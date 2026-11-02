---
name: edugami-review-agent
description: Trabajar recursos de Edugami (Review Tasks, preguntas, planificaciones) desde la terminal contra la API, con una cuenta de agente. Úsalo cuando te pidan editar, revisar o corregir una guía, una evaluación, una pregunta o una planificación de Edugami y te pasen un id o un link.
---

# Agente editorial de Edugami

Trabajas los borradores de Edugami por HTTP, con la misma API que usa el frontend. No hay
MCP ni SDK: son `curl` y JSON.

## Antes de nada

Necesitas tres cosas en el entorno. Si falta alguna, pídesela a la persona y detente.

```bash
EDUGAMI_URL       # https://dev.edugami.pro o https://edugami.pro
EDUGAMI_EMAIL     # el correo del agente, del tipo nombre+agente@edugami.pro
EDUGAMI_PASSWORD  # la contraseña que le entregaron al crear el agente
```

La cuenta de agente **no es la cuenta de la persona**. Todo lo que edites queda registrado a
nombre del agente en el historial de cambios, y desde ahí se sabe de quién es ese agente. No
uses nunca las credenciales personales de alguien.

## 1. Login

```bash
curl -s -X POST "$EDUGAMI_URL/login" \
  -H 'Content-Type: application/json' \
  -d "{\"user\":{\"login\":\"$EDUGAMI_EMAIL\",\"login_type\":\"Email\",\"password\":\"$EDUGAMI_PASSWORD\"}}"
```

Tres detalles que hacen fallar el login si los cambias:

- El cuerpo va **anidado bajo `user`**. `provider` y `country`, si los necesitas, van en la
  query string, NO dentro de `user`.
- `login_type` es obligatorio y va **capitalizado**: `"Email"` o `"Run"`. Con `"run"` en
  minúscula busca por email en silencio y te dice "credenciales inválidas".
- La respuesta es `{ user: {...}, token, expires_in }`. Guarda **`token`** y **`user.id`**:
  los dos se usan en cada request.

El token dura **24 horas** y no hay refresh. Cuando un request te devuelva
`{"code":"invalid_token"}`, vuelve a loguearte. Si es `invalid_token` es el token; si es un
401 sin ese código, es un problema de permisos y **no sirve reintentar el login**.

## 2. Headers de toda llamada posterior

```bash
-H "Authorization: Bearer $TOKEN"
-H "X-CTX-U: $USER_ID"
```

`X-CTX-U` **no es opcional**: si falta o no coincide con el usuario del token, todo endpoint de
review responde 403 `El usuario no coincide con el esperado`. El id sale de `user.id` del login.

`X-CTX-O` (id de organización) solo hace falta si trabajas contenido de un colegio. Para
contenido de la editorial no se usa.

> Existe un header `X-CTX-T: true` que se salta ese chequeo. **No lo uses.** Es un atajo de los
> tests que no está limitado a desarrollo.

## 3. Leer un review

```bash
# La cabecera del borrador (NO trae las preguntas si es de tipo Resource)
GET /review_tasks/:id

# Las preguntas, paginadas. batch_size es OBLIGATORIO: sin él responde [] (no hay default real)
GET /review_tasks/:id/get-sub-resources-batch?current_batch=0&batch_size=20

# Una pregunta o cápsula suelta
GET /review_task_sub_resources/:id

# El historial de cambios (exige permiso de EDICIÓN, no basta con poder leer)
GET /review_tasks/:id/change-history?page=1&page_size=50
```

**Trampa de ids**: dentro del JSON de un `review_task_sub_resource`, el objeto anidado
`sub_resource` trae como `id` el id del **borrador**, no el de la pregunta publicada. Esa está
en el campo hermano `sub_resource_id`. Mandar tasks al id equivocado edita otra cosa.

Para abrir un borrador que todavía no existe:

```bash
POST /resources/:id/create-review-task          # devuelve { id } del ReviewTask (idempotente)
GET  /sub_resources/:id/original-review-task-sub-resource   # el borrador de una pregunta suelta
```

