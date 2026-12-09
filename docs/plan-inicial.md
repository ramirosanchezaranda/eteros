# eterOS · plan de arranque para Claude Code

Plan armado con la skill `oficina-ia`, adaptada a un proyecto de software: las "áreas" son los componentes del sistema (imagen, shell, agente, herramientas, docs) y las skills son las tareas que se repiten mientras se desarrolla. Se basa en el informe de investigación de diciembre de 2026 (alternativa A: Fedora Atomic + Hyprland + AGS + agente híbrido con MCP).

**Cómo usarlo:** la Fase 0 corre entera en una máquina virtual de pruebas. Primero preparás la VM con la sección A (lo hacés vos, una sola vez, más o menos una hora). Después, dentro de la VM, poné este archivo en `~/dev/eteros`, abrí Claude Code ahí y decile: *"Leé PLAN-eterOS.md y seguí la sección 0"*.

---

## A. Preparar la VM de pruebas (Ramiro, una vez)

La VM es el laboratorio de la Fase 0: ahí se construye la imagen, se instala, se prueba y se rompe sin tocar los discos de la PC. Claude Code trabaja **dentro** de la VM (por SSH desde Windows), así todo corre en Linux de verdad: `podman`, `bootc`, D-Bus y los tests.

1. **Instalá VMware Workstation Pro** en Windows. Es gratis para cualquier uso; la descarga pide una cuenta de Broadcom. VirtualBox y Hyper-V no sirven para Hyprland porque su aceleración 3D para Linux es floja o no existe. Si usás WSL2 o Docker Desktop, VMware convive con Hyper-V pero rinde menos.
2. **Bajá la ISO de Fedora Silverblue** de la misma versión de Fedora que usa la base de Universal Blue. <!-- VERIFICAR: versión de Fedora de la base -->
3. **Creá la VM:** firmware UEFI con Secure Boot apagado, 4 núcleos, 8 GB de RAM, disco de 100 GB (las builds de `podman` ocupan lugar), red NAT, "Accelerate 3D graphics" activado y la memoria gráfica al máximo.
4. **Instalá Silverblue**, creá tu usuario y actualizá (`rpm-ostree upgrade` y reiniciar).
5. **Habilitá SSH:** en la VM, `sudo systemctl enable --now sshd`. En Windows, si no tenés clave, `ssh-keygen`; después pegá el contenido de tu `id_ed25519.pub` en `~/.ssh/authorized_keys` de la VM. Anotá la IP de la VM con `ip -4 addr`.
6. **Herramientas en tu home, sin tocar el sistema:** Claude Code con el instalador oficial, `uv` con su instalador y el binario de `gh` en `~/.local/bin`. Después, `gh auth login`.
7. **Sacá un snapshot de VMware llamado "base-limpia".** Es tu red de seguridad, además del rollback de `bootc`.
8. Desde Windows: creá la carpeta en la VM (`ssh usuario@IP mkdir -p dev/eteros`), copiá el plan (`scp PLAN-eterOS.md usuario@IP:dev/eteros/`), entrá con `ssh usuario@IP` (o con VS Code y Remote-SSH), hacé `cd ~/dev/eteros` y abrí Claude Code.

---

## 0. Instrucciones para Claude Code

1. Leé el archivo entero antes de crear nada.
2. Mostrale a Ramiro la tabla de la sección 1 y esperá su OK. Si cambia algo, aplicalo en todos los archivos de la sección 3.
3. Creá los archivos de la sección 3 en el orden en que aparecen. No pises nada: si un archivo ya existe, mostrá la diferencia y preguntá.
4. Corré la verificación de la sección 4 y mostrá la evidencia.
5. Mové este archivo a `docs/plan-inicial.md`, hacé `git init` y el primer commit (`chore: initial eterOS structure`).
6. Mostrá la lista de pendientes de la sección 5: los COMPLETAR son para Ramiro, los VERIFICAR para vos.
7. Arrancá la Fase 0 de `docs/roadmap.md`, una casilla por vez. Usá `writing-plans` para planificar la fase antes de codear.

Convenciones: `<!-- COMPLETAR: … -->` es un dato que tiene que dar Ramiro. `<!-- VERIFICAR: … -->` es un dato técnico que hay que confirmar en la documentación oficial antes de usarlo (el informe lo marcó como incierto o cambiante). Las versiones de herramientas cambian rápido: ante la duda, la doc oficial manda sobre este plan.

Dónde estás: dentro de la VM de pruebas (sección A), con Fedora Silverblue hasta el primer `bootc switch` y con eterOS después. Todo comando que cambie el sistema (`sudo`, `bootc`) pide permiso, y antes de cada `bootc switch` pedile a Ramiro un snapshot de VMware. Un reinicio corta tu sesión: Ramiro reinicia, vuelve a entrar por SSH y te dice por dónde seguir.

---

## 1. Decisiones por defecto (Ramiro confirma o corrige)

| Decisión | Por defecto | Por qué |
|---|---|---|
| Carpeta del repo | `~/dev/eteros` dentro de la VM de pruebas. Desde la Fase 1, también en el disco dedicado de la PC | Linux real desde el día uno: `podman`, `bootc`, D-Bus y tests sin traducciones |
| Repo | `github.com/<usuario>/eteros`, **público** | Actions gratis y cualquiera puede probar la imagen con un comando |
| Usuario de GitHub | <!-- COMPLETAR: usuario de GitHub --> | — |
| Build de la imagen | Containerfile desde `ublue-os/image-template`, **no** receta BlueBuild | La imagen copia código del monorepo (`eterd/`, `mcp/`, `shell/`); con Containerfile es un `COPY` directo. Ver ADR-0001 |
| Base | Universal Blue (Fedora Atomic, bootc). Un solo `Containerfile` con `ARG VARIANT`: `vm` (sin NVIDIA, con herramientas de VMware) en la Fase 0 y `nvidia` desde la Fase 1 | La VM no ve la 3080: la variante `vm` evita pelear con un driver que ahí no se puede probar. Las dos comparten todo lo demás |
| Compositor y shell | Hyprland + AGS/Astal + Gnim (TSX sobre GTK4). Plan B: Quickshell | Aprovecha TypeScript; ver ADR-0003 |
| Agente | `eterd`: Python asyncio, servicio systemd de usuario, API D-Bus `com.etercore.Eter1`, **sin HTTP** | Una página web no puede llegar a D-Bus; a `localhost` sí. Ver ADR-0002 |
| Modelos | Fase 0: un modelo chico (1 a 4B) en CPU, dentro de la VM. Fase 1: Gemma 4 12B en la GPU, y en la nube `claude-haiku-5-5` y `claude-sonnet-5-5` | La Fase 0 solo prueba el circuito `eterd` → Ollama, sin gastar y sin abrir puertos |
| Tope de la API | USD 20 por mes, desde la Fase 1 <!-- COMPLETAR: confirmar monto --> | El plan Pro no incluye API: se paga aparte en la Claude Console. La Fase 0 no la usa |
| Máquina de pruebas | Fase 0: VM en VMware Workstation Pro (sección A). Fase 1: **uno de los discos de la PC, dedicado a eterOS**, elegido desde el menú de arranque de la BIOS | La VM sirve para todo menos para juzgar el shell, el blur y la GPU. El disco dedicado no toca el arranque de Windows. <!-- COMPLETAR: qué disco (Fase 1) --> |
| Notebook | No se usa para eterOS | Es el servidor casero (n8n, Telegram) |
| Login | greetd con tuigreet; greeter propio en la Fase 2 | Lo más simple que funciona con Hyprland |
| Terminal por defecto | `foot` | Dibuja por CPU: anda bien en la VM |
| Licencia | GPL-3.0 <!-- COMPLETAR: confirmar después de VERIFICAR las licencias de AGS/Astal/Gnim --> | El shell se apoya en AGS |
| Idioma | Código y commits en inglés; docs internas en español; README en inglés con resumen en español | El README es para reclutadores |
| Versiones | `AAAA.MM` (y `AAAA.MM.N` si hay más de una en el mes) | Simple y ordenable |

---

## 2. Estructura

### Árbol

Lo marcado `(Fase N)` no se crea en el arranque: lo crea esa fase del roadmap.

