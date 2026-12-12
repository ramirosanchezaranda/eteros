# shell

La interfaz de eterOS: barra superior, Espacios (barra lateral), barra de eterAI, Apps, diálogo de confirmación y notificaciones. AGS/Astal + Gnim (TSX sobre GTK4), sobre Hyprland. El diseño de referencia es la página v2 del canvas «eterOS · interfaz» (ADR-0005).

## Qué hay acá
- `app.tsx`: entrada; monta las ventanas.
- `widgets/<Nombre>/`: un componente por carpeta. Fase 1: `Bar`, `Espacios`, `BarraEterAI`, `Apps`, `Confirmacion`, `Notificaciones`. Fase 2: `CentroDeControl`, `Inicio`, `Paneles`.
- `estilo/tokens.scss`: colores de los dos temas, radios, transparencias, espaciados y tipografía, sacados del diseño. Ningún componente usa valores sueltos.
- `servicios/eterd.ts`: el único cliente D-Bus de `eterd`. Los widgets no hablan D-Bus directo.
- `capturas/referencia/README.md`: el diseño de referencia: link al canvas, qué pantalla es cada componente, tokens, medidas y escala tipográfica.
- `capturas/`: capturas de cada cambio, para comparar.

## Tareas
| Tarea | Skill | Cada cuánto | Entra | Sale |
|---|---|---|---|---|
| Crear o cambiar un componente | `shell-componente` | Varias por semana | Pedido y su pantalla del diseño | Componente andando y captura nueva |

## Reglas del área
- No es React: no hay hooks ni DOM. La reactividad es la de Gnim y el layout lo hacen los contenedores GTK, no el CSS. <!-- VERIFICAR: API de Gnim en la doc de AGS -->
- El canvas es HTML: de ahí se copian colores, radios, tamaños, tipografía y proporciones. El layout se rehace con contenedores GTK y el blur con reglas de capa (GTK no tiene `backdrop-filter`).
- El blur lo pone Hyprland con reglas de capa por namespace (`eteros-<nombre>`). El widget define su namespace y un fondo semitransparente; la regla va en la imagen.
- Lavanda marca lo que hace o propone la IA (sugerencias, botón de IA, tarjeta de eterAI). Naranja es la acción principal, siempre con texto negro encima.
- Nada de assets de Apple: ni fuentes SF, ni logos, íconos o fondos. Fuentes Inter Tight e Instrument Serif; íconos Lucide y Papirus.
- Todo lo que el usuario le pide a la IA pasa por `eterd`. El shell solo hace directo lo trivial que ya resuelve Astal: volumen, brillo, abrir una app desde Espacios o Apps.
- Todo usable con teclado. Barra de eterAI: Super+Espacio.
- Para criterio visual, `frontend-design`. Si en 2 semanas AGS no rinde, proponé el plan B (Quickshell) con un ADR; no mezcles los dos.
