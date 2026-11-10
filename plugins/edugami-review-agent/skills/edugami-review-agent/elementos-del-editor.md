# Imágenes, diagramas y otros elementos del editor

Enunciados, explicaciones, alternativas y descripciones de bloques son el HTML que guarda el
editor de la plataforma. Además de texto y fórmulas, su barra inserta **elementos**: imágenes,
diagramas, GeoGebra, iframes, referencias, columnas y tablas; en planificaciones, también
menciones con `@`. Cada uno tiene una forma fija en el HTML. Acá está cuál es, qué puedes hacer
con cada uno y cómo subir un archivo.

## Por qué importa la forma exacta

- **El backend guarda tu HTML tal cual.** `statement`, `explanation` y compañía no pasan por
  ningún sanitizador, y las vistas que no son el editor (la del alumno, por ejemplo) pintan ese
  HTML sin procesarlo.
- **El editor no.** Cuando alguien abre la pregunta en la plataforma, el editor relee el HTML
  y se queda solo con lo que reconoce. Cuando esa persona guarda, lo demás desaparece de la base.

Juntas, esas dos cosas hacen que un elemento mal armado **se vea bien** —el GET lo devuelve, el
alumno lo ve— hasta el día en que una persona edita esa pregunta, y ahí se pierde sin aviso.
Releer después de escribir no lo detecta: hay que escribir con la forma que el editor entiende.

## Cómo reconocer cada elemento

| Elemento (botón de la barra) | Cómo se ve en el HTML | Qué puedes hacer |
|---|---|---|
| Imagen | `<img src="https://edugamifotos.s3.amazonaws.com/…" class="image-katex" style="width: 80%;">` | Agregar o reemplazar una (ver abajo), corregir su `alt` |
| Diagrama (Beta) | un `<img>` con `data-is-diagram="true"` y `data-diagram-url="https://…_diagrama.json"` | Leerlo, editarlo o crear uno, **siempre como versión nueva**. Ver "Diagramas" |
| GeoGebra | un `<img>` con `data-is-geogebra="true"`, `data-geogebra-url="https://…/geogebra/ggb/….ggb"` y a veces `data-geogebra-crop-*` | Leerlo, editarlo o crear uno, **siempre como versión nueva**. Ver "GeoGebra" |
| Fórmula | `<span class="katex __se__katex" data-exp="\frac{1}{2}" …>` con el HTML de KaTeX adentro (a veces envuelto en `<span class="math math-inline">`) | Lo de la regla 2 del SKILL: reemplazos puntuales. El LaTeX está en `data-exp` |
| IFrame | `<div class="iframe-wrapper eg--iframe-wrapper" src="URL" width="500" height="500" …><iframe src="URL" …></iframe></div>` | Agregar uno (ver abajo) |
| Link de YouTube pegado | `<div data-youtube-video><iframe src="https://www.youtube-nocookie.com/embed/…"></iframe></div>` | Dejarlo como está |
| Referencia | `<span data-type="reference-container" …><sup data-type="reference" data-reference-id="1">1</sup><span id="ref-content-1" class="d-none">texto de la nota</span></span>` | Corregir el texto de la nota, que va escondido en el `span.d-none` |
| Columnas | `<div data-type="columns" data-columns="2" data-widths='["50%","50%"]' …>` con un `<div data-type="column" data-width="50%" …>` por columna | Editar lo que hay dentro de cada columna. `data-widths` es JSON: si queda inválido, el editor no abre |
| Tabla | `<table>` con `data-color`, `data-borders`, `data-header`…, y `data-background` / `data-valign` en las celdas | Editar el texto de las celdas. Los `data-*` son el estilo: no los toques. El botón «Columnas» ya no crea el bloque de arriba: inserta una tabla de una fila con `data-borders="none"` |
| Mención de pregunta (planificación) | `<span class="question-mention" data-question-id="<id del rtsr>">Pregunta 3</span>` | Dejarla. Manda `data-question-id`; el texto es una foto del número |
| Mención de estrategia (planificación) | `<span class="teaching-strategy-mention" style="…" data-strategy-slug="<slug>">Nombre</span>` | Dejarla. Manda el slug; el texto es una foto del nombre |

Markdown y Mathpix también están en la barra, pero no dejan huella: convierten lo que se pega en
contenido normal.

