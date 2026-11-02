# Acciones de los endpoints /tasks

GENERADO por `rake review:catalog`. No lo edites a mano: los nombres salen de los
dispatchers y el resto de `lib/review_task_actions.yml`.

Todos los endpoints son `POST`, reciben `{ "tasks": [ ...tareas... ] }` y responden `200`
con `[{ "id": <task_id>, "state": "done" | "failed", "result"?, "error"? }]`. El lote
commitea tarea por tarea y corta en la primera que falla.
`update_info` es la excepción: params planos y `204`.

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

Reemplaza TODAS las etiquetas de la review task — borra las que no mandes; si no eres staff de Edugami las etiquetas de metadata Edugami se conservan solas y las que mandes de ese tipo se descartan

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

## POST /review_task_sub_resources/:id/tasks (Question)

`ReviewTaskQuestion#apply_task` — 29 acciones

### `addAlternative`

Agrega una alternativa vacía al final, con proto_id = el mayor existente + 1 — no-op silencioso si la pregunta ya tiene 5 alternativas: solo loguea el error y la tarea igual vuelve como done

`content.data`: — (el front manda question_proto_id, pero este dispatcher lo ignora)

```json
{"task_id":1,"action":"addAlternative","content":{"question_proto_id":1}}
```

### `addAdjacentParent`

Engancha la pregunta como adyacente a una cápsula (grupo de preguntas) y la reposiciona dentro del bloque de la planificación — guarda el adjacent_parent_id aunque el id no exista o no sea una cápsula, y la pregunta queda colgando sin que nadie avise

`content.data`: Integer, id del RTSR de la cápsula

```json
{"task_id":2,"action":"addAdjacentParent","content":{"data":48213}}
```

### `alternative`

Reemplaza el contenido HTML de una alternativa — si el proto_id no existe solo loguea y la tarea vuelve como done

`content.data`: proto_id + String (HTML)

```json
{"task_id":3,"action":"alternative","content":{"proto_id":2,"data":"<p>36 cm²</p>"}}
```

### `alternativeCorrect`

Marca o desmarca una alternativa como correcta; en ALTERNATIVE desmarca todas las demás, en CHECKBOX solo toca la indicada — compara con `== true`, así que "true" o 1 la dejan incorrecta en vez de marcarla

`content.data`: proto_id + Boolean

```json
{"task_id":4,"action":"alternativeCorrect","content":{"proto_id":2,"data":true}}
```

### `alternativeOrder`

Mueve una alternativa a una posición y renumera el orden del resto

`content.data`: proto_id + Integer >= 0, posición destino en base 0 (el order guardado queda en data + 1)

```json
{"task_id":5,"action":"alternativeOrder","content":{"proto_id":3,"data":0}}
```

### `deleteAlternative`

Borra una alternativa y renumera el orden de las que quedan — borra contenido sin vuelta atrás, y si el proto_id no existe solo loguea y la tarea vuelve como done

`content.data`: proto_id

```json
{"task_id":6,"action":"deleteAlternative","content":{"proto_id":4}}
```

### `explanation`

Reemplaza la explicación (pauta) de la pregunta

`content.data`: String (HTML)

```json
{"task_id":7,"action":"explanation","content":{"data":"<p>El área de un triángulo es (base · altura) / 2 = (9 · 8) / 2 = 36 cm².</p>"}}
```

### `statement`

Reemplaza el enunciado de la pregunta

`content.data`: String (HTML)

```json
{"task_id":8,"action":"statement","content":{"data":"<p>Un triángulo tiene 9 cm de base y 8 cm de altura. ¿Cuál es su área?</p>"}}
```

### `updateTags`

Reemplaza todas las etiquetas de la pregunta por la lista enviada — es reemplazo total, lo que no mandes se desetiqueta; si el usuario no es staff de Edugami las tags de metadata de Edugami se conservan igual, y la clave idType nunca se lee (siempre ids de Rails)

`content.data`: { tags: Array<Integer> ids de Tag, idType? (se ignora) }

```json
{"task_id":9,"action":"updateTags","content":{"data":{"tags":[1842,1907,2311]}}}
```

### `updateAllInfo`

Reemplaza de una pasada enunciado, explicación y la lista completa de alternativas — las alternativas se sobrescriben enteras (la que no mandes se borra y la clave que omitas queda vacía), statement y explanation en blanco se ignoran, y pasa `true` en la posición de applied_by, así que esos dos cambios nunca quedan en el historial

`content.data`: { statement? String (HTML), explanation? String (HTML), alternatives? Array<{ content, correct, order, proto_id, explanation, tag_ids }> }

```json
{"task_id":10,"action":"updateAllInfo","content":{"data":{"statement":"<p>Un triángulo tiene 9 cm de base y 8 cm de altura. ¿Cuál es su área?</p>","explanation":"<p>Área = (9 · 8) / 2 = 36 cm²</p>","alternatives":[{"content":"<p>36 cm²</p>","correct":true,"order":1,"proto_id":1,"explanation":"","tag_ids":[]},{"content":"<p>72 cm²</p>","correct":false,"order":2,"proto_id":2,"explanation":"<p>Multiplicó base por altura sin dividir en 2</p>","tag_ids":[5133]}]}}}
```

### `updateQuestionType`

Cambia el tipo de pregunta — un valor fuera de esos tres revienta al codificar el proto con un RangeError que nadie captura: se cae el request entero con 500, no vuelve como tarea failed

`content.data`: String: ALTERNATIVE | CHECKBOX | DEVELOPMENT (OPEN está deprecado)

```json
{"task_id":11,"action":"updateQuestionType","content":{"data":"CHECKBOX"}}
```

### `updateAnswerHeight`

Fija el alto en px del espacio de respuesta de las preguntas de desarrollo — es la única acción que no deja registro en el historial de cambios

`content.data`: Integer >= 0 (px), se le aplica to_i

```json
{"task_id":12,"action":"updateAnswerHeight","content":{"data":240}}
```

### `updateTitle`

Cambia el título interno con el que se identifica la pregunta en el banco

`content.data`: String

```json
{"task_id":13,"action":"updateTitle","content":{"data":"Área de triángulos — nivel 2"}}
```

### `removeAdjacentParent`

Desengancha la pregunta de su cápsula, la saca del adjacent_questions_order de esa cápsula y la reposiciona en el bloque

`content.data`: —

