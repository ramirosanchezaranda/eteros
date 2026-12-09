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