Las imágenes que ya están pueden traer más atributos que los de la tabla. Déjalos como están.

## Ningún elemento se pierde en una edición

Esto vale para **todo** campo que traiga elementos, también los de prosa libre que el SKILL te
deja reescribir enteros: reescribes el texto, pero cada elemento se copia tal cual. A un diagrama
que pierde su `data-diagram-url` no se le nota nada, pero desde ahí "Editar" lo abre como una
foto plana y hay que rehacerlo desde cero.

Antes de mandar el lote, compara la etiqueta de cada elemento del original con las del nuevo,
atributos incluidos. Contarlos no basta: perder una fórmula y duplicar otra deja la misma
cantidad.

```python
import re
from collections import Counter

ETIQUETA = re.compile(r'<([a-z]+)\b(?:[^>"\']|"[^"]*"|\'[^\']*\')*>')
MARCAS = ('data-exp=', 'eg--iframe-wrapper', 'data-youtube-video', 'data-reference-id',
          'data-type="columns"', 'data-type="column"', 'question-mention',
          'teaching-strategy-mention')

def huella(html):
    """La etiqueta de apertura de cada elemento del editor, con sus atributos."""
    return Counter(m.group(0) for m in ETIQUETA.finditer(html)
                   if m.group(1) in ('img', 'iframe', 'table', 'tr', 'th', 'td')
                   or any(marca in m.group(0) for marca in MARCAS))

def diferencia(original, nuevo):
    """Las etiquetas que desaparecen y las que aparecen."""
    antes, despues = huella(original), huella(nuevo)
    return list((antes - despues).elements()), list((despues - antes).elements())

se_van, llegan = diferencia(original, nuevo)
```

Las dos listas tienen que ser exactamente lo que cambias a propósito: vacías si solo tocas texto
(también el de una celda o el de la nota de una referencia), o la etiqueta vieja y la nueva si
reemplazas una imagen o pones la versión nueva de un diagrama o un GeoGebra. Cualquier otra cosa
es un elemento perdido, duplicado o alterado: no lo mandes.

## Chrome sin ventana

El PNG de un diagrama o de un GeoGebra se dibuja en Chrome, sin abrir ventanas. Esta función abre
una página y espera, en tiempo real, a que una expresión de JavaScript devuelva algo. Las funciones
de "Diagramas" y "GeoGebra" la usan: ponla en el mismo archivo. Necesita Google Chrome (o su ruta
en `CHROME`) y Python 3, en macOS o Linux.

