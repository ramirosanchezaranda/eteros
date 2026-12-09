# 0003 · Hyprland + AGS/Astal + Gnim para el shell; plan B Quickshell

Fecha: 2026-12-09 · Estado: aceptada

## Contexto
El shell tiene que ser propio (es lo que luce en el portfolio), parecerse a macOS (dock, barra, launcher, blur) y aprovechar TypeScript.

## Opciones
1. KDE Plasma tuneado: rápido, pero se ve como "un KDE con tema".
2. GNOME con extensiones: Mutter no soporta layer-shell y las extensiones se rompen entre versiones.
3. AGS/Astal + Gnim sobre Hyprland: TSX sobre GTK4; blur por reglas de capa.
4. Quickshell (QML) sobre Hyprland: más comunidad, pero hay que aprender QML.
5. Tauri o Electron a pantalla completa sobre cage: descartado, cage muestra una sola app y no gestiona ventanas.

## Decisión
Opción 3. Si en 2 semanas de trabajo real AGS no rinde, se pasa a la opción 4 con un ADR nuevo. La imagen y `eterd` no cambian.

## Consecuencias
- CSS de GTK, no CSS web; reactividad de Gnim, no React.
- La sintaxis de configuración de Hyprland cambia entre versiones: se fija la versión en la imagen y se sigue la wiki de esa versión.
