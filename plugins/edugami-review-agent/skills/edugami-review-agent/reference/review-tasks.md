---
tipo: API
nombre: Guías, evaluaciones y sus formas
acceso: editorial, agentes
---

# Guías, evaluaciones y sus formas

GENERADO por `rake review:catalog`. No lo edites a mano: los nombres salen de los
dispatchers y el resto de `lib/review_actions.yml`.

Todos los endpoints de este archivo son `POST` y reciben `{ "tasks": [ ...tareas... ] }`.
Si `tasks` no es una lista responden `400`; si lo es, responden `200` con
`[{ "id": <task_id>, "state": "done" | "failed", "result"?, "error"? }]`.
El lote commitea tarea por tarea y corta en la primera que falla.

Solo en este endpoint: con `"continue_on_error": true` en el body el lote sigue después
de una tarea fallida en vez de cortar.

## POST /review_tasks/:id/tasks

`ReviewTask#apply_task` — 34 acciones

### `name`

Renombra la review task — renombra además, al instante, el Resource publicado y sus folder items, sin esperar el publish

`content.data`: String (texto plano)

```json
{"task_id":1,"action":"name","content":{"data":"Guía de ecuaciones de primer grado - 7° básico"}}
```

### `img`

Cambia la miniatura del recurso en el borrador

`content.data`: String (URL)

```json
{"task_id":2,"action":"img","content":{"data":"https://edugami-platform.s3.amazonaws.com/resources/portada-ecuaciones.png"}}
```

### `banner`

Cambia la imagen de banner del recurso en el borrador

`content.data`: String (URL)

```json
{"task_id":3,"action":"banner","content":{"data":"https://edugami-platform.s3.amazonaws.com/resources/banner-algebra.png"}}
```

### `subResourceOrder`

Reemplaza el orden completo de preguntas y cápsulas y sincroniza la Forma A y el orden interno de las cápsulas — es un reemplazo: los ids que no mandes salen del recurso (sus preguntas hijas quedan desenganchadas) y los que no sean RTSR de esta review task se descartan en silencio

`content.data`: Array<Integer> ids de RTSR en el orden final

```json
{"task_id":4,"action":"subResourceOrder","content":{"data":[884213,884216,884214,884215]}}
```

### `removeSubResource`

Saca un sub-recurso del recurso, lo borra de las formas, del puntaje y de los materiales de planificación, y lo marca Deleted si ninguna otra review task lo usa — lee el id desde task["id"], no desde content.data: si lo mandas en data, hace find(0) y la tarea falla

`content.data`: — (el id del RTSR va en task["id"], no en content.data)

```json
{"task_id":5,"id":884215,"action":"removeSubResource","content":{}}
```

### `addForm`

Agrega una forma nueva (Forma B, C...) con su propio orden de preguntas — ignora el proto_id y la position que mandes y asigna los siguientes; si el recurso ya tiene 5 formas no hace nada y devuelve done

`content.data`: { proto_id (se ignora), sub_resources_order: Array<Integer> ids de RTSR }

```json
{"task_id":6,"action":"addForm","content":{"data":{"proto_id":2,"sub_resources_order":[884216,884214,884213,884215]}}}
```

### `updateForm`

Reescribe el orden de preguntas de una forma ya existente — si el proto_id es <= 0 o no existe esa forma no hace nada y devuelve done

`content.data`: { proto_id, sub_resources_order: Array<Integer> ids de RTSR }

```json
{"task_id":7,"action":"updateForm","content":{"data":{"proto_id":2,"sub_resources_order":[884214,884216,884215,884213]}}}
```

### `deleteForm`

Borra una forma y renumera las posiciones de las que quedan — no valida nada: con proto_id 1 borra la Forma A y el recurso queda sin su orden base, y con proto_id <= 0 es un no-op que devuelve done

`content.data`: { proto_id }

