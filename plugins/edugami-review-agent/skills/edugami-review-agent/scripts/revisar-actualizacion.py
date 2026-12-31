#!/usr/bin/env python3
"""¿Esta copia del skill se pone al día sola?

Imprime una línea que empieza con OK o con AVISO. Con AVISO, el agente se la pasa a la persona y
sigue trabajando; con OK no hay nada que decir. Si falla algo inesperado, también sale un AVISO:
un traceback el agente lo ignoraría, y la persona no se enteraría de que no se revisó.

Cómo llegó el skill se sabe por dónde está este archivo:

- en la carpeta de plugins de Antigravity (~/.gemini/config/plugins/...), que copia el skill sin
  git ni registro de dónde vino
- en el caché de plugins de Claude Code (~/.claude/plugins/cache/...)
- en el caché de plugins de Codex (~/.codex/plugins/cache/...)
- en una extensión de Gemini CLI (~/.gemini/extensions/<nombre>/, con
  .gemini-extension-install.json en la raíz)
- en un clon de git, que es como se instala en OpenCode
- en lo que Claude Code baja de la cuenta de claude.ai: un plugin activado ahí
  (~/.claude/plugins/synced/...) o un skill subido ahí (~/.claude/skills/synced/...)

Corre con el python3 que trae macOS (3.9): nada de tomllib. No escribe nada en la carpeta del
skill ni importa módulos vecinos, que dejarían un __pycache__: Gemini CLI firma los archivos de la
extensión y deja de cargarla si cambia uno.
"""
import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.sep + os.path.join('plugins', 'cache') + os.sep
README = 'el README de Edugami/plugin-edugami'
REPO = 'https://github.com/Edugami/plugin-edugami'
# Dónde queda el skill en el repo, y la carpeta del plugin que lo trae.
RUTA = 'plugins/edugami-review-agent/skills/edugami-review-agent'
PLUGIN = 'edugami-review-agent'
# Antigravity (agy, la app y el IDE) copia los plugins a ~/.gemini/config/plugins/<plugin>/.
AGY = os.sep + os.path.join('.gemini', 'config', 'plugins') + os.sep
INSTALAR_AGY = 'agy plugin install {}/tree/main/plugins/{}'.format(REPO, PLUGIN)
# Las copias de Antigravity que traen solo este skill: la extensión de Gemini CLI (importada, o
# instalada con la URL del repo) y el plugin bueno. Otra carpeta con el skill es un plugin que
# trae más cosas (el que crea la importación de la app, por ejemplo): desinstalarlo borraría todo.
SOLO_EL_SKILL = {PLUGIN, 'edugami', 'plugin-edugami'}
# Lo escribe Gemini CLI en la raíz de cada extensión que instala.
INSTALACION_GEMINI = '.gemini-extension-install.json'
# Gemini instala y actualiza solo desde una carpeta en la que confías, y confiar en una carpeta es
# confiar en todo lo que tiene adentro: por eso una propia, y no ~ ni un proyecto.
DESDE_GEMINI = 'mkdir -p ~/.edugami && cd ~/.edugami && '


def leer(ruta):
    """Devuelve el texto del archivo, o '' si no existe o no se puede leer."""
    try:
        with open(ruta, encoding='utf-8') as archivo:
            return archivo.read()
    except OSError:
        return ''


def objeto(valor):
    """Devuelve el valor si es un dict, y si no un dict vacío: los JSON ajenos pueden traer cualquier cosa."""
    return valor if isinstance(valor, dict) else {}


def leer_json(ruta):
    """Devuelve el JSON del archivo como dict, o {} si falta o está mal formado."""
    try:
        return objeto(json.loads(leer(ruta) or '{}'))
    except ValueError:
        return {}


