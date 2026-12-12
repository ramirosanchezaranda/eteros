# Diseño de referencia del shell

Fuente: canvas «eterOS · interfaz», página «v2 · dirección eterOS»: https://claude.ai/artifact/Hp2CzbxtmZKuN8SqvLv5jh (ADR-0005). La página «v1 · oscuro con acento lavanda» quedó descartada.

El canvas es HTML: sirve para copiar valores (colores, radios, tamaños, tipografía y proporciones). El layout se rehace con contenedores GTK y el blur lo pone Hyprland con reglas de capa.

## Pantallas y componentes

| Pantalla del canvas | Qué se toma | Componente | Fase |
|---|---|---|---|
| Sistema de diseño | Paleta, tipografía, espaciado, radios, movimiento, accesibilidad | `estilo/tokens.scss` | 1 |
| Escritorio · claro y oscuro | Barra superior, Espacios, barra de eterAI con sugerencias, fondo | `Bar`, `Espacios`, `BarraEterAI` | 1 |
| Apps | Lanzador en grilla con búsqueda | `Apps` | 1 |
| eterAI | Tarjeta de confirmación ("Ver antes" y la acción) y la marca de nube debajo de la respuesta | `Confirmacion` y el aviso de `CloudNotice` | 1 |
| Escritorio · claro y oscuro | Paneles de la derecha: clima, música, tareas de hoy | `Paneles` | 2 |
| Inicio · claro y oscuro | Reloj grande, barra de eterAI, "Seguí donde dejaste" | `Inicio` | 2 |
| Centro de control | Wi-Fi, Bluetooth, modo enfoque, brillo, volumen, tarjeta de eterAI | `CentroDeControl` | 2 |
| eterAI | App de conversaciones, panel de contexto, local o nube, preferencias | app eterAI (`apps/`) | 2 |
| Archivos + eterAI | Gestor de archivos con panel de eterAI | a decidir con un ADR | 2 |
| Celular · inicio y eterAI | — | no planificado | — |

Notificaciones no tiene pantalla en el canvas: se diseña con estos tokens.

## Paleta

| Nombre | Hex | Uso |
|---|---|---|
| Naranja | `#FF5A00` | Acción principal (texto negro encima) |
| Lavanda | `#C6A6FF` | IA |
| Lima | `#D8FF3B` | Destaque |
| Cobalto | `#2E3BFF` | Apoyo |
| Hueso | `#F7F4EE` | Fondo claro |
| Vacío | `#0B0B0B` | Fondo oscuro |

Soporte: `#E9E3FF`, `#D7E8FF`, `#F2D6C8` y `#D0D0D4`.

## Colores por tema

Salen de la pantalla «Escritorio».

| Token | Claro | Oscuro | Uso |
|---|---|---|---|
| `bg` | `#F7F4EE` | `#0B0B0B` | Fondo |
| `text` | `#0B0B0B` | `#F7F4EE` | Texto |
| `muted` | `#5E5E63` | `#A1A1A8` | Texto secundario |
| `surface` | `rgba(255,255,255,0.74)` | `rgba(24,24,27,0.78)` | Superficies con blur |
| `surface-solid` | `#FFFFFF` | `#18181B` | Superficies sin blur (barra de eterAI) |
| `line` | `rgba(11,11,11,0.08)` | `rgba(255,255,255,0.09)` | Bordes de 1 px |
| `sel` | `#E9E3FF` | `rgba(198,166,255,0.22)` | Ítem seleccionado |
| `kbd` | `rgba(11,11,11,0.06)` | `rgba(255,255,255,0.08)` | Atajos de teclado |
| `fondo-1` | `#FF5A00` | `#5B3BD6` | Forma grande del fondo |
| `fondo-2` | `#C6A6FF` | `rgba(198,166,255,0.55)` | Forma del fondo |
| `fondo-3` | `#F2D6C8` | `#1C1630` | Forma del fondo |