```python
import fcntl, json, os, select, shutil, tempfile, time

CHROME = (os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium')
          or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')

def esperar_en_chrome(url, expresion, limite=90):
    """Abre `url` en Chrome sin ventana y devuelve `expresion` (JS) cuando deja de ser vacía.
    Habla con Chrome por el protocolo de DevTools en un pipe, así que espera lo que tarde la
    página. Con --dump-dom y un presupuesto de tiempo virtual, la plataforma —una app completa—
    a veces no alcanzaba a dibujar antes de que Chrome entregara el resultado."""
    with tempfile.TemporaryDirectory() as tmp:
        chrome_lee, yo_escribo = os.pipe()   # Chrome lee los comandos en su fd 3
        yo_leo, chrome_escribe = os.pipe()   # y escribe las respuestas en su fd 4
        lejos = [fcntl.fcntl(fd, fcntl.F_DUPFD, 10) for fd in (chrome_lee, chrome_escribe)]
        nulo = os.open(os.devnull, os.O_RDWR)
        pid = os.posix_spawn(CHROME, [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                                      f'--user-data-dir={tmp}/perfil', '--remote-debugging-pipe',
                                      'about:blank'], os.environ,
                             file_actions=[(os.POSIX_SPAWN_DUP2, lejos[0], 3),
                                           (os.POSIX_SPAWN_DUP2, lejos[1], 4),
                                           (os.POSIX_SPAWN_DUP2, nulo, 1),
                                           (os.POSIX_SPAWN_DUP2, nulo, 2)])
        for fd in (chrome_lee, chrome_escribe, *lejos, nulo):
            os.close(fd)
        # Sin bloquear: si Chrome deja de leer, escribir también tiene que respetar el plazo.
        os.set_blocking(yo_escribo, False)
        fin, pendiente, ids = time.time() + limite, b'', iter(range(1, 1 << 30))

        def comando(metodo, params=None, sesion=None):
            nonlocal pendiente
            pedido = {'id': next(ids), 'method': metodo, 'params': params or {}}
            if sesion:
                pedido['sessionId'] = sesion
            salida = json.dumps(pedido).encode() + b'\0'
            while salida:  # un pedido grande no cabe entero en el pipe: sale por partes
                if not select.select([], [yo_escribo], [], max(0, fin - time.time()))[1]:
                    raise RuntimeError('Chrome no recibió el pedido a tiempo')
                try:
                    salida = salida[os.write(yo_escribo, salida):]
                except BlockingIOError:
                    pass
                except BrokenPipeError:
                    raise RuntimeError('Chrome se cerró')
            while True:
                while b'\0' not in pendiente:
                    if not select.select([yo_leo], [], [], max(0, fin - time.time()))[0]:
                        raise RuntimeError('La página no respondió a tiempo')
                    trozo = os.read(yo_leo, 1 << 20)
                    if not trozo:
                        raise RuntimeError('Chrome se cerró')
                    pendiente += trozo
                mensaje, pendiente = pendiente.split(b'\0', 1)
                respuesta = json.loads(mensaje)
                if respuesta.get('id') == pedido['id']:
                    if 'error' in respuesta:
                        raise RuntimeError(respuesta['error'].get('message'))
                    return respuesta.get('result', {})

        try:
            pestana = comando('Target.createTarget', {'url': url})['targetId']
            sesion = comando('Target.attachToTarget', {'targetId': pestana, 'flatten': True})['sessionId']
            while time.time() < fin:
                valor = comando('Runtime.evaluate', {'expression': expresion, 'returnByValue': True},
                                sesion)['result'].get('value')
                if valor:
                    return valor
                time.sleep(0.25)
            raise RuntimeError('La página no respondió a tiempo')
        finally:
            try:
                comando('Browser.close')
            except Exception:
                os.kill(pid, 9)
            os.waitpid(pid, 0)
            os.close(yo_escribo)
            os.close(yo_leo)
```

## Diagramas

El botón **Diagrama** abre un editor de esquemas (formas, flechas, textos, íconos, fórmulas,
imágenes). Al insertar, sube dos archivos al bucket y el contenido guarda solo un `<img>`:

```html
<img src="https://edugamifotos.s3.amazonaws.com/production/files/editor/39438/1794268820_…_diagrama.png"
     alt="…" data-is-diagram="true"
     data-diagram-url="https://edugamifotos.s3.amazonaws.com/production/files/editor/39438/1794268820_…_diagrama.json"
     class="image-katex" style="width: 80%;">
```

- `src` es el **PNG**: lo que ve el alumno y lo que sale en el PDF.
- `data-diagram-url` es la **fuente editable**, un JSON. La plataforma la vuelve a abrir desde
  ahí cuando una persona hace clic en la imagen → **Editar**.
- Cada vez que alguien guarda, se crean dos archivos nuevos; nada se sobrescribe. Una pregunta
  copiada apunta a los archivos viejos, así que editar una nunca cambia la otra.

### Leer el JSON

No necesita token: el bucket es público.

```bash
curl -s "$DIAGRAM_URL" -o /tmp/diagrama.json
```

En diagramas antiguos `data-diagram-url` puede ser `data:application/json;base64,…` en vez de una
URL: decodifica el base64.

Así se ve uno real, hecho con la plantilla "Título del proceso" y recortado a tres nodos y una
flecha:

```json
{
  "version": 1,
  "nodes": [
    { "id": "n_1a9a6b44cf", "kind": "text", "role": "title", "x": 0, "y": 0, "w": 705, "h": 31.5,
      "text": "Título del proceso",
      "style": { "font": "Lexend", "size": 22, "weight": 500, "italic": false, "underline": false, "ink": "navy", "align": "center" } },
    { "id": "n_27138d992b", "kind": "rect", "x": 0, "y": -93.6, "w": 150, "h": 70,
      "color": "green", "fillMode": "tint", "dashed": false, "text": "Paso 1",
      "style": { "font": "Lexend", "size": 18, "weight": 500, "italic": false, "underline": false, "ink": "navy", "align": "center" } },
    { "id": "n_42b4f796b0", "kind": "rect", "x": -56, "y": 181.3, "w": 150, "h": 70,
      "color": "purple", "fillMode": "tint", "dashed": false, "text": "Paso 2",
      "style": { "font": "Lexend", "size": 18, "weight": 500, "italic": false, "underline": false, "ink": "navy", "align": "center" } }
  ],
  "edges": [
    { "id": "e_0520402ce9",
      "from": { "nodeId": "n_27138d992b", "side": "auto" },
      "to": { "nodeId": "n_42b4f796b0", "side": "auto" },
      "routing": "straight", "bend": 0, "ink": "navy", "width": "thin", "dashed": false,
      "headStart": "none", "headEnd": "arrow", "label": "" }
  ],
  "groups": [],
  "altText": ""
}
```