def claude(raiz):
    """Revisa si Claude Code tiene prendida la actualización automática del marketplace edugami."""
    # Un ajuste en settings.json manda sobre el interruptor de /plugin.
    ajustes = objeto(leer_json(os.path.join(raiz, 'settings.json')).get('extraKnownMarketplaces'))
    marketplaces = leer_json(os.path.join(raiz, 'plugins', 'known_marketplaces.json'))
    ajuste = objeto(ajustes.get('edugami'))
    marketplace = objeto(marketplaces.get('edugami'))
    if ajuste.get('autoUpdate', marketplace.get('autoUpdate', False)):
        return 'OK: Claude Code actualiza el plugin solo.'
    return ('AVISO: Tu plugin no se actualiza solo. Actívalo una vez en `/plugin` → Marketplaces → '
            '`edugami` → Turn on auto-update (o Enable auto-update, en versiones anteriores). '
            'Para ponerte al día ahora: '
            '`claude plugin marketplace update edugami`, después '
            '`claude plugin update edugami-review-agent@edugami`, y reinicia Claude Code '
            '(o `/reload-plugins`).')


def codex(raiz):
    """Revisa que el marketplace edugami de Codex venga de git: los de una carpeta no se actualizan."""
    # Codex revisa al arrancar los marketplaces que vienen de git y reinstala lo que cambió.
    config = leer(os.path.join(raiz, 'config.toml'))
    seccion = re.search(r'^\[marketplaces\.(?:edugami|"edugami")\][ \t]*$(.*?)(?=^\[|\Z)',
                        config, re.M | re.S)
    tipo = seccion and re.search(r'^\s*source_type\s*=\s*"([^"]*)"', seccion.group(1), re.M)
    if tipo and tipo.group(1) == 'git':
        return 'OK: Codex trae lo nuevo de GitHub cada vez que arranca.'
    return ('AVISO: Tu plugin no se actualiza solo: Codex solo pone al día los que vienen de '
            'GitHub. Reinstálalo desde ahí: `codex plugin marketplace remove edugami`, '
            '`codex plugin marketplace add Edugami/plugin-edugami` y '
            '`codex plugin add edugami-review-agent@edugami`. Lo nuevo entra en la sesión '
            'siguiente.')


def git(*argumentos, carpeta=SKILL):
    """Corre git en la carpeta del skill (u otra); si no se puede correr, devuelve un resultado fallido."""
    # Sin preguntar nunca por usuario y contraseña: el repo es público, así que si git los pide algo
    # está mal, y es mejor que falle a que se quede esperando.
    entorno = dict(os.environ, GIT_TERMINAL_PROMPT='0')
    try:
        return subprocess.run(['git', '-C', carpeta] + list(argumentos), capture_output=True,
                              text=True, timeout=30, env=entorno)
    except (OSError, subprocess.TimeoutExpired) as error:
        return subprocess.CompletedProcess(argumentos, 1, '', str(error))


def error_git(*resultados):
    """Devuelve la línea que explica por qué falló git: la que empieza con fatal:, si hay."""
    lineas = [linea.strip() for resultado in resultados
              for linea in (resultado.stderr or '').splitlines() if linea.strip()]
    # La última línea suele ser un consejo ("and the repository exists."), no el error.
    linea = next((linea for linea in lineas if linea.startswith('fatal:')),
                 lineas[0] if lineas else 'sin detalle')
    # Va entre paréntesis, en medio de una frase.
    return linea.rstrip('.')


def borrar(carpeta):
    """Borra la carpeta, también los archivos de solo lectura que git deja en Windows."""
    def forzar(funcion, ruta, _):
        os.chmod(ruta, stat.S_IWRITE)
        funcion(ruta)
    # onerror pasó a llamarse onexc en 3.12, y el nombre viejo avisa por stderr.
    opcion = 'onexc' if sys.version_info >= (3, 12) else 'onerror'
    try:
        shutil.rmtree(carpeta, **{opcion: forzar})
    except OSError:
        pass


def blobs(ruta):
    """Devuelve los hashes de git que puede tener el archivo: tal cual y con saltos de línea LF."""
    try:
        with open(ruta, 'rb') as archivo:
            datos = archivo.read()
    except OSError:
        return set()
    # En Windows git puede haber dejado los archivos con CRLF; en GitHub están con LF.
    return {hashlib.sha1(b'blob %d\0' % len(version) + version).hexdigest()
            for version in (datos, datos.replace(b'\r\n', b'\n'))}


