---
tipo: Editor
nombre: Elementos del editor
acceso: editorial, agentes
---

# Elementos del editor

Enunciados, explicaciones, alternativas y descripciones de bloques son el HTML que guarda el
editor de la plataforma. Además de texto y fórmulas, su barra inserta **elementos**: imágenes,
diagramas, GeoGebra, iframes, referencias, columnas y tablas; en planificaciones, también menciones
con `@`. Cada uno tiene una forma fija en el HTML. Acá está cuál es, qué puedes hacer con cada uno,
cómo subir un archivo y cómo funcionan las páginas para verlo como lo abre el editor.

La portada del PDF de una guía o una evaluación (`cover_page.content`) también es HTML de este
editor: se cambia con la acción `coverPage` de «API · Guías, evaluaciones y sus formas».

Cada editor tiene además su propia entrada, con su página para verlo y probarlo (su `probar:`):

| Entrada | Qué tiene |
|---|---|
| [Preguntas](editor-preguntas.md) | Los campos de una pregunta y qué guardaría el editor de cada uno |
| [Diagramas](editor-diagramas.md) | El JSON de un diagrama: leerlo, editarlo o crear uno, y dibujar su PNG |
| [GeoGebra](editor-geogebra.md) | La construcción en base64 y su PNG: leerla, editarla o crear una, y subirla |
| [Portadas del plan anual](editor-portadas-plan-anual.md) | La portada de una unidad o una subunidad de un plan anual |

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
| Diagrama (Beta) | un `<img>` con `data-is-diagram="true"` y `data-diagram-url="https://…_diagrama.json"` | Leerlo, editarlo o crear uno, **siempre como versión nueva**. Ver [Diagramas](editor-diagramas.md) |
| GeoGebra | un `<img>` con `data-is-geogebra="true"`, `data-geogebra-url="https://…/geogebra/ggb/….ggb"` y a veces `data-geogebra-crop-*` | Leerlo, editarlo o crear uno, **siempre como versión nueva**. Ver [GeoGebra](editor-geogebra.md) |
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

Para saber además qué conservaría el editor de un HTML nuevo, ábrelo en su página: la de
[Preguntas](editor-preguntas.md) dice, campo por campo, qué elementos botaría.

## Las páginas para ver y probar

Cada editor tiene una página en el frontend, bajo `/visualizer/`, que abre su contenido con el
código de la plataforma, sin guardar nada. Cuál es, y lo que recibe y devuelve, está en su entrada (la tabla de arriba). Una
persona las usa para ver y probar; tú, para saber qué haría el editor antes de escribir. Todas
funcionan igual:

- **Exigen sesión.** Una persona que entró a la plataforma ya la tiene; tú mandas tu token y tu
  `user.id` dentro del pedido.
- **El pedido es un JSON en base64url, en el fragmento de la URL** (lo que va después del `#`, que
  el navegador no manda a ningún servidor):
  `{<lo que muestra la página>, "token": "…", "userId": 123}`. Cada página lee su campo:
  `question`, `doc`, `html` o `cover`.
- **Si no cabe en una URL**, pon el JSON en un archivo y pasa `?src=<URL https del archivo>`. El
  archivo lleva lo mismo menos la sesión, que sigue yendo en el fragmento.
- **El resultado queda en `#out`**, un `<pre>` escondido: `{"ok": true, …}` con lo que dice cada
  página, o `{"ok": false, "error": "…"}`. Ábrelas con `esperar_en_chrome` (abajo).
- **Sin pedido, una persona ve un ejemplo** —en GeoGebra, cómo armar el suyo— y el panel «Tu
  contenido», para pegar su JSON, su HTML o un `src`. `?showpanel=1` muestra ese panel y `?showpanel=0` lo
  esconde. Sin el parámetro solo sale cuando la URL no trae pedido, así que en las tuyas —que
  siempre traen uno— la página muestra solo el contenido y el editor.

## Chrome sin ventana

Las páginas para probar, y el PNG de un diagrama o de un GeoGebra, se abren en Chrome sin ventana.
Esta función abre una página y espera, en tiempo real, a que una expresión de JavaScript devuelva
algo. Las funciones de [Preguntas](editor-preguntas.md), [Diagramas](editor-diagramas.md) y
[GeoGebra](editor-geogebra.md) la usan: ponla en el mismo archivo. Necesita Google Chrome (o su
ruta en `CHROME`) y Python 3, en macOS o Linux.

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

Leer el JSON de un diagrama, editarlo o crear uno, y dibujar su PNG con la plataforma: está en
[Diagramas](editor-diagramas.md).

## GeoGebra

Leer una construcción, editarla o crear una, con su PNG, y subirla por su propio endpoint: está en
[GeoGebra](editor-geogebra.md).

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
- Un GeoGebra va por su propio endpoint, que sube la construcción y su PNG juntos: ver
  [GeoGebra](editor-geogebra.md).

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
   cambies por una imagen plana, que se pierde lo editable: haz una versión nueva como dicen
   [Diagramas](editor-diagramas.md) y [GeoGebra](editor-geogebra.md).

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