**Cada nodo** trae `id`, `kind`, `x` e `y` (su esquina superior izquierda, en px del lienzo; `y`
crece hacia abajo), `w`, `h` y, si está girado, `rotation` en grados. El resto depende del `kind`:

| `kind` | Campos propios |
|---|---|
| `rect`, `circle`, `oval`, `rhombus`, `triangle`, `bubble` (globo de diálogo), `blockArrow` (flecha gruesa), `container` (marco) | `text` (en un `container`, su título), `color` (`green`, `purple`, `orange`, `sky`, `pink`, `yellow`, `navy`), `fillMode` (`tint` = su color en claro, `white`, `none`), `dashed`, `style` |
| `text` | `text`, `role` (`title`, `body`, `paragraph`, `small`, `label`), `style` |
| `formula` | `latex`, `fontSize`, `ink` |
| `image` | `src`, y opcionales: `crop`, `mask`, `frame`, `frameColor`, `grayscale`, `brightness`, `contrast` |
| `icon` | `name` (el ícono de Material Design, como `mdiAtom`), `path` (su dibujo en SVG), `ink`, `badge` opcional |

`text` es texto plano, con `\n` entre párrafos. `style` trae `font` (`Lexend` o `Lato`), `size`,
`weight`, `italic`, `underline`, `ink` (los colores de `color` más `gray`) y `align`.

**Cada flecha** (`edges[]`) va de `from` a `to`, y cada punta es `{ "nodeId", "side" }` si está
pegada a un nodo (`side`: `top`, `right`, `bottom`, `left` o `auto`) o `{ "x", "y" }` si quedó
suelta. Las puntas dibujadas las dicen `headStart` y `headEnd` (`none`, `arrow`, `dot`): lo normal
es `headEnd: "arrow"`, que apunta a `to`. Además trae `label` (su texto), `routing` (`straight`,
`curve`, `elbow`), `bend`, `ink`, `width` (`thin`, `thick`) y `dashed`.

`groups[]` son agrupaciones (`{ "id", "nodeIds": [...] }`) y `altText` la descripción, que pasa a
ser el `alt` del `<img>`. `margin` es el blanco alrededor del PNG, en px (de 0 a 64; 16 en uno
nuevo). Si falta, el diagrama es de antes y usa 32. Una foto (una imagen sola que cubre todo el
contenido) sale de borde a borde, sin margen, diga lo que diga `margin`.

El orden de `nodes[]` es el de dibujo —lo de atrás primero—, no el de lectura. Para seguir un
proceso o un ciclo, sigue las flechas:

```python
import json

d = json.load(open('/tmp/diagrama.json'))
nombre = {n['id']: n.get('text') or n.get('latex') or n['kind'] for n in d['nodes']}

for n in d['nodes']:
    print(n['kind'], repr(n.get('text') or n.get('latex') or ''))
for e in d['edges']:
    a, b = (nombre.get(e[p].get('nodeId'), 'punta suelta') for p in ('from', 'to'))
    print(f'{a} → {b}', e['label'])
```

Con el diagrama completo del ejemplo, las flechas salen así:

```
Paso 1 → Paso 2
Paso 2 → Paso 3
Paso 3 → Paso 4
```

**El texto de un diagrama no está en el HTML**, así que `texto_plano` no lo ve. Si te piden
revisar ortografía o contenido de una pregunta con diagrama, baja su JSON y revisa también
`nodes[].text`, `edges[].label`, `nodes[].latex` y `altText`.

### Editarlo o crear uno

Los archivos que hay no se tocan nunca: armas un JSON nuevo, generas su PNG y subes los dos como
archivos nuevos. Eso es una **versión nueva** del diagrama, y la anterior queda intacta en el
bucket. Cómo llevar las versiones de la sesión está en el SKILL.

