# Fase 0 en la VM: guía paso a paso

Al final de esta guía tenés eterOS corriendo en una máquina virtual de VMware: arranca con su propio login, abre Hyprland y el agente `eterd` responde preguntas con un modelo local, sin internet ni nube. No se toca ningún disco de la PC.

Tiempo estimado: 1 hora para la VM, 15 a 30 minutos para la primera build y 15 minutos de pruebas.

Si algo falla, pegame la salida del comando (las últimas 40 líneas alcanzan) y lo resolvemos.

---

## 1. Preparar la VM (una sola vez)

1. **Instalá VMware Workstation Pro** en Windows. Es gratis; la descarga pide una cuenta de Broadcom.
2. **Bajá la ISO de Fedora Silverblue 44** desde la página oficial de Fedora. Silverblue es la base desde la que se "salta" a eterOS.
3. **Creá la VM** (File → New Virtual Machine → Custom):
   - Sistema invitado: Linux, Fedora 64-bit.
   - Firmware: **UEFI**, con Secure Boot **apagado** (VM Settings → Options → Advanced).
   - 4 núcleos, 8 GB de RAM, disco de 100 GB (no hace falta reservarlo entero).
   - Red: **NAT**.
   - Display: **"Accelerate 3D graphics" activado** y la memoria gráfica al máximo. Sin esto, Hyprland no arranca.
4. **Instalá Silverblue.** El teclado que elijas acá es el que va a usar eterOS. Creá tu usuario como administrador.
5. **Actualizá:** abrí una terminal en la VM y corré `sudo rpm-ostree upgrade`; después, `systemctl reboot`.
6. **Habilitá SSH** en la VM: `sudo systemctl enable --now sshd`. Anotá la IP con `ip -4 addr` (la de `ens…`, algo como `192.168.x.x`).
7. **Tu clave SSH**, desde PowerShell en Windows:
   ```powershell
   # Solo si todavía no tenés una clave:
   ssh-keygen -t ed25519
   # Copiarla a la VM (cambiá usuario e IP):
   type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh usuario@IP "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
   ```
   Probá entrar: `ssh usuario@IP`. No tendría que pedirte contraseña.
8. **Snapshot en VMware:** VM → Snapshot → Take Snapshot, con el nombre `base-limpia`.

## 2. Bajar el repo y construir la imagen

Todo esto va por SSH (`ssh usuario@IP`):

```bash
mkdir -p ~/dev && cd ~/dev
git clone https://github.com/ramirosanchezaranda/eteros
cd eteros
sudo podman build --build-arg VARIANT=vm -f image/Containerfile -t localhost/eteros-vm:dev .
```

- Va con `sudo` a propósito: `bootc` solo ve las imágenes construidas como root.
- La primera vez baja la base de Universal Blue y los paquetes: 15 a 30 minutos según tu conexión.
- Termina bien si ves `==> Listo` y después el paso de `bootc container lint` sin errores.

## 3. Instalar eterOS en la VM

1. **Snapshot en VMware** con el nombre `antes-del-switch`.
2. Por SSH:
   ```bash
   sudo bootc switch --transport containers-storage localhost/eteros-vm:dev
   systemctl reboot
   ```
   El cambio se aplica en el próximo arranque. Silverblue queda guardado como "rollback".

## 4. Probar

### En la ventana de VMware
- Tiene que aparecer el login de eterOS (pantalla de texto con el saludo "eterOS"). Entrá con tu usuario.
- Se abre Hyprland con una terminal. Atajos: `SUPER+Enter` abre otra terminal, `SUPER+Q` cierra la ventana, `SUPER+1…5` cambia de escritorio, `SUPER+SHIFT+E` sale.
- Escribí `ñ`, acentos y símbolos en la terminal para confirmar el teclado.
- Sacá una captura (con la herramienta de Windows) para el reporte.

### Por SSH
Volvé a entrar (`ssh usuario@IP`) y corré:

```bash
cd ~/dev/eteros
eteros descargar-modelo        # la primera vez: baja qwen3:1.7b (~1,4 GB)
eteros estado
eteros preguntar "Presentate en una línea"
bash image/pruebas/humo.sh | tee ~/humo.txt
```

`humo.sh` revisa solo lo que se puede revisar por comando (servicios, Ollama solo en 127.0.0.1, D-Bus, una pregunta de punta a punta) y termina con un resumen. Lo visual se revisa a mano con `image/pruebas/checklist-humo.md`.

**Pasame la salida de `humo.sh` y la captura de Hyprland**: con eso armo el reporte en `image/pruebas/resultados/` y tildamos el roadmap.

## 5. Probar la vuelta atrás

```bash
sudo bootc rollback && systemctl reboot     # arranca Silverblue (GNOME)
# ya en Silverblue, por SSH:
sudo bootc rollback && systemctl reboot     # vuelve a eterOS
```

Si los dos arranques funcionan, el rollback queda probado.

## 6. Cambiar algo y volver a probar

- **Cambio en la imagen** (paquetes, configuración, servicios):
  ```bash
  cd ~/dev/eteros && git pull
  sudo podman build --build-arg VARIANT=vm -f image/Containerfile -t localhost/eteros-vm:dev .
  sudo bootc switch --transport containers-storage localhost/eteros-vm:dev
  systemctl reboot
  ```
  Antes de reiniciar, sacá un snapshot si el cambio es grande.
- **Cambio solo en `eterd`** (ciclo rápido, sin reconstruir la imagen). Hace falta `uv`: `curl -LsSf https://astral.sh/uv/install.sh | sh`.
  ```bash
  systemctl --user stop eterd
  cd ~/dev/eteros/eterd && uv run eterd     # queda corriendo; en otra terminal: eteros preguntar "hola"
  ```
  Al terminar, `Ctrl+C` y `systemctl --user start eterd`.

## 7. Si algo falla

| Síntoma | Qué hacer |
|---|---|
| La build corta con `No match for argument: <paquete>` | Ese paquete no existe en Fedora 44 con ese nombre. Pasame el nombre y lo cambio. |
| La build corta al bajar el `.repo` del COPR | Puede ser un corte momentáneo de COPR: reintentá. Si sigue, pasame el error. |
| Pantalla negra o vuelve al login después de entrar | Entrá por SSH (o con `Ctrl+Alt+F3` en la VM) y pasame: `journalctl -b -u greetd --no-pager \| tail -40` y `cat $XDG_RUNTIME_DIR/hypr/*/hyprland.log \| tail -60`. Revisá que "Accelerate 3D graphics" esté activado. |
| Hyprland arranca con un cartel de error de configuración | Pasame `Hyprland --version` y el texto del cartel. La config es Lua y necesita Hyprland 0.55 o más nuevo. |
| El teclado escribe mal | `localectl status` muestra la distribución del sistema. Para cambiarla: `sudo localectl set-x11-keymap latam` (o `es`, `us`) y salir y entrar de nuevo. |
| `eteros estado` dice "Ollama disponible: no" | `systemctl status eteros-ollama` y `journalctl -b -u eteros-ollama --no-pager \| tail -40`. |
| `eteros` dice que eterd no responde | `systemctl --user status eterd` y `journalctl --user -b -u eterd --no-pager \| tail -40`. |
| No hay ni pantalla ni SSH | Volvé al snapshot `antes-del-switch` en VMware. |

Si Hyprland no levanta en VMware después de dos intentos, se anota en el reporte y esa prueba pasa a la Fase 1, en el disco de la PC. El resto de la Fase 0 se cierra igual por SSH.
