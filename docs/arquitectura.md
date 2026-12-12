# Arquitectura de eterOS

## Capas

```
[Shell (AGS): barra superior · Espacios · barra de eterAI · Apps · confirmación · notificaciones]
        │  D-Bus de sesión: com.etercore.Eter1
[eterd: servicio systemd de usuario, Python]
   ├─ Router: Ollama (127.0.0.1) ⇄ Claude API
   ├─ Política: clase de riesgo → confirmación → auditoría
   ├─ Cliente MCP → mcp/sistema · mcp/archivos · (Fase 2) escritorio por AT-SPI
   └─ Presupuesto mensual y carpetas privadas
[Imagen: Fedora Atomic (bootc) + Hyprland + NVIDIA, firmada en CI]
```

El shell no importa código de `eterd/` ni al revés: el único contrato es la API D-Bus. Cualquier cliente futuro (apps Tauri, un bot) habla con `eterd` por el mismo camino.

En la interfaz, el asistente se llama eterAI: es la cara de `eterd` para el usuario.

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
| señal | `Error(s id, s mensaje)` | El pedido falló o se canceló; el mensaje se puede mostrar al usuario |

En la Fase 0 existen `Ask`, `Cancel`, `Status`, `Chunk`, `Done` y `Error`. `Confirm`, `ConfirmationRequested` y `CloudNotice` llegan en la Fase 1.

Errores de los métodos: `com.etercore.Eter1.Error.ArgumentoInvalido` (texto vacío o demasiado largo, contexto que no es un objeto JSON) y `com.etercore.Eter1.Error.Ocupado` (demasiados pedidos en curso). El contexto admite `seleccion`, que viaja al modelo delimitado como dato, nunca como instrucción.

Una confirmación sin respuesta en 60 segundos cuenta como rechazo.

## Ruteo (MVP)

1. **Siempre local:** clasificar la intención, autocompletar la barra de eterAI, resumir texto seleccionado, búsqueda de archivos, comandos simples de sistema y todo lo que toque carpetas privadas.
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
