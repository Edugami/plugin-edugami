---
tipo: Editor
nombre: Preguntas
acceso: editorial, agentes
probar: /visualizer/question
---

# Preguntas

Cada campo de una pregunta —enunciado, alternativas, explicación— es HTML del editor, con sus
elementos (ver [Elementos del editor](elementos-del-editor.md)). Las acciones para cambiarla están
en «API · Preguntas y cápsulas» (`GET /knowledge/api/preguntas-y-capsulas`), para las de una guía en
revisión, y en «API · Preguntas ya publicadas» (`GET /knowledge/api/preguntas-ya-publicadas`), para
las del banco.

## Verla como la abre el editor

La página `/visualizer/question` monta la sección de pregunta del editor y su barra: cada campo pasa
por el editor como en la plataforma, así que lo que muestra es lo que el editor guardaría. No guarda
nada. Sirve para revisar un HTML **antes** de escribirlo: lo que el editor bota se pierde la primera
vez que una persona edita la pregunta (ver
[Por qué importa la forma exacta](elementos-del-editor.md#por-qué-importa-la-forma-exacta)).

El pedido (ver
[Las páginas para ver y probar](elementos-del-editor.md#las-páginas-para-ver-y-probar)) lleva la
pregunta en `question`, con los nombres de la importación JSON pero con **HTML** en cada valor, no
markdown:

```json
{"question": {
  "type": "alternativa",
  "statement": "<p>Calcula <span class=\"katex __se__katex\" data-exp=\"\\frac{1}{2}+\\frac{1}{4}\"></span>.</p>",
  "alternatives": {
    "A": "<p><span class=\"katex __se__katex\" data-exp=\"\\frac{3}{4}\"></span></p>",
    "B": "<p>1</p>"
  },
  "correct_answer": "A",
  "explanation": "<p>Se suman con un denominador común.</p>"
}}
```

- `type`: `alternativa` (si no viene) o `desarrollo`, que no lleva alternativas.
- `statement`, obligatorio. `explanation`, opcional.
- `alternatives`: letra → HTML, en orden; al menos una en una de alternativa.
- `correct_answer`: opcional, una de esas letras.
- Para una fórmula basta su `<span class="katex __se__katex" data-exp="…">` con el LaTeX en
  `data-exp`: el editor arma el KaTeX de adentro y le agrega un `data-key`.

## Lo que deja en `#out`

Por campo, el HTML que guardaría el editor y los elementos de tu HTML que botaría, con cuántos:

```json
{"ok": true, "fields": [
  {"field": "statement", "html": "<p>Calcula <span data-exp=\"…\" data-key=\"…\" class=\"katex __se__katex\">…</span>.</p>", "lost": []},
  {"field": "alternatives.B", "html": "<p>Mira esto</p>", "lost": [{"element": "imagen", "count": 1}]}
]}
```

Ese `alternatives.B` traía una imagen con el `src` en `data:` (base64): el alumno la vería, pero el
editor la bota. `lost` nombra los elementos por su id —`imagen`, `formula`, `diagrama`, `geogebra`,
`iframe`, `tabla`, `referencia`…; la lista entera está en «Cómo reconocer cada elemento», en
[Elementos del editor](elementos-del-editor.md#cómo-reconocer-cada-elemento)—. Si
trae algo, ese HTML no tiene la forma que entiende el editor: corrígelo antes de escribir.

`lost` cuenta los elementos de la barra, y también un `<iframe>` suelto, sin su `div`, que el editor
bota. Lo que no es ninguno de ellos —un `<video>`, por ejemplo— desaparece sin aparecer ahí: compara
también `html` con lo que mandaste.

Con un pedido que no sirve, `{"ok": false, "error": "…"}`.

Esta función abre la página y devuelve `fields`. Usa `esperar_en_chrome` (ver
[Chrome sin ventana](elementos-del-editor.md#chrome-sin-ventana)):

```python
import base64, json, os

def pregunta_en_editor(pregunta, token, user_id, url=None):
    """Lo que el editor guardaría de cada campo de la pregunta, y lo que botaría."""
    pedido = json.dumps({'question': pregunta, 'token': token, 'userId': int(user_id)}, ensure_ascii=False)
    pagina = ((url or os.environ['EDUGAMI_URL']).rstrip('/') + '/visualizer/question#'
              + base64.urlsafe_b64encode(pedido.encode()).decode().rstrip('='))
    r = json.loads(esperar_en_chrome(pagina, "document.getElementById('out')?.textContent"))
    if not r.get('ok'):
        raise RuntimeError(r['error'])
    return r['fields']
```

`campos = pregunta_en_editor(pregunta, TOKEN, USER_ID)`, con el token y el `user.id` del login.
Probada el 12-11-2026 contra el frontend en local: la imagen en `data:` sale en `lost` y la fórmula
vuelve armada.