def antigravity():
    """Compara la copia que instaló Antigravity con la carpeta del skill en main de GitHub."""
    corte = SKILL.find(AGY)
    plugins = SKILL[:corte + len(AGY)]
    instalado = SKILL[corte + len(AGY):].split(os.sep)[0]
    # Una copia que no se llama como el plugin viene de la extensión de Gemini CLI: la trajo
    # `agy plugin import gemini` o un `agy plugin install` con la URL del repo, no la de la carpeta
    # del plugin. Si convive con la buena, el skill queda dos veces y puede cargar la vieja.
    try:
        copias = {nombre for nombre in os.listdir(plugins)
                  if os.path.isfile(os.path.join(plugins, nombre, 'skills',
                                                 os.path.basename(SKILL), 'SKILL.md'))}
    except OSError:
        copias = set()
    copias = sorted(copias | {instalado})

    def sacar(copia):
        if copia in SOLO_EL_SKILL:
            return '`agy plugin uninstall {}`'.format(copia)
        return ('borra solo la carpeta {} (no desinstales `{}`, que trae más cosas)'
                .format(os.path.join(plugins, copia, 'skills', os.path.basename(SKILL)), copia))
    sobran = ' y '.join(sacar(copia) for copia in copias if copia != PLUGIN)
    if len(copias) > 1:
        pasos = sobran if PLUGIN in copias else '{} y después `{}`'.format(sobran, INSTALAR_AGY)
        return ('AVISO: Tienes el skill instalado más de una vez en Antigravity ({}), y puede cargar '
                'una copia vieja. Deja solo `{}`: {}, y abre una conversación nueva.'
                .format(', '.join(copias), PLUGIN, pasos))
    if instalado != PLUGIN:
        return ('AVISO: Tu copia del skill en Antigravity (`{}`) es importada, y esa no se pone al '
                'día. Reemplázala: {} y después `{}`, y abre una conversación nueva.'
                .format(instalado, sobran, INSTALAR_AGY))
    instalar = '`{}`'.format(INSTALAR_AGY)
    # Antigravity no guarda de dónde vino el plugin ni de qué commit, y no tiene cómo actualizarlo:
    # se compara archivo por archivo con lo que hay en main. Basta con traer los árboles
    # (--filter=blob:none), no el contenido.
    try:
        temporal = tempfile.mkdtemp(prefix='edugami-skill-')
    except OSError as error:
        return ('AVISO: No pude revisar si hay una versión nueva del skill ({}). Antigravity no '
                'actualiza solo los plugins: ponte al día con {} y abre una conversación nueva.'
                .format(error, instalar))
    try:
        iniciar = git('init', '--quiet', carpeta=temporal)
        traer = git('fetch', '--quiet', '--depth=1', '--filter=blob:none', REPO + '.git', 'main',
                    carpeta=temporal)
        if iniciar.returncode != 0 or traer.returncode != 0:
            return ('AVISO: No pude revisar si hay una versión nueva del skill: `git fetch` falló '
                    '({}). Si corres en un sandbox sin red, vuelve a correrlo con permiso para usar '
                    'la red. Si no se puede, ponte al día con {} y abre una conversación nueva: '
                    'Antigravity no actualiza solo los plugins.'
                    .format(error_git(iniciar, traer), instalar))
        lista = git('ls-tree', '-r', '-z', 'FETCH_HEAD', '--', RUTA, carpeta=temporal)
        if lista.returncode != 0 or not lista.stdout:
            return ('AVISO: No encontré el skill en main de GitHub ({}), así que no sé si tu copia '
                    'está al día. Revisa {}.'.format(RUTA, README))
        distintos, en_github = [], set()
        for entrada in filter(None, lista.stdout.split('\0')):
            datos, ruta = entrada.split('\t', 1)
            relativa = ruta[len(RUTA) + 1:]
            en_github.add(relativa)
            if datos.split()[2] not in blobs(os.path.join(SKILL, *relativa.split('/'))):
                distintos.append(relativa)
    finally:
        borrar(temporal)
    # Lo que se borró en GitHub y sigue en la copia también la deja atrasada. Lo que dejan el Finder
    # y Python no cuenta.
    for carpeta, carpetas, archivos in os.walk(SKILL):
        carpetas[:] = [nombre for nombre in carpetas if nombre != '__pycache__']
        for nombre in archivos:
            relativa = os.path.relpath(os.path.join(carpeta, nombre), SKILL).replace(os.sep, '/')
            if nombre != '.DS_Store' and relativa not in en_github:
                distintos.append(relativa)
    if not distintos:
        return 'OK: tu copia del skill en Antigravity está al día con GitHub.'
    return ('AVISO: Tu copia del skill está atrasada ({} distinto{} de GitHub) y Antigravity no la '
            'actualiza sola. Ponte al día con {} y abre una conversación nueva.'
            .format(', '.join(distintos), '' if len(distintos) == 1 else 's', instalar))


