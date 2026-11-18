# La base de conocimiento de Edugami

Lo que los agentes y los sistemas de Edugami necesitan saber de la plataforma (cómo guarda el
editor cada elemento, qué acciones acepta la API, cómo planifica Edugami, la línea gráfica…) vive
en un solo lugar: la tabla `knowledge_entries` de edugami-platform, detrás de `/knowledge`. Cada
repo escribe lo suyo junto al código que lo describe y lo publica en su deploy a producción. Quien
lee, sea un agente, una persona u otro sistema, ve solo lo que su rol le deja.

Esto cuenta la idea completa. Cómo lo hace el código, y qué hacer si falla una publicación, está en
[`.claude/context/knowledge.md`](https://github.com/Edugami/edugami-platform/blob/development/.claude/context/knowledge.md)
de edugami-platform.

## El problema

- **Copias desfasadas.** Este plugin traía copias del catálogo de acciones y de los formatos del
  editor. Dos workflows las copiaban desde `development`, pero los agentes trabajan contra
  producción, así que podían leer cosas que todavía no corrían.
- **Lo mismo, escrito varias veces.** Una fórmula, por ejemplo, la leían el editor, dos copias del
  render en ai-platform, el backend y este plugin, cada uno con su propia descripción.
- **Nadie decidía quién lee qué.** Lo que venía en el plugin lo leía cualquiera que lo instalara.

## La idea

- **Lo escribe quien lo sabe, junto al código.** Cada repo tiene una carpeta `knowledge/`. Lo que
  ahí se escribe cambia en el mismo PR que el código que describe, y llega a la base con el deploy
  a producción.
- **Se lee de un solo lugar:** la API `/knowledge`, con la misma sesión que el resto de la
  plataforma.
- **Cada uno lee lo suyo.** Cada entrada dice quién la lee, y la API filtra por el rol de quien
  pregunta.

## Una entrada

Cada entrada es una fila:

| Campo | Qué es | Ejemplo |
|---|---|---|
| tipo | De qué trata: uno de los seis de abajo. | `Editor` |
| nombre | Cuál es dentro de su tipo. Texto libre. | `Diagramas` |
| dirección | `tipo/nombre` sin tildes: su URL en la API. | `editor/diagramas` |
| contenido | El texto, en markdown. | |
| origen | Quién la escribe: un repo o `manual`. | `edugami-frontend` |
| audiencias | Quién la lee. | `editorial, agentes` |
| probar | Dónde verla funcionando, si aplica. | `/visualizer/diagram` |

Los tipos, con el repo que puede publicar cada uno:

| Tipo | Qué va | Lo publica |
|---|---|---|
| Editor | Cómo guarda el editor cada cosa, y sus visualizadores para verla y probarla. | edugami-frontend |
| API | Qué acciones acepta la API y qué hace cada una. | edugami-platform |
| IA | Qué hacen los flujos de IA, qué reciben y qué devuelven. | ai-platform, que todavía no publica |
| Pedagogía | Criterios: estrategias de enseñanza, cómo es una buena pregunta o rúbrica. | edugami-frontend |
| Planificaciones | Cómo se planifica en Edugami: lo común y lo de cada asignatura y nivel. Lo escribe el equipo de diseño. | edugami-frontend |
| Marca | La identidad visual: colores, tipografía e imágenes. | nadie: se escribe a mano |

Cualquier tipo se puede escribir también a mano, en el admin.

Las audiencias:

| Audiencia | Quiénes |
|---|---|
| Equipo editorial de Edugami (`editorial`) | Los académicos de la editorial de Edugami y los super admins. |
| Agentes (`agentes`) | Las cuentas de agente, como la de este plugin. Un agente también es académico, pero lee solo lo que es para agentes. |
| Docentes con plan pagado, Pro o gratuito | Los docentes, según su plan. |

Quién cae en cada audiencia se decide en un solo lugar: `KnowledgeEntry.audiences_for`, en
edugami-platform. Un archivo que no dice audiencias queda para `editorial`. Los admins académicos
de Edugami ven todas las entradas, porque son quienes eligen quién lee cada una.

## Cómo se escribe

**Desde un repo.** Un archivo en su `knowledge/`, con un encabezado:

```markdown
---
tipo: Editor
nombre: Diagramas
acceso: editorial, agentes
probar: /visualizer/diagram
---

# Diagramas
…
```

Se cambia en el mismo PR que el código que describe. El deploy a producción manda todos los
archivos de la carpeta, firmados con el token que GitHub Actions le da a esa corrida. El backend
revisa que venga del workflow de producción de un repo autorizado, y que escriba solo sus tipos
(`config/knowledge_publishers.yml`). Lo que no cambió no se toca, y lo que el repo dejó de mandar se
archiva. Estas entradas no se editan en el admin: se cambian con un PR.

**En subcarpetas.** edugami-frontend publica también las subcarpetas de su `knowledge/`. Cada
archivo sigue siendo una entrada, y su dirección sigue siendo `tipo/nombre`: la carpeta ordena, no
cambia la dirección. Así están las planificaciones, del tipo Planificaciones:

| Archivo, en `knowledge/planificaciones/` | Nombre | Dirección |
|---|---|---|
| `README.md` | Común | `planificaciones/comun` |
| `matematica/README.md` | Matemática | `planificaciones/matematica` |
| `matematica/basica/README.md` | Matemática · Básica | `planificaciones/matematica-basica` |
| `matematica/media/README.md` | Matemática · Media | `planificaciones/matematica-media` |

Lenguaje tiene las mismas tres, y cómo se combinan lo dice la común. Las escribe el equipo de
diseño, y son solo para `editorial, agentes`: un test del front falla si un archivo de esa carpeta
se abre a alguien más, si le falta tipo o nombre o si repite los de otro. Otra asignatura es una
copia de una carpeta con sus nombres cambiados.

**A mano.** En Admin → Conocimiento, los admins académicos de Edugami crean, editan, archivan y
vuelven a una versión anterior. Sirve para lo que no tiene un repo, como la marca. Una entrada
archivada vuelve, con su historial, creando otra con el mismo tipo y nombre.

Todo cambio queda en el historial, con quién lo hizo o de qué commit salió, y avisa en Slack, en
el canal de los agentes.

**Links entre entradas.** Un archivo enlaza a otro por su ruta desde su carpeta, como en GitHub:
`[Diagramas](editor-diagramas.md#chrome-sin-ventana)`, o `[lo común](../README.md)` desde una
subcarpeta. Así el link funciona en GitHub, en el admin (abre esa entrada y baja hasta el título)
y para el agente (el índice le muestra el archivo de cada entrada). En edugami-frontend, un test
falla si un link apunta a un archivo o a un título que no existe.

## Cómo se lee

Con la misma sesión que el resto de la API (`Authorization: Bearer …` y `X-CTX-U`):

- `GET /knowledge` es el índice: los seis tipos, cada uno con qué va, quién lo publica y las
  entradas que puedes leer, sin el contenido.
- `GET /knowledge/<dirección>` es una entrada, con su contenido y sus últimas 20 versiones. Si no
  es para ti, responde 404.

Este plugin lo hace así (sección 2 de `SKILL.md`): pide el índice al empezar y cada entrada cuando
la va a usar.

## Las piezas, repo por repo

| Repo | Qué tiene |
|---|---|
| edugami-platform | La tabla, la API (`/knowledge`), la publicación (`POST /knowledge/publish`) y su `knowledge/`: el catálogo de acciones, que genera `rake review:catalog`, y lo que no es una tarea, escrito a mano, como los avisos de las clases del plan anual. |
| edugami-frontend | Su `knowledge/`: un resumen del editor, una entrada por editor y, en `knowledge/planificaciones/`, cómo planifica Edugami, por asignatura y nivel. Además, Admin → Conocimiento y los visualizadores. |
| plugin-edugami | El agente editorial: lee `/knowledge` con su cuenta de agente, sin copias. |
| ai-platform | Puede publicar el tipo IA, pero todavía no lo hace. |

**Admin → Conocimiento** muestra todo el índice, y cada entrada con su contenido, su página para
probar, su fila tal como está en la base y su historial. Lo ven los super admins y los admins
académicos de Edugami, igual que Agentes.

**Los visualizadores** (`/visualizer/question`, `diagram`, `geogebra` y `annual_plan_cover`) abren
un contenido como lo abre el editor, sin guardar nada. Por ejemplo, muestran lo que el editor
guardaría de cada campo de una pregunta, o un diagrama dibujado desde su JSON. Piden sesión. Sin
contenido muestran un ejemplo y un panel para pegar el tuyo; con contenido, como los abre un
agente, muestran solo eso. `?showpanel=1` (o `0`) fuerza el panel. El `probar:` de una entrada
apunta a uno, y el admin lo abre en su pestaña «Probar».

## Decisiones, y por qué

- **Cada repo escribe su conocimiento junto al código, en el mismo PR.** Lo que describe el código
  cambia con él, y nadie tiene que acordarse de copiarlo.
- **Solo publica el deploy a producción.** El conocimiento describe lo que corre en producción,
  que es donde trabajan los agentes. Dev no publica, así que su deploy no depende de la API de
  conocimiento.
- **Publicar en cada deploy no ensucia nada.** Cada archivo es una fila que se reemplaza. Si no
  cambió, no se escribe nada: ni versión, ni aviso.
- **Se firma con el token de GitHub, no con un secreto guardado.** No hay nada que rotar ni que se
  filtre, y el backend decide por el token, nunca por lo que manda el pedido, qué repo puede
  escribir qué. El conocimiento son instrucciones que siguen los agentes: cambiarlo es tan delicado
  como mergear código, y lo puede hacer quien puede mergear a `main`.
- **El acceso por rol vive en la API.** La vista del front es solo para los admins académicos, que
  eligen quién lee cada entrada. Todos los demás leen por la API, filtrada por su rol. Se armó una
  página del front para todos los roles y se sacó.
- **Fuera de tus audiencias, 404**, para no revelar qué existe. Responder 403 con quién la lee
  queda pendiente.
- **`/knowledge`, no `/agents/knowledge`.** Un agente es un tipo más de usuario, y la leen también
  personas y sistemas.
- **Tipo y nombre, dos niveles.** «Frontend» nunca fue un tema: eso es el origen. El origen va
  aparte del tipo porque un tema no es un repo (la marca no tiene ninguno), y quién puede pisar qué
  depende del origen.
- **Planificaciones es un tipo aparte, no parte de Editor.** No dice cómo guarda algo el editor: es
  cómo hace Edugami sus planificaciones, y lo escribe el equipo de diseño. Vive en edugami-frontend
  porque ese repo ya publica y su deploy ya está autorizado. La asignatura y el nivel van en el
  nombre («Matemática · Básica») y en las carpetas, no en la dirección, que sigue con dos niveles.
- **El contenido es markdown, no binario ni proto.** El historial guarda los cambios en JSON, donde
  un binario no cabe, y la estructura (tipo, nombre, audiencias…) ya está en columnas.
- **Se archiva, no se borra,** para no perder el historial. Una entrada manual que vuelve parte
  como una nueva en lo que el pedido no dice (solo `editorial`, sin link), así no se reabre a
  quien la leía antes.
- **Las publicaciones no se ordenan por commit.** El conocimiento sigue al código desplegado: si
  alguien vuelve a correr un deploy anterior, el conocimiento tiene que volver con él.
- **Sin copias en el plugin.** Se borraron los workflows que copiaban: el agente lee lo que corre en
  producción, y un cambio de conocimiento no toca este repo.
- **Los links, por nombre de archivo.** La API entrega cada archivo tal cual, y el admin y el agente
  resuelven el link con el índice.

## Lo que falta

- Que el equipo de diseño escriba las planificaciones: hoy cada entrada dice que todavía no está
  escrita.
- Que ai-platform publique su `knowledge/`. El tipo IA ya existe y su repo ya está autorizado.
- Entradas para docentes: hoy lo del editor es solo para editorial y agentes, y la idea es
  abrírselo a los docentes con plan pagado.
- Responder 403 con quién lee una entrada, en vez de 404.
- Que ai-platform revise su HTML con `/visualizer/question` antes de entregarlo. Necesita una
  sesión, y hoy solo tiene su token de servicio.
- Borrar el secret `CLAUDE_EDITORIAL_TOKEN` de edugami-platform y edugami-frontend, que era solo
  para los syncs.
- Una idea: encriptar el conocimiento. El historial lo guardaría igual en claro.

## Dónde está cada cosa

- **edugami-platform:** `.claude/context/knowledge.md`, `app/models/knowledge_entry.rb`,
  `config/knowledge_publishers.yml` y `bin/publish_knowledge`.
- **edugami-frontend:** `knowledge/`, `scripts/publish-knowledge.mjs`,
  `pages/teacher/admin/specific/KnowledgeSection/`, `pages/visualizer/` y
  `lib/knowledgeMarkdown.ts`.
- **Este repo:** la sección 2 de `SKILL.md`.
- **Los PRs que lo armaron:** Edugami/edugami-platform#3383 y #3391, Edugami/edugami-frontend#2922,
  #2923 y #2932, y Edugami/plugin-edugami#16.