```json
{"task_id":8,"action":"deleteForm","content":{"data":{"proto_id":2}}}
```

### `instructions`

Reemplaza las instrucciones generales del recurso

`content.data`: String (HTML)

```json
{"task_id":9,"action":"instructions","content":{"data":"<p>Resuelve cada ejercicio en tu cuaderno y marca la alternativa correcta.</p>"}}
```

### `instructionsStudents`

Reemplaza las instrucciones para estudiantes que se imprimen en la guía

`content.data`: String (HTML)

```json
{"task_id":10,"action":"instructionsStudents","content":{"data":"<p>Tienes 45 minutos. Puedes usar calculadora solo en los ítems 7 y 8.</p>"}}
```

### `introduction`

Reemplaza el texto de introducción del recurso

`content.data`: String (HTML)

```json
{"task_id":11,"action":"introduction","content":{"data":"<p>En esta guía repasarás la resolución de ecuaciones lineales con una incógnita.</p>"}}
```

### `logo`

Pone el logo izquierdo o derecho del encabezado del PDF, creando el encabezado si no existía — cualquier position distinta del string exacto "Left" escribe el logo derecho

`content.data`: { logo: String (URL), position: "Left" | cualquier otra cosa }

```json
{"task_id":12,"action":"logo","content":{"data":{"logo":"https://edugami-platform.s3.amazonaws.com/orgs/colegio-san-mateo.png","position":"Left"}}}
```

### `hasCustomHeader`

Activa o desactiva el encabezado personalizado del PDF e inicializa su HTML en <p></p> si venía vacío — si el recurso nunca tuvo encabezado, resource[:header] es nil y revienta con NoMethodError, que no es un "failed" del lote sino un 500 de todo el request

`content.data`: Boolean

```json
{"task_id":13,"action":"hasCustomHeader","content":{"data":true}}
```

### `customHeader`

Reemplaza el HTML del encabezado personalizado del PDF — mismo 500 que hasCustomHeader si el recurso no tiene encabezado creado

`content.data`: String (HTML)

```json
{"task_id":14,"action":"customHeader","content":{"data":"<p>Colegio San Mateo — Matemática 7° básico — Prof. Carla Rojas</p>"}}
```

### `shareCommunity`

Marca en el borrador si el recurso se compartirá a la Comunidad — no comparte ni descomparte nada hasta el publish, que es el que aplica (y exige que todas las preguntas tengan alternativa correcta y etiquetas para quedar buscables)

`content.data`: Boolean

```json
{"task_id":15,"action":"shareCommunity","content":{"data":true}}
```

### `updateResourceSubType`

Cambia el sub-tipo del Resource YA publicado, no del borrador — usa update sin bang: un sub_type fuera del enum no se guarda, no avisa y la tarea igual devuelve done

`content.data`: String enum: Content | Exploration | Questionnaire | Leveling | Review | External | Curriculum | Revision | Evaluation | Feedback

```json
{"task_id":16,"action":"updateResourceSubType","content":{"data":"Evaluation"}}
```

### `updateMarginPdfSettings`

Fija el margen lateral del PDF

`content.data`: Integer >= 0 (px; el editor usa 48, 60 u 80)

```json
{"task_id":17,"action":"updateMarginPdfSettings","content":{"data":60}}
```

### `updateMarginTopPdfSettings`

Fija el margen superior del PDF

`content.data`: Integer >= 0 (px; el editor usa 56, 70 u 84)

```json
{"task_id":18,"action":"updateMarginTopPdfSettings","content":{"data":70}}
```

### `updateMarginBottomPdfSettings`

Fija el margen inferior del PDF

`content.data`: Integer >= 0 (px; el editor usa 48, 58 u 68)

```json
{"task_id":19,"action":"updateMarginBottomPdfSettings","content":{"data":58}}
```

### `updateFontSizePdfSettings`

Fija el tamaño de letra del PDF

