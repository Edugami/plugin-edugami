---
tipo: Editor
nombre: Portadas del plan anual
acceso: editorial, agentes
probar: /visualizer/annual_plan_cover
---

# Portadas del plan anual

Cada unidad de un plan anual, y cada subunidad, puede llevar una **portada** para el estudiante: una
hoja carta vertical con una cinta arriba («Unidad 2»), un título, un texto y, si se quiere, una
imagen. La dibuja `components/annualPlans/SubunitCoverPage.vue` del frontend, el mismo componente de
la vista previa y de la miniatura del editor. El bloque la guarda en `proto.cover`, y la de una
subunidad tiene la misma forma que la de una unidad.

## Sus campos

Así la exporta el JSON del plan anual:

```json
{
  "version": 1,
  "template": "image_right",
  "color": "purple",
  "ribbonLabel": "Unidad",
  "ribbonNumber": "2",
  "title": "Números hasta el 10.000",
  "text": "<p>Leemos, escribimos y comparamos números hasta el <strong>10.000</strong>.</p>",
  "imageUrl": "https://edugamifotos.s3.amazonaws.com/…/portada.png"
}
```

| Campo | Qué es |
|---|---|
| `template` | Cómo se reparten el texto y la imagen: `stacked` (la imagen debajo del texto), `image_right` (texto 60 % e imagen 40 %, lado a lado) o `image_left` (imagen 40 % y texto 60 %). Sin imagen, las dos de lado a lado quedan solo con el texto. El título siempre ocupa todo el ancho |
| `color` | Un solo color para toda la portada —cinta, título, recuadro del texto, viñetas y la onda de abajo—: `orange`, `purple`, `sky`, `green`, `pink` o `gray` |
| `ribbonLabel` | La cinta de arriba: «Unidad», «Subunidad» o lo que se escriba. Vacía, no hay cinta |
| `ribbonNumber` | Lo que sigue en la cinta: «2», «II» |
| `title` | Una línea de texto plano. Obligatorio |
| `text` | HTML del editor: párrafos, negrita, cursiva, listas y fórmulas (ver [Elementos del editor](elementos-del-editor.md)). Obligatorio |
| `imageUrl` | Opcional: una URL http o https |
| `version` | `1`. Sube cuando cambia la forma |

Todo tiene que caber en la hoja. Si no cabe, el editor avisa *«El contenido no cabe en la hoja»*:
hay que acortar el texto o elegir otra plantilla.

## Cambiarla

Con la acción `updateCover` de «API · Planes anuales» (`GET /knowledge/api/planes-anuales`), en las
tareas del bloque, sea unidad o subunidad: `content.data.value` es la portada entera, y `null` la
borra. Ahí los campos van en snake_case (`ribbon_label`, `ribbon_number`, `image_url`), con el
largo máximo de cada uno.

## Verla como la dibuja la plataforma

La página `/visualizer/annual_plan_cover` la dibuja con ese mismo componente, sin guardar nada (ver
[Las páginas para ver y probar](elementos-del-editor.md#las-páginas-para-ver-y-probar)). El pedido
lleva la portada en `cover` **tal como la recibe `updateCover`**: en snake_case (`ribbon_label`,
`ribbon_number`, `image_url`), no como la exporta el JSON del plan. Así, lo que pruebes ahí es lo
que después mandas.

`#out` dice cómo quedó y qué hay que corregir antes de mandarla:

```json
{
  "ok": true,
  "cover": {"template": "stacked", "color": "sky", "title": "…", "text": "<p>…</p>", "…": "…"},
  "ignored": ["subtitle"],
  "replaced": [{"field": "color", "sent": "blue", "used": "purple"}],
  "missing": ["title"],
  "overflows": false
}
```

- `cover`: lo que dibuja la portada, leído como lo lee el plan.
- `ignored`: campos que la portada no tiene (un nombre en camelCase cae acá: el backend también lo
  botaría).
- `replaced`: valores que el componente no puede usar —una plantilla o un color que no existen—, y
  lo que dibuja en su lugar.
- `missing`: `title` o `text` vacíos, que el backend rechaza.
- `overflows`: `true` si no cabe en la hoja, el mismo aviso del editor.

Con todo vacío y `overflows` en `false`, la portada se puede mandar tal cual.