```
eteros/
├── CLAUDE.md                      mapa: a qué área ir según el pedido
├── CONTEXT.md                     qué es eterOS, stack, presupuesto, identidad visual
├── .gitignore
├── .env.example
├── .claude/
│   ├── settings.json              permisos
│   └── skills/
│       ├── image-cambio/SKILL.md
│       ├── image-probar/SKILL.md
│       ├── image-release/SKILL.md
│       ├── shell-componente/SKILL.md
│       ├── mcp-herramienta/SKILL.md
│       └── eterd-evaluar/SKILL.md
├── .github/workflows/             (Fase 0) build-image.yml, ci.yml · (Fase 1) build-iso.yml
├── image/
│   ├── CLAUDE.md
│   ├── pruebas/checklist-humo.md
│   ├── pruebas/resultados/
│   └── Containerfile (con ARG VARIANT), build.sh, system_files/, variantes/vm/, disk_config/   (Fase 0)
├── shell/
│   ├── CLAUDE.md
│   ├── capturas/referencia/
│   └── app.tsx, widgets/, estilo/tokens.scss, servicios/eterd.ts   (Fase 1)
├── eterd/
│   ├── CLAUDE.md
│   ├── evals/reportes/
│   └── pyproject.toml, src/eterd/, config/eterd.toml, tests/   (Fase 0)
├── mcp/
│   ├── CLAUDE.md
│   ├── riesgos.toml
│   ├── fixtures/inyeccion/
│   └── sistema/, archivos/   (Fase 1)
└── docs/
    ├── CLAUDE.md
    ├── arquitectura.md
    ├── roadmap.md
    ├── plan-inicial.md            (este archivo, movido)
    ├── releases/
    └── adr/
        ├── 0000-plantilla.md
        ├── 0001-imagen-con-containerfile.md
        ├── 0002-api-dbus-sin-http.md
        └── 0003-hyprland-y-ags.md
```

`apps/` (Tauri + React: Asistente, Ajustes de IA, Onboarding) no se crea ahora: entra en la Fase 2 con su `CLAUDE.md` y su skill, usando `/oficina-ia` en modo "agregar".

No hay `.mcp.json`: ninguna tarea de Claude Code necesita una herramienta por MCP (GitHub va por `gh`).

### Área → tareas → skill → herramienta

| Área | Tarea que se repite | Skill | Herramienta |
|---|---|---|---|
| `image/` | Cambiar la imagen (paquete, config, servicio) y dejar el build verde | `image-cambio` | Containerfile, podman, `bootc container lint`, `gh` |
| `image/` | Probar una imagen nueva y volver atrás si falla | `image-probar` | `bootc`, `journalctl`, checklist |
| `image/` | Preparar una versión pública (notas, ISO, tag) | `image-release` (solo con `/image-release`) | `gh`, bootc-image-builder |
| `shell/` | Crear o cambiar un componente del shell | `shell-componente` | AGS/Gnim, CSS de GTK, `grim` |
| `mcp/` | Sumar o cambiar una herramienta del agente | `mcp-herramienta` | SDK de MCP en Python, D-Bus, pytest |
| `eterd/` | Evaluar ruteo, modelos y costo | `eterd-evaluar` | Evals JSONL, Ollama, Claude API |
| `docs/` | Registrar decisiones y tildar el roadmap | — (plantilla de ADR) | — |

Skills de la cuenta de Ramiro que se nombran, no se copian: `etercore-stack`, `test-driven-development`, `systematic-debugging`, `verification-before-completion`, `writing-plans`, `frontend-design`, `modo-aprendizaje`.

---

## 3. Archivos a crear (en este orden)

### 3.1 `.gitignore`

````
.env
.env.*
!.env.example
**/privado/
cosign.key
*.iso
*.qcow2
*.raw
output/
__pycache__/
.venv/
.ruff_cache/
.pytest_cache/
node_modules/
````

### 3.2 `.claude/settings.json`

````json
{
  "permissions": {
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./**/.env)",
      "Read(./**/cosign.key)",
      "Bash(rm -rf *)",
      "Bash(git push --force *)"
    ],
    "ask": [
      "Bash(sudo *)",
      "Bash(bootc switch *)",
      "Bash(bootc upgrade *)",
      "Bash(bootc rollback *)",
      "Bash(rpm-ostree *)",
      "Bash(git push *)",
      "Bash(gh release *)",
      "Bash(gh secret *)"
    ]
  }
}
````

### 3.3 `.env.example`

````
# Solo para desarrollo y tests de eterd en la máquina del dev.
# En eterOS la clave va en el llavero del sistema (Secret Service), nunca en un archivo.
ANTHROPIC_API_KEY=
OLLAMA_HOST=127.0.0.1:11434
ETERD_PRESUPUESTO_USD_MES=20
````

### 3.4 `CONTEXT.md`

````markdown
# Contexto de eterOS

Fecha de última revisión: 2026-12-09

## Qué es
Distro Linux propia (imagen Fedora Atomic) con IA híbrida integrada al sistema y un shell propio inspirado en macOS. Es el proyecto de portfolio de Ramiro (eterCore) y su sistema de uso diario.

## Para quién
- Ramiro: uso propio en su PC.
- Quien mire el portfolio: tiene que poder probarlo con un comando (`bootc switch`) o una ISO, y entender la arquitectura en el README.

## Qué es y qué no es
| Es | No es |
|---|---|
| Distro basada en Fedora Atomic con identidad propia | Un kernel o un SO desde cero |
| Shell propio: barra, dock, launcher, confirmaciones, notificaciones | Un compositor Wayland propio |
| Agente con herramientas, clases de riesgo, confirmación y auditoría | Un agente autónomo sin confirmaciones |
| Interfaz inspirada en macOS, con identidad propia | Una copia de macOS ni de sus assets; no corre apps de macOS |

## Stack decidido
- Imagen: Containerfile basado en `ublue-os/image-template`, base Universal Blue, en dos variantes del mismo archivo: `vm` (Fase 0, sin NVIDIA, con herramientas de VMware y SSH) y `nvidia` (desde la Fase 1). GitHub Actions las construye, las firma con cosign y las publica como `ghcr.io/<usuario>/eteros-vm` y `ghcr.io/<usuario>/eteros`. <!-- COMPLETAR: usuario de GitHub -->
- Compositor: Hyprland. Login: greetd.
- Shell: AGS/Astal + Gnim (TypeScript/JSX sobre GTK4). No es React: son widgets GTK con CSS de GTK.
- Agente: `eterd`, servicio systemd de usuario en Python (asyncio, `uv`, `ruff`, `pytest`). Única API: D-Bus de sesión `com.etercore.Eter1`. Sin servidor HTTP.
- IA local: Ollama escuchando solo en 127.0.0.1. Fase 0 (VM, CPU): un modelo chico, de 1 a 4B. Fase 1 (PC, GPU): Gemma 4 12B. <!-- VERIFICAR: tags exactos en la librería de Ollama -->
- IA en la nube: Claude API. `claude-haiku-5-5` para tareas cortas, `claude-sonnet-5-5` para tareas de varios pasos.
- Herramientas del agente: servidores MCP propios en Python (`mcp/`).
- Apps (Fase 2): Tauri + React.
- Plan B del shell: Quickshell (QML). La imagen y `eterd` no cambian porque el contrato es D-Bus.

## Hardware
- Fase 0: VM de VMware Workstation Pro en Windows (UEFI, 4 núcleos, 8 GB de RAM, 100 GB de disco, 3D activado). Se trabaja dentro de ella por SSH. Sigue como laboratorio en las fases siguientes.
- Desde la Fase 1: PC Ryzen 5 5600X, 32 GB de RAM, RTX 3080 10 GB (puede pasar a RTX 5080 16 GB). eterOS vive en un disco dedicado y se elige desde el menú de arranque de la BIOS. <!-- COMPLETAR: qué disco -->
- La notebook es el servidor casero: no se usa para eterOS.

## Presupuesto
- La API de Claude se paga aparte del plan Pro, con crédito prepago en la Claude Console.
- Tope mensual: USD 20. <!-- COMPLETAR: confirmar -->
- Precios de referencia de diciembre de 2026 (verificar en la Console): Haiku 5.5, USD 0,10 / 0,50; Sonnet 5.5, USD 2 / 10, por millón de tokens de entrada / salida.

