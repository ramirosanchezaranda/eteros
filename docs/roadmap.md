# Roadmap de eterOS

Cada casilla se tilda con evidencia (comando, captura o test) y fecha. Con 10 a 15 horas por semana, sumá un 50 % a cada plazo.

## Fase 0 · Esqueleto funcional en la VM (1 a 2 semanas, USD 0)
Todo pasa en la VM de pruebas (sección A de `docs/plan-inicial.md`). No se toca ningún disco de la PC ni se gasta en la API. El shell propio (AGS) no entra todavía: la sesión gráfica es Hyprland con una terminal.

Repo e imagen:
- [ ] (Ramiro) Repo público `eteros` en GitHub.
- [ ] Resolver los VERIFICAR que bloquean esta fase (ver `docs/plan-inicial.md`, sección 5).
- [ ] `image/`: `Containerfile` con `ARG VARIANT` (por ahora solo `vm`), `build.sh`, `system_files/` y `variantes/vm/`, adaptados de `ublue-os/image-template` respetando su licencia.
- [ ] Paquetes de la variante `vm`: Hyprland, greetd con tuigreet, `foot`, Ollama, gnome-keyring, las guest additions de VirtualBox, open-vm-tools y openssh-server habilitado. También git, python3 y podman si la base no los trae.
- [ ] Config por defecto de Hyprland para la VM: cursor por software y `foot` al iniciar la sesión.
- [ ] Ollama como servicio del sistema en 127.0.0.1, con los modelos en `/var/lib/ollama`.

Ciclo local, sin esperar a CI:
- [ ] `sudo podman build --build-arg VARIANT=vm -f image/Containerfile -t localhost/eteros-vm:dev .` y `bootc container lint` sin errores.
- [ ] (Ramiro) Instantánea de VirtualBox "antes-del-switch".
- [ ] `sudo bootc switch --transport containers-storage localhost/eteros-vm:dev`, reinicio e `image-probar`. <!-- VERIFICAR: sintaxis exacta en la doc de bootc -->
- [ ] `bootc rollback` probado: vuelve a Silverblue y de nuevo a eterOS.

Agente mínimo:
- [x] `eterd/`: `pyproject.toml`, servicio de usuario y D-Bus `Ask`, `Cancel`, `Status`, `Chunk`, `Done` y `Error` contra el Ollama local, con tests sobre un bus de D-Bus privado (2026-12-09: 27 tests en verde y prueba de punta a punta con un Ollama simulado). Falta probarlo en la VM.
- [x] CLI `eteros` (`preguntar`, `estado`, `modelo`, `descargar-modelo`) para probar el agente por SSH.
- [x] Ciclo rápido documentado en `eterd/CLAUDE.md`: parar el servicio y correr `eterd` desde el repo, sin reconstruir la imagen.
- [ ] Modelo chico descargado en la VM con `ollama pull`. <!-- VERIFICAR: tag -->

CI:
- [ ] `.github/workflows/ci.yml`: `ruff` y `pytest` de `eterd` en cada push. Escrito; el primer run (2026-12-09) no arrancó porque la cuenta de GitHub tiene un bloqueo de facturación. Los mismos tests pasan en el entorno de desarrollo (27 en verde).

Opcional, cuando quieras publicar la imagen (ADR-0004):
- [ ] (Ramiro) Par de claves cosign: `cosign.pub` al repo; la privada como secreto de GitHub y en el gestor de contraseñas. Claude Code no la lee.
- [ ] `.github/workflows/build-image.yml` construye, firma y publica `ghcr.io/ramirosanchezaranda/eteros-vm:latest`.
- [ ] La VM pasa de la imagen local a la publicada y `bootc upgrade` toma una build nueva de CI.

**Cierre (con evidencia en `image/pruebas/resultados/`; guía paso a paso en `docs/fase-0-vm.md`):**
1. `bootc status` muestra `localhost/eteros-vm:dev` como imagen en uso.
2. Login por greetd y sesión de Hyprland con `foot` abierta. Si VirtualBox no levanta Hyprland después de dos intentos documentados, se anota y este punto pasa a la Fase 1; el resto del cierre se prueba por SSH.
3. `eteros preguntar "hola"` responde con el modelo local, y `busctl --user call com.etercore.Eter1 /com/etercore/Eter1 com.etercore.Eter1 Status` devuelve el estado.
4. Rollback probado de ida y de vuelta.
5. CI de tests de `eterd` en verde.

