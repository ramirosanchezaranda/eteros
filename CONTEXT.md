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
- Repo: `github.com/ramirosanchezaranda/eteros` (público).
- Imagen: Containerfile al estilo de `ublue-os/image-template`, base `ghcr.io/ublue-os/base-main:44` (Fedora 44), en variantes del mismo archivo: `vm` (Fase 0, sin NVIDIA, con VMware y SSH) y `nvidia` (desde la Fase 1). En la Fase 0 se construye en la VM; publicarla firmada en `ghcr.io/ramirosanchezaranda/` es opcional (ADR-0004).
- Compositor: Hyprland 0.55 o más nuevo (config en Lua), desde el COPR `nett00n/hyprland`: Fedora 43 y 44 no lo traen. Login: greetd con tuigreet. Terminal: `foot`.
- Shell: AGS/Astal + Gnim (TypeScript/JSX sobre GTK4). No es React: son widgets GTK con CSS de GTK.
- Agente: `eterd`, servicio systemd de usuario en Python (asyncio, `uv`, `ruff`, `pytest`). Única API: D-Bus de sesión `com.etercore.Eter1`. Sin servidor HTTP.
- IA local: Ollama del paquete de Fedora, como `eteros-ollama.service`, escuchando solo en 127.0.0.1. Fase 0 (VM, CPU): `qwen3:1.7b`, con el "pensamiento" apagado. Fase 1 (PC, GPU): Gemma 4 12B. <!-- VERIFICAR: tag de Gemma 4 12B al empezar la Fase 1 -->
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
