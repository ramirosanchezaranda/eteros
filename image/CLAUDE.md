# image

La imagen del SO: base Universal Blue, paquetes, configuración por defecto y servicios, en variantes (`vm` en la Fase 0; `nvidia` desde la Fase 1). En la Fase 0 se construye en la VM con `podman`; publicarla con GitHub Actions es opcional y queda para más adelante (ADR-0004).

## Qué hay acá
- `Containerfile`: parte de `BASE_IMAGE` (por defecto `ghcr.io/ublue-os/base-main:44`), corre `build.sh` con `ARG VARIANT` y termina con `bootc container lint`. El contexto de build es la raíz del repo.
- `build.sh`: agrega el COPR de Hyprland, instala paquetes, copia archivos, instala `eterd` en `/usr/lib/eterd/venv`, habilita servicios y aplica la variante.
- `paquetes.txt`: paquetes de todas las variantes, uno por línea, con su porqué.
- `variantes/<variante>/`: `paquetes.txt`, `post.sh` (servicios propios) y `system_files/`. `vm`: guest additions de VirtualBox (y open-vm-tools para VMware), SSH y cursor por software.
- `system_files/`: se copia sobre `/`. Config de Hyprland (`/usr/share/eteros/hypr/`), login (`/etc/greetd/`), `eteros-sesion`, `eteros-ollama.service`, `eterd.service` y la activación D-Bus.
- `pruebas/checklist-humo.md`: lo que se revisa en cada imagen nueva.
- `pruebas/resultados/`: un reporte por prueba.

## Tareas
| Tarea | Skill | Cada cuánto | Entra | Sale |
|---|---|---|---|---|
| Cambiar la imagen | `image-cambio` | Varias por semana | Paquete, config o servicio a sumar o sacar | Commit con build local OK |
| Probar una imagen | `image-probar` | Cada build que se va a usar | Tag o digest | Reporte del checklist o rollback |
| Preparar una versión | `image-release` | Mensual | Imagen probada y evaluada | Notas, ISO y comandos para publicar |

## Reglas del área
- Sistema inmutable: ningún "instalá con dnf en la máquina". Todo cambio del sistema entra por `build.sh`, `paquetes.txt` o `system_files/`.
- Lo que va en `/etc` es solo un default; la config del usuario vive en `~/.config`.
- Cada paquete nuevo lleva su porqué en `paquetes.txt` y en el commit. Si viene de un COPR, también cuál y por qué; el COPR no queda habilitado en la imagen final.
- Usuarios de sistema: con `sysusers.d` o `DynamicUser=`, nunca con `useradd` en el build.
- Ciclo en la VM: `sudo podman build` y `sudo bootc switch --transport containers-storage` (ver `docs/fase-0-vm.md`).
- Antes de cada `bootc switch` en la VM, Ramiro saca una instantánea de VirtualBox.
- Lo que sirve para todas las variantes va en `system_files/`; lo de una sola, en `variantes/<variante>/`.
- Hyprland usa configuración en Lua (0.55 o más nueva). Si el paquete trae una versión anterior, la config no carga.
- Hyprland con NVIDIA: seguí la página de NVIDIA de la wiki de Hyprland para la versión instalada.
- No se toca el arranque de Windows: en la PC, eterOS vive en su propio disco.
- La clave privada de cosign nunca pasa por Claude Code.