## Fase 1 · MVP (4 a 6 semanas)
Pasar a hardware real (al empezar la fase):
- [ ] Variante `nvidia` en el `Containerfile` y en la matriz de CI (`ghcr.io/<usuario>/eteros`).
- [ ] (Ramiro) Fedora Atomic en el disco dedicado de la PC, con los demás discos desconectados durante la instalación; `bootc switch` a `eteros` e `image-probar` con `nvidia-smi`.
- [ ] Gemma 4 12B en la GPU.
- [ ] (Ramiro) Cuenta en la Claude Console, USD 10 de crédito y tope mensual configurado.
- [ ] La VM sigue como laboratorio: todo cambio de imagen se prueba primero ahí.

Shell (diseño en `shell/capturas/referencia/README.md`, ADR-0005):
- [ ] `estilo/tokens.scss` con los temas claro y oscuro, fuentes Inter Tight e Instrument Serif en la imagen, e íconos. <!-- VERIFICAR: si Fedora empaqueta las dos fuentes; si no, se copian de google/fonts (OFL) -->
- [ ] Barra superior transparente: fecha y hora, red, audio, batería, búsqueda, acceso al centro de control e indicador de `eterd` (local o nube, gasto del mes).
- [ ] Espacios: barra lateral izquierda con blur, con apps fijadas y abiertas.
- [ ] Barra de eterAI (Super+Espacio): pastilla abajo al centro con sugerencias; abre apps, busca archivos, pregunta y resume la selección.
- [ ] Apps: lanzador en grilla con búsqueda.
- [ ] Diálogo de confirmación con preview, usable con teclado.
- [ ] Notificaciones.

`eterd`:
- [ ] Ruteo local → Haiku → Sonnet según `docs/arquitectura.md`.
- [ ] Política de riesgo, confirmaciones y auditoría.
- [ ] Presupuesto mensual y carpetas privadas.
- [ ] Clave de Claude leída del llavero.
- [ ] Sandbox de systemd, con la salida de `systemd-analyze --user security eterd.service` en el PR.

`mcp/` (5 herramientas):
- [ ] `buscar_archivos` (lectura).
- [ ] `mover_archivos` (reversible, con preview y deshacer).
- [ ] `abrir_app` (reversible).
- [ ] `ajustes_sistema`: volumen, brillo y red (reversible).
- [ ] `ejecutar_comando` (destructiva, apagada por defecto).

Calidad y portfolio:
- [ ] Al menos 30 casos de evaluación (ruteo, herramientas, inyección); 0 fallas de inyección; ruteo correcto ≥ 90 %. <!-- propuesta, ajustable -->
- [ ] ISO con bootc-image-builder (`build-iso.yml`), probada en una VM hasta el login y alojada fuera de GitHub. <!-- COMPLETAR: dónde -->
- [ ] README (inglés con resumen en español), `docs/demo/guion.md` y video de 2 minutos.

**Cierre:** el video muestra arranque → barra de eterAI → "ordená mis descargas por tipo" con confirmación y preview → una pregunta que escala a Claude con el aviso → la línea en la auditoría.

## Fase 2 · v1 (3 a 4 meses)
- [ ] Búsqueda semántica de archivos: indexador con inotify, embeddings locales por Ollama y SQLite con extensión vectorial.
- [ ] Voz: whisper.cpp y Piper, con push-to-talk.
- [ ] Centro de control según el diseño: Wi-Fi, Bluetooth, modo enfoque, brillo, volumen y la tarjeta de eterAI (local o nube, preguntar antes de enviar, micrófono, gasto del mes).
- [ ] Pantalla de Inicio (reloj, barra de eterAI y "Seguí donde dejaste") y paneles del escritorio (clima, música, tareas de hoy).
- [ ] Control de apps por accesibilidad (AT-SPI) con `computer-use-linux`, sin su herramienta de shell.
- [ ] Sandbox fuerte: usuario separado o bubblewrap.
- [ ] Área `apps/` (Tauri + React): eterAI (conversaciones, archivos de contexto, local o nube), Ajustes de IA y Onboarding. Crear con `/oficina-ia` en modo agregar.
- [ ] Archivos con el panel de eterAI: decidir con un ADR si es un gestor propio o uno existente con un panel.
- [ ] Memoria de eterAI ("Preferencias que aprendió", con ver y borrar): ADR de privacidad antes de codear.
- [ ] Greeter propio.
- [ ] Prueba de arranque en QEMU dentro de CI.
- [ ] `docs/modelo-de-amenazas.md`.

## Fase 3 · Pulido (continuo)
- [ ] Accesibilidad y onboarding.
- [ ] Landing en Next.js con capturas y GIFs.
- [ ] Post técnico: "Cómo diseñé los permisos de un agente de sistema".

## Fuera de alcance (así lo dice el README)
Kernel propio, compositor propio, refracción tipo Liquid Glass, correr apps de macOS, usar assets de Apple, agente sin confirmaciones.