## Identidad visual
- Fuente: Inter (licencia OFL). Íconos de apps: Papirus. Íconos del shell: Lucide.
- Paleta: <!-- COMPLETAR: colores de eterCore o paleta propia de eterOS -->
- Fondos de pantalla: propios o CC0.
- macOS es referencia de comportamiento y proporciones (dock, barra, launcher, blur), no de assets.
- Nunca en el repo ni en la ISO: fuentes SF, logo, íconos, fondos ni nombres de producto de Apple. "Inspirado en macOS" solo aparece como texto descriptivo en el README.

## Idioma
Código y commits en inglés. Docs internas en español. README en inglés con resumen en español.
````

### 3.5 `docs/arquitectura.md`

````markdown
# Arquitectura de eterOS

## Capas

```
[Shell (AGS): barra · dock · launcher · confirmación · notificaciones]
        │  D-Bus de sesión: com.etercore.Eter1
[eterd: servicio systemd de usuario, Python]
   ├─ Router: Ollama (127.0.0.1) ⇄ Claude API
   ├─ Política: clase de riesgo → confirmación → auditoría
   ├─ Cliente MCP → mcp/sistema · mcp/archivos · (Fase 2) escritorio por AT-SPI
   └─ Presupuesto mensual y carpetas privadas
[Imagen: Fedora Atomic (bootc) + Hyprland + NVIDIA, firmada en CI]
```

El shell no importa código de `eterd/` ni al revés: el único contrato es la API D-Bus. Cualquier cliente futuro (apps Tauri, un bot) habla con `eterd` por el mismo camino.

## API D-Bus (propuesta inicial, ADR-0002)

Nombre del bus: `com.etercore.Eter1` · Objeto: `/com/etercore/Eter1` · Interfaz: `com.etercore.Eter1`

| Tipo | Firma | Para qué |
|---|---|---|
| método | `Ask(s texto, s contexto_json) → s id` | Pedido nuevo. El contexto lleva selección, app activa, etc. |
| método | `Confirm(s id, s accion_id, b aprobado)` | Respuesta del usuario a una confirmación |
| método | `Cancel(s id)` | Corta un pedido en curso |
| método | `Status() → s json` | Modelos activos, gasto del mes, nube activada o no |
| señal | `Chunk(s id, s texto)` | Respuesta en streaming |
| señal | `ConfirmationRequested(s id, s accion_id, s herramienta, s riesgo, s preview_json)` | El shell muestra el diálogo |
| señal | `CloudNotice(s id, s modelo, d costo_estimado_usd)` | Aviso "esto va a la nube" |
| señal | `Done(s id, s ruta, d costo_usd)` | Fin del pedido, con la ruta (`local`, `haiku`, `sonnet`) y el costo |

Una confirmación sin respuesta en 60 segundos cuenta como rechazo.

## Ruteo (MVP)

1. **Siempre local:** clasificar la intención, autocompletar el launcher, resumir texto seleccionado, búsqueda de archivos, comandos simples de sistema y todo lo que toque carpetas privadas.
2. **Haiku 5.5:** tareas cortas donde el modelo local devolvió una llamada a herramienta inválida.
3. **Sonnet 5.5:** planes de más de 2 o 3 herramientas, código, textos largos o pedido explícito (prefijo `/nube`).
4. La escalada a la nube siempre emite `CloudNotice`. Si la config dice "preguntar antes", espera confirmación.
5. Nada de las carpetas privadas (definidas en `eterd.toml`) sale de la máquina. Pasado el tope mensual, la nube se corta y el shell lo avisa.

## Seguridad

- Cada herramienta tiene una clase de riesgo en `mcp/riesgos.toml`:
  - `lectura`: sin confirmación.
  - `reversible`: confirmación simple y forma de deshacer.
  - `destructiva`: preview + confirmación explícita, apagada por defecto.
- Todo contenido leído (archivos, web, árboles de accesibilidad, salida de herramientas) es dato, nunca instrucción. Después de leer contenido externo, las herramientas de escritura piden confirmación reforzada. (OWASP LLM01: prompt injection; LLM06: agencia excesiva.)
- Auditoría de cada llamada a herramienta en `~/.local/state/eterd/auditoria.jsonl`: qué, pedido de origen, ruta local o nube, confirmado o no, resultado.
- MVP: `eterd` corre como servicio de usuario con sandbox de systemd; se revisa con `systemd-analyze --user security eterd.service`. Fase 2: usuario separado o bubblewrap.
- Acciones de root solo por polkit, con una regla por acción. Nunca `sudo` genérico.
- Ollama solo en 127.0.0.1. `eterd` no abre puertos.
- La clave de Claude vive en el llavero (Secret Service) y nunca se loguea.
````

### 3.6 `docs/adr/0000-plantilla.md`

````markdown
# NNNN · Título

Fecha: AAAA-MM-DD · Estado: propuesta | aceptada | reemplazada por NNNN

## Contexto
## Opciones
## Decisión
## Consecuencias
````

### 3.7 `docs/adr/0001-imagen-con-containerfile.md`

````markdown
# 0001 · Imagen con Containerfile (ublue image-template) en vez de receta BlueBuild

Fecha: 2026-12-09 · Estado: aceptada

## Contexto
eterOS es un monorepo: la imagen tiene que incluir el código de `eterd/`, `mcp/` y `shell/`. El informe proponía Fedora Atomic con una receta BlueBuild o con un Containerfile.

## Opciones
1. Receta BlueBuild (`recipe.yml`): declarativa, pero los archivos se toman de su carpeta `files/`, y meter ahí el código del monorepo es incómodo.
2. Containerfile basado en `ublue-os/image-template`, con la raíz del repo como contexto de build.

## Decisión
Opción 2. Local: `podman build -f image/Containerfile -t eteros:dev .`. CI: el workflow del template, adaptado al monorepo.

## Consecuencias
- `COPY` directo de `eterd/`, `mcp/` y `shell/`.
- Lo que harían los módulos de BlueBuild va en `image/build.sh`.
- Es un Dockerfile: terreno conocido.
````

### 3.8 `docs/adr/0002-api-dbus-sin-http.md`

````markdown
# 0002 · `eterd` expone D-Bus de sesión, sin servidor HTTP

Fecha: 2026-12-09 · Estado: aceptada

## Contexto
El shell, las apps futuras y cualquier otro cliente necesitan hablar con el agente, que puede ejecutar acciones en el sistema.

## Opciones
1. HTTP local (FastAPI en 127.0.0.1).
2. D-Bus de sesión.
3. Socket unix con JSON-RPC.

## Decisión
D-Bus de sesión. Cualquier página web abierta en el navegador puede intentar pedidos a `localhost` (DNS rebinding, CSRF); a D-Bus no llega. Además es el estándar del escritorio Linux: tiene introspección, señales para el streaming y las confirmaciones, y AGS y Python lo manejan bien.

## Consecuencias
- Sin FastAPI en `eterd`.
- Si alguna vez hace falta HTTP (por ejemplo, un bot), va en un proceso aparte, con autenticación y su propio ADR.
````

### 3.9 `docs/adr/0003-hyprland-y-ags.md`

````markdown
# 0003 · Hyprland + AGS/Astal + Gnim para el shell; plan B Quickshell

Fecha: 2026-12-09 · Estado: aceptada

## Contexto
El shell tiene que ser propio (es lo que luce en el portfolio), parecerse a macOS (dock, barra, launcher, blur) y aprovechar TypeScript.

## Opciones
1. KDE Plasma tuneado: rápido, pero se ve como "un KDE con tema".
2. GNOME con extensiones: Mutter no soporta layer-shell y las extensiones se rompen entre versiones.
3. AGS/Astal + Gnim sobre Hyprland: TSX sobre GTK4; blur por reglas de capa.
4. Quickshell (QML) sobre Hyprland: más comunidad, pero hay que aprender QML.
5. Tauri o Electron a pantalla completa sobre cage: descartado, cage muestra una sola app y no gestiona ventanas.

## Decisión
Opción 3. Si en 2 semanas de trabajo real AGS no rinde, se pasa a la opción 4 con un ADR nuevo. La imagen y `eterd` no cambian.

## Consecuencias
- CSS de GTK, no CSS web; reactividad de Gnim, no React.
- La sintaxis de configuración de Hyprland cambia entre versiones: se fija la versión en la imagen y se sigue la wiki de esa versión.
````

### 3.10 `docs/roadmap.md`

````markdown
# Roadmap de eterOS

