---
tipo: API
nombre: Preguntas y cápsulas
acceso: editorial, agentes
---

# Preguntas y cápsulas

GENERADO por `rake review:catalog`. No lo edites a mano: los nombres salen de los
dispatchers y el resto de `lib/review_actions.yml`.

Todos los endpoints de este archivo son `POST` y reciben `{ "tasks": [ ...tareas... ] }`.
Si `tasks` no es una lista responden `400`; si lo es, responden `200` con
`[{ "id": <task_id>, "state": "done" | "failed", "result"?, "error"? }]`.
El lote commitea tarea por tarea y corta en la primera que falla.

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

Reemplaza todas las etiquetas de la pregunta por la lista enviada — es reemplazo total, lo que no mandes se desetiqueta; si el usuario no es staff de Edugami las tags de metadata de Edugami se conservan igual, y la clave idType nunca se lee (siempre ids de Rails) — los ids salen de `GET /tags?system_tag_id=<id>`, y los sistemas de `GET /tag-systems`, donde `name_type` es el nombre legible (Asignatura, Nivel, Año)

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

Reemplaza las etiquetas de error asociadas a una alternativa — es reemplazo total, y si el proto_id no existe solo loguea y la tarea vuelve como done — los ids salen de `GET /tags?system_tag_id=<id>`, y los sistemas de `GET /tag-systems`, donde `name_type` es el nombre legible (Asignatura, Nivel, Año)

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

Reemplaza todas las etiquetas del borrador por las del arreglo — borra las relaciones previas (no agrega), así que un arreglo incompleto pierde etiquetas, y si no eres staff Edugami las de metadata Edugami se conservan a la fuerza — los ids salen de `GET /tags?system_tag_id=<id>`, y los sistemas de `GET /tag-systems`, donde `name_type` es el nombre legible (Asignatura, Nivel, Año)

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

Reemplaza las etiquetas de error del distractor (tag_ids de esa alternativa) — guarda el arreglo tal cual, sin filtrar, y si la pregunta o la alternativa no existen solo loguea y responde done — los ids salen de `GET /tags?system_tag_id=<id>`, y los sistemas de `GET /tag-systems`, donde `name_type` es el nombre legible (Asignatura, Nivel, Año)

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

