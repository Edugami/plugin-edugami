# claude-editorial

Plugins de Claude Code para el equipo editorial de Edugami.

## Instalar

```
/plugin marketplace add Edugami/claude-editorial
/plugin install edugami-review-agent@edugami
```

Necesitas ser miembro del org en GitHub y tener el `gh` CLI autenticado.

## Configurar tu agente

Pídele a alguien con rol **Academic/Super de Edugami** que te cree un agente desde
**Configuración → Agentes** en la plataforma. Te va a entregar un correo y una contraseña;
**la contraseña se muestra una sola vez**.

Después guárdalas en tu shell (o en un `.env` que no esté en ningún repo):

```bash
export EDUGAMI_URL=https://edugami.pro
export EDUGAMI_EMAIL=tu.nombre+agente@edugami.pro
export EDUGAMI_PASSWORD=...
```

Esa cuenta **no es la tuya**: todo lo que edite queda registrado a su nombre en el historial
de cambios, y desde ahí se sabe que es tu agente. Si se te filtra la contraseña, pide que te
la regeneren — eso corta las sesiones abiertas al instante.

## Qué puede hacer

Lee todo el catálogo de Edugami. Para **editar** una guía o una pregunta necesita que se la
compartas con permiso de edición desde la plataforma, igual que harías con una persona.

Antes de escribir cualquier cosa te muestra el cambio —qué, dónde y cómo queda— y espera tu
OK. Si no le respondes, no escribe.

No publica. Publicar lo decide un humano.

## Plugins

| Plugin | Qué hace |
| --- | --- |
| `edugami-review-agent` | Leer y editar Review Tasks, preguntas y planificaciones por la API |

## Mantenimiento

Los seis archivos de `skills/edugami-review-agent/reference/` **se generan**, no se escriben a
mano. Salen de los dispatchers de `edugami-platform`:

```bash
# en edugami-platform
bundle exec rake review:catalog     # escribe .claude/context/review/actions/
```

<!-- TODO(#3): traer el catálogo y los elementos del editor con una Action, no a mano -->
Allá hay un spec (`spec/lib/review_task_catalog_spec.rb`) que falla si alguien agrega una
acción al código y no la documenta, o si el catálogo quedó desactualizado. **Pero no alcanza
a este repo**: cuando los archivos cambien hay que copiarlos acá a mano.

El `SKILL.md` en cambio vive solo acá: se edita directo en este repo.

`elementos-del-editor.md` tampoco se genera: describe el HTML que arma el editor de
`edugami-frontend` (`components/tiptapEditor/extensions/`, y el formato de los diagramas en
`types/diagram.ts`). Si allá cambia un atributo, hay que corregirlo acá a mano.

**Cada cambio sube la `version`**, en `plugins/edugami-review-agent/.claude-plugin/plugin.json`
y en `.claude-plugin/marketplace.json`. Claude Code actualiza un plugin instalado solo cuando
cambia su versión: sin eso, quien ya lo tiene sigue con la copia vieja aunque el marketplace
tenga la nueva.