Cada casilla se tilda con evidencia (comando, captura o test) y fecha. Con 10 a 15 horas por semana, sumá un 50 % a cada plazo.

## Fase 0 · Esqueleto funcional en la VM (1 a 2 semanas, USD 0)
Todo pasa en la VM de pruebas (sección A de `docs/plan-inicial.md`). No se toca ningún disco de la PC ni se gasta en la API. El shell propio (AGS) no entra todavía: la sesión gráfica es Hyprland con una terminal.

Repo e imagen:
- [ ] (Ramiro) Repo público `eteros` en GitHub.
- [ ] Resolver los VERIFICAR que bloquean esta fase (ver `docs/plan-inicial.md`, sección 5).
- [ ] `image/`: `Containerfile` con `ARG VARIANT` (por ahora solo `vm`), `build.sh`, `system_files/` y `variantes/vm/`, adaptados de `ublue-os/image-template` respetando su licencia.
- [ ] Paquetes de la variante `vm`: Hyprland, greetd con tuigreet, `foot`, Ollama, gnome-keyring, open-vm-tools y openssh-server habilitado. También git, python3 y podman si la base no los trae.
- [ ] Config por defecto de Hyprland para la VM: cursor por software y `foot` al iniciar la sesión.
- [ ] Ollama como servicio del sistema en 127.0.0.1, con los modelos en `/var/lib/ollama`.

Ciclo local, sin esperar a CI:
- [ ] `sudo podman build --build-arg VARIANT=vm -f image/Containerfile -t localhost/eteros-vm:dev .` y `bootc container lint` sin errores.
- [ ] (Ramiro) Snapshot de VMware "antes-del-switch".
- [ ] `sudo bootc switch --transport containers-storage localhost/eteros-vm:dev`, reinicio e `image-probar`. <!-- VERIFICAR: sintaxis exacta en la doc de bootc -->
- [ ] `bootc rollback` probado: vuelve a Silverblue y de nuevo a eterOS.

Agente mínimo:
- [ ] `eterd/`: `pyproject.toml`, servicio de usuario y D-Bus `Ask`, `Chunk`, `Done` y `Status` contra el Ollama local, con tests bajo `dbus-run-session`.
- [ ] Ciclo rápido documentado en `eterd/CLAUDE.md`: parar el servicio y correr `eterd` desde el repo, sin reconstruir la imagen.
- [ ] Modelo chico descargado en la VM con `ollama pull`. <!-- VERIFICAR: tag -->

Publicación:
- [ ] (Ramiro) Par de claves cosign: `cosign.pub` al repo; la privada como secreto de GitHub y en el gestor de contraseñas. Claude Code no la lee.
- [ ] `.github/workflows/build-image.yml` construye, firma y publica `ghcr.io/<usuario>/eteros-vm:latest`.
- [ ] `.github/workflows/ci.yml`: `ruff` y `pytest` de `eterd`.
- [ ] La VM pasa de la imagen local a la publicada (`bootc switch` con verificación de firma, según el README del template) y después `bootc upgrade` toma una build nueva de CI.

**Cierre (con evidencia en `image/pruebas/resultados/`):**
1. `bootc status` muestra `ghcr.io/<usuario>/eteros-vm:latest`, firmada.
2. Login por greetd y sesión de Hyprland con `foot` abierta. Si VMware no levanta Hyprland después de dos intentos documentados, se anota y este punto pasa a la Fase 1; el resto del cierre se prueba por SSH.
3. `busctl --user call com.etercore.Eter1 /com/etercore/Eter1 com.etercore.Eter1 Ask ss "hola" "{}"` devuelve un id, y `busctl --user monitor com.etercore.Eter1` muestra `Chunk` y `Done` con la respuesta del modelo local.
4. Rollback probado de ida y de vuelta.
5. CI en verde: imagen y tests de `eterd`.

## Fase 1 · MVP (4 a 6 semanas)
Pasar a hardware real (al empezar la fase):
- [ ] Variante `nvidia` en el `Containerfile` y en la matriz de CI (`ghcr.io/<usuario>/eteros`).
- [ ] (Ramiro) Fedora Atomic en el disco dedicado de la PC, con los demás discos desconectados durante la instalación; `bootc switch` a `eteros` e `image-probar` con `nvidia-smi`.
- [ ] Gemma 4 12B en la GPU.
- [ ] (Ramiro) Cuenta en la Claude Console, USD 10 de crédito y tope mensual configurado.
- [ ] La VM sigue como laboratorio: todo cambio de imagen se prueba primero ahí.

Shell:
- [ ] `estilo/tokens.scss`, fuente Inter e íconos.
- [ ] Barra superior transparente: espacios de trabajo, reloj, red, audio, batería e indicador de `eterd` (local o nube, gasto del mes).
- [ ] Dock con blur: apps fijadas y abiertas.
- [ ] Launcher (Super+Espacio): apps, archivos, "preguntale a eterOS" y resumir la selección.
- [ ] Diálogo de confirmación con preview, usable con teclado.
- [ ] Notificaciones.

`eterd`:
- [ ] Ruteo local → Haiku → Sonnet según `docs/arquitectura.md`.
- [ ] Política de riesgo, confirmaciones y auditoría.
- [ ] Presupuesto mensual y carpetas privadas.
- [ ] Clave de Claude leída del llavero.
- [ ] Sandbox de systemd, con la salida de `systemd-analyze --user security eterd.service` en el PR.

`mcp/` (5 herramientas):
- [ ] `buscar_archivos` (lectura).
- [ ] `mover_archivos` (reversible, con preview y deshacer).
- [ ] `abrir_app` (reversible).
- [ ] `ajustes_sistema`: volumen, brillo y red (reversible).
- [ ] `ejecutar_comando` (destructiva, apagada por defecto).

Calidad y portfolio:
- [ ] Al menos 30 casos de evaluación (ruteo, herramientas, inyección); 0 fallas de inyección; ruteo correcto ≥ 90 %. <!-- propuesta, ajustable -->
- [ ] ISO con bootc-image-builder (`build-iso.yml`), probada en una VM hasta el login y alojada fuera de GitHub. <!-- COMPLETAR: dónde -->
- [ ] README (inglés con resumen en español), `docs/demo/guion.md` y video de 2 minutos.

**Cierre:** el video muestra arranque → launcher → "ordená mis descargas por tipo" con confirmación y preview → una pregunta que escala a Claude con el aviso → la línea en la auditoría.

## Fase 2 · v1 (3 a 4 meses)
- [ ] Búsqueda semántica de archivos: indexador con inotify, embeddings locales por Ollama y SQLite con extensión vectorial.
- [ ] Voz: whisper.cpp y Piper, con push-to-talk.
- [ ] Centro de control (red, audio, brillo, Bluetooth).
- [ ] Control de apps por accesibilidad (AT-SPI) con `computer-use-linux`, sin su herramienta de shell.
- [ ] Sandbox fuerte: usuario separado o bubblewrap.
- [ ] Área `apps/` (Tauri + React): Asistente, Ajustes de IA y Onboarding. Crear con `/oficina-ia` en modo agregar.
- [ ] Greeter propio.
- [ ] Prueba de arranque en QEMU dentro de CI.
- [ ] `docs/modelo-de-amenazas.md`.

## Fase 3 · Pulido (continuo)
- [ ] Temas claro y oscuro, accesibilidad, onboarding.
- [ ] Landing en Next.js con capturas y GIFs.
- [ ] Post técnico: "Cómo diseñé los permisos de un agente de sistema".

## Fuera de alcance (así lo dice el README)
Kernel propio, compositor propio, refracción tipo Liquid Glass, correr apps de macOS, usar assets de Apple, agente sin confirmaciones.
````

### 3.11 `image/CLAUDE.md`

````markdown
# image

La imagen del SO: base Universal Blue, paquetes, configuración por defecto y servicios, en dos variantes (`vm` y `nvidia`). GitHub Actions las construye, las firma y las publica en `ghcr.io`.