```json
{"task_id":14,"action":"removeAdjacentParent","content":{}}
```

### `updateAlternativesDisplay`

Cambia cómo se distribuyen las alternativas al imprimir

`content.data`: Integer: 0 = 1 columna, 1 = 1 fila, 2 = 2 columnas

```json
{"task_id":15,"action":"updateAlternativesDisplay","content":{"data":2}}
```

### `explanationAlternative`

Escribe la explicación propia de una alternativa (por qué ese distractor está mal) — si el proto_id no existe solo loguea y la tarea vuelve como done

`content.data`: proto_id + String (HTML)

```json
{"task_id":16,"action":"explanationAlternative","content":{"proto_id":3,"data":"<p>Quien marca 72 cm² multiplicó base por altura y olvidó dividir en 2.</p>"}}
```

### `updateTagsDistractorAlternative`

Reemplaza las etiquetas de error asociadas a una alternativa — es reemplazo total, y si el proto_id no existe solo loguea y la tarea vuelve como done

`content.data`: proto_id + Array<Integer> ids de Tag

```json
{"task_id":17,"action":"updateTagsDistractorAlternative","content":{"proto_id":3,"data":[5120,5133]}}
```

### `updateRubric`

Reemplaza la rúbrica completa pasándola por RubricHelpers.parse_rubric — solo sobreviven esas claves, los ids repetidos se renumeran solos, y el puntaje de la pregunta dentro del recurso no se toca (eso es updateSlideTotalScore en el endpoint del Review Task)

`content.data`: Array<{ id, name, total_score, is_valid, options: Array<{ id, position, description, score, is_valid }> }>

```json
{"task_id":18,"action":"updateRubric","content":{"data":[{"id":1,"name":"Procedimiento","total_score":4,"is_valid":true,"options":[{"id":1,"position":1,"description":"Plantea el área del triángulo y reemplaza correctamente","score":4,"is_valid":true},{"id":2,"position":2,"description":"Plantea la fórmula pero se equivoca al reemplazar","score":2,"is_valid":true},{"id":3,"position":3,"description":"No plantea la fórmula","score":0,"is_valid":true}]}]}}
```

### `updateDifficulty`

Fija la dificultad declarada de la pregunta

`content.data`: Integer 0-5 (0 sin definir, 1 muy fácil … 5 muy difícil), se le aplica to_i

```json
{"task_id":19,"action":"updateDifficulty","content":{"data":3}}
```

### `updateLineHeight`

Fija el interlineado del enunciado como razón

`content.data`: Number (se le aplica to_f); 0 = hereda del recurso

```json
{"task_id":20,"action":"updateLineHeight","content":{"data":1.5}}
```

### `updateSeparationBetweenParagraphs`

Fija la separación entre párrafos del enunciado — guarda el valor crudo, así que un decimal o un string hace fallar la tarea al codificar el proto

`content.data`: Integer >= 0 (px)

```json
{"task_id":21,"action":"updateSeparationBetweenParagraphs","content":{"data":12}}
```

### `updateStartNewPage`

Fuerza (o deja de forzar) que la pregunta parta en una página nueva del PDF

`content.data`: Boolean

```json
{"task_id":22,"action":"updateStartNewPage","content":{"data":true}}
```

### `updateSourceKind`

Marca el borrador como original de su pregunta o como copia/sombra — un valor fuera del par solo se advierte en el log y la validación del modelo deja la tarea como failed; además, si la pregunta estaba Deprecated la revive a Building

`content.data`: String: Original | Shadow

```json
{"task_id":23,"action":"updateSourceKind","content":{"data":"Original"}}
```

### `updateStatus`

Cambia el estado del borrador de la pregunta — no marca la pregunta como modificada ni resetea ai_reviewed, y es no-op si ya está en ese estado

`content.data`: String del enum de estado: Draft | Building | WaitingReview | Reviewing | NeedImprove | WaitingApproved | Approved | Deprecated | Deleted

```json
{"task_id":24,"action":"updateStatus","content":{"data":"WaitingReview"}}
```

### `updateAiReviewed`

Marca si la pregunta ya pasó por revisión de IA — no marca la pregunta como modificada, y es no-op si el valor ya es ese

`content.data`: Boolean

```json
{"task_id":25,"action":"updateAiReviewed","content":{"data":true}}
```

### `updateShowBorder`

Muestra u oculta el recuadro de la pregunta en el PDF

`content.data`: Boolean

```json
{"task_id":26,"action":"updateShowBorder","content":{"data":true}}
```

### `updateDevSpaceStyle`

Cambia el estilo del espacio de respuesta de las preguntas de desarrollo — no valida nada, cualquier string se guarda tal cual

`content.data`: String: blank | ruled | grid

```json
{"task_id":27,"action":"updateDevSpaceStyle","content":{"data":"ruled"}}
```

### `updateDevSpaceSize`

Fija el tamaño del trazado del espacio de respuesta (líneas o cuadrícula) — un valor no entero o negativo tira ActionController::BadRequest, o sea un 400 para todo el request, no una tarea failed

`content.data`: Integer >= 0 (px, default 31); acepta string numérico

```json
{"task_id":28,"action":"updateDevSpaceSize","content":{"data":31}}
```

### `publish`

Publica el borrador sobre el SubResource real, decidiendo solo si lo crea, lo actualiza, lo sobrescribe o lo forkea — sale antes del save!, así que publica lo ya guardado por las tareas anteriores del lote, y un origin/scope distinto del default se cae en silencio a ReviewTask/Everywhere si la política no autoriza sobrescribir en sitio

`content.data`: { origin? 'ReviewTask' | 'GroupAssignment', scope? 'Everywhere' | 'GroupAssignment', group_assignment_ids? Array<Integer> } — todo opcional, {} basta

```json
{"task_id":29,"action":"publish","content":{"data":{}}}
```

## POST /review_task_sub_resources/:id/tasks (Capsule)

`ReviewTaskCapsule#apply_task` — 25 acciones

### `addAlternative`

Agrega una alternativa vacía al final de la pregunta indicada — no-op silencioso si la pregunta ya tiene 5 alternativas o si el question_proto_id no existe: solo loguea y responde done

`content.data`: — (usa content.question_proto_id)

```json
{"task_id":1,"action":"addAlternative","content":{"question_proto_id":1}}
```

### `alternative`

Reemplaza el contenido HTML de una alternativa — si la pregunta o la alternativa no existen solo loguea y responde done