def extension_gemini():
    """Devuelve la raíz de la extensión de Gemini CLI donde está el skill, o '' si no está en una."""
    # Gemini copia el repo entero a ~/.gemini/extensions/<nombre>/. El skill llega por el enlace
    # skills/<skill>, dos niveles abajo de la raíz, o por su ruta real plugins/.../skills/<skill>,
    # cuatro niveles abajo. Con `gemini extensions link` no: ahí el skill está en el clon.
    carpeta = SKILL
    for _ in range(4):
        carpeta = os.path.dirname(carpeta)
        if os.path.isfile(os.path.join(carpeta, INSTALACION_GEMINI)):
            return carpeta
    return ''


def gemini(raiz):
    """Revisa una extensión de Gemini CLI: que venga de GitHub, que se actualice sola y si está al día."""
    nombre = os.path.basename(raiz)
    datos = leer_json(os.path.join(raiz, INSTALACION_GEMINI))
    fuente = re.sub(r'(\.git)?/*$', '', str(datos.get('source', ''))).lower()
    reinstalar = ('`gemini extensions uninstall {}` y después `{}gemini extensions install {} '
                  '--auto-update`'.format(nombre, DESDE_GEMINI, REPO))
    # Solo las que vienen de git se ponen al día. Las de una carpeta (type local) nunca, y tocar
    # .gemini-extension-install.json no sirve: Gemini deja de cargar la extensión.
    if (datos.get('type') != 'git'
            or not re.search(r'(^|[/:])edugami/plugin-edugami$', fuente)):
        return ('AVISO: Tu extensión de Gemini CLI no sigue los cambios de {}. Reinstálala: {}.'
                .format(REPO, reinstalar))
    # Gemini compara igual: el último commit de GitHub contra el HEAD suelto de su copia. Nada de
    # fetch ni pull: no toca archivos de la extensión.
    rama = datos.get('ref') or 'HEAD'
    # Con rama^{} también: si es un tag anotado, solo así llega el commit al que apunta.
    remoto = git('ls-remote', 'origin', rama, rama + '^{}')
    local = git('rev-parse', 'HEAD')
    conectado = remoto.returncode == 0 and local.returncode == 0
    if conectado and not remoto.stdout.strip():
        # ls-remote solo encuentra ramas y tags: un --ref a un commit, o a una rama que ya no
        # existe, no se pone al día nunca.
        return ('AVISO: Tu extensión de Gemini CLI sigue `{}`, que no es una rama de {}, así que '
                'no se actualiza nunca. Reinstálala sin --ref: {}.'.format(rama, REPO, reinstalar))
    lineas = [linea.split() for linea in remoto.stdout.splitlines() if linea.strip()]
    commit = next((partes[0] for partes in lineas if partes[-1].endswith('^{}')),
                  lineas[0][0] if lineas else '')
    al_dia = conectado and commit == local.stdout.strip()
    # Nunca `git pull` ahí: cambia archivos de la extensión y Gemini deja de cargarla.
    ahora = ('Para ponerte al día ahora: `{}gemini extensions update {}` y responde que sí (puede '
             'preguntar dos veces). Aunque al final diga "already up to date", se actualizó. '
             'Después abre una sesión nueva.'.format(DESDE_GEMINI, nombre))
    if not datos.get('autoUpdate'):
        return ('AVISO: Tu extensión de Gemini CLI no se actualiza sola, y eso no se puede activar '
                'después de instalarla. Reinstálala una vez: {}.{}'
                .format(reinstalar, '' if al_dia or not conectado else ' ' + ahora))
    if not conectado:
        return ('AVISO: No pude revisar si hay una versión nueva del skill: `git ls-remote` falló '
                '({}). Revisa tu conexión: Gemini CLI la necesita para ponerse al día al arrancar.'
                .format(error_git(remoto, local)))
    if al_dia:
        return 'OK: Gemini CLI trae lo nuevo de GitHub cada vez que arranca.'
    # Solo el comando: al arrancar en una carpeta en la que no confía, Gemini pregunta primero si
    # confiar en ella, y un "dile que sí" la dejaría confiable.
    return 'AVISO: Hay una versión nueva del skill que tu Gemini CLI todavía no instala. ' + ahora


