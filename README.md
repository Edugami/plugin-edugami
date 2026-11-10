# claude-editorial

Plugins de Claude Code para el equipo editorial de Edugami.

## Instalar

```
/plugin marketplace add Edugami/claude-editorial
/plugin install edugami-review-agent@edugami
```

Necesitas ser miembro del org en GitHub y tener el `gh` CLI autenticado.

**Activa la actualización automática**, una sola vez: `/plugin` → pestaña **Marketplaces** →
`edugami` → **Enable auto-update**. En los marketplaces que no son de Anthropic viene apagada, y
sin ella te quedas con lo que había el día que instalaste. Revisa en segundo plano después de tu
primer mensaje, y lo nuevo entra en la sesión siguiente (o con `/reload-plugins`).

Ese chequeo usa tus credenciales de git y nunca pregunta: si `git` te pide usuario y contraseña
para este repo, falla en silencio. `gh auth setup-git` lo arregla.

Para actualizar a mano: `claude plugin marketplace update edugami` y después
`claude plugin update edugami-review-agent@edugami`.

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

Edita y crea GeoGebra y diagramas. Cada cambio es una versión nueva, y puedes volver a una
anterior en la misma sesión. Para dibujarlos usa **Google Chrome**, sin abrir ventanas: tenlo
instalado. Si no puede dibujar un diagrama, te entrega su JSON y no toca la pregunta.

## Plugins

| Plugin | Qué hace |
| --- | --- |
| `edugami-review-agent` | Leer y editar Review Tasks, preguntas y planificaciones por la API |

## Mantenimiento

El skill tiene tres tipos de archivo, y solo uno se edita acá:

| Archivo | De dónde sale |
|---|---|
| `SKILL.md` | se escribe en este repo |
| `reference/*.md` | lo genera `edugami-platform` y llega solo |
| `elementos-del-editor.md` | lo escribe `edugami-frontend` y llega solo |

**El catálogo** (`reference/`) sale de los dispatchers de `edugami-platform` con
`bundle exec rake review:catalog`, y allá un spec (`spec/lib/review_task_catalog_spec.rb`) falla
si alguien agrega una acción y no la documenta. Cuando cambia en `development`, el workflow
`sync-review-catalog.yaml` de ese repo lo copia acá con un commit directo a `main`.

**`elementos-del-editor.md`** describe el HTML que guarda el editor. Vive en `edugami-frontend`
(`.claude/context/review-agent/`), junto al código que lo define, y el workflow
`sync-review-agent-docs.yml` de ese repo lo copia acá igual.

No edites acá ninguno de los dos: el próximo sync pisa el cambio. Cada workflow usa el secret
`CLAUDE_EDITORIAL_TOKEN` de su repo, un token con escritura sobre este.

**El plugin no lleva `version`, a propósito.** Sin ella, Claude Code toma el commit como versión
y todo lo que llega a `main` —a mano o por un sync— es una actualización. Con una `version` fija,
quien ya instaló el plugin no recibe nada hasta que alguien la suba.
