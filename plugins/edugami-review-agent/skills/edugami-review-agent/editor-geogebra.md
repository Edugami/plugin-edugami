---
tipo: Editor
nombre: GeoGebra
acceso: editorial, agentes
probar: /visualizer/geogebra
---

# GeoGebra

Es como un [diagrama](editor-diagramas.md): `src` es un PNG que exporta el applet de GeoGebra y
`data-geogebra-url`, la construcción. Ese archivo es **texto**: el `.ggb` —que es un zip— en
base64. El editor lo baja y lo abre con `setBase64`.

> **El error típico es subir el `.ggb` binario.** La pregunta se sube bien y el gráfico se ve,
> pero al abrirlo en el editor sale "error al abrir el archivo" y no se puede editar. Ya pasó con
> una persona del equipo editorial: el agente había subido el archivo tal como venía. Lo que va
> en `data-geogebra-url` es siempre el texto base64.

`data-geogebra-crop-*`, si está, es el recorte que eligió la persona, en coordenadas del plano: el
PNG muestra solo ese rectángulo.

## Leerlo

El bucket es público:

```bash
curl -s "$GGB_URL" | base64 -d > /tmp/construccion.ggb
unzip -p /tmp/construccion.ggb geogebra.xml
```

`geogebra.xml` trae cada objeto: cómo se define (`<command>` o `<expression>`) y su estilo y
etiqueta (`<element>`).

## Verlo como lo abre el editor

La página `/visualizer/geogebra` muestra el PNG, como lo ve el alumno, al lado de la construcción
abierta en el mismo applet que abre «Editar geogebra». No guarda nada. El pedido (ver
[Las páginas para ver y probar](elementos-del-editor.md#las-páginas-para-ver-y-probar)) lleva el
HTML en `html`, y la página toma el primer `<img>` con `data-geogebra-url`, que tiene que ser una
URL https:

```json
{"html": "<img src=\"https://…_.png\" class=\"image-katex\" style=\"width: 80%;\" data-is-geogebra=\"true\" data-geogebra-url=\"https://…_.ggb\">"}
```

En `#out` deja los objetos de la construcción una vez abierta,
`{"ok": true, "objects": ["f", "A"]}`, o `{"ok": false, "error": "…"}` si no se pudo abrir: el
`.ggb` binario de arriba falla ahí, aunque la pregunta lo muestre bien.

## Editarlo o crear uno

Acá el PNG sí lo puedes generar: lo exporta el mismo applet que usa el editor, desde la misma
construcción. Cada edición es una **versión nueva** —construcción y PNG en archivos nuevos— y la
anterior queda intacta.

Esta función abre el applet en Chrome sin ventana, aplica los comandos y devuelve la construcción
en base64, el PNG y los objetos que quedaron. Usa `esperar_en_chrome` (ver
[Chrome sin ventana](elementos-del-editor.md#chrome-sin-ventana)) y necesita conexión, porque el
applet se baja de geogebra.org:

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