El PNG lo dibuja la plataforma, con el mismo código que usa el editor al guardar: la página
`/review/diagram-png` recibe el JSON y devuelve el PNG. Un PNG hecho de otra forma mostraría algo
distinto de lo que abre "Editar". La página exige sesión: le pasas tu token en el fragmento de la
URL (lo que va después del `#`), que el navegador no manda a ningún servidor.

1. **Arma el JSON.** Para editar, parte del actual y cambia solo lo pedido: posiciones, colores e
   ids quedan como estaban. Para crear, usa el formato de arriba. El editor lo valida al abrirlo y
   **rechaza el diagrama entero** si algo no calza:
   - `version: 1` y los arreglos `nodes`, `edges` y `groups`, aunque vayan vacíos.
   - Ids únicos entre nodos, flechas y grupos: hasta 64 letras, números, `_` o `-`. Para los
     nuevos imita al editor: `n_` más 10 hexadecimales en los nodos, `e_` en las flechas.
   - Cada nodo con todos los campos de su `kind`, con los valores de las tablas de arriba y
     números finitos.
   - Puntas de flecha y grupos que apuntan a nodos que existen.
   - A lo más 500 nodos y flechas en total.
   - `margin`, si va, un entero de 0 a 64. En uno nuevo pon `16`, como el editor: sin `margin`
     sale con el 32 de los diagramas antiguos.

   La forma no crece sola con su texto: si el nuevo es más largo, súbele `w` o `h`. Un diagrama
   sin nada dibujado no se puede exportar.
2. **Dibuja el PNG** con esta función, que usa `esperar_en_chrome` (ver "Chrome sin ventana"):

   ```python
   import base64, json, os

   def diagrama_png(doc, token, user_id, url=None):
       """PNG (bytes) del diagrama, dibujado por la plataforma con el mismo código del editor."""
       pedido = json.dumps({'doc': doc, 'token': token, 'userId': int(user_id)}, ensure_ascii=False)
       pagina = ((url or os.environ['EDUGAMI_URL']).rstrip('/') + '/review/diagram-png#'
                 + base64.urlsafe_b64encode(pedido.encode()).decode().rstrip('='))
       try:
           r = json.loads(esperar_en_chrome(pagina, "document.getElementById('out')?.textContent"))
       except RuntimeError as e:
           raise RuntimeError(f'{e}: revisa que la página exista en ese EDUGAMI_URL y que Chrome abra')
       if not r.get('ok'):
           raise RuntimeError(r['error'])
       return base64.b64decode(r['png'])
   ```

   `png = diagrama_png(doc, TOKEN, USER_ID)`, con el token y el `user.id` del login. En las
   pruebas tardó entre 2 y 8 segundos.
   - Si el JSON no pasa la validación, el error es el mismo que daría el editor al abrirlo —*"La
     fuente del diagrama tiene un elemento dañado."*—: corrígelo y vuelve a dibujar.
   - Si la sesión no sirve, dice *"La sesión no es válida o ya expiró"*: vuelve a hacer login.
   - La página vive en el frontend. En `edugami.pro` y `dev.edugami.pro` es el mismo
     `EDUGAMI_URL`; si trabajas contra una API en localhost, pásale la URL del frontend en `url=`.
3. **En la confirmación**, muestra el PNG —ábrelo con `open` para que la persona lo vea— y cuenta
   el cambio en formas y flechas: *"el rectángulo «Pazo 3» pasa a «Paso 3»"*.
4. **Con el OK, sube los dos** (ver "Subir un archivo") como los sube el editor: el PNG con el
   nombre `diagrama.png` y `;type=image/png`, y el JSON como `diagrama.json` con
   `;type=application/json`.
5. **En el `<img>`**, cambia `src` por el PNG, `data-diagram-url` por el JSON y, si cambiaste el
   `altText`, el `alt`. Si el `style` trae `height`, quítalo: la versión nueva puede tener otra
   proporción. Uno nuevo va dentro de un párrafo:

   ```html
   <p><img src="URL_PNG" alt="…" data-is-diagram="true" data-diagram-url="URL_JSON" class="image-katex" style="width: 80%;"></p>
   ```

