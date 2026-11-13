---
tipo: Editor
nombre: Diagramas
acceso: editorial, agentes
probar: /visualizer/diagram
---

# Diagramas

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

## Leer el JSON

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

## Editarlo o crear uno

Los archivos que hay no se tocan nunca: armas un JSON nuevo, generas su PNG y subes los dos como
archivos nuevos. Eso es una **versión nueva** del diagrama, y la anterior queda intacta en el
bucket. Cómo llevar las versiones de la sesión está en el SKILL.

El PNG lo dibuja la plataforma, con el mismo código que usa el editor al guardar: la página
`/review/diagram-png` recibe el JSON y devuelve el PNG. Un PNG hecho de otra forma mostraría algo
distinto de lo que abre "Editar". La página exige sesión, que va en el pedido como en todas las
páginas para probar (ver
[Las páginas para ver y probar](elementos-del-editor.md#las-páginas-para-ver-y-probar)). La misma
página responde también en `/visualizer/diagram`, su dirección nueva: ahí una persona ve el
diagrama y prueba uno suyo.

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
2. **Dibuja el PNG** con esta función, que usa `esperar_en_chrome` (ver
   [Chrome sin ventana](elementos-del-editor.md#chrome-sin-ventana)):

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
4. **Con el OK, sube los dos** (ver [Subir un archivo](elementos-del-editor.md#subir-un-archivo))
   como los sube el editor: el PNG con el nombre `diagrama.png` y `;type=image/png`, y el JSON
   como `diagrama.json` con `;type=application/json`.
5. **En el `<img>`**, cambia `src` por el PNG, `data-diagram-url` por el JSON y, si cambiaste el
   `altText`, el `alt`. Si el `style` trae `height`, quítalo: la versión nueva puede tener otra
   proporción. Uno nuevo va dentro de un párrafo:

   ```html
   <p><img src="URL_PNG" alt="…" data-is-diagram="true" data-diagram-url="URL_JSON" class="image-katex" style="width: 80%;"></p>
   ```

**Si no puedes dibujarlo** —la página no responde, no hay Chrome o la sesión no sirve—, no toques
el contenido. Guarda el JSON en un archivo, dile a la persona dónde quedó y qué falló. Un `<img>`
con un JSON nuevo y el PNG viejo mostraría un dibujo y abriría otro.