`content.data`: Integer >= 0 (px; el editor ofrece 12 a 40)

```json
{"task_id":20,"action":"updateFontSizePdfSettings","content":{"data":14}}
```

### `updateLineHeightPdfSettings`

Fija el interlineado del PDF — le hace to_f, así que "1.5" como string también sirve, y cualquier texto no numérico se convierte en 0.0 sin avisar

`content.data`: Number (razón, ej 1.5; 0 = sin definir)

```json
{"task_id":21,"action":"updateLineHeightPdfSettings","content":{"data":1.5}}
```

### `updateFormatPdfSettings`

Fija el tamaño de hoja del PDF — no valida el string: cualquier otro valor se guarda igual

`content.data`: String enum: "LETTER" | "A4"

```json
{"task_id":22,"action":"updateFormatPdfSettings","content":{"data":"LETTER"}}
```

### `coverPage`

Reemplaza el contenido de la portada del PDF; manda "" para sacarla

`content.data`: String (HTML de la portada)

```json
{"task_id":23,"action":"coverPage","content":{"data":"<h1>Guía de ecuaciones de primer grado</h1><p>Matemática · 7° básico · Colegio San Mateo</p>"}}
```

### `updateStatusRT`

Cambia el estado de la review task — el valor va en CamelCase sin espacios ("WaitingReview", no "Waiting Review") y cualquier otro levanta RecordInvalid y falla la tarea

`content.data`: String enum (CamelCase, sin espacios): Draft | Building | WaitingReview | Reviewing | NeedImprove | WaitingApproved | Approved | Deleted | Deprecated

```json
{"task_id":24,"action":"updateStatusRT","content":{"data":"WaitingReview"}}
```

### `updateAlternativesDisplay`

Define cómo se muestran las alternativas en la versión digital del recurso

`content.data`: String enum: "default" | "interactive"

```json
{"task_id":25,"action":"updateAlternativesDisplay","content":{"data":"interactive"}}
```

### `updateTagsReviewTask`

Reemplaza TODAS las etiquetas de la review task — borra las que no mandes; si no eres staff de Edugami las etiquetas de metadata Edugami se conservan solas y las que mandes de ese tipo se descartan — los ids salen de `GET /tags?system_tag_id=<id>`, y los sistemas de `GET /tag-systems`, donde `name_type` es el nombre legible (Asignatura, Nivel, Año)

`content.data`: { tags: Array<Integer> ids de Tag }

```json
{"task_id":26,"action":"updateTagsReviewTask","content":{"data":{"tags":[1203,1288,4571]}}}
```

### `updateSlideTotalScore`

Fija el puntaje de una pregunta (o de una pregunta dentro de una cápsula) en este recurso — las tres claves son obligatorias y si falta alguna levanta ArgumentError; también falla si no existe un slides_info con ese par sub_resource_id + proto_id

`content.data`: { sub_resource_id, proto_id, total_score } — las tres obligatorias

```json
{"task_id":27,"action":"updateSlideTotalScore","content":{"data":{"sub_resource_id":884213,"proto_id":1,"total_score":4}}}
```

### `createSubResource`

Crea una pregunta o cápsula nueva en el borrador y la inserta en el orden — sin content_question crea la pregunta/cápsula de ejemplo por defecto, y con content_question la clave alternatives es obligatoria (si falta revienta el request entero); sub_type es Alternative|Checkbox|Development para Question y Statement|Question|Text para Capsule

`content.data`: { type: "Question"|"Capsule", sub_type?, position?, adjacent_sub_resource_id?, content_question?: { statement, explanation?, alternatives: [{ html, correct?, explanation? }], rubric?, answer_height?, dev_space?: { style, size } }, review_planning_class_block_id?, adjacent_parent_id?, materials_order_position?, is_digitalize? }

