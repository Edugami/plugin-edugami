---
tipo: API
nombre: Planes anuales
acceso: editorial, agentes
---

# Planes anuales

GENERADO por `rake review:catalog`. No lo edites a mano: los nombres salen de los
dispatchers y el resto de `lib/review_actions.yml`.

Todos los endpoints de este archivo son `POST` y reciben `{ "tasks": [ ...tareas... ] }`.
Si `tasks` no es una lista responden `400`; si lo es, responden `200` con
`[{ "id": <task_id>, "state": "done" | "failed", "result"?, "error"? }]`.
El lote commitea tarea por tarea y corta en la primera que falla.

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

Reemplaza todas las etiquetas del plan por las del array — omitir value las borra todas, y si la cuenta no es staff Edugami los tags de metadata Edugami quedan intactos aunque los mandes — los ids salen de `GET /tags?system_tag_id=<id>`, y los sistemas de `GET /tag-systems`, donde `name_type` es el nombre legible (Asignatura, Nivel, Año)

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

Reemplaza todas las etiquetas del bloque por las del array — la clave es tag_ids, no value como en el plan, y omitirla borra todas las etiquetas — los ids salen de `GET /tags?system_tag_id=<id>`, y los sistemas de `GET /tag-systems`, donde `name_type` es el nombre legible (Asignatura, Nivel, Año)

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

Reemplaza todas las etiquetas del ítem por las del array — la clave es tag_ids, no value, y omitirla borra todas las etiquetas — los ids salen de `GET /tags?system_tag_id=<id>`, y los sistemas de `GET /tag-systems`, donde `name_type` es el nombre legible (Asignatura, Nivel, Año)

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

