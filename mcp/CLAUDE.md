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
