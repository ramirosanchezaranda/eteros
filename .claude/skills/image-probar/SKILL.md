---
name: image-probar
description: Prueba una imagen nueva de eterOS en la VM de pruebas o en el disco dedicado de la PC, corre el checklist de humo y vuelve atrás si algo crítico falla. Usala cuando Ramiro diga "probá la imagen nueva", "pasá a la última build", "actualicé y no anda X" o "¿la imagen está bien?", aunque no la nombre.
---

# Probar una imagen

## Antes de empezar
Leé `image/CLAUDE.md` y `image/pruebas/checklist-humo.md`. Con `bootc status`, anotá la imagen actual y la de rollback.

## Pasos
1. Anotá el digest actual para poder volver. En la VM, pedile a Ramiro una instantánea de VirtualBox antes de seguir.
2. Actualizá. Imagen local de la VM: `sudo bootc switch --transport containers-storage localhost/eteros-vm:dev`. Imagen publicada: `sudo bootc upgrade` (la misma) o `sudo bootc switch ghcr.io/<usuario>/<imagen>:<tag>`. Todos piden permiso.
3. El reinicio corta tu sesión: avisale a Ramiro que reinicie, que vuelva a entrar por SSH y te diga "seguí con image-probar". Antes, dejá anotado en el reporte en qué paso quedaste.
4. Después del reinicio, recorré el checklist de humo punto por punto y guardá la evidencia.
5. Revisá errores: `journalctl -b -p err` y `journalctl --user -b -u eterd`.
6. Si falla algo crítico (no entra a Hyprland, no hay red, NVIDIA roto, `eterd` caído): proponé `sudo bootc rollback` y el reinicio, y armá un issue con los logs. En la VM, si ni siquiera hay SSH, Ramiro vuelve al snapshot.
7. Si falla algo no crítico, anotalo y seguí.

## Resultado
`image/pruebas/resultados/AAAA-MM-DD-<tag>.md` con cada punto en OK o FALLA, su evidencia, el digest probado y la decisión: queda o rollback.

## Verificación
Ningún punto en OK sin evidencia. Si hubo rollback, `bootc status` muestra de nuevo el digest anterior.
