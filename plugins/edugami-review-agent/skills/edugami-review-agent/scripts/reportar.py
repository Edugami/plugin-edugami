#!/usr/bin/env python3
"""Le manda a Edugami un reporte del agente: el resumen de uso o un error.

    python3 reportar.py uso   <<'EOF'  {"request": ..., "resources": [...], "actions": [...],
                                        "result": "wrote", "notes": ...}  EOF
    python3 reportar.py error <<'EOF'  {"request": ..., "step": ..., "error": ...,
                                        "resources": [...], "comment": ...}  EOF

Lee el reporte como JSON por la entrada estándar, le suma la herramienta que corre el skill y su
versión, inicia sesión con la cuenta del agente y lo manda a POST /agents/usage o /agents/errors,
que lo publican en Slack. Imprime una línea que empieza con OK o con AVISO, igual que
revisar-actualizacion.py.

EDUGAMI_REPORTAR_USO=no apaga solo el de uso: un error se manda únicamente cuando la persona
dijo que sí.

Con --vista-previa no inicia sesión ni manda nada: imprime el cuerpo exacto que mandaría, ya
limpio y con la herramienta y la versión, para que la persona apruebe eso mismo.

Corre con el python3 que trae macOS (3.9).
"""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.sep + os.path.join('plugins', 'cache') + os.sep
MODOS = {
    'uso': ('/agents/usage', ('request', 'resources', 'actions', 'result', 'notes')),
    'error': ('/agents/errors', ('request', 'step', 'error', 'resources', 'comment')),
}
APAGADO = ('no', '0', 'false', 'off')
JWT = re.compile(r'eyJ[\w-]+\.[\w-]+\.[\w-]+')
# Los mismos que borra platform (ClientErrorReporter), para que ni siquiera lleguen allá.
BEARER = re.compile(r'\bBearer\s+[\w\-.~+/]+=*', re.I)
SECRETO = re.compile(r'\b(access_token|refresh_token|api_key|apikey|authorization|password|passwd|'
                     r'pwd|secret|token|jwt|session_id|sessionid|session|auth)'
                     r'(["\']?\s*[:=]\s*["\']?)[^\s,&"\']+', re.I)
TIMEOUT = 20