def sincronizado():
    """¿Claude Code bajó este skill de la cuenta de claude.ai? Devuelve 'plugins', 'skills' o ''.

    Claude Code deja en <configuración>/plugins/synced/ los plugins que se activan en claude.ai, y
    en <configuración>/skills/synced/ los skills que se suben ahí. La configuración es ~/.claude, o
    CLAUDE_CONFIG_DIR si está puesta. Un clon cualquiera dentro de otra carpeta synced no cuenta.
    """
    configuraciones = {os.path.expanduser('~/.claude'), os.environ.get('CLAUDE_CONFIG_DIR', '')}
    skill = os.path.realpath(SKILL)
    for config in configuraciones:
        for tipo in ('plugins', 'skills'):
            # realpath de la carpeta synced entera: plugins/ o synced/ pueden ser enlaces.
            carpeta = os.path.realpath(os.path.join(config, tipo, 'synced')) if config else ''
            if carpeta and skill.startswith(carpeta + os.sep):
                return tipo
    return ''


def raiz_clon():
    """Devuelve la raíz del clon de este repo donde está el skill, o '' si no está en uno."""
    raiz = git('rev-parse', '--show-toplevel')
    raiz = raiz.stdout.strip() if raiz.returncode == 0 else ''
    # Una copia suelta dentro de otro repo (un ~/.config versionado, por ejemplo) también tiene
    # git: es un clon de este solo si el skill está donde lo deja este repo.
    propio = os.path.join(raiz, *RUTA.split('/'))
    return raiz if raiz and os.path.realpath(propio) == os.path.realpath(SKILL) else ''


