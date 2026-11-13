---
tipo: API
nombre: Preguntas ya publicadas
acceso: editorial, agentes
---

# Preguntas ya publicadas

GENERADO por `rake review:catalog`. No lo edites a mano: los nombres salen de los
dispatchers y el resto de `lib/review_actions.yml`.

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

