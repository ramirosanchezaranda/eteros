# eterd

El agente del sistema: recibe pedidos por D-Bus, decide si van al modelo local (Ollama) o a la nube (Claude API), usa herramientas MCP pasando por la política de riesgo, pide confirmación al shell y registra todo.

## Qué hay acá
- `src/eterd/` (Fase 0): `dbus_api.py` (interfaz `com.etercore.Eter1`), `servicio.py` (entrada `eterd`), `cli.py` (comando `eteros`), `bus.py` (conexión al bus de sesión), `config.py`, `proveedores/ollama.py`.
- Llegan en la Fase 1: `router.py`, `politica.py` (riesgo y confirmaciones), `auditoria.py`, `mcp_cliente.py`, `presupuesto.py`, `proveedores/claude.py`.
- `config/eterd.toml`: default del sistema (la imagen lo instala en `/usr/share/eteros/eterd.toml`); el usuario lo pisa en `~/.config/eteros/eterd.toml`. Capas: `config.py`.
- `evals/` (Fase 1): casos en JSONL (`ruteo`, `herramientas`, `inyeccion`) y `reportes/`.
- `tests/`: cada test levanta su propio bus de D-Bus privado (`dbus-daemon`); no toca el del sistema. Correr con `uv run pytest`.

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