`content.data`: String (HTML) + content.proto_id (alternativa), content.question_proto_id (pregunta)

```json
{"task_id":2,"action":"alternative","content":{"question_proto_id":1,"proto_id":3,"data":"<p>12 cm&sup2;</p>"}}
```

### `alternativeCorrect`

Marca o desmarca la alternativa como correcta y desmarca las demás salvo si la pregunta es CHECKBOX — exige el booleano true literal: cualquier otro valor (incluido el string "true") la deja incorrecta

`content.data`: Boolean + content.proto_id, content.question_proto_id

```json
{"task_id":3,"action":"alternativeCorrect","content":{"question_proto_id":1,"proto_id":3,"data":true}}
```

### `alternativeOrder`

Mueve la alternativa a la posición indicada (base 0) y renumera las demás — si el question_proto_id no existe lanza un 400 que tumba el request completo, no solo esta tarea

`content.data`: Integer >= 0 (posición destino, base 0) + content.proto_id, content.question_proto_id

```json
{"task_id":4,"action":"alternativeOrder","content":{"question_proto_id":1,"proto_id":3,"data":0}}
```

### `deleteAlternative`

Borra la alternativa y renumera las que quedan — si el question_proto_id no existe lanza un 400 que tumba el request completo; si la alternativa no existe solo loguea y responde done

`content.data`: — (usa content.proto_id y content.question_proto_id)

```json
{"task_id":5,"action":"deleteAlternative","content":{"question_proto_id":1,"proto_id":4}}
```

### `explanation`

Reemplaza la explicación de la respuesta correcta de una pregunta de la cápsula — si el question_proto_id no existe solo loguea y responde done

`content.data`: String (HTML) + content.question_proto_id

```json
{"task_id":6,"action":"explanation","content":{"question_proto_id":1,"data":"<p>El área del triángulo es (base × altura) ÷ 2 = (8 × 3) ÷ 2 = 12 cm&sup2;.</p>"}}
```

### `updateTags`

Reemplaza todas las etiquetas del borrador por las del arreglo — borra las relaciones previas (no agrega), así que un arreglo incompleto pierde etiquetas, y si no eres staff Edugami las de metadata Edugami se conservan a la fuerza

`content.data`: { tags: Array<Integer> ids de Tag }

```json
{"task_id":7,"action":"updateTags","content":{"data":{"tags":[1042,1187,2310]}}}
```

### `updateSubType`

Cambia el tipo de la cápsula — pisa capsule.questions en los tres casos: Statement y Text la dejan vacía, Question la reemplaza por una pregunta de ejemplo con 3 alternativas, y Text además desancla las preguntas adyacentes y vacía adjacent_questions_order

`content.data`: String: "Statement" | "Question" | "Text"

```json
{"task_id":8,"action":"updateSubType","content":{"data":"Question"}}
```

### `statement`

Reemplaza el enunciado de la cápsula, o el de una de sus preguntas cuando viene question_proto_id — con un question_proto_id que no existe solo loguea y responde done

`content.data`: String (HTML) + content.question_proto_id? (si falta, edita el enunciado de la cápsula)

```json
{"task_id":9,"action":"statement","content":{"question_proto_id":1,"data":"<p>¿Cuál es el área de un triángulo de base 8 cm y altura 3 cm?</p>"}}
```

### `updateQuestionType`

Cambia el tipo de una pregunta de la cápsula — un nombre fuera del enum revienta el request con 500 (RangeError) y un question_proto_id inexistente solo loguea y responde done

`content.data`: String: "ALTERNATIVE" | "CHECKBOX" | "DEVELOPMENT" (OPEN deprecado) + content.question_proto_id

```json
{"task_id":10,"action":"updateQuestionType","content":{"question_proto_id":1,"data":"DEVELOPMENT"}}
```

### `updateAnswerHeight`

Fija en píxeles el alto del espacio de respuesta de una pregunta de desarrollo — si el question_proto_id no existe solo loguea y responde done

`content.data`: Integer >= 0 (px, pasa por to_i) + content.question_proto_id

```json
{"task_id":11,"action":"updateAnswerHeight","content":{"question_proto_id":1,"data":180}}
```

### `updateTitle`

Cambia el título del borrador, el nombre con que se lista la cápsula en el editor

`content.data`: String (texto plano)

```json
{"task_id":12,"action":"updateTitle","content":{"data":"Área de triángulos — texto base"}}
```

### `explanationAlternative`

Reemplaza la explicación propia de una alternativa (por qué ese distractor está mal) — si la pregunta o la alternativa no existen solo loguea y responde done

`content.data`: String (HTML) + content.proto_id, content.question_proto_id

```json
{"task_id":13,"action":"explanationAlternative","content":{"question_proto_id":1,"proto_id":2,"data":"<p>Calcula el perímetro en vez del área: suma los lados en lugar de usar (base × altura) ÷ 2.</p>"}}
```

### `updateTagsDistractorAlternative`

Reemplaza las etiquetas de error del distractor (tag_ids de esa alternativa) — guarda el arreglo tal cual, sin filtrar, y si la pregunta o la alternativa no existen solo loguea y responde done

`content.data`: Array<Integer> ids de Tag + content.proto_id, content.question_proto_id

```json
{"task_id":14,"action":"updateTagsDistractorAlternative","content":{"question_proto_id":1,"proto_id":2,"data":[4517,4520]}}
```

### `updateLineHeight`

Fija el interlineado de la cápsula como razón

`content.data`: Float (pasa por to_f; 0 = heredar del recurso)

```json
{"task_id":15,"action":"updateLineHeight","content":{"data":1.5}}
```

### `updateSeparationBetweenParagraphs`

Fija en píxeles la separación entre párrafos de la cápsula — el valor entra crudo al proto: mandarlo como string falla la tarea

`content.data`: Integer >= 0 (px)

```json
{"task_id":16,"action":"updateSeparationBetweenParagraphs","content":{"data":12}}
```

### `updateStartNewPage`

Fuerza que la cápsula empiece en una página nueva del PDF

`content.data`: Boolean

```json
{"task_id":17,"action":"updateStartNewPage","content":{"data":true}}
```

### `updateShowMsgeNextQuestions`

Muestra u oculta el mensaje «Responde las siguientes preguntas…» bajo el enunciado de la cápsula

`content.data`: Boolean

```json
{"task_id":18,"action":"updateShowMsgeNextQuestions","content":{"data":true}}
```