## Tipografía

| Estilo | Tamaño / interlineado (px) | Fuente y peso |
|---|---|---|
| H1 | 88 / 92 | Instrument Serif 400 |
| H2 | 56 / 60 | Instrument Serif 400 |
| H3 | 40 / 44 | Instrument Serif 400 |
| H4 | 28 / 32 | Inter Tight 600 |
| H5 | 20 / 24 | Inter Tight 500 |
| Cuerpo | 16 / 24 | Inter Tight 400 |
| Detalle | 12 / 16 | Inter Tight 400 |

El reloj de Inicio usa Instrument Serif a 220 px. La barra superior usa Inter Tight 13 px, peso 500.

## Medidas

- **Barra superior:** 48 px de alto, 32 px de margen lateral e íconos de 17 px. A la izquierda va la fecha y la hora (en Inicio y Apps, el nombre «eterOS» en Instrument Serif de 22 px). A la derecha, red, volumen, batería, búsqueda y centro de control.
- **Espacios:** 64 px de ancho, a 24 px del borde izquierdo y a 112 px del borde superior. Radio de 22, padding de 12 × 10, separación de 10 y blur de 24. Botones de 44 × 44 con radio de 12. Íconos de 22 px con trazo de 1,8. El ítem activo lleva fondo `sel`.
- **Barra de eterAI:** pastilla de 480 × 56 en el escritorio y de 540 × 60 en Inicio, centrada a 40 px del borde inferior. Fondo `surface-solid`, borde `line` y sombra `0 16px 40px rgba(11,11,11,0.16)`. A la izquierda va el símbolo de eterAI y a la derecha el atajo «Super Espacio» (12 px, fondo `kbd`, radio de 8). Encima van las sugerencias: pastillas de 34 px de alto, texto de 13 px y peso 500, separadas 8 px, con fondo `surface` y blur de 20.
- **Ventanas y paneles:** radio de 18 a 22, borde de 1 px `line` y fondo `surface` con blur de 24 a 28. Sombra de ventana: `0 24px 60px rgba(11,11,11,0.18)`.
- **Apps:** panel de 760 px de ancho, radio de 28, padding de 24 × 28 y sombra `0 30px 80px rgba(11,11,11,0.16)`. Arriba, un buscador de 48 px con radio de 24. Grilla de 6 columnas con separación de 22 × 8. Íconos de 68 × 68 con radio de 20 y nombre de 13 px, peso 500.
- **Confirmación:** tarjeta con borde de 1 px, radio de 16 y padding de 16. Lleva el título (qué va a hacer), una línea con el efecto («Crea 3 archivos nuevos · se puede deshacer») y dos botones de 44 px con radio de 12: «Ver antes» (secundario, con borde) y la acción (naranja, texto negro, peso 600).
- **Aviso de nube:** debajo de la respuesta, en 12 px `muted`: «Respondido en la nube · Claude Sonnet · USD 0,02». En la barra superior: «Nube · este chat».
- **Centro de control (Fase 2):** 392 px de ancho, a 20 px del borde derecho y a 58 px de arriba. Radio de 24, padding de 16 y sombra `0 30px 80px rgba(11,11,11,0.2)`. Bloques internos con radio de 16. La tarjeta de eterAI va en negro con acentos lavanda y una barra de gasto en naranja.

## Símbolo de eterAI

Una estrella de cuatro puntas, en un `viewBox` de 24:

```
M12 2c.6 4.8 2.7 7.4 8 8-5.3.6-7.4 3.2-8 8-.6-4.8-2.7-7.4-8-8 5.3-.6 7.4-3.2 8-8z
```

Va en el color del texto sobre fondos claros, y en lavanda o hueso sobre negro.

## Pendiente

- Capturas PNG de cada pantalla, exportadas del canvas y guardadas en esta carpeta, para comparar con las de `grim`.
