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