### `addAdjacentSubResource`

Ancla una pregunta existente a la cápsula agregando su id al final de adjacent_questions_order — manda el id pelado: el hash { id, position } llega como ActionController::Parameters, no pasa el is_a?(Hash) y la tarea falla; además es no-op si la cápsula es tipo Text o si el id ya estaba en la lista

`content.data`: Integer id (de BD) del RTSR pregunta — el hash { id, position? } solo funciona llamando al modelo, no por HTTP

```json
{"task_id":19,"action":"addAdjacentSubResource","content":{"data":48213}}
```

### `removeAdjacentParent`

Saca una pregunta del orden de adyacentes de la cápsula — solo toca la lista de la cápsula: el adjacent_parent_id de la pregunta sigue apuntando acá, para soltarla de verdad manda removeAdjacentParent al endpoint de la pregunta

`content.data`: Integer id (de BD) del RTSR pregunta

```json
{"task_id":20,"action":"removeAdjacentParent","content":{"data":48213}}
```

### `updateAiReviewed`

Marca o desmarca el borrador como revisado por IA sin marcarlo como modificado — cualquier otra acción del mismo lote lo deja de nuevo en false

`content.data`: Boolean

```json
{"task_id":21,"action":"updateAiReviewed","content":{"data":true}}
```

### `updateStatus`

Cambia el status del borrador sin marcarlo como modificado — toda acción de contenido lo pisa de vuelta a "Building", así que va última en el lote

`content.data`: String: "Draft" | "Building" | "WaitingReview" | "Reviewing" | "NeedImprove" | "WaitingApproved" | "Approved" | "Deprecated" | "Deleted"

```json
{"task_id":22,"action":"updateStatus","content":{"data":"WaitingReview"}}
```

### `updateShowBorder`

Muestra u oculta el borde de la cápsula en el PDF

`content.data`: Boolean

```json
{"task_id":23,"action":"updateShowBorder","content":{"data":true}}
```

### `updateBorderStyle`

Fija color, redondeo y relleno del borde de la cápsula — reescribe las tres claves siempre: lo que no mandes queda en color vacío (negro) y false

`content.data`: { border_color (clave de color del pdf-generator, p. ej. "orange"; vacío = negro), border_rounded, border_fill }

```json
{"task_id":24,"action":"updateBorderStyle","content":{"data":{"border_color":"orange","border_rounded":true,"border_fill":false}}}
```

### `publish`

Materializa el borrador sobre su SubResource publicado — publica suelto, sin Resource padre (no hereda identidad editorial ni reconstruye la adyacencia), y este dispatcher ignora el aislamiento por group_assignment_ids, así que el cambio sale para todos

`content.data`: { origin?: "Review Task" | "Group Assignment", scope?: "Everywhere" | "Group Assignment", group_assignment_ids?: Array<String> } — o {} para publicar normal

```json
{"task_id":25,"action":"publish","content":{"data":{}}}
```

## POST /review_planning_classes/:id/tasks

`ReviewPlanningClass#apply_task` — 9 acciones

### `draggedBlock`

Reordena los momentos de la clase con el orden que mandas — es el orden completo: el bloque que omitas sale de blocks_order y deja de aparecer en la clase

`content.data`: Array<Integer> ids de bloques (el orden completo)

```json
{"task_id":1,"action":"draggedBlock","content":{"data":[48219,48220,48221,48222]}}
```

### `removeBlock`

Elimina el momento de la clase — además de invalidar el bloque borra todos sus materiales y saca sus preguntas de la review task

`content.data`: Integer id del bloque

```json
{"task_id":1,"action":"removeBlock","content":{"data":48221}}
```

### `updateName`

Renombra la clase y propaga el nombre al recurso, a la review task y a los items de carpeta

`content.data`: String

```json
{"task_id":1,"action":"updateName","content":{"data":"Multiplicación de fracciones"}}
```

### `updateClassType`

Fija el tipo de clase

`content.data`: String enum: Curricular | Reinforcement | Evaluation | Reading | Other

```json
{"task_id":1,"action":"updateClassType","content":{"data":"Curricular"}}
```

### `updateTags`

Reemplaza TODAS las etiquetas de la clase por las que mandas — borra las anteriores antes de agregar, no suma

`content.data`: Array<Integer> ids de Tag (la lista completa)

```json
{"task_id":1,"action":"updateTags","content":{"data":[1204,1877,2310]}}
```

### `updateObjective`

Guarda el objetivo de la clase y lo espeja en la cápsula de objetivo, envuelto en el recuadro naranjo con «Objetivo de la clase:» — si la review todavía no tiene objective_rtsr solo guarda el texto y no actualiza ninguna cápsula

`content.data`: String (HTML)

```json
{"task_id":1,"action":"updateObjective","content":{"data":"<p>Multiplicar fracciones y simplificar el resultado</p>"}}
```

### `updateClassMaterials`

Reemplaza la lista completa de materiales de la clase — descarta en silencio los resource_ids que el usuario no puede ver y los items que quedan sin texto ni recursos

`content.data`: Array<{ content (HTML), resource_ids? Array<Integer> }> (también acepta Strings sueltos)

```json
{"task_id":1,"action":"updateClassMaterials","content":{"data":[{"content":"Cuadernillo del estudiante","resource_ids":[83412]},{"content":"Regla y transportador"}]}}
```

### `createPlanningClassBlock`

Crea un momento vacío de 10 minutos, lo inserta en el orden y devuelve el bloque creado — solo se permite un ExitTicket válido por review, el segundo revienta la validación

`content.data`: { block_type, position? } — block_type obligatorio, enum PriorKnowledge | Objective | NewContent | GuidedPractice | IndependentPractice | ExitTicket | Closure; position es 1-based y se clampea, nil = al final

```json
{"task_id":1,"action":"createPlanningClassBlock","content":{"data":{"block_type":"GuidedPractice","position":3}}}
```

### `publish`

Publica la review sobre la PlanningClass — invalida los bloques y materiales publicados y los recrea con ids nuevos, y deja en Deprecated las otras reviews abiertas de la clase

`content.data`: String? estado de ReviewTask (default 'Approved')

```json
{"task_id":1,"action":"publish","content":{"data":"Approved"}}
```

## POST /review_planning_class_blocks/:id/tasks

`ReviewPlanningClassBlock#apply_task` — 15 acciones

