# eterOS · oficina del proyecto

Distro Linux (Fedora Atomic) con IA híbrida integrada y un shell propio, cálido y editorial. Proyecto de portfolio y sistema de uso diario de Ramiro (eterCore).
Respondé en español rioplatense, directo. Si un pedido no encaja en ningún área, preguntá antes de crear carpetas.

## Cómo trabajar acá

1. Buscá el área del pedido en el mapa.
2. Antes de tocar nada, leé el `CLAUDE.md` de esa carpeta.
3. Si hay una skill para la tarea, usala.
4. Para stack, presupuesto, hardware e identidad visual, leé `CONTEXT.md`. Para el diseño de la interfaz, `shell/capturas/referencia/README.md`. Para el diseño técnico, `docs/arquitectura.md`. Para lo que sigue, `docs/roadmap.md`. No inventes datos: si falta uno, preguntá.
5. Trabajá por fases: no adelantes trabajo de una fase posterior sin que Ramiro lo pida.

## Mapa de áreas

| Si el pedido es sobre… | Carpeta | Skills |
|---|---|---|
| Paquetes, servicios, config del sistema, build, ISO, versiones | `image/` | `image-cambio`, `image-probar`, `image-release` |
| Barra superior, Espacios, barra de eterAI, Apps, confirmaciones, notificaciones, estilo visual | `shell/` | `shell-componente` |
| El agente: ruteo local o nube, modelos, costos, auditoría, API D-Bus | `eterd/` | `eterd-evaluar` |
| Lo que el agente puede hacer: archivos, ajustes, apps, comandos | `mcp/` | `mcp-herramienta` |
| Arquitectura, decisiones (ADR), roadmap, README, demo | `docs/` | — |

Skills de la cuenta que se usan acá: `etercore-stack` (convenciones de TS y Python), `test-driven-development` (en `eterd/` y `mcp/`), `systematic-debugging` (ante cualquier falla), `verification-before-completion` (antes de dar algo por terminado), `writing-plans` (al arrancar cada fase), `frontend-design` (criterio visual del shell). Si Ramiro dice "modo aprendizaje", usá `modo-aprendizaje`.

## Entorno

- Fase 0: dentro de la VM de pruebas (VirtualBox, por SSH desde Windows), con el repo en `~/dev/eteros`. La imagen se construye y se prueba ahí mismo (`docs/fase-0-vm.md`); el CI solo corre los tests de `eterd` (ADR-0004).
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
