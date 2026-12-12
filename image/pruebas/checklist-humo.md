# Checklist de humo

Cada punto lleva evidencia: el comando con su salida resumida, o una captura. El reporte va en `image/pruebas/resultados/AAAA-MM-DD-<tag>.md`.

## Arranque y sesión
- [ ] Arranca hasta el login de eterOS (tuigreet, con el saludo "eterOS").
- [ ] Al entrar, abre Hyprland con una terminal `foot`. `SUPER+Enter` abre otra; `SUPER+Q` la cierra.
- [ ] El teclado escribe bien (ñ, acentos, símbolos). Si no, anotá qué distribución muestra `localectl status`.
- [ ] `cat /etc/os-release | grep PRETTY_NAME` dice `eterOS (Fedora 44)`.

## Sistema
- [ ] `bootc status` muestra la imagen esperada y una de rollback.
- [ ] Hay red: `ping -c1 fedoraproject.org`.
- [ ] `journalctl -b -p err` sin errores nuevos respecto de la imagen anterior.
- [ ] (variante `vm`) Entra por SSH desde Windows (`ssh -p 2222 usuario@localhost`) y `systemctl is-active vboxservice` devuelve `active` (en VMware, `vmtoolsd`).
- [ ] (variante `nvidia`) `nvidia-smi` muestra la GPU.

## IA local
- [ ] `systemctl is-active eteros-ollama` devuelve `active`.
- [ ] Ollama escucha solo en 127.0.0.1: `ss -ltn | grep 11434` muestra `127.0.0.1:11434` y nada más.
- [ ] `eteros descargar-modelo` termina bien (la primera vez).
- [ ] `eteros estado` dice "Ollama disponible: sí" y "Modelo descargado: sí".
- [ ] `eteros preguntar "decime hola en una línea"` responde.
- [ ] `busctl --user call com.etercore.Eter1 /com/etercore/Eter1 com.etercore.Eter1 Status` devuelve el JSON de estado.
- [ ] `systemctl --user is-active eterd` devuelve `active`.