### `draggedBlock`

Reordena los momentos de la clase desde el endpoint del bloque y renumera los encabezados repetidos — no deduplica, un id repetido queda dos veces en blocks_order

`content.data`: Array<Integer> ids de bloques (el orden completo)

```json
{"task_id":1,"action":"draggedBlock","content":{"data":[48219,48221,48220]}}
```

### `draggedMaterial`

Reordena los materiales del momento y recalcula el adjacent_questions_order de sus cápsulas — el encabezado se fuerza siempre a la primera posición y el material que omitas sale del orden

`content.data`: Array<Integer> ids de materiales del bloque (el orden completo)

```json
{"task_id":1,"action":"draggedMaterial","content":{"data":[91345,91348,91346,91347]}}
```

### `removeMaterial`

Saca el material del momento y su pregunta de la review task, y si es cápsula se lleva también sus preguntas adjuntas — levanta error si el id es el encabezado del bloque o si el material no pertenece a este bloque

`content.data`: Integer id del material (ReviewPlanningClassBlockMaterial, no el RTSR)

```json
{"task_id":1,"action":"removeMaterial","content":{"data":91346}}
```

### `updateDescription`

Reemplaza la descripción del momento

`content.data`: String (HTML)

```json
{"task_id":1,"action":"updateDescription","content":{"data":"<p>Los estudiantes resuelven en parejas los ejercicios 1 a 4 y comparan procedimientos</p>"}}
```

### `updateBlockType`

Cambia el tipo de momento y renumera los encabezados del tipo viejo y del nuevo — al pasar a ExitTicket borra el encabezado y todas las preguntas y cápsulas Per Student del bloque, y al salir de ExitTicket borra los Resource Per Student

`content.data`: String enum: PriorKnowledge | Objective | NewContent | GuidedPractice | IndependentPractice | ExitTicket | Closure

```json
{"task_id":1,"action":"updateBlockType","content":{"data":"IndependentPractice"}}
```

### `updateEstimatedTimeMinutes`

Fija los minutos estimados del momento — un valor vacío lo deja nulo y la validación de presencia rechaza el guardado

`content.data`: Integer > 0 (minutos, pasa por to_i)

```json
{"task_id":1,"action":"updateEstimatedTimeMinutes","content":{"data":15}}
```

### `updateAchievementIndicators`

Reemplaza el texto libre de indicadores de logro del bloque — es otro campo, distinto de los indicators con id que manejan addIndicator/updateIndicator/removeIndicator

`content.data`: String (texto libre)

```json
{"task_id":1,"action":"updateAchievementIndicators","content":{"data":"Multiplica fracciones propias y simplifica el resultado obtenido"}}
```

### `moveMaterial`

Mueve un material a otro momento de la misma clase y lo deja al final del destino; con move_group true arrastra las preguntas de la cápsula y con false desengancha la pregunta de su cápsula — levanta error si el material es el encabezado, y si el material o el bloque destino no existe o es de otra clase no hace nada y responde done

`content.data`: { material_id, target_block_id, move_group? Boolean } (lee las claves como string)

```json
{"task_id":1,"action":"moveMaterial","content":{"data":{"material_id":91346,"target_block_id":48221,"move_group":true}}}
```

### `updateHeaderTextCapsule`

Reescribe los encabezados de todos los bloques de ese tipo con el nombre en español, numerados si hay 2 o más — ignora cualquier contenido que mandes y, si falta block_type, no hace nada y responde done

`content.data`: { block_type }

```json
{"task_id":1,"action":"updateHeaderTextCapsule","content":{"data":{"block_type":"GuidedPractice"}}}
```

### `addIndicator`

Agrega un indicador de logro al momento con id autoincremental — una position fuera de rango no falla, lo deja al final

`content.data`: { content, position? } — position es índice 0-based en indicators_order

```json
{"task_id":1,"action":"addIndicator","content":{"data":{"content":"Amplifica y simplifica fracciones equivalentes","position":0}}}
```

### `updateIndicator`

Cambia el texto de un indicador existente del momento — levanta error si el id no existe, y si mandas el task sin content lo deja en blanco

`content.data`: { id, content }

```json
{"task_id":1,"action":"updateIndicator","content":{"data":{"id":2,"content":"Resuelve problemas de multiplicación de fracciones en contexto"}}}
```

### `removeIndicator`

Borra el indicador del momento y lo saca del orden — levanta error si el id no existe en el bloque

`content.data`: Integer id del indicador

```json
{"task_id":1,"action":"removeIndicator","content":{"data":2}}
```

### `draggedIndicator`

Reordena los indicadores de logro del momento — filtra en silencio los ids que no existen y los repetidos, y el indicador que omitas desaparece de la lista aunque siga guardado

`content.data`: Array<Integer> ids de indicadores (el orden completo)

```json
{"task_id":1,"action":"draggedIndicator","content":{"data":[3,1,2]}}
```

### `createBlockMaterial`

Crea material en el momento y devuelve los materiales creados: sin reference_id crea una pregunta nueva, con reference_id importa un SubResource existente y, si es cápsula, también sus preguntas adjuntas — reference_id es id de SubResource (no de RTSR) y la clave duplicate se acepta pero no la lee nadie

`content.data`: { reference_type, material_type, reference_id?, position?, resource_id?, sub_resource_type?, sub_type?, question_type?, capsule_type?, duplicate? } — obligatorios reference_type ('Resource' | 'ReviewTaskSubResource') y material_type ('PerStudent' | 'Projectable'); reference_id obligatorio salvo con ReviewTaskSubResource; position 1-based (nil = al final); sub_resource_type 'Question'|'Capsule', sub_type 'Alternative'|'Checkbox'|'Development', capsule_type 'Statement'|'Question'|'Text', question_type ALTERNATIVE|CHECKBOX|DEVELOPMENT

```json
{"task_id":1,"action":"createBlockMaterial","content":{"data":{"reference_type":"ReviewTaskSubResource","material_type":"PerStudent","sub_resource_type":"Question","sub_type":"Alternative","question_type":"ALTERNATIVE","position":2}}}
```

### `duplicateBlockMaterial`

Duplica el recurso de un material y deja la copia en la misma posición del momento, con los permisos del PlanningClass propagados — solo sirve para materiales de tipo Resource, con una pregunta levanta error

`content.data`: { material_id }

```json
{"task_id":1,"action":"duplicateBlockMaterial","content":{"data":{"material_id":91350}}}
```