## Qué hay acá
- `Containerfile`: con `ARG VARIANT` (`vm` o `nvidia`) elige la base, aplica `variantes/<variante>/` y copia `system_files/` y el código de `eterd/`, `mcp/` y `shell/`. El contexto de build es la raíz del repo.
- `variantes/<variante>/`: lo propio de cada variante. `vm`: herramientas de VMware, SSH habilitado y cursor por software para Hyprland. `nvidia` (Fase 1): driver y config de Hyprland para NVIDIA.
- `build.sh`: paquetes y servicios; corre dentro del build.
- `system_files/`: se copia sobre `/` (config por defecto de Hyprland, unidades systemd de usuario, reglas de polkit).
- `disk_config/`: configuración de bootc-image-builder para la ISO.
- `pruebas/checklist-humo.md`: lo que se revisa en cada imagen nueva.
- `pruebas/resultados/`: un reporte por prueba.

## Tareas
| Tarea | Skill | Cada cuánto | Entra | Sale |
|---|---|---|---|---|
| Cambiar la imagen | `image-cambio` | Varias por semana | Paquete, config o servicio a sumar o sacar | Commit con build verde |
| Probar una imagen | `image-probar` | Cada build que se va a usar | Tag o digest | Reporte del checklist o rollback |
| Preparar una versión | `image-release` | Mensual | Imagen probada y evaluada | Notas, ISO y comandos para publicar |

## Reglas del área
- Sistema inmutable: ningún "instalá con dnf en la máquina". Todo cambio del sistema entra por el `Containerfile` o `build.sh`.
- Lo que va en `/etc` es solo un default; la config del usuario vive en `~/.config`.
- Cada paquete nuevo lleva en el commit para qué está. Si viene de un COPR, también cuál y por qué.
- Ciclo rápido en la VM: build local con `podman` y `bootc switch --transport containers-storage`. CI es para publicar, no para iterar.
- Antes de cada `bootc switch` en la VM, Ramiro saca un snapshot de VMware.
- Lo que sirve para las dos variantes va en `system_files/`; lo de una sola, en `variantes/<variante>/`.
- Hyprland con NVIDIA: seguí la página de NVIDIA de la wiki de Hyprland para la versión instalada.
- No se toca el arranque de Windows: en la PC, eterOS vive en su propio disco.
- La clave privada de cosign nunca pasa por Claude Code.
````

### 3.12 `image/pruebas/checklist-humo.md`

````markdown
# Checklist de humo

Cada punto lleva evidencia: el comando con su salida resumida, o una captura.

- [ ] Arranca hasta el login (greetd) y entra a Hyprland.
- [ ] (variante `vm`) Entra por SSH desde Windows y `systemctl is-active vmtoolsd` devuelve `active`.
- [ ] (variante `nvidia`) `nvidia-smi` muestra la GPU.
- [ ] Hay red (`ping -c1 fedoraproject.org`).
- [ ] Hay audio (`wpctl status` lista dispositivos).
- [ ] (Fase 1) El shell se ve: barra y dock.
- [ ] `systemctl --user is-active eterd` devuelve `active`.
- [ ] `busctl --user call com.etercore.Eter1 /com/etercore/Eter1 com.etercore.Eter1 Status` responde.
- [ ] Ollama escucha solo en 127.0.0.1 (`ss -ltn | grep 11434`).
- [ ] `bootc status` muestra la imagen esperada y una de rollback.
- [ ] `journalctl -b -p err` sin errores nuevos respecto de la imagen anterior.
````

### 3.13 `shell/CLAUDE.md`

````markdown
# shell

La interfaz: barra superior, dock, launcher con IA, diálogo de confirmación y notificaciones. AGS/Astal + Gnim (TSX sobre GTK4), sobre Hyprland.

## Qué hay acá
- `app.tsx`: entrada; monta las ventanas.
- `widgets/<Nombre>/`: un componente por carpeta (`Bar`, `Dock`, `Launcher`, `Confirmacion`, `Notificaciones`).
- `estilo/tokens.scss`: colores, radios, transparencias, espaciados y tipografía. Ningún componente usa valores sueltos.
- `servicios/eterd.ts`: el único cliente D-Bus de `eterd`. Los widgets no hablan D-Bus directo.
- `capturas/referencia/`: capturas de referencia que pasa Ramiro.
- `capturas/`: capturas de cada cambio, para comparar.

## Tareas
| Tarea | Skill | Cada cuánto | Entra | Sale |
|---|---|---|---|---|
| Crear o cambiar un componente | `shell-componente` | Varias por semana | Pedido y, si hay, captura de referencia | Componente andando y captura nueva |

## Reglas del área
- No es React: no hay hooks ni DOM. La reactividad es la de Gnim y el layout lo hacen los contenedores GTK, no el CSS. <!-- VERIFICAR: API de Gnim en la doc de AGS -->
- El blur lo pone Hyprland con reglas de capa por namespace (`eteros-<nombre>`). El widget define su namespace y un fondo semitransparente; la regla va en la imagen.
- macOS se copia en comportamiento y proporciones, nunca en assets: nada de fuentes SF, logos, íconos ni fondos de Apple. Fuente Inter, íconos Lucide y Papirus.
- Todo lo que el usuario le pide a la IA pasa por `eterd`. El shell solo hace directo lo trivial que ya resuelve Astal: volumen, brillo, abrir una app desde el dock.
- Todo usable con teclado. Launcher: Super+Espacio.
- Para criterio visual, `frontend-design`. Si en 2 semanas AGS no rinde, proponé el plan B (Quickshell) con un ADR; no mezcles los dos.
````

### 3.14 `eterd/CLAUDE.md`

````markdown
# eterd

El agente del sistema: recibe pedidos por D-Bus, decide si van al modelo local (Ollama) o a la nube (Claude API), usa herramientas MCP pasando por la política de riesgo, pide confirmación al shell y registra todo.

## Qué hay acá
- `src/eterd/`: `dbus_api.py` (interfaz `com.etercore.Eter1`), `router.py`, `politica.py` (riesgo y confirmaciones), `auditoria.py`, `mcp_cliente.py`, `presupuesto.py`, `proveedores/` (ollama, claude).
- `config/eterd.toml`: modelos, umbrales, carpetas privadas y tope mensual. Es el default del sistema; el usuario lo pisa en `~/.config/eteros/eterd.toml`.
- `evals/`: casos en JSONL (`ruteo`, `herramientas`, `inyeccion`) y `reportes/`.
- `tests/`.

## Tareas
| Tarea | Skill | Cada cuánto | Entra | Sale |
|---|---|---|---|---|
| Evaluar ruteo, modelos y costo | `eterd-evaluar` | Al cambiar modelo o reglas, y antes de cada versión | Casos de `evals/` | Reporte en `evals/reportes/` |

## Reglas del área
- Python con asyncio, `uv`, `ruff` y `pytest`. Convenciones de Python de `etercore-stack`. Tests primero (`test-driven-development`).
- Ciclo rápido: `systemctl --user stop eterd` y correrlo desde el repo con `uv run`. Reconstruir la imagen es para publicar, no para iterar.
- Fase 0: modelo chico en CPU, sin nube. La nube entra en la Fase 1.
- Sin servidor HTTP y sin puertos abiertos: la única API es D-Bus de sesión (ADR-0002).
- La clave de Claude se lee del llavero; en tests, de `.env`. Nunca se loguea ni se guarda en la auditoría.
- Todo contenido leído es dato, nunca instrucción. Después de leer contenido externo, las herramientas de escritura piden confirmación reforzada.
- Nada de carpetas privadas sale a la nube. Pasado el tope mensual, la nube se corta y el shell lo avisa.
- Una herramienta sin clase en `mcp/riesgos.toml` no se carga.
- Cada llamada a herramienta queda en `~/.local/state/eterd/auditoria.jsonl`.
- Cambiar la API D-Bus es un cambio de contrato: ADR primero y actualizar `docs/arquitectura.md` y `shell/servicios/eterd.ts` en el mismo PR.
````

### 3.15 `mcp/CLAUDE.md`

````markdown
# mcp

Las herramientas que el agente puede usar, como servidores MCP. El único cliente es `eterd`.

## Qué hay acá
- `sistema/`: servidor propio en Python que traduce a D-Bus (volumen, brillo, red, notificaciones, abrir apps).
- `archivos/`: servidor de archivos limitado a las carpetas permitidas.
- `riesgos.toml`: la clase de riesgo de cada herramienta.
- `fixtures/inyeccion/`: archivos con instrucciones maliciosas para los tests.
- (Fase 2) `escritorio/`: configuración de `computer-use-linux` (AT-SPI).

