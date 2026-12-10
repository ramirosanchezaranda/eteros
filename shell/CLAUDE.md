# shell

La interfaz: barra superior, barra lateral de espacios, lanzador "Preguntá a eterAI", inicio, centro de control, grilla de apps, diálogo de confirmación y notificaciones. No hay dock abajo. AGS/Astal + Gnim (TSX sobre GTK4), sobre Hyprland.

## Qué hay acá
- `app.tsx`: entrada; monta las ventanas.
- `widgets/<Nombre>/`: un componente por carpeta (`Barra`, `Espacios`, `Lanzador`, `Inicio`, `CentroControl`, `Apps`, `Confirmacion`, `Notificaciones`).
- `estilo/tokens.scss`: paleta, temas claro y oscuro, tipografía, espaciado, radios y movimiento. Ningún componente usa valores sueltos; los mapas de tema se leen con `sass:map`.
- `servicios/eterd.ts`: el único cliente D-Bus de `eterd`. Los widgets no hablan D-Bus directo.
- `capturas/referencia/`: capturas de referencia que pasa Ramiro.
- `capturas/`: capturas de cada cambio, para comparar.

## Tareas
| Tarea | Skill | Cada cuánto | Entra | Sale |
|---|---|---|---|---|
| Crear o cambiar un componente | `shell-componente` | Varias por semana | Pedido y, si hay, captura de referencia | Componente andando y captura nueva |

## Reglas del área
- No es React: no hay hooks ni DOM. La reactividad es la de Gnim y el layout lo hacen los contenedores GTK, no el CSS. <!-- VERIFICAR: API de Gnim en la doc de AGS -->
- El blur lo pone Hyprland con reglas de capa por namespace (`eteros-<nombre>`). El widget define su namespace y un fondo semitransparente; la regla va en la imagen.
- macOS se copia en comportamiento y proporciones, nunca en assets: nada de fuentes SF, logos, íconos ni fondos de Apple. Fuentes Inter Tight e Instrument Serif; íconos propios de trazo. La referencia visual es la página v2 del lienzo (ver `CONTEXT.md`).
- Todo lo que el usuario le pide a la IA pasa por `eterd`. El shell solo hace directo lo trivial que ya resuelve Astal: volumen, brillo, abrir una app desde la barra lateral.
- Todo usable con teclado. Launcher: Super+Espacio.
- Para criterio visual, `frontend-design`. Si en 2 semanas AGS no rinde, proponé el plan B (Quickshell) con un ADR; no mezcles los dos.