## POST /review_presentations/:id/tasks

`ReviewPresentationActionModule#apply_task` — 6 acciones

### `updateName`

Renombra la presentación — escribe el nombre en la Presentation PUBLICADA al instante (presentation.update!), sin pasar por publish

`content.data`: String (nombre de la presentación)

```json
{"task_id":1,"action":"updateName","content":{"data":"Clase 4: Teorema de Pitágoras"}}
```

### `createSlide`

Crea una diapositiva vacía en el borrador, la engancha al review y la inserta en el orden, devolviendo el ReviewSlide serializado en `result` — position fuera de rango (o ausente) la manda al final, y un slide_type distinto de "Content" revienta con ArgumentError

`content.data`: { title?, slide_type?, position? } — slide_type solo "Content", position 1-based

```json
{"task_id":2,"action":"createSlide","content":{"data":{"title":"Área de triángulos","slide_type":"Content","position":3}}}
```

### `dragSlide`

Reordena las diapositivas del borrador — exige el orden completo: si falta un id válido o aparece uno que no pertenece al review, revienta con ArgumentError en vez de reordenar lo que le mandaste

`content.data`: Array<Integer> ids de ReviewSlide (orden COMPLETO)

```json
{"task_id":3,"action":"dragSlide","content":{"data":[48213,48215,48214]}}
```

### `removeSlide`

Saca la diapositiva del orden del borrador — además invalida el ReviewSlide y su fila de join (is_valid=false): no es solo reordenar, el borrador de esa lámina queda muerto

`content.data`: Integer id de ReviewSlide

```json
{"task_id":4,"action":"removeSlide","content":{"data":48214}}
```

### `updateSlideTitle`

Cambia el título de una diapositiva del borrador y la marca como modificada — si omites `title` lo graba en null y borra el título que tenía

`content.data`: { review_slide_id, title }

```json
{"task_id":5,"action":"updateSlideTitle","content":{"data":{"review_slide_id":48213,"title":"Repaso: área y perímetro"}}}
```

### `publish`

Materializa el borrador sobre la presentación publicada y cierra el ciclo — deja en Deprecated los otros borradores abiertos de esa presentación y deshabilita las slides publicadas que ya no están en el borrador

`content.data`: String status: "Approved" | "Reviewing" | null (null ⇒ Approved)

```json
{"task_id":6,"action":"publish","content":{"data":"Approved"}}
```

## POST /sub_resources/:id/update_info

`SubResource#update_info` — 5 acciones

### `changeVisibility`

Cambia la visibilidad editorial de la pregunta publicada escribiendo source_privacy, no privacy — una pregunta de Comunidad marcada como buscable no puede quedar Private: la validación public_if_in_community_bank rechaza el save

`content`: String: "Public" | "Private" | "Paid"

```json
{"action_update":"changeVisibility","content":"Public"}
```

### `changeStatus`

Cambia el estado de la pregunta publicada — no hay validación de inclusión, cualquier string se persiste, y desde Invalid/Deleted no hay vuelta atrás: retired_status_is_terminal rechaza el save

`content`: String: "Approved" | "Construction" | "Deleted" | "Improve" | "Invalid" | "Revision" | "Pending" | "Reviewing"

```json
{"action_update":"changeStatus","content":"Approved"}
```

### `changeDifficulty`

Fija la dificultad de la pregunta publicada — escribe difficulty y prior_difficulty con el mismo valor, así que pisa la dificultad previa guardada en prior_difficulty

`content`: Integer 0-5 (0 sin dificultad, 1 muy fácil … 5 muy difícil)

```json
{"action_update":"changeDifficulty","content":3}
```

### `changeIsSearchable`

Marca o desmarca la pregunta publicada como buscable en el banco

`content`: Boolean

```json
{"action_update":"changeIsSearchable","content":true}
```

### `changeTitle`

Cambia el título de la pregunta publicada y lo propaga a todos los ReviewTaskSubResource con source_kind Original de la misma editorial que la apuntan

`content`: String (título plano, sin HTML)

```json
{"action_update":"changeTitle","content":"Área de un triángulo rectángulo dados sus catetos"}
```

## POST /reviews/review_annual_plans/:id/tasks

`ReviewAnnualPlanActionModule::ACTION_HANDLERS` — 14 acciones

### `updateName`

Renombra la planificación anual — escribe el mismo nombre al tiro en el AnnualPlan vivo y en todos sus folder_items, sin esperar el publish

`content.data`: { value: String }

```json
{"task_id":1,"action":"updateName","content":{"data":{"value":"Matemática 5° básico 2026"}}}
```

### `updateDates`

Fija las fechas de inicio y término del plan — no parsea las fechas: un string inválido se guarda como null y recién ahí deja de validar que end >= start

`content.data`: { start_date: String (ISO), end_date: String (ISO) }

```json
{"task_id":2,"action":"updateDates","content":{"data":{"start_date":"2026-03-02","end_date":"2026-12-04"}}}
```

### `updateBlocksOrder`

Reordena las unidades (bloques raíz) del plan — no exige la lista completa y el orden es la única fuente de verdad, así que la unidad que omitas desaparece del plan

`content.data`: { value: Array<Integer> ids de bloques raíz, sin repetidos }

```json
{"task_id":3,"action":"updateBlocksOrder","content":{"data":{"value":[8821,8823,8822]}}}
```

### `createRootBlock`

Crea una unidad (bloque raíz) y la agrega al final del orden del plan

`content.data`: { name: String (1 a 200 chars) }

```json
{"task_id":4,"action":"createRootBlock","content":{"data":{"name":"Unidad 1: Números hasta el 10.000"}}}
```

### `updateTags`

Reemplaza todas las etiquetas del plan por las del array — omitir value las borra todas, y si la cuenta no es staff Edugami los tags de metadata Edugami quedan intactos aunque los mandes

`content.data`: { value: Array<Integer> ids de Tag }

```json
{"task_id":5,"action":"updateTags","content":{"data":{"value":[1402,1537,2581]}}}
```

### `createOffPeriod`

Agrega al final un periodo sin clases (vacaciones, feriado o evento del colegio) con id UUID nuevo

`content.data`: { name: String (1 a 200 chars), start_date: ISO, end_date: ISO, off_type: Vacation|Holiday|SchoolEvent }