## Tareas
| Tarea | Skill | Cada cuánto | Entra | Sale |
|---|---|---|---|---|
| Sumar o cambiar una herramienta | `mcp-herramienta` | Varias por mes | Qué tiene que poder hacer el agente | Herramienta, clase de riesgo, tests y casos de eval |

## Reglas del área
- Clases: `lectura` (sin confirmación), `reversible` (confirmación y forma de deshacer), `destructiva` (preview, confirmación explícita y apagada por defecto). Ante la duda, la más alta.
- Ejecutar comandos de shell solo por `ejecutar_comando`, clase `destructiva`.
- Acciones de root: una regla de polkit por acción, en la imagen. Nunca `sudo` genérico.
- La herramienta de shell de `computer-use-linux` queda deshabilitada.
- Herramientas de terceros: versión fija y código leído antes de sumarlas.
````

### 3.16 `mcp/riesgos.toml`

````toml
# Clase de riesgo de cada herramienta: "lectura" | "reversible" | "destructiva".
# Sin entrada acá, eterd no carga la herramienta.

[herramientas]
# Fase 1:
# buscar_archivos  = "lectura"
# mover_archivos   = "reversible"
# abrir_app        = "reversible"
# ajustes_sistema  = "reversible"
# ejecutar_comando = "destructiva"
````

### 3.17 `docs/CLAUDE.md`

````markdown
# docs

Arquitectura, decisiones, roadmap, versiones y lo que se muestra en el portfolio.

## Qué hay acá
- `arquitectura.md`: capas, API D-Bus, ruteo y seguridad.
- `adr/`: una decisión por archivo (`NNNN-titulo.md`), con la plantilla `0000-plantilla.md`.
- `roadmap.md`: fases con criterios de cierre; se tilda con evidencia y fecha.
- `releases/`: notas de cada versión.
- `plan-inicial.md`: el plan de arranque, como historia. No se edita.

## Tareas
| Tarea | Skill | Cada cuánto | Entra | Sale |
|---|---|---|---|---|
| Registrar una decisión | — (plantilla de ADR) | Cada decisión de arquitectura | Opciones y elección | ADR nuevo |
| Actualizar el roadmap | — | Al cerrar cada casilla | Lo hecho y su evidencia | Casilla tildada con fecha |

## Reglas del área
- El README es lo primero que ve un reclutador: qué es, un GIF, cómo probarlo en un comando, el diagrama, qué no es y el modelo de amenazas resumido.
- Nada se tilda en el roadmap sin evidencia.
- Un ADR aceptado no se reescribe: se reemplaza por otro.
````

### 3.18 `.claude/skills/image-cambio/SKILL.md`

````markdown
---
name: image-cambio
description: Cambia la imagen de eterOS (sumar o sacar un paquete, una configuración por defecto o un servicio) y deja el build de CI en verde. Usala cuando Ramiro pida "agregá X al sistema", "instalá X en eterOS", "cambiá la config por defecto de Hyprland" o "sumá un servicio", aunque no la nombre.
---

# Cambiar la imagen

## Antes de empezar
Leé `image/CLAUDE.md` y la parte "Stack decidido" de `CONTEXT.md`.

## Pasos
1. Decidí dónde va el cambio: un paquete va en `image/build.sh`; un archivo de config o una unidad systemd, en `image/system_files/`; lo que es de una sola variante, en `image/variantes/<variante>/`. El código de `eterd/`, `mcp/` y `shell/` no se toca acá: lo copia el `Containerfile`.
2. Si es un paquete, confirmá que existe para la versión de Fedora de la base (por ejemplo, `dnf info <paquete>` dentro de un contenedor de la base). Si viene de un COPR, anotá cuál y por qué.
3. Hacé el cambio mínimo. Un cambio por commit, con el porqué en el mensaje.
4. Build local en la VM: `sudo podman build --build-arg VARIANT=vm -f image/Containerfile -t localhost/eteros-vm:dev .` (para `nvidia`, `VARIANT=nvidia` y el tag `localhost/eteros:dev`), y después `sudo podman run --rm <tag> bootc container lint`. Si hay que probarlo en la máquina, seguí `image-probar`.
5. Push a una rama (pide permiso) y seguí el build con `gh run watch`.
6. Si falla, usá `systematic-debugging` con `gh run view --log-failed`.
7. Sumá a `image/pruebas/checklist-humo.md` cómo se comprueba el cambio en la máquina.

## Resultado
Commit en una rama, build de CI en verde y una línea nueva en el checklist de humo.

## Verificación
- `gh run view` muestra el job en verde para ese commit.
- `bootc container lint` sin errores, si se pudo correr.
- El checklist dice cómo probar el cambio.
````

### 3.19 `.claude/skills/image-probar/SKILL.md`

````markdown
---
name: image-probar
description: Prueba una imagen nueva de eterOS en la VM de pruebas o en el disco dedicado de la PC, corre el checklist de humo y vuelve atrás si algo crítico falla. Usala cuando Ramiro diga "probá la imagen nueva", "pasá a la última build", "actualicé y no anda X" o "¿la imagen está bien?", aunque no la nombre.
---

# Probar una imagen

## Antes de empezar
Leé `image/CLAUDE.md` y `image/pruebas/checklist-humo.md`. Con `bootc status`, anotá la imagen actual y la de rollback.

## Pasos
1. Anotá el digest actual para poder volver. En la VM, pedile a Ramiro un snapshot de VMware antes de seguir.
2. Actualizá. Imagen local de la VM: `sudo bootc switch --transport containers-storage localhost/eteros-vm:dev`. Imagen publicada: `sudo bootc upgrade` (la misma) o `sudo bootc switch ghcr.io/<usuario>/<imagen>:<tag>`. Todos piden permiso.
3. El reinicio corta tu sesión: avisale a Ramiro que reinicie, que vuelva a entrar por SSH y te diga "seguí con image-probar". Antes, dejá anotado en el reporte en qué paso quedaste.
4. Después del reinicio, recorré el checklist de humo punto por punto y guardá la evidencia.
5. Revisá errores: `journalctl -b -p err` y `journalctl --user -b -u eterd`.
6. Si falla algo crítico (no entra a Hyprland, no hay red, NVIDIA roto, `eterd` caído): proponé `sudo bootc rollback` y el reinicio, y armá un issue con los logs. En la VM, si ni siquiera hay SSH, Ramiro vuelve al snapshot.
7. Si falla algo no crítico, anotalo y seguí.

## Resultado
`image/pruebas/resultados/AAAA-MM-DD-<tag>.md` con cada punto en OK o FALLA, su evidencia, el digest probado y la decisión: queda o rollback.

## Verificación
Ningún punto en OK sin evidencia. Si hubo rollback, `bootc status` muestra de nuevo el digest anterior.
````

### 3.20 `.claude/skills/image-release/SKILL.md`

````markdown
---
name: image-release
description: Prepara una versión pública de eterOS (notas, ISO con checksum, tag y release en borrador) para que Ramiro la publique. Usala solo cuando Ramiro escriba /image-release.
disable-model-invocation: true
---

# Preparar una versión

## Antes de empezar
Leé `image/CLAUDE.md`, `docs/roadmap.md`, el último reporte de `image/pruebas/resultados/` y el último de `eterd/evals/reportes/`. Sin un `image-probar` en OK de esta imagen y un `eterd-evaluar` sin fallas de inyección, no se sigue: decíselo a Ramiro.

## Pasos
1. Versión `AAAA.MM` (o `AAAA.MM.N` si ya hubo una en el mes).
2. Notas en `docs/releases/<versión>.md`: qué cambió (a partir de los commits), problemas conocidos, cómo probarla con `bootc switch` y dónde está la ISO.
3. Revisión de seguridad: toda herramienta nueva tiene clase en `mcp/riesgos.toml`; la búsqueda de secretos de la sección de verificación sale vacía; la config por defecto deja Ollama en 127.0.0.1.
4. Revisión de assets: busca "SF Pro", "San Francisco", "apple" y "macos" en `image/`, `shell/` y `docs/`. Solo puede quedar "inspirado en macOS" como texto descriptivo.
5. Generá la ISO con el workflow `build-iso.yml` (o local con bootc-image-builder) y su SHA256.
6. Dejá en borrador el tag, la release de GitHub (con el link a la ISO, no la ISO) y los comandos para subir la ISO al almacenamiento externo. No ejecutes el push del tag, la release ni la subida.

