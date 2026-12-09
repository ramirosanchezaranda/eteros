---
name: image-cambio
description: Cambia la imagen de eterOS (sumar o sacar un paquete, una configuración por defecto o un servicio) y deja la build funcionando. Usala cuando Ramiro pida "agregá X al sistema", "instalá X en eterOS", "cambiá la config por defecto de Hyprland" o "sumá un servicio", aunque no la nombre.
---

# Cambiar la imagen

## Antes de empezar
Leé `image/CLAUDE.md` y la parte "Stack decidido" de `CONTEXT.md`.

## Pasos
1. Decidí dónde va el cambio: un paquete va en `image/paquetes.txt` (o en `image/variantes/<variante>/paquetes.txt` si es de una sola variante), con su porqué en el comentario; un archivo de config o una unidad systemd, en `image/system_files/`; habilitar un servicio, en `image/build.sh` (o en el `post.sh` de la variante). El código de `eterd/`, `mcp/` y `shell/` no se toca acá: lo copia el build.
2. Si es un paquete, confirmá que existe para la versión de Fedora de la base (por ejemplo, `sudo podman run --rm ghcr.io/ublue-os/base-main:44 dnf info <paquete>`). Si viene de un COPR, anotá cuál y por qué, y que el COPR no quede habilitado en la imagen.
3. Hacé el cambio mínimo. Un cambio por commit, con el porqué en el mensaje.
4. Chequeo rápido: `bash -n` sobre los scripts que tocaste.
5. Build local en la VM: `sudo podman build --build-arg VARIANT=vm -f image/Containerfile -t localhost/eteros-vm:dev .` (para `nvidia`, `VARIANT=nvidia` y el tag `localhost/eteros:dev`). El `Containerfile` ya corre `bootc container lint` al final.
6. Si falla, usá `systematic-debugging` con las últimas líneas de la build.
7. Sumá a `image/pruebas/checklist-humo.md` (y a `image/pruebas/humo.sh` si se puede automatizar) cómo se comprueba el cambio en la máquina. Para probarlo, seguí `image-probar`.
8. Commit en una rama. El push pide permiso; el CI corre los tests de `eterd` y la sintaxis de los scripts.

## Resultado
Commit en una rama, build local terminada con `==> Listo` y el lint sin errores, y el checklist de humo actualizado.

## Verificación
- La build local terminó sin errores (mostrá las últimas líneas).
- `bash -n` sin errores en los scripts tocados.
- El checklist dice cómo probar el cambio.