**Si no puedes dibujarlo** —la página no responde, no hay Chrome o la sesión no sirve—, no toques
el contenido. Guarda el JSON en un archivo, dile a la persona dónde quedó y qué falló. Un `<img>`
con un JSON nuevo y el PNG viejo mostraría un dibujo y abriría otro.

## GeoGebra

Es como un diagrama: `src` es un PNG que exporta el applet de GeoGebra y `data-geogebra-url`, la
construcción. Ese archivo es **texto**: el `.ggb` —que es un zip— en base64. El editor lo baja y
lo abre con `setBase64`.

> **El error típico es subir el `.ggb` binario.** La pregunta se sube bien y el gráfico se ve,
> pero al abrirlo en el editor sale "error al abrir el archivo" y no se puede editar. Ya pasó con
> una persona del equipo editorial: el agente había subido el archivo tal como venía. Lo que va
> en `data-geogebra-url` es siempre el texto base64.

`data-geogebra-crop-*`, si está, es el recorte que eligió la persona, en coordenadas del plano: el
PNG muestra solo ese rectángulo.

### Leerlo

El bucket es público:

```bash
curl -s "$GGB_URL" | base64 -d > /tmp/construccion.ggb
unzip -p /tmp/construccion.ggb geogebra.xml
```

`geogebra.xml` trae cada objeto: cómo se define (`<command>` o `<expression>`) y su estilo y
etiqueta (`<element>`).

### Editarlo o crear uno

Acá el PNG sí lo puedes generar: lo exporta el mismo applet que usa el editor, desde la misma
construcción. Cada edición es una **versión nueva** —construcción y PNG en archivos nuevos— y la
anterior queda intacta.

Esta función abre el applet en Chrome sin ventana, aplica los comandos y devuelve la construcción
en base64, el PNG y los objetos que quedaron. Usa `esperar_en_chrome` (ver "Chrome sin ventana") y
necesita conexión, porque el applet se baja de geogebra.org:

```python
import base64, json, os, tempfile

PAGINA = r"""<!doctype html><meta charset="utf-8">
<script src="https://www.geogebra.org/apps/deployggb.js"></script>
<div id="ggb"></div><pre id="out"></pre><script>
const E = __ENTRADA__, fin = (o) => { document.getElementById('out').textContent = JSON.stringify(o); };
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
async function trabajar(api) {
  try {
    if (E.ggb) {
      const abierto = new Promise((r) => api.setBase64(E.ggb, r));
      if (await Promise.race([abierto.then(() => true), espera(20000)]) !== true)
        throw new Error('El .ggb no se pudo abrir: ¿está en base64 y entero?');
      // Con un .ggb dañado (o binario en vez de base64) GeoGebra abre una construcción vacía.
      if (!api.getAllObjectNames().length) throw new Error('El .ggb no se pudo abrir: ¿está en base64?');
    } else {
      api.setPerspective('G');
      api.setSize(800, 600);
    }
    // evalCommand devuelve false también en los de scripting (SetColor, SetCaption…) aunque
    // funcionen: lo que vale es la lista de objetos y el PNG.
    for (const c of E.comandos) api.evalCommand(c);
    await espera(500);
    // El PNG sale de la vista gráfica 1: una construcción que se ve en la 2 o en la 3D saldría
    // como una cuadrícula vacía, sin aviso.
    const vistas = [...api.getPerspectiveXML().matchAll(/<view id="(\d+)"[^>]*visible="true"/g)].map((v) => v[1]);
    if (vistas.includes('16') || vistas.includes('512'))
      throw new Error('La construcción se ve en la vista gráfica 2 o en la 3D, y el PNG sale de la 1: edítala en la plataforma');
    const ggb = await new Promise((r) => api.getBase64(r));
    const m = /<euclidianView>[\s\S]*?<size\b[^>]*\bwidth="(\d+)"[^>]*\bheight="(\d+)"/.exec(api.getXML());
    const [w, h] = m && +m[1] > 50 && +m[2] > 50 ? [Math.min(4000, +m[1]), Math.min(4000, +m[2])] : [800, 600];
    api.setPerspective('G');
    api.setSize(w, h);
    let png = '', previa = null;
    for (let i = 0; i < 20 && png !== previa; i++) { await espera(300); previa = png; png = api.getPNGBase64(2, false); }
    if (E.recorte) {
      const v = JSON.parse(api.getViewProperties(1)), c = E.recorte;
      const ancho = v.width * v.invXscale, alto = v.height * v.invYscale;
      const img = new Image(); img.src = 'data:image/png;base64,' + png; await img.decode();
      const sx = Math.round((c.xmin - v.xMin) / ancho * img.naturalWidth);
      const sy = Math.round((v.yMin + alto - c.ymax) / alto * img.naturalHeight);
      const sw = Math.max(1, Math.round((c.xmax - c.xmin) / ancho * img.naturalWidth));
      const sh = Math.max(1, Math.round((c.ymax - c.ymin) / alto * img.naturalHeight));
      const lienzo = Object.assign(document.createElement('canvas'), { width: sw, height: sh });
      lienzo.getContext('2d').drawImage(img, sx, sy, sw, sh, 0, 0, sw, sh);
      png = lienzo.toDataURL('image/png').split(',')[1];
    }
    fin({ ok: true, ggb, png, objetos: api.getAllObjectNames() });
  } catch (e) { fin({ ok: false, error: String(e && e.message || e) }); }
}
new GGBApplet({ appName: 'classic', width: 800, height: 600, language: 'es', showToolBar: false,
  showMenuBar: false, showAlgebraInput: false, appletOnLoad: trabajar }, true).inject('ggb');
</script>"""

def geogebra(ggb=None, comandos=(), recorte=None):
    """(ggb en base64, PNG en bytes, objetos). ggb=None arma una construcción nueva."""
    entrada = json.dumps({'ggb': ggb, 'comandos': list(comandos), 'recorte': recorte})
    entrada = entrada.replace('</', '<\\/')   # que ningún texto cierre el <script>
    with tempfile.TemporaryDirectory() as tmp:
        ruta = os.path.join(tmp, 'ggb.html')
        open(ruta, 'w').write(PAGINA.replace('__ENTRADA__', entrada))
        r = json.loads(esperar_en_chrome('file://' + ruta, "document.getElementById('out').textContent"))
    if not r.get('ok'):
        raise RuntimeError(r.get('error'))
    return r['ggb'], base64.b64decode(r['png']), r['objetos']
```

