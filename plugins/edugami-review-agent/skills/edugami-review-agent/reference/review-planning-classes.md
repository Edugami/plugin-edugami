---
tipo: API
nombre: Planificaciones de clase y sus bloques
acceso: editorial, agentes
---

# Planificaciones de clase y sus bloques

GENERADO por `rake review:catalog`. No lo edites a mano: los nombres salen de los
dispatchers y el resto de `lib/review_actions.yml`.

Todos los endpoints de este archivo son `POST` y reciben `{ "tasks": [ ...tareas... ] }`.
Si `tasks` no es una lista responden `400`; si lo es, responden `200` con
`[{ "id": <task_id>, "state": "done" | "failed", "result"?, "error"? }]`.
El lote commitea tarea por tarea y corta en la primera que falla.

## POST /review_planning_classes/:id/tasks

`ReviewPlanningClass#dispatch_task` — 9 acciones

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

Reemplaza TODAS las etiquetas de la clase por las que mandas — borra las anteriores antes de agregar, no suma — los ids salen de `GET /tags?system_tag_id=<id>`, y los sistemas de `GET /tag-systems`, donde `name_type` es el nombre legible (Asignatura, Nivel, Año)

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

`ReviewPlanningClassBlock#dispatch_task` — 15 acciones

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