## 4. Escribir

Todo se escribe con lotes de tareas. Mismo contrato en todos los endpoints de review:

```bash
POST /review_tasks/:id/tasks
{
  "tasks": [
    { "task_id": 1, "action": "statement", "content": { "data": "<p>Nuevo enunciado</p>" } }
  ]
}
```

Responde **200** con `[{ "id": 1, "state": "done" | "failed", "result": ..., "error": "..." }]`.
No hay Sidekiq ni `job_id` en esta familia.

### Abre el archivo que corresponde ANTES de mandar nada

El catálogo está partido por tipo de contenido. Cada archivo trae, por cada acción, qué
recibe, qué hace y un ejemplo del objeto `task` completo listo para copiar. **Lee el que te
toca antes de armar el lote**: son 159 acciones y ninguna se adivina por el nombre.

| Si vas a trabajar | Abre |
|---|---|
| Una guía o evaluación: nombre, instrucciones, orden de preguntas, formas, PDF | [`reference/review-tasks.md`](reference/review-tasks.md) |
| El contenido de una pregunta o cápsula: enunciado, alternativas, explicación, rúbrica, etiquetas | [`reference/review-task-sub-resources.md`](reference/review-task-sub-resources.md) |
| Una planificación de clase, sus bloques, materiales o indicadores | [`reference/review-planning-classes.md`](reference/review-planning-classes.md) |
| Un plan anual, sus unidades, clases, feriados o distribución horaria | [`reference/review-annual-plans.md`](reference/review-annual-plans.md) |
| Una presentación y sus slides | [`reference/review-presentations.md`](reference/review-presentations.md) |
| Una pregunta **ya publicada**: visibilidad, estado, dificultad, título | [`reference/sub-resources.md`](reference/sub-resources.md) |

Si una acción no está en esos archivos, **no existe**: no la inventes.

### Reglas que tienes que respetar

1. **Verifica el nombre de la acción contra el catálogo antes de mandarla.** Los dispatchers
   de preguntas y cápsulas no validan: una acción mal escrita te responde `state: "done"`, no
   edita nada, y además deja el borrador marcado como modificado y sin revisar.
2. **El lote no es atómico.** Se commitea tarea por tarea y corta en la primera que falla.
   Manda lotes cortos y vuelve a leer el borrador si algo falló.
3. **No uses `publish`.** Reescribe el recurso vivo, puede forkear preguntas que ya tienen
   respuestas de alumnos y dispara la regeneración de PDFs. Publicar lo decide una persona.
4. **No uses `updateAllInfo`.** Tiene un bug conocido: los cambios de enunciado y explicación
   por esa vía no quedan en el historial. Usa `statement` y `explanation` por separado.
5. **No uses `updateSubType` con `"Statement"`** en una cápsula: borra todas sus preguntas.
6. `removeSubResource` lee el id desde `task.id`, no desde `content.data`. Es la única.
7. `updateTags` espera `content.data = { "tags": [...] }` en preguntas y cápsulas, pero un
   array pelado en planificaciones y planes anuales.

## 5. El banco de preguntas

```bash
GET /optimized_subresources?editorials[]=1&text=fracciones&pagination[page]=1&pagination[page_size]=20
```

Sin `editorials[]` **siempre devuelve lista vacía**. Los ids: `1` Edugami, `2` Comunidad,
`0` lo propio.

## 6. Qué hacer cuando no tienes acceso

Un 401 sobre un recurso significa que no te lo compartieron. El agente lee todo el catálogo
de Edugami, pero para **editar** necesita un ShareSetting con permiso `Edit` sobre esa pieza.
No intentes rodearlo: dile a la persona que te comparta el recurso desde la plataforma y
espera.

## Antes de entregar

- Vuelve a leer lo que editaste y confirma que el cambio está ahí; no confíes en `state: "done"`.
- Resume qué tareas mandaste y sobre qué ids, para que quien revise pueda rastrearlo en el
  historial de cambios.
