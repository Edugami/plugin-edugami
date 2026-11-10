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
| Diagrama (Beta) | un `<img>` con `data-is-diagram="true"` y `data-diagram-url="https://…_diagrama.json"` | **Solo leerlo.** Ver "Diagramas" |
| GeoGebra | un `<img>` con `data-is-geogebra="true"`, `data-geogebra-url="https://…/geogebra/ggb/….ggb"` y a veces `data-geogebra-crop-*` | **Nada.** Ver "GeoGebra" |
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
reemplazas una imagen. Cualquier otra cosa es un elemento perdido, duplicado o alterado: no lo
mandes.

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

### Corregirlo no se puede por la API

El PNG lo dibuja el navegador cuando la persona aprieta "Guardar cambios": no hay nada en el
servidor que lo genere. Si cambias el JSON, o apuntas `data-diagram-url` a uno nuevo, el PNG
queda como estaba: el alumno ve un dibujo y el editor abre otro. Así que no toques ni el `<img>`
ni su JSON. Reporta lo que encontraste y deriva: *"el diagrama de la pregunta 4 dice «Pazo 3»:
hay que corregirlo en la plataforma (clic en el diagrama → Editar → Guardar cambios)"*.

Por lo mismo, tampoco puedes crear un diagrama nuevo.

## GeoGebra

Funciona igual que un diagrama: `src` es un PNG que exporta el applet de GeoGebra,
`data-geogebra-url` es la construcción (`.ggb` en base64) y `data-geogebra-crop-*` el recorte. El
PNG solo lo regenera el applet, así que no se edita por la API y su contenido no es legible: si
hay que cambiar algo, deriva igual que con un diagrama (clic en el gráfico → Editar).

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

   Para reemplazar una que ya está, cambia solo su `src`. Si es un diagrama o un GeoGebra, no.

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
