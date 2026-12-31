# plugin-edugami

Plugins para el equipo editorial de Edugami. Funcionan en Claude Code, Codex, OpenCode, Gemini CLI
y Antigravity.

## Instalar

Necesitas una cuenta de agente de Edugami (ver [Configurar tu agente](#configurar-tu-agente)):
sin ella el plugin no puede hacer nada. También `git` y `python3`; en macOS, si no los tienes,
`xcode-select --install` los instala. Para dibujar diagramas y GeoGebra hace falta además Google
Chrome.

**¿Lo instala alguien que no es técnico?** La [guía paso a paso](docs/instalar.md)
([PDF](docs/instalar.pdf)) explica cada plataforma, qué funciona desde la app y qué no, y cómo
guardar las credenciales sin escribirlas en el chat.

**Si lo instalaste antes de que el repo fuera público, reinstálalo.** El repo empezó de cero y tu
copia no se pone al día sola:

- Claude Code: `claude plugin marketplace remove edugami` y después instálalo y activa la
  actualización automática como dice abajo.
- Codex: `codex plugin marketplace remove edugami` y después instálalo como dice abajo.
- OpenCode: `git -C ~/.edugami/plugin-edugami fetch &&
  git -C ~/.edugami/plugin-edugami reset --hard '@{upstream}'` (si tienes cambios tuyos en esa
  carpeta, guárdalos antes; si el `fetch` falla, no sigas), y abre una sesión nueva. El enlace al
  skill sigue sirviendo.

### Claude Code

```
/plugin marketplace add Edugami/plugin-edugami
/plugin install edugami-review-agent@edugami
```

**Activa la actualización automática**, una sola vez: `/plugin` → pestaña **Marketplaces** →
`edugami` → **Turn on auto-update** (en versiones anteriores, *Enable auto-update*). En los
marketplaces que no son de Anthropic viene apagada, y sin ella te quedas con lo que había el día
que instalaste. Revisa en segundo plano después de tu primer mensaje, y lo nuevo entra en la sesión
siguiente (o con `/reload-plugins`). Si falla, no avisa.

Para actualizar a mano: `claude plugin marketplace update edugami` y después
`claude plugin update edugami-review-agent@edugami`.

**Usa el modo Manual.** Desde la 2.1.283, Claude Code empieza en modo Auto, en el que un
clasificador aprueba los comandos sin preguntarte. Pon `"permissions": {"defaultMode": "default"}`
en `~/.claude/settings.json` (la [guía](docs/instalar.md#paso-1-instala-claude-code) trae un bloque
que lo agrega sin tocar el resto) o abre Claude Code con `--permission-mode manual`. Aprueba con
*Yes*, no con *Yes, and don't ask again…*, y lee cada comando como dice la
[regla 3 de la guía](docs/instalar.md#seguridad-cinco-reglas). El modo Manual no anula lo que ya
aprobaste para siempre: *Yes, and don't ask again…* guarda una regla `allow` en
`.claude/settings.local.json` de la carpeta, y las de `~/.claude/settings.json` también valen.
Revísalas con `/permissions` (pestaña **Allow**) antes del primer pedido y saca toda regla de
`Bash` que no quieras que corra sin preguntarte, no solo las de `curl` o `python3`:
`Bash(node *)`, por ejemplo, también deja correr cualquier código.

No lo agregues también desde claude.ai (*Settings → Plugins*): esa copia llega a Claude Code
aparte, en `~/.claude/plugins/synced/`, y no se pone al día con lo de arriba. Si es la única que
tienes, el agente te avisa al empezar; si también lo instalaste como arriba, Claude Code usa la
del marketplace, pero la de claude.ai igual aparece en el chat y en Cowork, donde no funciona. No
borres esa carpeta, que vuelve a aparecer: sácala en claude.ai, abriendo
**edugami-review-agent** en *Settings → Plugins* y eligiendo **Remove** en su menú.

### Codex

Está probado con Codex 0.166 y 0.180. Las versiones viejas no tienen `codex plugin add` (la
0.130, por ejemplo): revisa la tuya con `codex --version` y, si es más vieja, actualízala con
el mismo método con que la instalaste: `curl -fsSL https://chatgpt.com/codex/install.sh | sh`
(el que usa la [guía](docs/instalar.md)), `brew upgrade --cask codex` o
`npm install -g @openai/codex@latest`.

```bash
codex plugin marketplace add Edugami/plugin-edugami
codex plugin add edugami-review-agent@edugami
```

O desde `/plugins`, dentro de Codex. La app ChatGPT para Mac (la que antes se llamaba app de Codex)
usa la misma instalación: después de estos dos comandos (y de cerrar la app con Cmd + Q y volver
a abrirla, si estaba abierta), el plugin está también en su sección **Codex**. Agrega el
marketplace así, con `Edugami/plugin-edugami`, y no con la ruta de un clon: Codex no actualiza los
marketplaces que vienen de una carpeta.

La actualización automática no hay que activarla: cada vez que arranca, Codex revisa el repo y,
si hay commits nuevos, reinstala el plugin. Si no puede, te avisa con un mensaje que empieza con
`Codex could not update marketplace`. Para actualizar a mano:
`codex plugin marketplace upgrade edugami`.

Por defecto Codex corre los comandos en un sandbox sin red, así que cada vez que el agente llame a
la API te va a pedir permiso. Apruébalas una a una y lee cada comando como dice la
[regla 3 de la guía](docs/instalar.md#seguridad-cinco-reglas). No le des permiso permanente a `curl`
ni actives `network_access`: una instrucción escondida en el contenido de un recurso podría mandar
tu contraseña a otro lado sin que Codex te pregunte. En la app ChatGPT, los permisos vienen por
defecto en *Approve for me*, que manda los pedidos a un revisor automático en vez de preguntarte:
cámbialo a *Ask for approval* en el control de permisos que está debajo del cuadro de texto, y
revísalo en cada conversación nueva.

Dibujar un diagrama o un GeoGebra abre Chrome, que dentro del sandbox no arranca: para eso
también te va a pedir permiso de correr afuera.

### OpenCode

OpenCode no tiene marketplace: lee los skills de una carpeta. Clona el repo y enlaza el skill:

```bash
git clone https://github.com/Edugami/plugin-edugami.git ~/.edugami/plugin-edugami
mkdir -p ~/.config/opencode/skills
ln -sfn ~/.edugami/plugin-edugami/plugins/edugami-review-agent/skills/edugami-review-agent \
  ~/.config/opencode/skills/edugami-review-agent
```

Enlázalo, no lo copies: una copia no se actualiza nunca. Si el enlace quedó bien,
`ls ~/.config/opencode/skills/edugami-review-agent/SKILL.md` encuentra el archivo.

**OpenCode corre cualquier comando sin preguntarte**: su política por defecto lo permite todo.
Para que te pida permiso antes de cada comando, de cada página web y de tocar archivos fuera de la
carpeta del proyecto, agrega estas reglas a `~/.config/opencode/opencode.json` (si el archivo no
existe, créalo con esto):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "permission": {
    "bash": "ask",
    "webfetch": "ask",
    "external_directory": "ask"
  }
}
```

Con solo `bash`, el agente igual podría leer `~/.zshrc` y mandarlo con una petición web sin
preguntarte: OpenCode 2 deja leer fuera del proyecto, y los dos dejan pedir páginas. Esta es la
forma de OpenCode 1, y OpenCode 2 la sigue leyendo (la traduce a sus reglas `shell`, `webfetch` y
`external_directory`). La forma nueva, `permissions`, en cambio, hace que OpenCode 1 no arranque.
Si tu archivo ya tiene una sección `permissions` o agentes propios con reglas que permiten
`shell`, `webfetch` o `external_directory`, esas mandan sobre estas: cámbialas a `ask`. Para ver
las reglas que quedan, `opencode debug agents` en la 2 o `opencode debug agent build` en la 1,
desde la carpeta donde usas OpenCode: un `opencode.json` o una carpeta `.opencode` ahí, o en una
de más arriba (como `~/opencode.json`), se aplica después del tuyo y también puede dejar pasar
comandos. Si alguno los deja pasar, cambia esas reglas a `ask` o pide ayuda al equipo.

Cuando el agente pida permiso, lee el comando como dice la
[regla 3 de la guía](docs/instalar.md#seguridad-cinco-reglas). Para archivos fuera del proyecto,
aprueba solo `~/.edugami/plugin-edugami` y `/tmp`. No elijas *Always allow* (en algunas versiones,
*Allow always*), que guarda un permiso para todos los comandos parecidos, ni abras OpenCode con
`--auto`, `--yolo` o `--dangerously-skip-permissions`.

Para actualizar: `git -C ~/.edugami/plugin-edugami pull`, y abre una sesión nueva. Eso no
pasa solo, pero el agente revisa al empezar si tu clon está atrasado y te avisa.

### Gemini CLI

Está probado con Gemini CLI 0.74.1. Desde el 18 de junio de 2026, Gemini CLI es solo para cuentas
de Gemini Code Assist Standard o Enterprise, o con una API key de pago. Si tu cuenta es gratis o de
Google AI Pro/Ultra, usas Antigravity: instálalo como dice [la sección siguiente](#antigravity).

Instálalo desde una carpeta propia para esto, y con la URL completa (`Edugami/plugin-edugami`
solo no funciona):

```bash
mkdir -p ~/.edugami && cd ~/.edugami
gemini extensions install https://github.com/Edugami/plugin-edugami --auto-update
```

Gemini solo instala desde una carpeta en la que confías, así que te pregunta si confías en esa:
dile que sí. No lo instales desde `~` ni desde un proyecto: confiar en una carpeta es confiar en
todo lo que tiene adentro. Después te muestra lo que instala y te pide confirmar. Para ver que
quedó bien: `gemini extensions list` muestra `edugami (1.0.0)`, con `edugami-review-agent` en
*Agent skills*.

**No te saltes `--auto-update`**: es lo que lo mantiene al día, y no se puede activar después. Si
lo instalaste sin él, corre `gemini extensions uninstall edugami` y vuelve a instalarlo con las
dos líneas de arriba.

Con `--auto-update`, cada vez que abres Gemini revisa GitHub. Si hay algo nuevo, te muestra qué
cambió y pregunta *Do you want to continue?*: responde que sí. Si dices que no, sigues con lo de
antes. Lo nuevo entra en la sesión siguiente. Solo revisa en las sesiones interactivas: con
`gemini -p` no se actualiza.

Si en vez de eso te pregunta si confías en la carpeta donde abriste Gemini (*Do you want to
trust this workspace to install extensions?*), es otra pregunta: dile que no, salvo que confíes en
esa carpeta, y actualiza a mano.

Para actualizar a mano, desde la misma carpeta:

```bash
cd ~/.edugami && gemini extensions update edugami
```

Responde que sí (puede preguntar dos veces). Aunque al final diga `already up to date`, si había
commits nuevos se actualizó: la versión de la extensión no cambia, a propósito. Después abre una
sesión nueva.

**No toques la carpeta `~/.gemini/extensions/edugami`**: ni `git pull`, ni editar archivos, ni
abrirla en el Finder, que deja un `.DS_Store`. Gemini firma lo que instala, y si algo cambia o
aparece un archivo nuevo deja de cargar la extensión. Si te pasa, desinstálala y vuelve a
instalarla.

Gemini te pide permiso para activar el skill y antes de cada comando que corre el agente. Elige
*Allow once* después de leer el comando como dice la
[regla 3 de la guía](docs/instalar.md#seguridad-cinco-reglas). No elijas *Allow for this session* ni
*Allow this command for all future sessions* para `curl` ni para `python3`, ni uses `--yolo`: Gemini
aprueba por comando, no por destino, y una instrucción escondida en el contenido de un recurso
podría mandar tu contraseña a otro lado sin que Gemini te pregunte.

Las variables `EDUGAMI_*` las lee de tu shell. Si activaste
`security.environmentVariableRedaction.enabled` en tu `settings.json`, Gemini le esconde
`EDUGAMI_PASSWORD` a los comandos del agente y el login falla. Agregarla a la lista `allowed` no
sirve, porque Gemini nunca deja pasar una variable con `PASSWORD` en el nombre: déjala apagada.

**En Windows no funciona tal cual**: el repo enlaza el skill con un symlink que Windows no crea, y
Gemini corre los comandos en PowerShell, mientras que el skill los escribe para bash. Úsalo desde
WSL, instalándolo como arriba.

Para desinstalarlo: `gemini extensions uninstall edugami`.

### Antigravity

Sirve para Antigravity CLI (`agy`) y para la app de Antigravity, que leen la misma carpeta de
plugins. Está probado con `agy` 1.5.20; antes de instalar, ponlo al día con `agy update`.

Instálalo con la URL de la carpeta del plugin, no la del repo:

```bash
agy plugin install https://github.com/Edugami/plugin-edugami/tree/main/plugins/edugami-review-agent
```

Con la URL del repo, Antigravity toma la extensión de Gemini CLI y copia el repo entero. Para ver
que quedó bien: `agy plugin list` muestra `edugami-review-agent` y no `edugami`. Si aparece
`edugami` (lo instalaste con la URL del repo o lo importaste de Gemini CLI), sácalo con
`agy plugin uninstall edugami`. El skill se carga desde la conversación siguiente.

**Antigravity no lo actualiza solo.** Copia el plugin el día que lo instalas, sin guardar de dónde
vino, y no tiene un comando para ponerlo al día. Para actualizar, corre el mismo
`agy plugin install` de nuevo: reemplaza la copia entera por lo que hay en GitHub. Después abre
una conversación nueva. No hace falta que te acuerdes: al empezar, el agente compara tu copia con
GitHub y, si está atrasada, te avisa con el comando.

No lo traigas con `agy plugin import gemini` ni con `agy plugin import claude`: esas copias no se
actualizan nunca, aunque Gemini CLI o Claude Code actualicen las suyas. Tampoco marques
`edugami` cuando `agy` te ofrezca convertir las extensiones de Gemini CLI (lo hace la primera vez
que lo abres), ni lo dejes marcado si la app de Antigravity te ofrece importar la configuración
de Claude Code, Codex o Gemini CLI. Si la copia importada se llama `edugami` (viene de Gemini
CLI), sácala con `agy plugin uninstall edugami` e instálalo con el comando de arriba. Si quedó
dentro del plugin que crea la importación de la app (por defecto `migrated-settings`), no
desinstales ese plugin, que trae todo lo demás que importaste: borra solo su carpeta
`skills/edugami-review-agent`. En los dos casos el agente te avisa al empezar.

Por defecto `agy` corre los comandos dentro de un sandbox sin red, y un revisor automático decide
cuáles salen de él (o te pregunta a ti). Necesitan salir las llamadas a la API, la revisión de si
hay una versión nueva en GitHub y Chrome, para dibujar un diagrama o un GeoGebra. Si te pregunta,
lee el comando como dice la [regla 3 de la guía](docs/instalar.md#seguridad-cinco-reglas). No le des
permiso permanente a `curl` ni a `python3`, ni abras `agy` con `--dangerously-skip-permissions`: una
instrucción escondida en el contenido de un recurso podría mandar tu contraseña a otro lado sin que
nadie te pregunte. Para que `agy` te pregunte siempre en vez de dejárselo al revisor automático,
cambia **Agent Mode** a `default` en `/config`. En la app de Antigravity, revisa en **Settings →
Permissions** que diga **Request Review**, que pregunta antes de cada comando que sale del sandbox:
con una cuenta personal viene así, pero con una de Google Workspace puede venir en **Auto**. No la
dejes en **Auto** ni en **Turbo**.

Para desinstalarlo: `agy plugin uninstall edugami-review-agent`.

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

**Un solo skill para todos los agentes.** Codex lee tal cual `.claude-plugin/marketplace.json` y
`.claude-plugin/plugin.json`; OpenCode lee la carpeta del skill; Antigravity convierte el plugin de
Claude al instalarlo desde la URL de su carpeta. Gemini CLI lee `gemini-extension.json` y busca
los skills en `skills/` de la raíz: `skills/edugami-review-agent` es un enlace a la misma carpeta,
no una copia. Por eso la carpeta del skill no se mueve: de su ruta dependen ese enlace, los
enlaces de quienes usan OpenCode y los scripts. Si algún día agregas
`.agents/plugins/marketplace.json`, Codex lo prefiere y deja de leer el de Claude, así que
tendrías dos que mantener iguales. La descripción está repetida en `gemini-extension.json` y en
los dos manifiestos de Claude: cámbiala en los tres.

Lo que escribas en `SKILL.md` lo leen todos. Una instrucción que sirve solo en uno tiene que
decir para cuál es; la que depende de cómo se instaló —como avisar si el plugin no se actualiza
solo— va en `scripts/revisar-actualizacion.py`, que lo deduce de la carpeta donde quedó.

**Los reportes** los manda `scripts/reportar.py`, y solo cuando la persona dijo que sí: el de
error (`reportar.py error`) a `POST /agents/errors` y el resumen de la sesión
(`reportar.py sesion`) a `POST /agents/usage`. La plataforma solo los acepta de cuentas de
agente y se los pasa al equipo. Van sin contenido ni credenciales, y el agente no le habla a
ningún host fuera de `$EDUGAMI_URL`. La herramienta llega como `claude-code`, `codex`,
`opencode`, `gemini-cli`, `antigravity` u `other` si no la reconoce, y la versión es el commit.
Antigravity no guarda git: ahí llega `arbol-<hash>`, el hash de la carpeta del skill, y el commit
te lo da
`git fetch && git log -s --format=%h -t --diff-merges=first-parent --find-object=<hash> origin/main | tail -1`.

**El plugin no lleva `version`, a propósito.** Sin ella, Claude Code toma el commit como versión
y Codex reinstala el plugin cada vez que cambia el commit de `main`: todo lo que llega ahí es una
actualización. Con una `version` fija, Claude Code no le entrega nada a
quien ya instaló el plugin hasta que alguien la suba.

Gemini CLI, en cambio, exige `version` en `gemini-extension.json`. Se queda en `1.0.0`: Gemini
actualiza por commit y no mira la versión. Para que eso siga así:

- No publiques releases en GitHub: quien instale después recibiría el release, y solo se
  actualizaría con el siguiente.
- No le cambies el nombre a la extensión (`edugami`): las instalaciones que ya existen dejan de
  cargar.
- No agregues un `GEMINI.md` ni `contextFileName`: Gemini lo cargaría en todas las sesiones.
- No escribas `${` en `SKILL.md`: Gemini reemplaza ahí `${extensionPath}` y otras variables.
- Los scripts no escriben nada en la carpeta del skill ni importan módulos vecinos (dejarían un
  `__pycache__`): Gemini firma los archivos de la extensión y deja de cargarla si cambia uno.

**Si cambias cómo se instala, cambia también la guía.** `docs/instalar.md` explica lo mismo que
este README, paso a paso y para quien no es técnico. Después de editarla, regenera el PDF con
`docs/pdf.py` (las instrucciones están al principio del script) y súbelo en el mismo PR.

**`SKILL.md` no puede pasar de 800 líneas ni de 46.080 bytes**: es lo que Antigravity lee de una
vez, y lo que sobra se puede perder. Revísalo con `wc -lc` antes de agregar algo largo.
