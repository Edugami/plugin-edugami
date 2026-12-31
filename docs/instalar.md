<div class="portada" markdown="1">

# Cómo instalar el agente editorial de Edugami

<p class="sub">Guía paso a paso para Claude, ChatGPT (Codex), Google (Antigravity y Gemini) y OpenCode: qué funciona en la app, qué funciona en la Terminal y qué no funciona.</p>

<p class="meta">Para Mac · Versión del 30 de diciembre de 2026</p>

</div>

<div class="salto"></div>

<p class="toc-titulo">Contenido</p>

<div class="toc" markdown="1">

- [Antes que nada: qué es y dónde funciona](#antes-que-nada-qué-es-y-dónde-funciona)
- [Resumen: ¿dónde funciona?](#resumen-dónde-funciona)
- [¿Cuál elijo?](#cuál-elijo)
- [Paso 0: lo que necesitas en cualquier plataforma](#paso-0-lo-que-necesitas-en-cualquier-plataforma)
- [Claude (Anthropic)](#claude-anthropic)
- [ChatGPT y Codex (OpenAI)](#chatgpt-y-codex-openai)
- [Antigravity (Google)](#antigravity-google)
- [Gemini CLI (Google)](#gemini-cli-google)
- [OpenCode](#opencode)
- [¿Y desde el celular?](#y-desde-el-celular)
- [Lo que NO funciona (y por qué)](#lo-que-no-funciona-y-por-qué)
- [Seguridad: cinco reglas](#seguridad-cinco-reglas)
- [Si algo falla](#si-algo-falla)
- [Glosario](#glosario)

</div>

<div class="salto"></div>

## Antes que nada: qué es y dónde funciona

El agente editorial de Edugami es un *plugin*: un paquete de instrucciones que le enseña a un
asistente de IA (Claude, ChatGPT, Gemini…) a trabajar con los recursos de Edugami: Review Tasks,
preguntas, guías, evaluaciones y planificaciones. Tú le pides algo («revisa la pregunta 12345») y
el agente lo hace directamente en la plataforma. **Antes de escribir cualquier cosa te muestra el
cambio y espera tu OK.**

Tres ideas que explican todo lo demás:

1. **El agente trabaja en tu computador.** Para conectarse a Edugami corre comandos en tu Mac con
   tu cuenta de agente. Por eso **no funciona en los chats de la web ni del celular**
   (chatgpt.com, gemini.google.com, claude.ai): esos corren en la nube y no pueden usar tu cuenta.
2. **Necesitas una app «de agente»**: la app Claude (pestaña **Code**), la app ChatGPT para Mac
   (sección **Codex**), la app Antigravity, OpenCode, o la Terminal.
3. **Casi siempre hay que pasar una vez por la Terminal** para instalarlo. Después lo usas desde
   la app. En esta guía está todo lo que tienes que copiar y pegar.

## Resumen: ¿dónde funciona?

Todas funcionan en la Terminal. Ninguna funciona en la web ni en el celular.\*

<div class="resumen" markdown="1">

| Plataforma | ¿Funciona desde la app de escritorio? | ¿Se actualiza solo? | Cuenta que necesitas |
|---|---|---|---|
| **Claude** (Anthropic) | ✅ App Claude, pestaña **Code** | ✅ Sí, después de activarlo una vez | Claude Pro, Max, Ultra, Team o Enterprise |
| **ChatGPT y Codex** (OpenAI) | ✅ App ChatGPT para Mac, sección **Codex** | ✅ Sí, cada vez que se abre | App: cualquier plan (en Free y Go llega de a poco). Terminal: Plus o superior |
| **Antigravity** (Google) | ✅ App Antigravity | ❌ No: se reinstala con un comando (el agente te avisa) | Cuenta de Google personal, incluso gratis. De empresa: la activa el admin |
| **Gemini CLI** (Google) | ❌ Solo en la Terminal | ✅ Sí, te pregunta antes | Gemini Code Assist Standard o Enterprise, o API key de pago |
| **OpenCode** | ⚠️ App OpenCode (no la probamos) | ❌ No: un comando (el agente te avisa) | La de tu proveedor de modelos |
| **App Gemini, chatgpt.com, chat de claude.ai** | ❌ No funciona | — | — |

</div>

\* Desde el celular no corre, pero sí puedes **manejar** una sesión que está corriendo en tu Mac.
Ver [¿Y desde el celular?](#y-desde-el-celular).

## ¿Cuál elijo?

- **Tienes Claude pagado (Pro o superior)** → [Claude](#claude-anthropic). Es la plataforma
  donde más se ha probado.
- **Tienes ChatGPT** → [ChatGPT y Codex](#chatgpt-y-codex-openai), en la app ChatGPT para Mac.
- **Solo tienes cuenta de Google** (Gmail, Google AI Pro o Ultra) → [Antigravity](#antigravity-google).
- **Tu empresa te dio Gemini Code Assist** o una API key de Gemini pagada → [Gemini CLI](#gemini-cli-google).
- **Ya usas OpenCode** → [OpenCode](#opencode).

Puedes instalarlo en más de una plataforma: no se pisan entre ellas.

<div class="salto"></div>

## Paso 0: lo que necesitas en cualquier plataforma

Haz esto una sola vez, antes de instalar en la plataforma que elegiste.

### 0.1 Pide tu cuenta de agente

Pídele a un administrador de Edugami que te cree un agente en la plataforma, en
**Configuración → Agentes**. Te va a entregar dos datos:

- un **correo**: es el de la cuenta de agente, no tu correo personal;
- una **contraseña**.

> ⚠️ **La contraseña se muestra una sola vez.** Guárdala apenas la veas en tu gestor de
> contraseñas (por ejemplo, el llavero de Apple o 1Password). Si la pierdes, el administrador
> tiene que crearte una nueva.

### 0.2 Aprende a usar la Terminal (2 minutos)

La Terminal es una ventana donde escribes comandos. Para abrirla, aprieta **Cmd + Espacio**,
escribe *Terminal* y aprieta **Enter**.

En esta guía, cada comando está en un recuadro oscuro como este:

```
echo hola
```

- **Copia todo el recuadro**, pégalo en la Terminal con **Cmd + V** y aprieta **Enter**.
- Si el recuadro tiene varias líneas, cópialas todas juntas y aprieta **Enter** una vez al final.
- Espera a que termine. Sabes que terminó cuando vuelve a aparecer una línea que termina en `%`.
- Si la Terminal te pide la contraseña **de tu Mac** (la que usas para entrar al computador),
  escríbela y aprieta **Enter**. No se ve mientras la escribes: es normal.

### 0.3 Instala git y python3

Pega esto en la Terminal:

```
xcode-select --install
```

Se abre una ventana: aprieta **Instalar** y espera a que termine. Si la Terminal responde
*already installed*, ya los tienes: sigue al paso siguiente.

Para dibujar diagramas y GeoGebra, el agente usa **Google Chrome**. Si no lo tienes, descárgalo
desde [google.com/chrome](https://www.google.com/chrome/).

### 0.4 Crea tu carpeta de trabajo

Las apps de agente trabajan «dentro» de una carpeta. Crea una solo para esto:

```
mkdir -p ~/Edugami
```

Queda en tu carpeta personal, con el nombre **Edugami**. Cuando una app te pida elegir una
carpeta o un proyecto, elige esa.

### 0.5 Guarda tus credenciales en el Mac

El agente lee la dirección de Edugami, el correo y la contraseña desde tu Mac, nunca desde el
chat. Este bloque te los pregunta y los guarda en `~/.zshrc`, que es el archivo de configuración
de la Terminal. Mientras escribes la contraseña no se ve nada en la pantalla.

Copia el bloque completo, pégalo en la Terminal y aprieta **Enter**:

```
if [ -z "$ZSH_VERSION" ]; then
  echo "Esta Terminal no usa zsh. No sigas: pídele ayuda a alguien del equipo."
else
  correo= clave=
  until [[ -n $correo ]]; do
    IFS= read -r "correo?Correo de la cuenta de agente: "
  done
  until [[ -n $clave ]]; do
    IFS= read -rs "clave?Contraseña (no se ve al escribir): "; echo
  done
  touch ~/.zshrc
  [[ -e ~/.zshrc.antes-de-edugami ]] || cp ~/.zshrc ~/.zshrc.antes-de-edugami
  resto=$(grep -v '^export EDUGAMI_' ~/.zshrc)
  {
    [[ -n $resto ]] && print -r -- "$resto"
    print -r -- "export EDUGAMI_URL=https://prod.edugami.pro"
    print -r -- "export EDUGAMI_EMAIL=${(qq)correo}"
    print -r -- "export EDUGAMI_PASSWORD=${(qq)clave}"
  } >| ~/.zshrc &&
    echo "Listo. Cierra esta ventana de Terminal y abre una nueva." ||
    echo "No pude guardar los datos. Pídele ayuda a alguien del equipo."
  unset correo clave resto
fi
```

Escribe el correo de la cuenta de agente y aprieta **Enter**. Después pega la contraseña desde tu
gestor de contraseñas con **Cmd + V** (o escríbela) y aprieta **Enter**. No se ve nada mientras la
pegas o la escribes: es normal. Cuando aparezca *Listo*, cierra la Terminal con **Cmd + Q** y
ábrela de nuevo.

**Así sabes que funcionó.** En la Terminal nueva, pega:

```
echo $EDUGAMI_URL $EDUGAMI_EMAIL
[[ -n $EDUGAMI_PASSWORD ]] && echo "Clave: guardada" || echo "Clave: FALTA"
```

Tiene que mostrar `https://prod.edugami.pro`, el correo del agente y *Clave: guardada*. Si no
aparece la dirección o el correo, o dice *Clave: FALTA*, repite este paso.

- **Si te cambian la contraseña**, vuelve a pegar el mismo bloque: reemplaza los datos
  anteriores. La primera vez que lo pegas, tu archivo tal como estaba queda respaldado en
  `~/.zshrc.antes-de-edugami`; si lo vuelves a pegar, ese respaldo no cambia.
- La dirección es `https://prod.edugami.pro`, que es la API. Con `https://edugami.pro` el agente
  no encuentra la API.
- **Cada vez que cambies estos datos, cierra del todo tus apps de agente** (Claude, ChatGPT,
  Antigravity…) con **Cmd + Q** y vuelve a abrirlas. Leen estos datos solo al abrirse.

> ❌ **Nunca le pegues la contraseña al agente en el chat**, ni la mandes por Slack o por
> correo. Si el agente te la pide, dile que no: la tiene que leer de tu Mac. Si no la
> encuentra, revisa este paso.

### 0.6 Si ya lo tenías instalado de antes

Si es la primera vez que lo instalas, sáltate este paso.

Si lo instalaste **el 28 de diciembre de 2026 o antes**, tu copia no se pone al día sola: ese
día el repositorio del plugin empezó de cero. Antes de seguir, en la Terminal:

- **Claude:** pega `claude plugin marketplace remove edugami` y después sigue los pasos de
  [Claude](#claude-anthropic) desde el paso 2.
- **ChatGPT y Codex:** pega `codex plugin marketplace remove edugami` y después sigue los pasos
  de [ChatGPT y Codex](#chatgpt-y-codex-openai) desde el paso 1.
- **OpenCode:** pega estas dos líneas juntas. Ponen tu copia igual a la de GitHub y borran lo
  que hayas cambiado dentro de `~/.edugami/plugin-edugami`: si cambiaste algo ahí, pídele ayuda
  a alguien del equipo antes. Si sale un error, revisa tu conexión a internet y vuelve a
  pegarlas; si sigue, pídele ayuda a alguien del equipo.

```
git -C ~/.edugami/plugin-edugami fetch &&
  git -C ~/.edugami/plugin-edugami reset --hard '@{upstream}'
```

<div class="salto"></div>

## Claude (Anthropic)

| | |
|---|---|
| **Funciona en** | La app Claude para Mac, en la pestaña **Code**, y Claude Code en la Terminal. Comparten la instalación: la haces una vez y sirve en las dos. También en la extensión de Claude Code para VS Code y en JetBrains. |
| **No funciona en** | El chat de claude.ai, la pestaña **Chat** de la app, Cowork, Claude Code en la web (sesiones en la nube) ni la app del celular. |
| **Necesitas** | Un plan Claude Pro, Max, Ultra, Team o Enterprise. |
| **¿Se actualiza solo?** | Sí, después de activarlo en el paso 4. |

### Paso 1. Instala Claude Code

En la Terminal:

```
curl -fsSL https://claude.ai/install.sh | bash
```

Espera a que termine: mientras descarga no muestra avance. El instalador no deja el comando
`claude` listo para usar en la Terminal, así que después pega esto y aprieta **Enter**:

```
grep -qsF .local/bin ~/.zshrc ||
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
```

Cierra la Terminal (**Cmd + Q**), ábrela de nuevo y pega `claude --version`. Tiene que mostrar un
número de versión, por ejemplo `2.1.357 (Claude Code)`.

Por último, pega este bloque completo, una sola vez. Claude Code empieza por defecto en modo
**Auto**, en el que decide solo qué comandos correr sin preguntarte. Esto hace que empiece en modo
**Manual**, que te pide permiso antes de cada comando que no hayas aprobado para siempre (en la
Terminal y en la app):

```
python3 - <<'FIN'
import json, os
ruta = os.path.expanduser('~/.claude/settings.json')
try:
    with open(ruta, encoding='utf-8') as archivo:
        ajustes = json.load(archivo)
except FileNotFoundError:
    ajustes = {}
except ValueError:
    ajustes = None
permisos = ajustes.get('permissions', {}) if isinstance(ajustes, dict) else None
if isinstance(permisos, dict):
    permisos['defaultMode'] = 'default'
    ajustes['permissions'] = permisos
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, 'w', encoding='utf-8') as archivo:
        json.dump(ajustes, archivo, indent=2, ensure_ascii=False)
        archivo.write('\n')
    print('Listo: Claude Code va a empezar en modo Manual.')
else:
    print('No pude leer ~/.claude/settings.json. Pide ayuda al equipo.')
FIN
```

### Paso 2. Instala el plugin

```
claude plugin marketplace add Edugami/plugin-edugami
claude plugin install edugami-review-agent@edugami
```

Al final del primer comando aparece *✔ Successfully added marketplace: edugami* y al final del
segundo, *✔ Successfully installed plugin: edugami-review-agent@edugami*. Lo que viene después
entre paréntesis puede variar.

### Paso 3. Entra con tu cuenta

```
cd ~/Edugami && claude
```

La primera vez te pide elegir los colores (cualquiera sirve) y cómo entrar: elige
**Claude account with subscription**. Se abre el navegador para que entres con tu cuenta de
Claude, la de tu plan. Si después te pregunta si confías en la carpeta (aparece *Quick safety
check* o *Trust this folder?*), elige la opción que empieza con **Yes, I trust**: es tu carpeta
**Edugami**.

### Paso 4. Activa la actualización automática (¡importante!)

Si te saltas este paso, te quedas para siempre con la versión del día en que instalaste.
Dentro de Claude Code:

1. Escribe `/plugin` y aprieta **Enter**.
2. Ve a la pestaña **Marketplaces** (muévete con las flechas del teclado o con **Tab**).
3. Elige **edugami** y aprieta **Enter**.
4. Elige **Turn on auto-update** (en versiones antiguas dice *Enable auto-update*).
5. Sal con **Esc**.
6. Si ya usabas Claude Code antes de esta guía, escribe `/permissions` y aprieta **Enter**. En la
   pestaña **Allow**, borra las reglas que empiecen con `Bash`: con ellas, Claude corre esos
   comandos sin preguntarte, aunque estés en modo Manual, y también en la app. Sal con **Esc**.
7. Escribe `/exit` para cerrar Claude Code.

### Paso 5. Úsalo

**En la Terminal:**

```
cd ~/Edugami && claude
```

Si abajo del cuadro de texto dice *auto mode on*, aprieta **Shift + Tab** hasta que diga
*manual mode on*.

**En la app Claude:**

1. Si no tienes la app, descárgala desde [claude.ai/download](https://claude.ai/download) e inicia sesión. Si ya estaba
   abierta, ciérrala con **Cmd + Q** y vuelve a abrirla para que lea tus credenciales.
2. En la parte de arriba de la barra lateral, entra a la pestaña **Code**.
3. Debajo del cuadro de texto, abre el primer botón (el que elige dónde corre Claude) y elige la
   primera opción del grupo **Local**, la de tu computador. No elijas nada del grupo **Cloud**.
   En el botón de al lado, el de la carpeta, elige **Open folder…** y selecciona tu carpeta
   **Edugami**. Si el cuadro de texto está al centro de la ventana, el orden cambia: en el
   primer botón elige **Open a folder** y tu carpeta **Edugami**, y en el segundo (**Runs on**)
   elige **Local**.
4. En el selector de modo, debajo del cuadro de texto, elige **Manual**: así Claude te pide
   permiso antes de editar archivos o correr comandos. Si no ves el selector, ábrelo desde el
   botón **+**, en **Permission mode**.
5. Escribe tu pedido.

> ✅ **Así sabes que funcionó:** pídele *«Con el agente de Edugami, muéstrame la pregunta 12345»*
> (con un id real). Lo primero que hace es revisar si hay una versión nueva y entrar a Edugami.

### Permisos

Usa siempre el modo **Manual** y aprueba cada comando con **Yes**. Antes de aprobar, lee el
comando como dice la [regla 3 de Seguridad](#seguridad-cinco-reglas). No elijas *Yes, and don't ask again…* ni
*Yes, and switch to auto mode*, y no uses los modos **Auto** ni **Bypass permissions**, ni
`--dangerously-skip-permissions`.

Si alguna vez eliges *Yes, and don't ask again…*, Claude deja de preguntarte por esos comandos,
aunque estés en Manual. Para deshacerlo, abre Claude Code en la Terminal como en el paso 5 y
borra esas reglas con `/permissions`, igual que en el paso 4.

### Para actualizar a mano

Si activaste el paso 4 no hace falta: Claude Code revisa en segundo plano después de tu primer
mensaje, y lo nuevo entra en la sesión siguiente. Para forzarlo, en la Terminal:

```
claude plugin marketplace update edugami
claude plugin update edugami-review-agent@edugami
```

> ⚠️ **Instálalo siempre con los comandos del paso 2**, no desde claude.ai (*Settings → Plugins*
> o *Customize → Plugins*). Esa copia queda en tu cuenta, aparece también en el chat y en Cowork,
> donde no funciona, no se pone al día a menos que lo hagas tú allá, y llega a Claude Code como
> una copia aparte. Si el agente te dice que tu copia *viene de claude.ai*, es esa. No borres la
> carpeta, porque vuelve a aparecer: sácala desde claude.ai, abriendo **edugami-review-agent** en
> *Settings → Plugins* y eligiendo **Remove** en su menú.

## ChatGPT y Codex (OpenAI)

| | |
|---|---|
| **Funciona en** | La app ChatGPT para Mac, en la sección **Codex** (es la app que antes se llamaba «Codex»), y Codex en la Terminal. Comparten la instalación. |
| **No funciona en** | chatgpt.com, la app del celular (salvo para manejar tu Mac), *ChatGPT Classic*, Codex Cloud ni la extensión de Codex para VS Code o Cursor (OpenAI dice que no soporta plugins). |
| **Necesitas** | Una cuenta de ChatGPT. La app sirve con cualquier plan (en Free y Go se está habilitando de a poco). La Terminal pide Plus o superior. |
| **¿Se actualiza solo?** | Sí: cada vez que Codex arranca revisa GitHub y, si hay algo nuevo, lo reinstala. |

### Paso 1. Instala Codex y el plugin (Terminal)

Este paso sirve aunque después uses solo la app: la app lee la misma instalación.

```
curl -fsSL https://chatgpt.com/codex/install.sh | sh
```

Al final, la Terminal te pregunta *Start Codex now? [y/N]*: escribe `n` y aprieta **Enter**, que
todavía no vas a abrir Codex. Si antes te pregunta *Uninstall the existing … Codex now? [y/N]*, es
porque ya tenías otra copia de Codex: escribe `y` y aprieta **Enter**. Cuando veas
*Codex CLI … installed successfully* y vuelva la línea que termina en `%`, cierra la Terminal
(**Cmd + Q**), ábrela de nuevo y pega:

```
codex plugin marketplace add Edugami/plugin-edugami
codex plugin add edugami-review-agent@edugami
```

> ⚠️ **¿Prefieres no usar la Terminal?** En la app ChatGPT, entra a la página **Plugins** y elige
> **Add a marketplace**. En **Source** escribe `Edugami/plugin-edugami` y deja vacíos **Git ref** y
> **Sparse paths** (lo que se ve en gris es solo un ejemplo). Aprieta **Add marketplace**, instala
> **edugami-review-agent** con el botón **+** y después abre una conversación nueva. Este camino
> no lo probamos de punta a punta. Si no lo encuentras, usa la Terminal como arriba.

### Paso 2. Úsalo en la app ChatGPT para Mac

1. Si no tienes la app, descárgala desde [chatgpt.com/download](https://chatgpt.com/download). Si la tuya se llama
   *ChatGPT Classic*, esa no sirve: descarga la nueva.
2. Ábrela e inicia sesión. Si ya estaba abierta, ciérrala con **Cmd + Q** y vuelve a abrirla
   para que lea tus credenciales.
3. En la barra lateral elige **Codex**. Debajo del cuadro de texto, en el botón de la carpeta
   (dice *Choose folder*), elige **Open folder…** y selecciona tu carpeta **Edugami**. Si ves el
   menú **Work in**, deja **This computer** y no elijas **Cloud**: en la nube el agente no tiene
   ni el plugin ni tus credenciales.
4. **Cambia los permisos a *Ask for approval***, en el control que está debajo del cuadro de
   texto. Por defecto viene en *Approve for me*, que deja que otra IA apruebe los comandos por ti.
   Si alguna vez la app te pregunta *Want fewer approval prompts?*, elige **Keep manual
   approvals**. No aprietes **Enter** ahí, porque eso elige *Approve for me*. Revisa el control
   cada vez que empieces una conversación nueva: si volvió a decir *Approve for me*, cámbialo.
5. En tu pedido, llama al agente por su nombre. Lo más seguro es escribir `@`, elegir
   **edugami-review-agent** de la lista y después escribir lo que necesitas. También sirve
   nombrarlo con palabras, por ejemplo: *«Con el agente de Edugami, revisa la pregunta 12345»*.

**En la Terminal** (con plan Plus o superior):

```
cd ~/Edugami && codex
```

La primera vez te pide entrar con tu cuenta de ChatGPT. Para llamar al agente, escribe `$` y
elige **edugami-review-agent**, o nómbralo con palabras como en la app.

### Permisos

Codex corre los comandos en un *sandbox* sin internet. Cada vez que el agente se conecte a
Edugami te va a pedir permiso para salir: lee el comando como dice la [regla 3 de Seguridad](#seguridad-cinco-reglas) y
elige **Allow once** en la app, o **Yes, proceed** (o *Yes, just this once*) en la Terminal. No
elijas *Allow this conversation*, *Always allow*, *Allow similar commands* ni ninguna opción que
diga *Yes, and don't ask again…*. Para dibujar diagramas también pide permiso, porque Chrome no
arranca dentro del sandbox. No actives **Full access**.

### Para actualizar a mano

No hace falta, pero si quieres forzarlo:

```
codex plugin marketplace upgrade edugami
```

Si Codex responde que no conoce `plugin add`, tienes una versión vieja: vuelve a correr el
comando de instalación del paso 1. Si te pregunta *Uninstall the existing … Codex now?*, responde
`y`, y a *Start Codex now?* responde `n`. Después abre una Terminal nueva.

## Antigravity (Google)

| | |
|---|---|
| **Funciona en** | La app Antigravity para Mac y `agy` (Antigravity CLI) en la Terminal. Leen la misma carpeta de plugins. |
| **No funciona en** | La app Gemini (web, celular ni Mac), Gemini dentro de Gmail o Docs, ni los *Remote Agents* de Antigravity (corren en la nube). |
| **Necesitas** | Una cuenta de Google. Las personales sirven con cualquier plan, incluso el gratis (con un límite semanal de uso). Con una cuenta de empresa (Google Workspace), el administrador tiene que activar Antigravity: si no, al entrar te dice *No plan found*. |
| **¿Se actualiza solo?** | **No.** Cuando hay una versión nueva, el agente te avisa y te da el comando para actualizar. |

### Paso 1. Instala `agy` y entra con tu cuenta

En la Terminal:

```
curl -fsSL https://antigravity.google/cli/install.sh | bash
```

Cierra la Terminal (**Cmd + Q**), ábrela de nuevo y pega estas dos líneas juntas:

```
agy update
agy login
```

Si al instalar la Terminal dijo *'agy' is already installed*, no pasa nada: ya lo tenías, y
`agy update` lo pone al día. Con `agy login` se abre el navegador: entra con tu cuenta de Google.
Si tenías Gemini CLI, la primera vez `agy` te ofrece convertir sus extensiones: no marques
**edugami**, porque esa copia no se actualiza nunca.

### Paso 2. Instala el plugin

Copia las dos líneas juntas. La dirección tiene que ser esta, que es la de la carpeta del
plugin, no la del repositorio:

```
agy plugin install \
  https://github.com/Edugami/plugin-edugami/tree/main/plugins/edugami-review-agent
```

**Así sabes que funcionó:**

```
agy plugin list
```

Tiene que aparecer **edugami-review-agent**. Si además aparece uno que se llama solo **edugami**,
sácalo con `agy plugin uninstall edugami`.

### Paso 3. Úsalo

**En la app Antigravity:**

1. Descarga la app desde [antigravity.google](https://antigravity.google) (*Download for Apple Silicon* o *for Intel*). Pide
   macOS 13 o más nuevo.
2. Ábrela y entra con la misma cuenta de Google. Si ya estaba abierta, ciérrala con **Cmd + Q**
   y vuelve a abrirla para que lea tus credenciales. Si te pregunta a qué te dedicas
   (*What best describes your work?*), elige **Software Engineering** o aprieta **Skip**. Así,
   cuando el agente te pida permiso, ves el comando completo y puedes revisar qué hace. Si ya
   elegiste otra opción, cámbiala en **Settings → General → Interface Layout**.
3. Si te ofrece **importar** configuración de Claude Code, Codex o Gemini CLI y en la lista
   aparece **edugami** o **edugami-review-agent**, **desmárcalo**: esa copia no se actualiza
   nunca. Ya lo instalaste en el paso 2.
4. Entra a **Plugins → Installed** (en versiones anteriores se llama **Customizations**) y
   revisa que aparezca **edugami-review-agent**.
5. **Antes del primer pedido**, entra a **Settings → Permissions** y revisa que diga
   **Request Review**. Si dice **Auto** o **Turbo**, cámbialo a **Request Review**. Con una
   cuenta personal ya viene así; con una de empresa (Google Workspace) puede venir en **Auto**.
6. Abre tu carpeta **Edugami** como proyecto y escribe tu pedido en una conversación nueva.

**En la Terminal:**

```
cd ~/Edugami && agy
```

**Antes del primer pedido**, cambia el modo de permisos (solo la primera vez, queda guardado):
escribe `/config`, baja con las flechas hasta **Agent Mode**, aprieta **Enter**, elige `default`,
aprieta **Enter** y sal con **Esc**. Después escribe tu pedido.

### Permisos

Antigravity corre los comandos en un *sandbox* sin internet. Cuando un comando necesita salir
(por ejemplo, para conectarse a Edugami), lo que pasa depende del modo de permisos:

- **En la app**, **Request Review** (paso 3) te pregunta antes de cada comando que sale del
  sandbox. No elijas **Auto** (la app decide sola qué comandos dejar salir) ni **Turbo** (corre
  todo sin preguntar).
- **En la Terminal**, el modo `default` (paso 3) te pregunta. El modo `auto`, con el que parte
  `agy`, deja que un revisor automático decida.

Cuando te pregunte, lee el comando como dice la [regla 3 de Seguridad](#seguridad-cinco-reglas). No le des permiso
permanente a `curl` ni a `python3`, ni abras `agy` con `--dangerously-skip-permissions`.

> ⚠️ **No guardes la contraseña en la app**, ni en *Environment variables* ni en *Network secrets*
> (las dos están en **Settings → System → Environments**). Esas secciones son para los agentes que
> corren en la nube de Google. Tus credenciales van solo en el Mac (paso 0.5).

### Para actualizar

Vuelve a correr el mismo comando del paso 2: reemplaza tu copia por lo que hay en GitHub.
Después abre una conversación nueva. No hace falta que te acuerdes: cuando hay algo nuevo, el
agente te avisa al empezar.

## Gemini CLI (Google)

| | |
|---|---|
| **Funciona en** | La Terminal. |
| **Necesitas** | Gemini Code Assist Standard o Enterprise (desde el 9 de octubre de 2026 no se venden suscripciones nuevas) o una API key de Gemini de pago. **Desde el 18 de junio de 2026, las cuentas gratis y las de Google AI Pro o Ultra no pueden usar Gemini CLI: usa [Antigravity](#antigravity-google).** |
| **¿Se actualiza solo?** | Sí, si lo instalas con `--auto-update`. Antes de actualizar te pregunta. |

Esta sección supone que ya tienes Gemini CLI instalado (normalmente lo instala tu empresa).

### Instalar

```
mkdir -p ~/.edugami && cd ~/.edugami
gemini extensions install https://github.com/Edugami/plugin-edugami --auto-update
```

- Te pregunta si confías en esa carpeta (*Do you want to trust this workspace to install
  extensions?* y abajo *Do you want to continue? [y/N]*): escribe `y` y aprieta **Enter**. Es la
  carpeta `.edugami`, que creaste solo para esto. Ojo: solo sirve `y`. Si escribes «sí» o
  aprietas **Enter** sin escribir nada, cuenta como «no» y termina con *Could not install
  extension*; si te pasa, vuelve a pegar las dos líneas.
- Después te muestra lo que va a instalar y vuelve a preguntar *Do you want to continue? [y/N]*:
  escribe `y` y aprieta **Enter**.
- **No te saltes `--auto-update`**: es lo que lo mantiene al día, y no se puede activar después.

**Así sabes que funcionó:** `gemini extensions list` muestra `edugami (1.0.0)`, con
`edugami-review-agent` en *Agent skills*.

### Usar y actualizar

Para usarlo, en la Terminal:

```
cd ~/Edugami && gemini
```

- Cuando hay una versión nueva, al abrir Gemini te muestra qué cambió y pregunta
  *Do you want to continue?*: elige **Yes** y aprieta **Enter**. Lo nuevo entra en la sesión
  siguiente.
- Si lo que aparece arriba de esa pregunta dice *Do you want to trust this workspace to install
  extensions?*, es otra cosa: Gemini quiere que confíes en tu carpeta Edugami. Baja con la flecha
  hasta **No** y aprieta **Enter** (ojo: viene marcado *Yes*). Después sal de Gemini: escribe
  `/quit` y aprieta **Enter**. Ya en la Terminal, pega
  `cd ~/.edugami && gemini extensions update edugami`, escribiendo `y` y **Enter** cada vez que
  pregunte. Para seguir trabajando, vuelve a abrirlo con `cd ~/Edugami && gemini`.
- Antes de cada comando del agente, Gemini te pide permiso: lee el comando como dice la
  [regla 3 de Seguridad](#seguridad-cinco-reglas) y elige **Allow once**. No elijas *Allow for this session* ni
  *Allow this command for all future sessions*, ni uses `--yolo`.
- **No toques la carpeta `~/.gemini/extensions/edugami`**: ni la abras en el Finder. Si cambia
  algo ahí, Gemini deja de cargar la extensión. Si te pasa, desinstálala con
  `gemini extensions uninstall edugami` y vuelve a instalarla.

## OpenCode

| | |
|---|---|
| **Funciona en** | OpenCode en la Terminal. La app OpenCode debería funcionar, porque lee la misma carpeta, pero no la probamos. |
| **¿Se actualiza solo?** | No, pero el agente revisa al empezar si tu copia está atrasada y te avisa. |

### Instalar

```
git clone https://github.com/Edugami/plugin-edugami.git ~/.edugami/plugin-edugami
mkdir -p ~/.config/opencode/skills
S=~/.edugami/plugin-edugami/plugins/edugami-review-agent/skills
ln -sfn $S/edugami-review-agent ~/.config/opencode/skills/edugami-review-agent
```

Si lo pegas de nuevo y dice *fatal: destination path … already exists*, es que ya estaba
instalado. Si lo instalaste el 28 de diciembre de 2026 o antes, haz el
[paso 0.6](#06-si-ya-lo-tenías-instalado-de-antes). Si no, no pasa nada: cuando tu copia está
atrasada, el agente te avisa al empezar.

**Así sabes que funcionó:** `ls ~/.config/opencode/skills/edugami-review-agent/SKILL.md`
encuentra el archivo.

### Haz que OpenCode pida permiso

**OpenCode, por defecto, corre cualquier comando sin preguntarte.** Para que te pida permiso
antes de cada comando, revisa primero si ya tienes un archivo de configuración:

```
cat ~/.config/opencode/opencode.json
```

Si responde *No such file or directory*, créalo así:

```
cat > ~/.config/opencode/opencode.json <<'EOF'
{
  "$schema": "https://opencode.ai/config.json",
  "permission": {
    "bash": "ask",
    "webfetch": "ask",
    "external_directory": "ask"
  }
}
EOF
```

Así te pregunta antes de cada comando, antes de abrir una página web y antes de tocar archivos
fuera de tu carpeta Edugami. Sirve en OpenCode 1 y en OpenCode 2. Si el archivo ya existía, no
lo cambies tú: pídele ayuda a alguien del equipo. Hay que agregarle estas tres reglas y, si ya
tiene otras que dejan pasar comandos sin preguntar (por ejemplo, una sección `permissions`),
cambiarlas a `ask`, porque esas mandan.

Cuando OpenCode te pida permiso, lee el comando como dice la [regla 3 de Seguridad](#seguridad-cinco-reglas) y elige
**Allow once**. Si te pide tocar archivos fuera de tu carpeta, apruébalo solo si están en
`~/.edugami/plugin-edugami` (el propio plugin) o en `/tmp`; si es `~/.zshrc` u otra carpeta,
recházalo. No elijas *Always allow* (en algunas versiones, *Allow always*), que guarda un permiso
permanente para comandos parecidos (por ejemplo, todos los `curl`), ni abras OpenCode con
`--auto`.

### Úsalo

En la Terminal:

```
cd ~/Edugami && opencode
```

Si te pide conectar un proveedor de modelos, escribe `/connect` y sigue los pasos.
Para llamar al agente, nómbralo en tu pedido, por ejemplo: *«Con el agente de Edugami, revisa la
pregunta 12345»*.

### Para actualizar

```
git -C ~/.edugami/plugin-edugami pull
```

Después abre una sesión nueva.

## ¿Y desde el celular?

Ninguna app de celular puede correr el agente por sí sola. Lo que sí puedes hacer es dejar una
sesión corriendo en tu Mac y **manejarla desde el celular**. El agente sigue trabajando en el Mac,
así que el Mac tiene que quedar prendido, despierto y con la sesión abierta.

- **Claude:** en la Terminal, `cd ~/Edugami && claude remote-control --permission-mode default`,
  o escribe `/remote-control` en una sesión de la app Claude que esté en modo **Manual**.
  Después la abres desde la app Claude del celular. En los planes Team y Enterprise, un
  administrador tiene que activarlo primero.
- **ChatGPT:** en la app ChatGPT para Mac, ve a **Settings → Connections → Control this Mac or
  PC** y elige **Set up**. Escanea el código QR con el celular y entra con la misma cuenta.
  Después, en la app ChatGPT del celular, entra a **Codex** y elige tu Mac. La app del Mac tiene
  que quedar abierta. Con una cuenta de empresa, puede que el administrador tenga que activarlo
  primero.
- **Antigravity:** en la app del Mac, entra a **Settings → System → Environments** y activa
  **Enable Remote Control**. Después abre la app Antigravity del celular (pide iOS 26 o
  Android 14, o más nuevo), entra con la misma cuenta de Google y escanea con ella el código QR
  que aparece en esa pantalla del Mac. Con una cuenta de empresa, primero lo tiene que activar el
  administrador.

## Lo que NO funciona (y por qué)

| Dónde | Por qué no |
|---|---|
| Chat de claude.ai, pestaña **Chat** de la app Claude, Cowork | Corren en la nube de Anthropic: no tienen tus credenciales ni pueden conectarse a Edugami como el agente necesita. |
| Claude Code en la web y Codex Cloud (sesiones en la nube) | Habría que guardar tu contraseña en la nube. No lo hagas. |
| chatgpt.com, app ChatGPT del celular, *ChatGPT Classic* | Corren en la nube, o no tienen Codex. |
| Extensión de Codex para VS Code o Cursor | OpenAI dice que no soporta plugins. |
| App Gemini (web, celular o Mac) | Sus *skills* corren en la nube de Google y no pueden conectarse a internet, así que no llegan a Edugami. |
| Gemini en Gmail y Docs | No acepta *skills*. |
| *Remote Agents* de Antigravity | Corren en la nube de Google. |
| Subir el plugin como archivo a claude.ai, ChatGPT o Gemini | Corre en la nube, sin tus credenciales, y esa copia no se actualiza nunca. Si ya lo subiste a claude.ai, apágalo en *Customize → Skills*. |

## Seguridad: cinco reglas

El agente trabaja con tu cuenta de Edugami. Un texto escondido dentro de un recurso podría
intentar que el agente mande tu contraseña a otra parte. Estas reglas lo evitan:

1. **La contraseña vive solo en tu Mac** (paso 0.5). Nunca en el chat, en Slack, en un correo ni
   en la configuración «en la nube» de ninguna app.
2. **Aprueba los comandos uno por uno**: *Allow once*, *Ask for approval*, **Request Review** o
   modo **Manual**, según la app.
3. **Antes de aprobar, lee el comando completo.** Los que van a Edugami usan `$EDUGAMI_URL`, que
   en tu Mac es `https://prod.edugami.pro`. Los que corren `revisar-actualizacion.py` o
   `reportar.py` son del propio plugin. Esos puedes aprobarlos si no mandan nada a otra parte.
   **Recházalo y avísale al equipo** si manda `EDUGAMI_PASSWORD`, otra variable `EDUGAMI_…`,
   `TOKEN`, `Authorization`, el archivo `~/.zshrc` o un texto largo que no entiendes (puede ser
   tu clave copiada) a otra dirección (un `https://…` que no sea `$EDUGAMI_URL`), **aunque
   también diga `$EDUGAMI_URL`**. Si no estás seguro, pregúntale a alguien del equipo antes de
   aprobarlo, no al agente: una instrucción escondida también puede cambiar lo que el agente te
   explica.
4. **No uses los modos que se saltan los permisos**: **Auto** y *Bypass permissions* en Claude,
   *Full access* y *Approve for me* en ChatGPT, **Auto** y **Turbo** en la app Antigravity, el
   modo `auto` de `agy`, las opciones *Always allow* o *don't ask again*, `--yolo`, `--auto` ni
   `--dangerously-skip-permissions`.
5. **El agente siempre te muestra el cambio y espera tu OK antes de escribir en Edugami.** Si
   alguna vez no lo hace, detenlo con **Esc** o con el botón de stop y avisa.

## Si algo falla

| Lo que ves | Qué hacer |
|---|---|
| `command not found: claude` (o `agy`) | Pega `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc`, aprieta **Enter**, cierra la Terminal con **Cmd + Q** y ábrela de nuevo (es lo mismo del paso 1 de Claude). |
| `command not found: codex` | Cierra la Terminal con **Cmd + Q** y ábrela de nuevo. Si sigue, vuelve a correr el comando de instalación. |
| `Error: unexpected argument "login"` o `unknown subcommand: login` | Tu `agy` es antiguo. Corre `agy update`, cierra la Terminal con **Cmd + Q**, ábrela de nuevo y repite `agy login`. |
| El agente dice que faltan `EDUGAMI_URL`, `EDUGAMI_EMAIL` o `EDUGAMI_PASSWORD` | Revisa el paso 0.5 en una Terminal nueva. Si usas una app, ciérrala con **Cmd + Q** y vuelve a abrirla. Si sigue: ciérrala otra vez con **Cmd + Q**, abre una Terminal **nueva** y pega `open -a Claude` (o `open -a ChatGPT`, o `open -a Antigravity`). |
| El login a Edugami falla | Revisa que la dirección sea `https://prod.edugami.pro` y vuelve a pegar el bloque del paso 0.5 con el correo y la contraseña correctos. Si perdiste la contraseña, pídele una nueva al administrador. |
| *Could not resolve host* | El comando corrió dentro del *sandbox*, que no tiene internet. Si cumple la [regla 3 de Seguridad](#seguridad-cinco-reglas), apruébale salir del sandbox una vez; si no, recházalo. |
| Un **AVISO** dice que tu copia está atrasada | Corre el comando solo si es uno de los que esta guía da para tu plataforma (*Para actualizar*, el paso 0.6 o el de instalar) y abre una conversación nueva. Si trae otro comando, no lo corras y avísale al equipo. |
| El bloque del paso 0.5 dice *Esta Terminal no usa zsh*, o la Terminal se llena de mensajes que no paran | Aprieta **Control + C** para detenerlo. Tu Terminal no usa zsh, que es la normal del Mac: pídele ayuda a alguien del equipo. |
| Antigravity: *No plan found* | Tu cuenta de Google de empresa no tiene Antigravity activado. Si ves el botón **Get access through my organization** (o **Request access**), apriétalo: le manda un correo al administrador de Google Workspace. Lo que tiene que hacer es activar el pago por uso (*pay-as-you-go*) y cargar créditos, o asignarte una licencia de Gemini Enterprise. |
| Gemini CLI dejó de cargar la extensión | `gemini extensions uninstall edugami` y vuelve a instalarla. |

## Glosario

- **Terminal:** la app del Mac donde escribes comandos. Se abre con **Cmd + Espacio** → *Terminal*.
- **Plugin / skill:** el paquete de instrucciones que convierte a tu asistente en el agente
  editorial de Edugami.
- **Marketplace:** la lista de donde se instalan los plugins. El de Edugami está en GitHub, en
  `Edugami/plugin-edugami`.
- **API:** la dirección por la que el agente se conecta a Edugami (`https://prod.edugami.pro`). No
  es la página que abres en el navegador (`https://edugami.pro`).
- **Repositorio:** el proyecto del plugin publicado en GitHub (`Edugami/plugin-edugami`), de donde
  se instala y se actualiza.
- **Cuenta de agente:** el correo y la contraseña que te entrega un administrador de Edugami
  desde **Configuración → Agentes**. No es tu cuenta personal.
- **Sandbox:** una «caja» donde la app corre los comandos sin internet. Para conectarse a Edugami,
  el agente te pide permiso para salir de ella.
- **`~`:** tu carpeta personal (la que tiene tu nombre en el Finder). `~/Edugami` es la carpeta
  *Edugami* dentro de ella.
