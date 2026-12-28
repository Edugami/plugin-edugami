# plugin-edugami

Plugins para el equipo editorial de Edugami. Funcionan en Claude Code, Codex y OpenCode.

## Instalar

Necesitas una cuenta de agente de Edugami (ver [Configurar tu agente](#configurar-tu-agente)):
sin ella el plugin no puede hacer nada. También `git` y `python3`; en macOS, si no los tienes,
`xcode-select --install` los instala. Para dibujar diagramas y GeoGebra hace falta además Google
Chrome.

**Si lo instalaste antes de que el repo fuera público, reinstálalo.** El repo empezó de cero y tu
copia no se pone al día sola:

- Claude Code: `claude plugin marketplace remove edugami` y después instálalo y activa la
  actualización automática como dice abajo.
- Codex: `codex plugin marketplace remove edugami` y después instálalo como dice abajo.
- OpenCode: `git -C ~/.edugami/plugin-edugami fetch` y
  `git -C ~/.edugami/plugin-edugami reset --hard '@{upstream}'` (si tienes cambios tuyos en esa
  carpeta, guárdalos antes), y abre una sesión nueva. El enlace al skill sigue sirviendo.

### Claude Code

```
/plugin marketplace add Edugami/plugin-edugami
/plugin install edugami-review-agent@edugami
```

**Activa la actualización automática**, una sola vez: `/plugin` → pestaña **Marketplaces** →
`edugami` → **Enable auto-update**. En los marketplaces que no son de Anthropic viene apagada, y
sin ella te quedas con lo que había el día que instalaste. Revisa en segundo plano después de tu
primer mensaje, y lo nuevo entra en la sesión siguiente (o con `/reload-plugins`). Si falla, no
avisa.

Para actualizar a mano: `claude plugin marketplace update edugami` y después
`claude plugin update edugami-review-agent@edugami`.

### Codex

Está probado con Codex 0.166. Las versiones viejas no tienen `codex plugin add` (la 0.130, por
ejemplo): revisa la tuya con `codex --version` y, si es más vieja, actualízala con
`brew upgrade codex` o `npm install -g @openai/codex@latest`, según cómo la instalaste.

```bash
codex plugin marketplace add Edugami/plugin-edugami
codex plugin add edugami-review-agent@edugami
```

O desde `/plugins`, dentro de Codex. Agrega el marketplace así, con `Edugami/plugin-edugami`,
y no con la ruta de un clon: Codex no actualiza los marketplaces que vienen de una carpeta.

La actualización automática no hay que activarla: cada vez que arranca, Codex revisa el repo y,
si hay commits nuevos, reinstala el plugin. Si no puede, te avisa con un mensaje que empieza con
`Codex could not update marketplace`. Para actualizar a mano:
`codex plugin marketplace upgrade edugami`.

Por defecto Codex corre los comandos en un sandbox sin red, así que cada vez que el agente llame
a la API te va a pedir permiso. Apruébalas una a una y fíjate que vayan a tu `EDUGAMI_URL`. No le
des permiso permanente a `curl` ni actives `network_access`: una instrucción escondida en el
contenido de un recurso podría mandar tu contraseña a otro lado sin que Codex te pregunte.

Dibujar un diagrama o un GeoGebra abre Chrome, que dentro del sandbox no arranca: para eso
también te va a pedir permiso de correr afuera.

### OpenCode

OpenCode no tiene marketplace: lee los skills de una carpeta. Clona el repo y enlaza el skill:

```bash
git clone https://github.com/Edugami/plugin-edugami.git ~/.edugami/plugin-edugami
mkdir -p ~/.config/opencode/skills
ln -s ~/.edugami/plugin-edugami/plugins/edugami-review-agent/skills/edugami-review-agent \
  ~/.config/opencode/skills/edugami-review-agent
```

Enlázalo, no lo copies: una copia no se actualiza nunca. Si el enlace quedó bien,
`ls ~/.config/opencode/skills/edugami-review-agent/SKILL.md` encuentra el archivo.

Para actualizar: `git -C ~/.edugami/plugin-edugami pull`, y abre una sesión nueva. Eso no
pasa solo, pero el agente revisa al empezar si tu clon está atrasado y te avisa.

## Configurar tu agente

Pídele a un administrador de Edugami que te cree un agente desde
**Configuración → Agentes** en la plataforma. Te va a entregar un correo y una contraseña;
**la contraseña se muestra una sola vez**.

Después guárdalas en tu shell (o en un `.env` que no esté en ningún repo):

```bash
export EDUGAMI_URL=https://prod.edugami.pro
export EDUGAMI_EMAIL=...      # el correo que te entregaron
export EDUGAMI_PASSWORD=...
```

`EDUGAMI_URL` es la API, no la página: con `https://edugami.pro` el agente no la encuentra.

Esa cuenta **no es la tuya**: todo lo que edite queda a su nombre, y desde ahí se sabe que es
tu agente. Si se te filtra la contraseña, pide que te
la regeneren — eso corta las sesiones abiertas al instante.

## Qué puede hacer

Lee todo el catálogo de Edugami. Para **editar** una guía o una pregunta necesita que se la
compartas con permiso de edición desde la plataforma, igual que harías con una persona.

Comenta preguntas en el mismo panel de comentarios del editor y responde los de cualquier
persona, pero solo edita o elimina los suyos. Para comentar le basta con poder leer la pregunta.
No resuelve comentarios: eso lo decide quien revisa.

Antes de escribir cualquier cosa te muestra el cambio —qué, dónde y cómo queda— y espera tu
OK. Si no le respondes, no escribe.

No publica. Publicar lo decide un humano.

Pone, cambia y quita el aviso de una clase de un plan anual si puede editar el plan: compártele
el plan con permiso de edición.

Edita y crea GeoGebra y diagramas. Cada cambio es una versión nueva, y puedes volver a una
anterior en la misma sesión. Para dibujarlos usa **Google Chrome**, sin abrir ventanas: tenlo
instalado. Si no puede dibujar un diagrama, te entrega su JSON y no toca la pregunta.

No le manda nada a Edugami por su cuenta. Si algo le falla, te pregunta si se lo reporta al
equipo, te muestra qué va a mandar y espera tu OK. Al cerrar la sesión te pregunta una vez si le
manda a Edugami una línea diciendo si funcionó bien o mal.
Los dos le llegan al equipo por Slack, sin contenido ni credenciales, y solo si dices que sí.

## Plugins

| Plugin | Qué hace |
| --- | --- |
| `edugami-review-agent` | Leer y editar Review Tasks, preguntas y planificaciones por la API |

## Mantenimiento

El skill tiene dos tipos de archivo, y los dos se escriben en este repo:

| Archivo | Qué es |
|---|---|
| `SKILL.md` | cómo trabaja el agente: login, mostrar el cambio y esperar el OK, reglas, reportes |
| `scripts/` | lo que corre el agente: reportar y revisar si el plugin se actualiza |

**Lo que el agente sabe de la plataforma no viaja en el plugin.** El catálogo de acciones, la
forma de cada elemento del editor y el resto los lee de la API (`GET /knowledge`, sección 2 de
`SKILL.md`), con su cuenta de agente. Así siempre lee lo que corre en producción, y solo lo que
es para agentes. Ese conocimiento lo escribe el equipo de Edugami junto al código de la
plataforma: cambiarlo no toca este repo.

**Un solo plugin para los tres agentes.** Codex lee tal cual `.claude-plugin/marketplace.json` y
`.claude-plugin/plugin.json`, y OpenCode lee la carpeta del skill: no hay manifiestos por agente
que mantener. Si algún día agregas `.agents/plugins/marketplace.json`, Codex lo prefiere y deja
de leer el de Claude, así que tendrías dos que mantener iguales.

Lo que escribas en `SKILL.md` lo leen los tres. Una instrucción que sirve solo en uno tiene que
decir para cuál es; la que depende de cómo se instaló —como avisar si el plugin no se actualiza
solo— va en `scripts/revisar-actualizacion.py`, que lo deduce de la carpeta donde quedó.

**Los reportes** los manda `scripts/reportar.py`, y solo cuando la persona dijo que sí: el de
error (`reportar.py error`) a `POST /agents/errors` y el resumen de la sesión
(`reportar.py sesion`) a `POST /agents/usage`. La plataforma solo los acepta de cuentas de
agente y se los pasa al equipo. Van sin contenido ni credenciales, y el agente no le habla a
ningún host fuera de `$EDUGAMI_URL`.

**El plugin no lleva `version`, a propósito.** Sin ella, Claude Code toma el commit como versión
y Codex reinstala el plugin cada vez que cambia el commit de `main`: todo lo que llega ahí es una
actualización. Con una `version` fija, Claude Code no le entrega nada a
quien ya instaló el plugin hasta que alguien la suba.