Probado el 10-11-2026 con Chrome en macOS: crear una desde comandos, editar una que ya estaba,
partir de un archivo `.ggb`, respetar el recorte, avisar cuando el `.ggb` viene dañado o binario y
rechazar una construcción en la vista gráfica 2 o en la 3D. Cada caso tardó entre 2 y 8 segundos.

- **Una nueva:** `ggb, png, objetos = geogebra(comandos=['f(x) = x^2 - 2', 'A = (1, -1)'])`.
- **Editar la que hay:** pásale el texto de `data-geogebra-url` tal cual (`ggb=texto`) y los
  comandos que la cambian. Para redefinir un objeto, asígnalo de nuevo con su nombre:
  `g(x) = -x + 1`.
- **Si te pasan un archivo `.ggb`**, pásalo antes a base64, que es lo que guarda la plataforma:
  `base64.b64encode(open('figura.ggb', 'rb').read()).decode()`.
- Los comandos son los de la barra de entrada, con el nombre en inglés: `SetColor(f, "Red")`,
  `SetCaption(A, "Vértice")`, `ShowLabel(A, true)`, `Delete(g)`.
- **Si el `<img>` trae recorte**, pásale sus `data-geogebra-crop-*` como
  `recorte={'xmin': …, 'xmax': …, 'ymin': …, 'ymax': …}` y deja esos atributos como están: el PNG
  sale con el mismo encuadre.
- **Solo la vista gráfica 1, la 2D.** Si la construcción se ve en la vista gráfica 2 o en la 3D,
  la función falla en vez de devolver un PNG que no la muestra: esa se edita en la plataforma.
- GeoGebra no avisa cuando un comando falla. Revisa `objetos` y **mira el PNG** antes de
  mostrarlo.

Con el OK, guarda la construcción —el texto base64, no el zip— en un archivo que termine en `.ggb`
y súbela junto con el PNG. GeoGebra tiene su propio endpoint, el mismo que usa el editor:

```bash
curl -s -X PUT "$EDUGAMI_URL/geogebra/upload.json" \
  -H "Authorization: Bearer $TOKEN" -H "X-CTX-U: $USER_ID" \
  -F "image=@/tmp/edugami/ggb-v2.png;type=image/png" \
  -F "geogebra=@/tmp/edugami/ggb-v2.ggb;type=text/plain" \
  -F "id=$REVIEW_TASK_ID"
# → {"image":"https://…/review_task/39438/geogebra/png/1794…_.png",
#    "ggbUrl":"https://…/review_task/39438/geogebra/ggb/1794…_.ggb"}
```

