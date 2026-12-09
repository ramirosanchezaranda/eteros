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