```json
{"task_id":28,"action":"createSubResource","content":{"data":{"type":"Question","sub_type":"Alternative","position":3,"content_question":{"statement":"<p>¿Cuál es la solución de la ecuación 3x + 5 = 20?</p>","explanation":"<p>Restamos 5 a ambos lados: 3x = 15; dividimos por 3: x = 5</p>","alternatives":[{"html":"<p>x = 5</p>","correct":true},{"html":"<p>x = 15</p>"},{"html":"<p>x = 25/3</p>"},{"html":"<p>x = 8</p>"}]}}}}
```

### `addExistingSubResource`

Agrega al recurso una pregunta ya publicada del banco creando o reusando su RTSR — si omites proto_id o score quedan en 0 (to_i de nil), o sea la pregunta queda valiendo 0 puntos y después updateSlideTotalScore con proto_id 1 no la encuentra: manda siempre proto_id 1 y score explícito

`content.data`: { sub_resource_id (id de SubResource PUBLICADO), proto_id, score, position?, adjacent_parent_id?, adjacent_sub_resource_id?, review_planning_class_block_id?, materials_order_position? }

```json
{"task_id":29,"action":"addExistingSubResource","content":{"data":{"sub_resource_id":45120,"proto_id":1,"score":2,"position":5}}}
```

### `duplicateSubResource`

Duplica una pregunta o cápsula del borrador copiando sus etiquetas, su puntaje y su cápsula padre, e inserta la copia en el orden — el find del RTSR no está acotado a esta review task, así que un id de otra review task se duplica igual

`content.data`: { sub_resource_id (id de RTSR), position?, review_planning_class_block_id?, adjacent_sub_resource_id?, adjacent_parent_id?, materials_order_position? }

```json
{"task_id":30,"action":"duplicateSubResource","content":{"data":{"sub_resource_id":884213,"position":4}}}
```

### `switchCapsuleSubType`

Cambia el tipo de una cápsula — borra datos: a Statement vacía las preguntas embebidas y a Text además desengancha todas las preguntas hijas; un sub_type desconocido no cambia nada, igual escribe el historial y devuelve done

`content.data`: { sub_resource_id (id de RTSR cápsula), sub_type: "Statement" | "Question" | "Text" }

```json
{"task_id":31,"action":"switchCapsuleSubType","content":{"data":{"sub_resource_id":884220,"sub_type":"Text"}}}
```

### `updateSubResourceTags`

Reemplaza las etiquetas de una pregunta del borrador sin tener que pegarle a su endpoint aparte — sin fill_ancestors borra las etiquetas que no mandes, y con fill_ancestors suma las que ya tenía y completa la cadena de tags padre

`content.data`: { sub_resource_id (id de RTSR) | sub_resource_ref, tags: Array<Integer> ids de Tag, fill_ancestors?: Boolean }

```json
{"task_id":32,"action":"updateSubResourceTags","content":{"data":{"sub_resource_id":884213,"tags":[6621,6630],"fill_ancestors":true}}}
```

### `markSubResourceOrigin`

Ata una pregunta recién creada a la pregunta publicada de la que se escribió, dejándola como Shadow modificada — exige que el origen exista, sea del mismo tipo (Question/Capsule) y esté Approved, o la tarea falla

`content.data`: { sub_resource_id (id de RTSR) | sub_resource_ref, origin_sub_resource_id (id de SubResource publicado) }

```json
{"task_id":33,"action":"markSubResourceOrigin","content":{"data":{"sub_resource_id":884213,"origin_sub_resource_id":45120}}}
```

### `publish`

Publica el borrador sobre el recurso vivo (auto-sana el orden, materializa preguntas, etiquetas, formas, puntajes y el share a Comunidad) y encola un job de PDF por cada forma — sin data deja la review task y las preguntas en Approved; con data, ese estado queda en la review task y frena la aprobación automática de las preguntas

`content.data`: String (estado destino) u omitido

```json
{"task_id":34,"action":"publish","content":{}}
```

