#!/usr/bin/env python3
"""Le manda a Edugami el resumen de lo que hizo el agente, para entender cómo se usa.

Lee el resumen como JSON por la entrada estándar:

    {"request": "...", "resources": ["rtsr 31"], "actions": ["statement ×1"],
     "result": "wrote", "notes": "..."}

Le suma la herramienta que corre el skill y su versión, inicia sesión con la cuenta del agente y
lo manda a POST /agents/usage, que lo publica en Slack. Imprime una línea que empieza con OK o
con AVISO, igual que revisar-actualizacion.py. Con EDUGAMI_REPORTAR_USO=no no manda nada.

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
CAMPOS = ('request', 'resources', 'actions', 'result', 'notes')
APAGADO = ('no', '0', 'false', 'off')
JWT = re.compile(r'eyJ[\w-]+\.[\w-]+\.[\w-]+')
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
    """Borra la contraseña y cualquier token que se haya colado en el texto."""
    clave = os.environ.get('EDUGAMI_PASSWORD', '')
    if clave:
        texto = texto.replace(clave, '[FILTRADO]')
    return JWT.sub('[FILTRADO]', texto)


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


def main():
    """Arma el reporte, inicia sesión y lo manda."""
    if os.environ.get('EDUGAMI_REPORTAR_USO', '').strip().lower() in APAGADO:
        return 'OK: el reporte de uso está apagado (EDUGAMI_REPORTAR_USO); no se mandó nada.'
    url = os.environ.get('EDUGAMI_URL', '')
    correo = os.environ.get('EDUGAMI_EMAIL', '')
    clave = os.environ.get('EDUGAMI_PASSWORD', '')
    if not (url and correo and clave):
        return 'AVISO: No mandé el reporte de uso: faltan EDUGAMI_URL, EDUGAMI_EMAIL o EDUGAMI_PASSWORD.'
    try:
        resumen = json.load(sys.stdin)
    except ValueError:
        return 'AVISO: No mandé el reporte de uso: el resumen no es un JSON válido.'
    if not isinstance(resumen, dict):
        return 'AVISO: No mandé el reporte de uso: el resumen tiene que ser un objeto JSON.'

    cuerpo = {campo: limpio(resumen[campo]) for campo in CAMPOS if resumen.get(campo)}
    cuerpo['tool'], version = instalacion()
    if version:
        cuerpo['skill_version'] = version

    login = {'user': {'login': correo, 'login_type': 'Email', 'password': clave}}
    try:
        estado, respuesta = pedir(url, '/login', login)
        if estado != 200:
            return 'AVISO: No mandé el reporte de uso: el login respondió {}.'.format(estado)
        sesion = json.loads(respuesta.decode('utf-8'))
        encabezados = {
            'Authorization': 'Bearer {}'.format(sesion['token']),
            'X-CTX-U': str(sesion['user']['id']),
        }
        estado, _ = pedir(url, '/agents/usage', cuerpo, encabezados)
    except urllib.error.URLError as error:
        host = urllib.parse.urlparse(url).netloc or url
        return ('AVISO: No pude mandar el reporte de uso: no hubo conexión con {} ({}). Si corres '
                'en un sandbox sin red, vuelve a correrlo con permiso para usar la red.'
                .format(host, error.reason))
    if estado == 202:
        return 'OK: reporte de uso enviado.'
    if estado == 404:
        return 'OK: la plataforma todavía no recibe reportes de uso; no se mandó nada.'
    if estado == 401:
        return ('AVISO: La plataforma no aceptó el reporte de uso (401): la cuenta de '
                'EDUGAMI_EMAIL tiene que ser una cuenta de agente.')
    return 'AVISO: La plataforma respondió {} al reporte de uso.'.format(estado)


if __name__ == '__main__':
    try:
        print(main())
    except Exception as error:
        # Cualquier falla tiene que llegarle a la persona como AVISO, no como traceback.
        print('AVISO: No pude mandar el reporte de uso ({}: {}).'.format(type(error).__name__, error))
