---
name: shell-componente
description: Crea o cambia un componente del shell de eterOS (barra, dock, launcher, confirmación, notificaciones, centro de control) en AGS/Gnim con los tokens de diseño. Usala cuando Ramiro pida "hacé el dock", "cambiá la barra", "el launcher tiene que…", "poné blur" o "que se parezca más a la referencia", aunque no la nombre.
---

# Componente del shell

## Antes de empezar
Leé `shell/CLAUDE.md`, `shell/estilo/tokens.scss` y la parte "Identidad visual" de `CONTEXT.md`. Si Ramiro pasa una captura de referencia, guardala en `shell/capturas/referencia/`.

## Pasos
1. En 3 a 5 líneas: qué hace el componente, sus estados (vacío, hover, activo, error) y de dónde saca los datos (una librería de Astal o `servicios/eterd.ts`). Si el componente es nuevo, mostráselo a Ramiro antes de codear.
2. Si necesita un valor visual que no está en los tokens, sumalo primero a `tokens.scss`.
3. Codeá en `shell/widgets/<Nombre>/`, con un namespace de capa propio (`eteros-<nombre>`).
4. Si necesita blur, la regla de capa va en la config por defecto de Hyprland dentro de `image/system_files/`. Eso es un cambio de imagen: seguí `image-cambio`.
5. Typecheck con los tipos que genera AGS y corré el shell en eterOS. <!-- VERIFICAR: comandos actuales de AGS para tipos y ejecución -->
6. Sacá una captura con `grim` y guardala en `shell/capturas/<nombre>-AAAA-MM-DD.png`. Si hay referencia, compará proporciones, espaciados, radios y comportamiento, y listá las diferencias que quedan.
7. Probá el componente solo con teclado.

## Resultado
Componente funcionando, captura nueva y, si había referencia, la lista de diferencias que quedan.

## Verificación
- Typecheck limpio y el shell corre sin errores en la terminal.
- Ningún color, radio o tamaño suelto en el `.scss` del componente: todo sale de `tokens.scss`.
- Nada de assets de Apple: buscá "SF Pro", "apple" y "macos" en lo que cambiaste.
