# Fase 0 en la VM: guía paso a paso

Al final de esta guía tenés eterOS corriendo en una máquina virtual de VirtualBox: arranca con su propio login, abre Hyprland y el agente `eterd` responde preguntas con un modelo local, sin internet ni nube. No se toca ningún disco de la PC.

Tiempo estimado: 1 hora para la VM, 15 a 30 minutos para la primera build y 15 minutos de pruebas.

Si algo falla, pegame la salida del comando (las últimas 40 líneas alcanzan) y lo resolvemos.

---

## 1. Preparar la VM (una sola vez)

1. **VirtualBox** en Windows: ya lo tenés. Es software libre (GPLv3); el "Extension Pack" no hace falta.
2. **Bajá la ISO de Fedora Silverblue 44** desde la página oficial de Fedora. Silverblue es la base desde la que se "salta" a eterOS.
3. **Creá la VM** con el botón **Nueva**:
   - Nombre: `eteros-lab`. Imagen ISO: la de Silverblue. Tipo: Linux; versión: Fedora (64-bit).
   - Marcá **"Omitir instalación desatendida"**: la instalación automática de VirtualBox no sirve para Silverblue.
   - Hardware: 8192 MB de memoria, 4 procesadores y **"Habilitar EFI"** marcado.
   - Disco: 100 GB, VDI, sin reservarlo entero.
4. **Ajustes antes del primer arranque**, con el botón **Configuración**:
   - **Sistema → Placa base:** EFI habilitado y **Secure Boot apagado**.
   - **Pantalla:** controlador gráfico **VMSVGA**, **"Habilitar aceleración 3D"** marcado y la memoria de video al máximo. Sin esto, Hyprland no arranca.
   - **Red → Adaptador 1:** NAT. En **Avanzado → Reenvío de puertos**, sumá una regla: nombre `ssh`, protocolo TCP, IP anfitrión `127.0.0.1`, puerto anfitrión `2222`, IP invitado vacía, puerto invitado `22`. Así entrás desde Windows con `ssh -p 2222 usuario@localhost`.
5. **Instalá Silverblue.** El teclado que elijas acá es el que va a usar eterOS. Creá tu usuario como administrador. Si al reiniciar vuelve a aparecer el instalador, apagá la VM y sacá la ISO en **Configuración → Almacenamiento**.
6. **Actualizá:** abrí una terminal en la VM y corré `sudo rpm-ostree upgrade`; después, `systemctl reboot`.
7. **Habilitá SSH** en la VM: `sudo systemctl enable --now sshd`.
8. **Tu clave SSH**, desde PowerShell en Windows:
   ```powershell
   # Solo si todavía no tenés una clave:
   ssh-keygen -t ed25519
   # Copiarla a la VM (cambiá "usuario" por el tuyo):
   type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh -p 2222 usuario@localhost "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
   ```
   Probá entrar: `ssh -p 2222 usuario@localhost`. No tendría que pedirte contraseña.
9. **Instantánea:** en VirtualBox, en el menú de la máquina, **Instantáneas → Tomar**, con el nombre `base-limpia`.

Si en la ventana de la VM aparece una tortuga verde abajo a la derecha, VirtualBox está corriendo sobre Hyper-V (lo activan WSL2, Docker Desktop o la "Plataforma de máquina virtual" de Windows). Funciona, pero más lento.

## 2. Bajar el repo y construir la imagen

Todo esto va por SSH (`ssh -p 2222 usuario@localhost`):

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

1. **Instantánea en VirtualBox** con el nombre `antes-del-switch`.
2. Por SSH:
   ```bash
   sudo bootc switch --transport containers-storage localhost/eteros-vm:dev
   systemctl reboot
   ```
   El cambio se aplica en el próximo arranque. Silverblue queda guardado como "rollback".

## 4. Probar

### En la ventana de la VM
- Tiene que aparecer el login de eterOS (pantalla de texto con el saludo "eterOS"). Entrá con tu usuario.
- Se abre Hyprland con una terminal. Atajos: `SUPER+Enter` abre otra terminal, `SUPER+Q` cierra la ventana, `SUPER+1…5` cambia de escritorio, `SUPER+SHIFT+E` sale.
- Escribí `ñ`, acentos y símbolos en la terminal para confirmar el teclado.
- Sacá una captura para el reporte (con la herramienta de recortes de Windows, o con `Host+E` en VirtualBox).

### Por SSH
Volvé a entrar (`ssh -p 2222 usuario@localhost`) y corré:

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
  Antes de reiniciar, sacá una instantánea si el cambio es grande.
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
| Pantalla negra o vuelve al login después de entrar | Entrá por SSH (o con `Host+F3` en VirtualBox, que por defecto es Ctrl derecho + F3) y pasame: `journalctl -b -u greetd --no-pager \| tail -40` y `cat $XDG_RUNTIME_DIR/hypr/*/hyprland.log \| tail -60`. Revisá que en **Configuración → Pantalla** estén el controlador VMSVGA y "Habilitar aceleración 3D". |
| Hyprland arranca con un cartel de error de configuración | Pasame `Hyprland --version` y el texto del cartel. La config es Lua y necesita Hyprland 0.55 o más nuevo. |
| El teclado escribe mal | `localectl status` muestra la distribución del sistema. Para cambiarla: `sudo localectl set-x11-keymap latam` (o `es`, `us`) y salir y entrar de nuevo. |
| `eteros estado` dice "Ollama disponible: no" | `systemctl status eteros-ollama` y `journalctl -b -u eteros-ollama --no-pager \| tail -40`. |
| `eteros` dice que eterd no responde | `systemctl --user status eterd` y `journalctl --user -b -u eterd --no-pager \| tail -40`. |
| `ssh: connect to host localhost port 2222` falla | Revisá la regla de reenvío de puertos (paso 1.4) y que `sshd` esté activo en la VM. |
| No hay ni pantalla ni SSH | Volvé a la instantánea `antes-del-switch` en VirtualBox. |

Si Hyprland no levanta en VirtualBox después de dos intentos, se anota en el reporte y esa prueba pasa a la Fase 1, en el disco de la PC. El resto de la Fase 0 se cierra igual por SSH.