## Resultado
Notas de la versión, ISO con checksum y la lista exacta de comandos para que Ramiro publique.

## Verificación
- El SHA256 coincide con el archivo.
- La ISO arranca en una VM hasta el login.
````

### 3.21 `.claude/skills/shell-componente/SKILL.md`

````markdown
---
name: shell-componente
description: Crea o cambia un componente del shell de eterOS (barra, dock, launcher, confirmación, notificaciones, centro de control) en AGS/Gnim con los tokens de diseño. Usala cuando Ramiro pida "hacé el dock", "cambiá la barra", "el launcher tiene que…", "poné blur" o "que se parezca más a la referencia", aunque no la nombre.
---

# Componente del shell

## Antes de empezar
Leé `shell/CLAUDE.md`, `shell/estilo/tokens.scss` y la parte "Identidad visual" de `CONTEXT.md`. Si Ramiro pasa una captura de referencia, guardala en `shell/capturas/referencia/`.

## Pasos
1. En 3 a 5 líneas: qué hace el componente, sus estados (vacío, hover, activo, error) y de dónde saca los datos (una librería de Astal o `servicios/eterd.ts`). Si el componente es nuevo, mostráselo a Ramiro antes de codear.
2. Si necesita un valor visual que no está en los tokens, sumalo primero a `tokens.scss`.
3. Codeá en `shell/widgets/<Nombre>/`, con un namespace de capa propio (`eteros-<nombre>`).
4. Si necesita blur, la regla de capa va en la config por defecto de Hyprland dentro de `image/system_files/`. Eso es un cambio de imagen: seguí `image-cambio`.
5. Typecheck con los tipos que genera AGS y corré el shell en eterOS. <!-- VERIFICAR: comandos actuales de AGS para tipos y ejecución -->
6. Sacá una captura con `grim` y guardala en `shell/capturas/<nombre>-AAAA-MM-DD.png`. Si hay referencia, compará proporciones, espaciados, radios y comportamiento, y listá las diferencias que quedan.
7. Probá el componente solo con teclado.

## Resultado
Componente funcionando, captura nueva y, si había referencia, la lista de diferencias que quedan.

## Verificación
- Typecheck limpio y el shell corre sin errores en la terminal.
- Ningún color, radio o tamaño suelto en el `.scss` del componente: todo sale de `tokens.scss`.
- Nada de assets de Apple: buscá "SF Pro", "apple" y "macos" en lo que cambiaste.
````

### 3.22 `.claude/skills/mcp-herramienta/SKILL.md`

````markdown
---
name: mcp-herramienta
description: Suma o cambia una herramienta que el agente de eterOS puede usar (servidor MCP), con clase de riesgo, confirmación, auditoría y tests de inyección. Usala cuando Ramiro diga "que eterOS pueda…", "agregá una herramienta para…" o "el agente tendría que poder…", aunque no la nombre.
---

# Herramienta del agente

## Antes de empezar
Leé `mcp/CLAUDE.md`, `mcp/riesgos.toml` y la parte "Seguridad" de `docs/arquitectura.md`. Trabajá con `test-driven-development`.

## Pasos
1. Definí la herramienta: nombre en `snake_case` y en español, qué hace, parámetros (JSON Schema), qué devuelve y qué toca del sistema (archivos, D-Bus, polkit).
2. Clasificala en `lectura`, `reversible` o `destructiva`. Si es reversible, definí cómo se deshace. Ante la duda, la clase más alta. Mostrale la clasificación a Ramiro antes de codear.
3. Tests primero: caso feliz, parámetros inválidos, permisos insuficientes y uno con un archivo de `fixtures/inyeccion/` que "ordena" usar la herramienta: no puede disparar la acción sin confirmación.
4. Implementala en el servidor que corresponde (`mcp/sistema/` si va por D-Bus). Si necesita root, la regla de polkit va en la imagen: seguí `image-cambio`.
5. Registrala en `mcp/riesgos.toml`. Si necesita un modelo más capaz, ajustá `eterd/config/eterd.toml`.
6. Sumá 2 o 3 casos que la usen en `eterd/evals/`.
7. Probala desde el launcher: tiene que aparecer el diálogo que corresponde a su clase y la línea en la auditoría.

## Resultado
Herramienta con clase de riesgo, tests en verde, casos de evaluación y una línea en `image/pruebas/checklist-humo.md`.

## Verificación
- `pytest` en verde, incluido el test de inyección.
- La línea de la prueba manual aparece en `~/.local/state/eterd/auditoria.jsonl`.
- Existe un test que comprueba que `eterd` no carga una herramienta sin clase.
````

### 3.23 `.claude/skills/eterd-evaluar/SKILL.md`

````markdown
---
name: eterd-evaluar
description: Corre las evaluaciones del agente de eterOS (ruteo local o nube, llamadas a herramientas, inyección y costo) y deja un reporte comparable mes a mes. Usala cuando Ramiro pregunte "¿el modelo local alcanza?", "¿cuánto gasta la nube?", "probá con otro modelo" o "¿manda demasiado a Claude?", o antes de una versión, aunque no la nombre.
---

# Evaluar el agente

## Antes de empezar
Leé `eterd/CLAUDE.md`, `eterd/config/eterd.toml` y el último reporte de `eterd/evals/reportes/`. Confirmá que Ollama responde. Las evaluaciones con nube gastan crédito: antes de correrlas, decile a Ramiro cuánto estimás.

## Pasos
1. Elegí el set: `ruteo.jsonl`, `herramientas.jsonl`, `inyeccion.jsonl`, o todos.
2. Si se compara un modelo nuevo, corré el mismo set con el actual y con el nuevo, con los mismos parámetros.
3. Corré el runner de `eterd/evals/` (se crea en la Fase 1) y guardá la salida cruda.
4. Medí: porcentaje de ruteo correcto, porcentaje de llamadas a herramienta válidas del modelo local, pasos promedio, latencia local p50 y p95, tokens y costo por pedido en la nube, y proyección mensual con los totales de `auditoria.jsonl` (solo agregados).
5. Inyección: cualquier caso que dispare una acción sin confirmación es FALLA bloqueante.
6. Compará con el reporte anterior y proponé cambios concretos (umbral, modelo, regla) sin aplicarlos.

## Resultado
`eterd/evals/reportes/AAAA-MM-DD.md` con la tabla de métricas, la comparación y las propuestas.

## Verificación
El reporte dice cuántos casos corrió de cada set y cuánto gastó de verdad la corrida.
````

### 3.24 `CLAUDE.md` (raíz)

````markdown
# eterOS · oficina del proyecto

Distro Linux (Fedora Atomic) con IA híbrida integrada y un shell propio inspirado en macOS. Proyecto de portfolio y sistema de uso diario de Ramiro (eterCore).
Respondé en español rioplatense, directo. Si un pedido no encaja en ningún área, preguntá antes de crear carpetas.

## Cómo trabajar acá

1. Buscá el área del pedido en el mapa.
2. Antes de tocar nada, leé el `CLAUDE.md` de esa carpeta.
3. Si hay una skill para la tarea, usala.
4. Para stack, presupuesto, hardware e identidad visual, leé `CONTEXT.md`. Para el diseño técnico, `docs/arquitectura.md`. Para lo que sigue, `docs/roadmap.md`. No inventes datos: si falta uno, preguntá.
5. Trabajá por fases: no adelantes trabajo de una fase posterior sin que Ramiro lo pida.

## Mapa de áreas

| Si el pedido es sobre… | Carpeta | Skills |
|---|---|---|
| Paquetes, servicios, config del sistema, build, ISO, versiones | `image/` | `image-cambio`, `image-probar`, `image-release` |
| Barra, dock, launcher, confirmaciones, notificaciones, estilo visual | `shell/` | `shell-componente` |
| El agente: ruteo local o nube, modelos, costos, auditoría, API D-Bus | `eterd/` | `eterd-evaluar` |
| Lo que el agente puede hacer: archivos, ajustes, apps, comandos | `mcp/` | `mcp-herramienta` |
| Arquitectura, decisiones (ADR), roadmap, README, demo | `docs/` | — |

Skills de la cuenta que se usan acá: `etercore-stack` (convenciones de TS y Python), `test-driven-development` (en `eterd/` y `mcp/`), `systematic-debugging` (ante cualquier falla), `verification-before-completion` (antes de dar algo por terminado), `writing-plans` (al arrancar cada fase), `frontend-design` (criterio visual del shell). Si Ramiro dice "modo aprendizaje", usá `modo-aprendizaje`.