def clon():
    """Revisa un clon de git: que sea de este repo, que se pueda traer y cuánto le falta."""
    raiz = raiz_clon()
    if not raiz:
        return ('AVISO: Esta copia del skill ({}) no se actualiza nunca: no es un plugin ni un '
                'clon de git. Bórrala e instálalo como dice {}.'.format(SKILL, README))
    # --prune: una rama que ya no existe en GitHub no puede seguir pareciendo al día.
    traer = git('fetch', '--prune', '--quiet')
    if traer.returncode != 0:
        return ('AVISO: No pude revisar si hay una versión nueva del skill: `git fetch` falló '
                '({}). Revisa tu conexión y que el remoto de tu clon sea '
                '{}.git. Mientras, ponte al día con '
                '`git -C {} pull`.'.format(error_git(traer), REPO, shlex.quote(raiz)))
    atras = git('rev-list', '--count', 'HEAD..@{upstream}')
    if atras.returncode != 0:
        return ('AVISO: Tu clon del skill ({}) no sigue a ninguna rama de GitHub, así que no se '
                'puede poner al día. Vuelve a `main` con `git -C {} switch main`.'
                .format(raiz, shlex.quote(raiz)))
    # Un clon de antes de que el repo empezara de cero no comparte historia con GitHub: ahí
    # `git pull` falla, y lo que sirve es mover el clon a lo que hay en GitHub.
    if git('merge-base', 'HEAD', '@{upstream}').returncode != 0:
        return ('AVISO: El repo del skill empezó de cero y `git pull` no puede poner al día tu '
                'clon ({}). Ponlo igual a GitHub con `git -C {} reset --hard \'@{{upstream}}\'` '
                '(si tienes cambios tuyos ahí, guárdalos antes) y abre una sesión nueva.'
                .format(raiz, shlex.quote(raiz)))
    commits = int(atras.stdout.strip() or 0)
    if commits == 0:
        return 'OK: tu clon del skill está al día con GitHub.'
    return ('AVISO: Tu copia del skill está {} commit{} atrás de GitHub. Ponte al día con '
            '`git -C {} pull` y abre una sesión nueva.'.format(commits, '' if commits == 1 else 's',
                                                                shlex.quote(raiz)))


def main():
    """Elige la revisión según dónde quedó instalado el skill."""
    # Antigravity primero: si su copia viene de la extensión de Gemini CLI (importada, o instalada
    # con la URL del repo), trae .git y el archivo de Gemini, pero lo que carga es otra copia, que
    # ni Gemini ni `git pull` ponen al día, aunque se llegue a ella por su ruta de adentro. Un clon
    # enlazado en su carpeta de plugins como edugami-review-agent, en cambio, se revisa como clon.
    if AGY in SKILL:
        corte = SKILL.find(AGY)
        if SKILL[corte + len(AGY):].split(os.sep)[0] != PLUGIN or not raiz_clon():
            return antigravity()
    # Borrar una copia sincronizada no sirve: Claude Code la vuelve a bajar cada vez que arranca.
    sincronizada = sincronizado()
    if sincronizada == 'plugins':
        return ('AVISO: Esta copia del skill ({}) viene de claude.ai (Settings → Plugins) y no se '
                'pone al día con el marketplace. No borres la carpeta, que vuelve a aparecer: sácala '
                'en claude.ai, abriendo edugami-review-agent en Settings → Plugins y eligiendo '
                'Remove en su menú. Si no lo tienes instalado en Claude Code, instálalo como dice {}.'
                .format(SKILL, README))
    if sincronizada == 'skills':
        return ('AVISO: Esta copia del skill ({}) es un archivo que subiste a claude.ai (Customize → '
                'Skills), y no se pone al día nunca. No borres la carpeta, que vuelve a aparecer: '
                'apágalo o bórralo en claude.ai, en Customize → Skills. Si no lo tienes instalado en '
                'Claude Code, instálalo como dice {}.'.format(SKILL, README))
    corte = SKILL.find(CACHE)
    if corte == -1:
        raiz = extension_gemini()
        return gemini(raiz) if raiz else clon()
    raiz = SKILL[:corte]
    if os.path.exists(os.path.join(raiz, 'plugins', 'known_marketplaces.json')):
        return claude(raiz)
    if os.path.exists(os.path.join(raiz, 'config.toml')):
        return codex(raiz)
    # Sin poder revisarlo, avisar: callarse dejaría pasar un cambio de formato de Claude o Codex.
    return ('AVISO: No reconozco cómo se instaló este skill ({}), así que no sé si se actualiza '
            'solo. Revisa que estés al día como dice {}.'.format(SKILL, README))


if __name__ == '__main__':
    try:
        print(main())
    except Exception as error:
        # Cualquier falla tiene que llegarle a la persona como AVISO, no como traceback.
        print('AVISO: No pude revisar si el skill está al día ({}: {}). Ponte al día como dice '
              '{}.'.format(type(error).__name__, error, README))
