# docs

Arquitectura, decisiones, roadmap, versiones y lo que se muestra en el portfolio.

## Qué hay acá
- `arquitectura.md`: capas, API D-Bus, ruteo y seguridad.
- `adr/`: una decisión por archivo (`NNNN-titulo.md`), con la plantilla `0000-plantilla.md`.
- `roadmap.md`: fases con criterios de cierre; se tilda con evidencia y fecha.
- `fase-0-vm.md`: guía paso a paso para armar la VM, construir la imagen y probarla.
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
