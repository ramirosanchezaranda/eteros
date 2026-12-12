# 0005 · Dirección visual: página v2 del canvas «eterOS · interfaz»

Fecha: 2026-12-12 · Estado: aceptada

## Contexto
El plan inicial proponía un shell al estilo macOS: barra arriba, dock abajo y launcher. Ramiro diseñó la interfaz en un canvas con dos direcciones: «v1 · oscuro con acento lavanda» y «v2 · dirección eterOS».

## Opciones
1. El layout tipo macOS del plan inicial.
2. La v1 del canvas.
3. La v2 del canvas.

## Decisión
Opción 3, por decisión de Ramiro ("esta tiene que ser la interfaz"):
- Identidad cálida y editorial: Hueso, Vacío y Naranja, con Lavanda para la IA.
- Instrument Serif para títulos e Inter Tight para la interfaz.
- Temas claro y oscuro.
- Una barra lateral («Espacios») en lugar del dock.
- La barra de eterAI, abajo al centro, como entrada principal (Super+Espacio). Apps es un lanzador en grilla aparte.

## Consecuencias
- Cambian `CONTEXT.md` (identidad visual), `shell/CLAUDE.md`, la skill `shell-componente` y las fases 1 a 3 del roadmap. Los valores del diseño quedan en `shell/capturas/referencia/README.md`.
- ADR-0003 no cambia: AGS sigue siendo la tecnología del shell. Su mención de macOS queda como contexto histórico.
- Pasan a la Fase 2 las pantallas del canvas que no entran en la Fase 1: centro de control, Inicio, paneles, la app eterAI y Archivos con eterAI. La versión de celular no está planificada.
- Dos funciones del diseño necesitan su propio ADR antes de codearse: la memoria de eterAI («Preferencias que aprendió») y Archivos (gestor propio o existente).
- Las fuentes Inter Tight e Instrument Serif tienen que entrar en la imagen.