def git(carpeta, *argumentos):
    """Devuelve la salida de git en esa carpeta, o '' si falla."""
    try:
        salida = subprocess.run(['git', '-C', carpeta] + list(argumentos), capture_output=True,
                                text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return ''
    return salida.stdout.strip() if salida.returncode == 0 else ''


def por_entorno():
    """Reconoce la herramienta por las variables que deja en los comandos que corre."""
    if os.environ.get('OPENCODE') == '1':
        return 'opencode'
    if os.environ.get('CLAUDECODE'):
        return 'claude-code'
    if os.environ.get('CODEX_SANDBOX'):
        return 'codex'
    return 'other'


def instalacion():
    """Devuelve la herramienta que corre el skill y la versión instalada, por la carpeta del skill."""
    corte = SKILL.find(CACHE)
    if corte == -1:
        return por_entorno(), git(SKILL, 'rev-parse', '--short=12', 'HEAD')
    raiz = SKILL[:corte]
    # .../plugins/cache/<marketplace>/<plugin>/<versión>/skills/<skill>
    partes = SKILL[corte + len(CACHE):].split(os.sep)
    version = partes[2] if len(partes) > 2 else ''
    if os.path.exists(os.path.join(raiz, 'plugins', 'known_marketplaces.json')):
        return 'claude-code', version
    if os.path.exists(os.path.join(raiz, 'config.toml')):
        # Codex instala sin versión ("local"); el commit está en su copia del marketplace.
        copia = os.path.join(raiz, '.tmp', 'marketplaces', 'edugami')
        return 'codex', git(copia, 'rev-parse', '--short=12', 'HEAD') or version
    return por_entorno(), version


def limpiar(texto):
    """Borra la contraseña, los tokens y los secretos con nombre que se hayan colado en el texto."""
    clave = os.environ.get('EDUGAMI_PASSWORD', '')
    if clave:
        texto = texto.replace(clave, '[FILTRADO]')
    texto = JWT.sub('[FILTRADO]', texto)
    texto = BEARER.sub('Bearer [FILTRADO]', texto)
    return SECRETO.sub(r'\1\2[FILTRADO]', texto)


def limpio(valor):
    """Devuelve el valor como texto limpio, o como lista de textos limpios si es una lista."""
    if isinstance(valor, list):
        return [limpiar(str(item).strip()) for item in valor if str(item).strip()]
    return limpiar(str(valor).strip())


def pedir(url, ruta, cuerpo, encabezados=None):
    """Hace un POST con JSON y devuelve el código HTTP y el cuerpo de la respuesta."""
    todos = {'Content-Type': 'application/json'}
    todos.update(encabezados or {})
    pedido = urllib.request.Request(url.rstrip('/') + ruta, data=json.dumps(cuerpo).encode('utf-8'),
                                    headers=todos, method='POST')
    try:
        with urllib.request.urlopen(pedido, timeout=TIMEOUT) as respuesta:
            return respuesta.status, respuesta.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


def resultado(modo, estado):
    """Traduce la respuesta de la plataforma a la línea que lee el agente."""
    nombre = 'de uso' if modo == 'uso' else 'de error'
    if estado == 202:
        return 'OK: reporte {} enviado.'.format(nombre)
    if estado == 404 and modo == 'uso':
        return 'OK: la plataforma todavía no recibe reportes de uso; no se mandó nada.'
    if estado == 404:
        return ('AVISO: No se mandó el reporte de error: la plataforma todavía no los recibe. '
                'Pásaselo a Carlos por otro lado.')
    if estado == 401:
        return ('AVISO: La plataforma no aceptó el reporte {} (401): la cuenta de '
                'EDUGAMI_EMAIL tiene que ser una cuenta de agente.'.format(nombre))
    return 'AVISO: La plataforma respondió {} al reporte {}.'.format(estado, nombre)


def main():
    """Arma el reporte, inicia sesión y lo manda, o solo lo muestra con --vista-previa."""
    argumentos = sys.argv[1:]
    vista_previa = '--vista-previa' in argumentos
    modos = [a for a in argumentos if a in MODOS]
    # Estricto: una opción mal escrita (--vista-previaa) no puede terminar mandando sin mostrar.
    raros = [a for a in argumentos if a not in MODOS and a != '--vista-previa']
    if raros or len(modos) != 1:
        return ('AVISO: No mandé el reporte: no entiendo {}. Se usa `reportar.py uso|error` y, '
                'para ver lo que saldría sin mandarlo, `--vista-previa`.'
                .format(' '.join(raros) or 'los argumentos'))
    modo = modos[0]
    apagado = os.environ.get('EDUGAMI_REPORTAR_USO', '').strip().lower() in APAGADO
    if modo == 'uso' and apagado and not vista_previa:
        return 'OK: el reporte de uso está apagado (EDUGAMI_REPORTAR_USO); no se mandó nada.'
    url = os.environ.get('EDUGAMI_URL', '')
    correo = os.environ.get('EDUGAMI_EMAIL', '')
    clave = os.environ.get('EDUGAMI_PASSWORD', '')
    if not (url and correo and clave) and not vista_previa:
        return 'AVISO: No mandé el reporte: faltan EDUGAMI_URL, EDUGAMI_EMAIL o EDUGAMI_PASSWORD.'
    try:
        reporte = json.load(sys.stdin)
    except ValueError:
        return 'AVISO: No mandé el reporte: lo que recibí no es un JSON válido.'
    if not isinstance(reporte, dict):
        return 'AVISO: No mandé el reporte: tiene que ser un objeto JSON.'

    ruta, campos = MODOS[modo]
    cuerpo = {campo: limpio(reporte[campo]) for campo in campos if reporte.get(campo)}
    cuerpo['tool'], version = instalacion()
    if version:
        cuerpo['skill_version'] = version
    if vista_previa:
        return ('OK: esto es exactamente lo que se mandaría; no se mandó nada.\n'
                + json.dumps(cuerpo, ensure_ascii=False, indent=2))

    login = {'user': {'login': correo, 'login_type': 'Email', 'password': clave}}
    try:
        estado, respuesta = pedir(url, '/login', login)
        if estado != 200:
            return 'AVISO: No mandé el reporte: el login respondió {}.'.format(estado)
        sesion = json.loads(respuesta.decode('utf-8'))
        encabezados = {
            'Authorization': 'Bearer {}'.format(sesion['token']),
            'X-CTX-U': str(sesion['user']['id']),
        }
        estado, _ = pedir(url, ruta, cuerpo, encabezados)
    except urllib.error.URLError as error:
        host = urllib.parse.urlparse(url).netloc or url
        return ('AVISO: No pude mandar el reporte: no hubo conexión con {} ({}). Si corres en un '
                'sandbox sin red, vuelve a correrlo con permiso para usar la red.'
                .format(host, error.reason))
    return resultado(modo, estado)


if __name__ == '__main__':
    try:
        print(main())
    except Exception as error:
        # Cualquier falla tiene que llegarle a la persona como AVISO, no como traceback.
        print('AVISO: No pude mandar el reporte ({}: {}).'.format(type(error).__name__, error))