Las extensiones de esas URL salen de los nombres de los archivos: que terminen en `.png` y `.ggb`.

En el `<img>`, cambia solo `src` por `image` y `data-geogebra-url` por `ggbUrl`, y quita el
`height` del `style` si lo trae. Uno nuevo va dentro de un párrafo:

```html
<p><img src="URL_IMAGE" class="image-katex" style="width: 80%;" data-is-geogebra="true" data-geogebra-url="URL_GGB"></p>
```

Para confirmar que el editor lo va a poder abrir, baja `ggbUrl`: tiene que ser texto que empieza
con `UEsDB`, el comienzo de un zip en base64.

## Subir un archivo

El endpoint existe y es el mismo que usa el editor. Acepta cualquier tipo y lo guarda en el
bucket público:

```bash
curl -s -X PUT "$EDUGAMI_URL/images/upload.json?path=files/editor/$REVIEW_TASK_ID" \
  -H "Authorization: Bearer $TOKEN" -H "X-CTX-U: $USER_ID" \
  -F "image=@/tmp/grafico.png;type=image/png"
# → {"name":"grafico.png","url":"https://edugamifotos.s3.amazonaws.com/production/files/editor/39438/1794…_grafico.png"}
```

- El campo se llama `image` aunque no sea una imagen.
- **Pon siempre `;type=`.** La extensión de la URL sale de ese tipo, no del nombre del archivo:
  sin él, curl manda `application/octet-stream` para lo que no sea png, jpg, gif o svg, y el
  archivo queda guardado como `….octet-stream`.
- `path` es solo la carpeta. El editor usa `files/editor/<id del ReviewTask>`; el backend no la
  valida.
- Cada subida crea un archivo con nombre único: nada se sobrescribe.
- Subir no cambia ningún contenido, pero es una escritura: hazlo después del OK, como parte del
  lote. Si al final el cambio no se hace, el archivo queda huérfano en el bucket.
- Un GeoGebra va por su propio endpoint, que sube la construcción y su PNG juntos: ver "GeoGebra".

### Agregar o reemplazar una imagen

1. Muéstralo en la confirmación, como cualquier cambio, y espera el OK. Todavía no subas nada: si
   te dicen que no, no queda ningún archivo en el bucket.

   ```
   Pregunta 4 (rtsr 31) — enunciado
     se sube grafico.png y se agrega como imagen después del primer párrafo
   ```

2. Con el OK, súbela (arriba) y toma la `url`. Si te pasaron un link a una imagen de otro sitio,
   descárgala y súbela: un link externo puede romperse o dejar de responder.
3. Insértala dentro de un párrafo:

   ```html
   <p><img src="URL" alt="Gráfico de barras con las ventas por mes" class="image-katex" style="width: 80%;"></p>
   ```

   Para reemplazar una que ya está, cambia solo su `src`. A un diagrama o un GeoGebra no lo
   cambies por una imagen plana, que se pierde lo editable: haz una versión nueva como dicen sus
   secciones.

**Nunca uses `data:` (base64) en un `src`.** El alumno la ve, pero el editor la descarta: la
próxima persona que edite la pregunta la borra sin saberlo.

### Agregar un iframe

El editor lee `src`, `width` y `height` **del `div` que envuelve**, no del `<iframe>`. Un
`<iframe>` suelto, sin ese `div`, el alumno lo ve y el editor lo descarta. Es un bloque: va
entre párrafos, nunca dentro de un `<p>`.

```html
<div class="iframe-wrapper eg--iframe-wrapper" src="URL" width="500" height="500" style="width: 500px; height: 500px"><iframe width="100%" height="100%" style="max-width:500px;max-height:500px;aspect-ratio:1" src="URL" allowfullscreen="true" frameborder="0"></iframe></div>
```

`500 × 500` es lo que propone el editor. Si cambias el tamaño, cambia los números en los dos
lugares y el `aspect-ratio` (ancho / alto). Para YouTube usa la URL de embed
(`https://www.youtube.com/embed/<id>`), no la de `watch?v=`: esa no se reproduce dentro de un
iframe.
