#!/usr/bin/env python3
"""¿Esta copia del skill se pone al día sola?

Imprime una línea que empieza con OK o con AVISO. Con AVISO, el agente se la pasa a la persona y
sigue trabajando; con OK no hay nada que decir. Si falla algo inesperado, también sale un AVISO:
un traceback el agente lo ignoraría, y la persona no se enteraría de que no se revisó.

Cómo llegó el skill se sabe por dónde está este archivo:

- en el caché de plugins de Claude Code (~/.claude/plugins/cache/...)
- en el caché de plugins de Codex (~/.codex/plugins/cache/...)
- en un clon de git, que es como se instala en OpenCode

Corre con el python3 que trae macOS (3.9): nada de tomllib.
"""
import json
import os
import re
import shlex
import subprocess

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.sep + os.path.join('plugins', 'cache') + os.sep
README = 'el README de Edugami/plugin-edugami'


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
            '`edugami` → Enable auto-update. Para ponerte al día ahora: '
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


def git(*argumentos):
    """Corre git en la carpeta del skill; si no se puede correr, devuelve un resultado fallido."""
    # Sin preguntar nunca por usuario y contraseña: el repo es público, así que si git los pide algo
    # está mal, y es mejor que falle a que se quede esperando.
    entorno = dict(os.environ, GIT_TERMINAL_PROMPT='0')
    try:
        return subprocess.run(['git', '-C', SKILL] + list(argumentos), capture_output=True,
                              text=True, timeout=30, env=entorno)
    except (OSError, subprocess.TimeoutExpired) as error:
        return subprocess.CompletedProcess(argumentos, 1, '', str(error))


def clon():
    """Revisa un clon de git: que sea de este repo, que se pueda traer y cuánto le falta."""
    raiz = git('rev-parse', '--show-toplevel')
    raiz = raiz.stdout.strip() if raiz.returncode == 0 else ''
    # Una copia suelta dentro de otro repo (un ~/.config versionado, por ejemplo) también tiene
    # git: es un clon de este solo si el skill está donde lo deja este repo.
    propio = os.path.join(raiz, 'plugins', 'edugami-review-agent', 'skills', 'edugami-review-agent')
    if not raiz or os.path.realpath(propio) != os.path.realpath(SKILL):
        return ('AVISO: Esta copia del skill ({}) no se actualiza nunca: no es un plugin ni un '
                'clon de git. Bórrala e instálalo como dice {}.'.format(SKILL, README))
    # --prune: una rama que ya no existe en GitHub no puede seguir pareciendo al día.
    traer = git('fetch', '--prune', '--quiet')
    if traer.returncode != 0:
        error = (traer.stderr.strip().splitlines() or ['sin detalle'])[-1]
        return ('AVISO: No pude revisar si hay una versión nueva del skill: `git fetch` falló '
                '({}). Revisa tu conexión y que el remoto de tu clon sea '
                'https://github.com/Edugami/plugin-edugami.git. Mientras, ponte al día con '
                '`git -C {} pull`.'.format(error, shlex.quote(raiz)))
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
    corte = SKILL.find(CACHE)
    if corte == -1:
        return clon()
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