```json
{"task_id":6,"action":"createOffPeriod","content":{"data":{"name":"Vacaciones de invierno","start_date":"2026-07-13","end_date":"2026-07-24","off_type":"Vacation"}}}
```

### `updateOffPeriod`

Edita un periodo sin clases existente, solo en las claves que mandes — si pasas una sola fecha, la otra se toma de la que ya estaba y se revalida el rango

`content.data`: { id: String (UUID), name?, start_date?: ISO, end_date?: ISO, off_type? }

```json
{"task_id":7,"action":"updateOffPeriod","content":{"data":{"id":"6f1c2a4e-9b3d-4f0a-8e21-5c7d9a0b1e34","name":"Vacaciones de invierno","start_date":"2026-07-13","end_date":"2026-07-25"}}}
```

### `removeOffPeriod`

Borra el periodo sin clases del proto, sin vuelta atrás — un id que no existe no falla: devuelve done sin tocar nada

`content.data`: { id: String (UUID) }

```json
{"task_id":8,"action":"removeOffPeriod","content":{"data":{"id":"6f1c2a4e-9b3d-4f0a-8e21-5c7d9a0b1e34"}}}
```

### `updateOffPeriodsOrder`

Reordena los periodos sin clases según el array — acepta listas parciales: lo que no listes queda al final y los ids desconocidos se ignoran en silencio

`content.data`: { value: Array<String> UUIDs de off periods }

```json
{"task_id":9,"action":"updateOffPeriodsOrder","content":{"data":{"value":["b2d4e8f0-1a3c-4d5e-9f70-2b4c6d8e0a12","6f1c2a4e-9b3d-4f0a-8e21-5c7d9a0b1e34"]}}}
```

### `createWeeklyDistribution`

Agrega un tramo a la distribución semanal: cuántas clases por semana y de cuántos minutos cada una

`content.data`: { count: Integer > 0, duration_minutes: Integer > 0 }

```json
{"task_id":10,"action":"createWeeklyDistribution","content":{"data":{"count":3,"duration_minutes":45}}}
```

### `updateWeeklyDistribution`

Cambia la cantidad o la duración de un tramo de la distribución semanal, solo en las claves que mandes

`content.data`: { id: String (UUID), count?: Integer > 0, duration_minutes?: Integer > 0 }

```json
{"task_id":11,"action":"updateWeeklyDistribution","content":{"data":{"id":"a3f5c7e9-2b4d-46a8-8c0e-1f3a5b7c9d11","count":2,"duration_minutes":90}}}
```

### `removeWeeklyDistribution`

Borra el tramo de la distribución semanal del proto — un id que no existe no falla: devuelve done sin tocar nada

`content.data`: { id: String (UUID) }

```json
{"task_id":12,"action":"removeWeeklyDistribution","content":{"data":{"id":"a3f5c7e9-2b4d-46a8-8c0e-1f3a5b7c9d11"}}}
```

### `updateWeeklyDistributionsOrder`

Reordena los tramos de la distribución semanal, que es lo que define cuántos minutos dura cada clase según su lugar en la semana — acepta listas parciales: lo que no listes queda al final

`content.data`: { value: Array<String> UUIDs de weekly distributions }

```json
{"task_id":13,"action":"updateWeeklyDistributionsOrder","content":{"data":{"value":["a3f5c7e9-2b4d-46a8-8c0e-1f3a5b7c9d11","c1d2e3f4-5a6b-47c8-9d0e-1f2a3b4c5d66"]}}}
```

### `publish`

Publica la revisión sobre el AnnualPlan vivo (nombre, fechas y todo el árbol de bloques e ítems) y cierra la revisión dejándola Approved e is_valid=false

`content.data`: —

```json
{"task_id":14,"action":"publish","content":{"data":{}}}
```

## POST /reviews/review_annual_plan_blocks/:id/tasks

`ReviewAnnualPlanBlockActionModule::ACTION_HANDLERS` — 9 acciones

### `updateName`

Renombra el bloque: la unidad si es raíz, la subunidad si es carpeta

`content.data`: { value: String (1 a 200 chars) }

```json
{"task_id":1,"action":"updateName","content":{"data":{"value":"Unidad 2: Fracciones y números decimales"}}}
```

### `updateTags`

Reemplaza todas las etiquetas del bloque por las del array — la clave es tag_ids, no value como en el plan, y omitirla borra todas las etiquetas

`content.data`: { tag_ids: Array<Integer> ids de Tag }

```json
{"task_id":2,"action":"updateTags","content":{"data":{"tag_ids":[1402,2581]}}}
```

### `updateBlockItemsOrder`

Reordena los ítems del bloque — exige el set exacto de ítems vigentes: si falta o sobra un id la tarea falla

`content.data`: { value: Array<Integer> ids de ítems, todos y sin repetidos }

```json
{"task_id":3,"action":"updateBlockItemsOrder","content":{"data":{"value":[51203,51201,51202]}}}
```

### `createBlockItem`

Crea una clase dentro del bloque en la posición indicada, al final si no mandas position — solo acepta item_type Class: para carpetas hay que usar createFolder

`content.data`: { item_type: "Class", description?: String, class_type?: Curricular|Reinforcement|Evaluation|Reading|Other, position?: Integer >= 0 }

```json
{"task_id":4,"action":"createBlockItem","content":{"data":{"item_type":"Class","class_type":"Curricular","description":"Comparar fracciones de igual denominador","position":0}}}
```

### `createFolder`

Crea una subunidad, que son dos registros en una sola tarea: el bloque tipo Folder más el ítem carpeta que lo referencia — falla si se llama sobre una carpeta (el árbol es Bloque ▸ Carpeta ▸ Clase) y sin name queda «Carpeta»

`content.data`: { name?: String, position?: Integer >= 0 }

```json
{"task_id":5,"action":"createFolder","content":{"data":{"name":"Subunidad: Fracciones propias","position":1}}}
```

### `moveTo`

Mueve la carpeta a otro bloque raíz del mismo plan y la inserta en esa posición — solo vale sobre bloques tipo Folder y el destino tiene que ser un bloque raíz del mismo plan

`content.data`: { new_parent_block_id: Integer > 0, position?: Integer >= 0 }

```json
{"task_id":6,"action":"moveTo","content":{"data":{"new_parent_block_id":8823,"position":0}}}
```

### `remove`

Invalida el bloque y en cascada sus ítems y subbloques, y lo saca del orden del padre — es borrado lógico y ninguna acción lo revierte