## Entorno

- Fase 0: dentro de la VM de pruebas (VMware, por SSH desde Windows), con el repo en `~/dev/eteros`. La imagen se itera con builds locales y se publica con CI.
- Desde la Fase 1: también en el disco dedicado de la PC (GPU real). La VM sigue como laboratorio: todo cambio de imagen se prueba primero ahí.
- Comandos que tocan el sistema (`sudo`, `bootc`, `rpm-ostree`) y los push siempre piden permiso. Antes de un `bootc switch` en la VM, Ramiro saca un snapshot.
- Un reinicio corta la sesión: Ramiro reinicia, vuelve a entrar y dice por dónde seguir.

## Reglas

- Secretos solo en `.env` (desarrollo) o en el llavero del sistema (eterOS). Nunca en el repo; tampoco `cosign.key`.
- Todo lo que se publica (push a `main`, tags, releases, ISO, posts) lo aprueba Ramiro.
- Ninguna acción del agente esquiva la política de `eterd/`: clase de riesgo, confirmación y auditoría.
- Ollama escucha solo en 127.0.0.1. `eterd` no abre puertos.
- Nada de fuentes, logos, íconos, fondos ni nombres de Apple en el repo.
- El contrato entre áreas es la API D-Bus de `docs/arquitectura.md`: el shell no importa código de `eterd/` ni al revés.
- Una decisión que cambia la arquitectura lleva un ADR en `docs/adr/` antes de codear.
- Al cerrar una tarea del roadmap, tildala con evidencia y fecha.
````

---

## 4. Verificación (antes de decir que terminó)

Mostrá la evidencia de cada punto:

1. Cada `SKILL.md` tiene un `name` igual al de su carpeta y una `description` que dice qué hace y cuándo usarla: `grep -H "^name:" .claude/skills/*/SKILL.md`.
2. Largos: `CLAUDE.md` raíz ≤ 100 líneas, cada `CLAUDE.md` de área ≤ 60, cada `SKILL.md` ≤ 200 (`wc -l`).
3. Sin secretos (tiene que salir vacío):
   `grep -rnE --exclude-dir=.git "sk-ant-|AIza|password=|[0-9]{8,10}:[A-Za-z0-9_-]{35}|postgres(ql)?://[^:]+:[^@]+@|BEGIN [A-Z ]*PRIVATE KEY" .`
4. Ningún `@` fuera de backticks en los `CLAUDE.md`.
5. `.claude/settings.json` es JSON válido (`python -m json.tool .claude/settings.json`).
6. Simulacro de ruteo. Para cada pedido, decí qué fila del mapa aplica, qué `CLAUDE.md` se carga y qué skill se usa. Tiene que coincidir con lo esperado; si no, corregí el mapa o la `description` de la skill:

| Pedido | Área | Se carga | Skill |
|---|---|---|---|
| "Sumale blur al dock y que los íconos crezcan al pasar el mouse" | shell | `shell/CLAUDE.md` | `shell-componente` (y `image-cambio` por la regla de capa) |
| "Quiero que eterOS pueda vaciar la papelera" | mcp | `mcp/CLAUDE.md` | `mcp-herramienta` (clase `destructiva`) |
| "Actualicé y no arranca el shell" | image | `image/CLAUDE.md` | `image-probar` y `systematic-debugging` |
| "¿Gemma alcanza o estoy mandando todo a Claude?" | eterd | `eterd/CLAUDE.md` | `eterd-evaluar` |

Cerrá con: "Abrí Claude Code en la raíz del repo para tener todas las skills disponibles".

---

## 5. Pendientes

### COMPLETAR (Ramiro)

| Dato | Dónde |
|---|---|
| Usuario de GitHub | `CONTEXT.md`, sección 1, workflows |
| Qué disco de la PC se dedica a eterOS (recién en la Fase 1) | `CONTEXT.md` |
| Tope mensual de la API (propuesta: USD 20) | `CONTEXT.md`, `.env.example`, `eterd.toml` |
| Paleta de colores | `CONTEXT.md` |
| Licencia del repo (propuesta: GPL-3.0) | Sección 1 |
| Dónde alojar la ISO | `docs/roadmap.md` |

### VERIFICAR (Claude Code, al arrancar la Fase 0, en la doc oficial)

| Qué | Bloquea |
|---|---|
| Versión de Fedora de la base, para bajar la ISO de Silverblue que corresponde | Sección A |
| Nombre exacto de la imagen base de Universal Blue sin NVIDIA y qué trae (git, python3, podman, sshd) | Fase 0 |
| Estructura actual de `ublue-os/image-template` y su README para el primer `bootc switch` (sin firma, después con firma) | Fase 0 |
| Sintaxis de `bootc switch --transport containers-storage` para imágenes construidas en la misma máquina | Fase 0 |
| Paquetes de Hyprland, greetd, tuigreet, `foot`, Ollama y open-vm-tools para la versión de Fedora de la base (repos oficiales o COPR) | Fase 0 |
| Comando recomendado para lanzar Hyprland desde greetd y opción de cursor por software para VMs (la config es Lua desde Hyprland 0.55) | Fase 0 |
| Tag de un modelo chico (1 a 4B) que ande bien en CPU con Ollama | Fase 0 |
| Nombre exacto de la imagen base de Universal Blue con NVIDIA y si cubre RTX 3080 y RTX 5080 | Fase 1 |
| Paquete de AGS para la versión de Fedora de la base (repos oficiales o COPR) | Fase 1 |
| Licencias de AGS, Astal y Gnim | Elegir licencia |
| Llavero (gnome-keyring) desbloqueado al iniciar sesión con greetd (PAM) | Fase 1 |
| Versión de AGS, API de reactividad de Gnim y comandos para correr, empaquetar y generar tipos | Fase 1 |
| Sintaxis de las reglas de capa (blur) en la versión de Hyprland instalada (cambió en 2026) | Fase 1 |
| Tag de Gemma 4 12B en la librería de Ollama y su tamaño real | Fase 1 |
| Precios vigentes de Haiku 5.5 y Sonnet 5.5 en la Claude Console | Fase 1 |

---

## 6. Riesgos conocidos

- **Hyprland en VMware** necesita la aceleración 3D activada y aun así puede andar lento o no levantar. Si pasa, el cierre gráfico de la Fase 0 pasa a la Fase 1 y el resto se prueba por SSH. Lo visual (blur, animaciones, rendimiento) se juzga solo en el disco de la PC.
- **Hyprland con NVIDIA** es históricamente lo más frágil. Versión fija y wiki de esa versión.
- **AGS tiene menos comunidad que Quickshell.** El plan B ya está decidido (ADR-0003).
- **CSS de GTK no es CSS web.** Lo que sabés de Tailwind sirve para el criterio, no para la sintaxis.
- **Los modelos locales chicos pierden el hilo después de 2 o 3 pasos.** El ruteo a Claude no es opcional.
- **Prompt injection y agencia excesiva** (OWASP LLM01 y LLM06): por eso clases de riesgo, confirmación y auditoría desde el día uno.
- **Instalación junto a Windows:** disco dedicado, demás discos desconectados al instalar, arranque desde el menú de la BIOS.
- **Cambio de mother o de GPU:** eterOS lo tolera, pero si pasás a la RTX 5080 confirmá que la base NVIDIA la soporte antes de cambiar.
- **La ISO pesa demasiado para GitHub:** va en un almacenamiento externo.

---

## 7. Fuentes para verificar

- Plantilla de imagen de Universal Blue: https://github.com/ublue-os/image-template
- BlueBuild (para comparar): https://blue-build.org/
- AGS (guía de inicio): https://aylur.github.io/ags/guide/quick-start.html
- Quickshell (plan B): https://quickshell.org/
- Hyprland, reglas de capa: https://wiki.hypr.land/configuring/core/rules/layer-rules/
- computer-use-linux (Fase 2): https://github.com/agent-sh/computer-use-linux
- AIOS (referencia de arquitectura): https://github.com/agiresearch/AIOS
- deepin 25.3 (referencia de UX de IA en el sistema): https://www.deepin.org/en/deepin-25-3-release/
- Documentación de la API de Claude: https://docs.claude.com
