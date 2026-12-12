# 0006 · Laboratorio de la Fase 0 en VirtualBox en lugar de VMware

Fecha: 2026-12-12 · Estado: aceptada

## Contexto
El plan usaba VMware Workstation Pro como VM de pruebas. Es gratis, pero no es software libre y la descarga pasa por el portal de Broadcom, que ofrece comprarlo. Ramiro quiere un laboratorio de software libre y ya tiene VirtualBox instalado en Windows.

## Opciones
1. VMware Workstation Pro: gratis, privativo.
2. VirtualBox: GPLv3. El Extension Pack es privativo y no hace falta.
3. QEMU en Windows: libre, pero sin aceleración gráfica útil para Hyprland con anfitrión Windows.
4. Sin VM, directo al disco dedicado de la PC: adelanta la Fase 1 y se pierde el laboratorio seguro.

## Decisión
Opción 2. La variante `vm` suma `virtualbox-guest-additions` y conserva `open-vm-tools`: cada servicio arranca solo en su hipervisor (`ConditionVirtualization`), así la misma imagen sirve en las dos. La VM usa el adaptador VMSVGA con aceleración 3D, que en el invitado usa el mismo driver que VMware (`vmwgfx`).

## Consecuencias
- Todo el laboratorio es software libre.
- Hyprland en VirtualBox es frágil. Si no levanta después de dos intentos documentados, esa prueba pasa al disco de la PC en la Fase 1, como ya estaba previsto con VMware.
- El SSH entra por un reenvío de puerto de la red NAT: `localhost:2222` en Windows va al puerto 22 de la VM.
- Si en Windows están activos WSL2, Docker Desktop o Hyper-V, VirtualBox corre sobre Hyper-V y anda más lento.
- ADR-0004 sigue vigente; su mención de VMware queda como contexto histórico.
