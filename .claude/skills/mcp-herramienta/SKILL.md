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
7. Probala desde la barra de eterAI: tiene que aparecer el diálogo que corresponde a su clase y la línea en la auditoría.

## Resultado
Herramienta con clase de riesgo, tests en verde, casos de evaluación y una línea en `image/pruebas/checklist-humo.md`.

## Verificación
- `pytest` en verde, incluido el test de inyección.
- La línea de la prueba manual aparece en `~/.local/state/eterd/auditoria.jsonl`.
- Existe un test que comprueba que `eterd` no carga una herramienta sin clase.
