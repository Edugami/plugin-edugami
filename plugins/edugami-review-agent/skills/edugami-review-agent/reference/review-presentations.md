---
tipo: API
nombre: Presentaciones
acceso: editorial, agentes
---

# Presentaciones

GENERADO por `rake review:catalog`. No lo edites a mano: los nombres salen de los
dispatchers y el resto de `lib/review_actions.yml`.

Todos los endpoints de este archivo son `POST` y reciben `{ "tasks": [ ...tareas... ] }`.
Si `tasks` no es una lista responden `400`; si lo es, responden `200` con
`[{ "id": <task_id>, "state": "done" | "failed", "result"?, "error"? }]`.
El lote commitea tarea por tarea y corta en la primera que falla.

## POST /review_presentations/:id/tasks

`ReviewPresentationActionModule#dispatch_task` — 6 acciones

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