`content.data`: —

```json
{"task_id":7,"action":"remove","content":{"data":{}}}
```

### `updateCover`

Reemplaza la portada del bloque, sea unidad o subunidad — mandar value null, u omitirlo, borra la portada en vez de fallar

`content.data`: { value: { version: 1, template: stacked|image_right|image_left, color: orange|purple|sky|green|pink|gray, title (1 a 200), text (1 a 20.000, HTML), ribbon_label? (max 40), ribbon_number? (max 20), image_url? (http(s), max 2.000) } | null }

```json
{"task_id":8,"action":"updateCover","content":{"data":{"value":{"version":1,"template":"stacked","color":"purple","ribbon_label":"Unidad","ribbon_number":"1","title":"Números hasta el 10.000","text":"<p>Leemos, escribimos y comparamos números hasta el 10.000.</p>","image_url":""}}}}
```

### `updatePurpose`

Escribe el propósito de la unidad — solo vale en bloques raíz: el propósito de una subunidad es el description de su ítem carpeta (updateDescription)

`content.data`: { value: String }

```json
{"task_id":9,"action":"updatePurpose","content":{"data":{"value":"Que las y los estudiantes comparen y ordenen números hasta el 10.000 usando el valor posicional"}}}
```

## POST /reviews/review_annual_plan_block_items/:id/tasks

`ReviewAnnualPlanBlockItemActionModule::ACTION_HANDLERS` — 13 acciones

### `updateTags`

Reemplaza todas las etiquetas del ítem por las del array — la clave es tag_ids, no value, y omitirla borra todas las etiquetas

`content.data`: { tag_ids: Array<Integer> ids de Tag }

```json
{"task_id":1,"action":"updateTags","content":{"data":{"tag_ids":[1402,3310]}}}
```

### `updateDescription`

Escribe la descripción del ítem, que en un ítem carpeta es el propósito de la subunidad — no valida nada: value null guarda string vacío

`content.data`: { value: String }

```json
{"task_id":2,"action":"updateDescription","content":{"data":{"value":"Resolver problemas de suma y resta con números hasta el 10.000"}}}
```

### `updateClassType`

Fija el tipo de la clase — solo en ítems Class, y value null o vacío lo deja sin tipo

`content.data`: { value: Curricular|Reinforcement|Evaluation|Reading|Other | null }

```json
{"task_id":3,"action":"updateClassType","content":{"data":{"value":"Evaluation"}}}
```

### `updateClassAchievementIndicators`

Reemplaza los indicadores de logro de la clase — solo en ítems Class; los de content vacío se descartan en silencio y el reason que dejó la IA se reconserva calzando por el texto exacto del indicador

`content.data`: { value: Array<{ content: String }> }

```json
{"task_id":4,"action":"updateClassAchievementIndicators","content":{"data":{"value":[{"content":"Compara fracciones de igual denominador usando los signos < y >"},{"content":"Representa fracciones en la recta numérica"}]}}}
```

### `updatePrerequisiteAchievementIndicators`

Reemplaza los indicadores de logro previos (prerrequisitos) de la clase, con el mismo formato y las mismas reglas que los de la clase

`content.data`: { value: Array<{ content: String }> }

```json
{"task_id":5,"action":"updatePrerequisiteAchievementIndicators","content":{"data":{"value":[{"content":"Reconoce el numerador y el denominador de una fracción"}]}}}
```

### `addReference`

Agrega una referencia (clase planificada o recurso) al ítem acumulando con las que ya tiene — exige que la cuenta que manda la tarea tenga acceso al target (can_access?), y si es la primera referencia del ítem y no tiene class_type se lo asigna (el de la PlanningClass, o Evaluation si es Resource)

`content.data`: { reference_type: PlanningClass|Resource, reference_id: Integer > 0, position?: Integer >= 0 }

```json
{"task_id":6,"action":"addReference","content":{"data":{"reference_type":"Resource","reference_id":184236,"position":0}}}
```

### `removeReference`

Da de baja una referencia del ítem y la saca del orden — el id que pide es el de la fila de referencia (el id que devuelve addReference), no el de la PlanningClass ni el del Resource

`content.data`: { reference_row_id: Integer > 0 }

```json
{"task_id":7,"action":"removeReference","content":{"data":{"reference_row_id":90142}}}
```

### `reorderReferences`

Reordena las referencias del ítem — exige el set exacto de filas vigentes: si falta o sobra un id la tarea falla

`content.data`: { reference_ids: Array<Integer> ids de filas de referencia, todas y sin repetidas }

```json
{"task_id":8,"action":"reorderReferences","content":{"data":{"reference_ids":[90143,90142]}}}
```

### `linkPlanningClass`

Alias legacy que deja esa clase planificada como la única referencia tipo PlanningClass del ítem — invalida todas las anteriores antes de agregar, a diferencia de addReference que acumula, y no acepta position ni recursos

`content.data`: { planning_class_id: Integer > 0 }

```json
{"task_id":9,"action":"linkPlanningClass","content":{"data":{"planning_class_id":77214}}}
```

### `unlinkPlanningClass`

Da de baja todas las referencias a clases planificadas del ítem y las saca del orden, sin tocar las referencias a recursos

`content.data`: —

```json
{"task_id":10,"action":"unlinkPlanningClass","content":{"data":{}}}
```

### `remove`

Invalida el ítem, lo saca del orden del bloque y arrastra en cascada el bloque anidado si es una carpeta — falla si el ítem es un borrador suelto (sin bloque padre)

`content.data`: —

```json
{"task_id":11,"action":"remove","content":{"data":{}}}
```

### `moveTo`

Mueve el ítem a otro bloque del mismo plan y lo inserta en esa posición, al final si no mandas position — un ítem carpeta solo puede quedar bajo un bloque raíz, y falla si el ítem es un borrador suelto

`content.data`: { new_parent_block_id: Integer > 0, position?: Integer >= 0 }

```json
{"task_id":12,"action":"moveTo","content":{"data":{"new_parent_block_id":8824,"position":2}}}
```

### `publish`

Publica el borrador del ítem sobre su ítem vivo (atributos, referencias y etiquetas) y cierra el borrador con is_valid=false — en un ítem sin contraparte viva, como uno recién creado con createBlockItem, revienta con 500 en vez de devolver failed

`content.data`: —

```json
{"task_id":13,"action":"publish","content":{"data":{}}}
```

