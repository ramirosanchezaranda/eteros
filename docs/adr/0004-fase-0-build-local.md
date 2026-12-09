# 0004 · Fase 0: imagen construida en la VM, sin CI de imagen; Hyprland desde un COPR

Fecha: 2026-12-09 · Estado: aceptada

## Contexto
La Fase 0 corre entera en una VM de VMware. Ramiro preguntó si GitHub Actions era obligatorio. Además, Fedora 43 y 44 no traen Hyprland en sus repos oficiales.

## Opciones
1. Construir y firmar la imagen en GitHub Actions y bajarla en la VM desde `ghcr.io`.
2. Construir la imagen en la VM con `sudo podman build` e instalarla con `bootc switch --transport containers-storage`.
3. Para Hyprland: compilarlo en el build, o usar un COPR mantenido.

## Decisión
- Opción 2 para la Fase 0. El CI solo corre los tests de `eterd`. Publicar la imagen firmada en `ghcr.io` queda como paso opcional, para cuando haya algo que mostrar.
- Hyprland desde el COPR `nett00n/hyprland` (fork mantenido del de solopasha, con Fedora 43, 44 y 45). El repo se agrega solo durante el build y no queda habilitado.
- Ollama desde el paquete de Fedora, con un servicio propio (`eteros-ollama.service`) que escucha solo en 127.0.0.1.

## Consecuencias
- Cero dependencias externas para probar: alcanza con la VM y el repo.
- Cada cambio de imagen se prueba en minutos, sin esperar a CI.
- Nadie más puede probar la imagen hasta que se publique.
- Dependemos de que el COPR siga al día; si se abandona, se cambia por otro (hay varios) o se compila.
