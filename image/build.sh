#!/usr/bin/bash
# Corre DENTRO del build de la imagen (lo llama image/Containerfile).
# /ctx es el contexto de solo lectura: build.sh, paquetes.txt, system_files, variantes y eterd.
set -euo pipefail

VARIANT="${VARIANT:?falta VARIANT (vm o nvidia)}"
CTX=/ctx
FEDORA="$(rpm -E %fedora)"
DIR_VARIANTE="${CTX}/variantes/${VARIANT}"

if [[ ! -d "${DIR_VARIANTE}" ]]; then
    echo "ERROR: no existe la variante '${VARIANT}' en image/variantes/" >&2
    exit 1
fi

echo "==> eterOS · variante ${VARIANT} · Fedora ${FEDORA}"

# --- 1. Repos extra ---------------------------------------------------------
# Hyprland no está en los repos oficiales de Fedora 43/44: viene del COPR nett00n/hyprland.
COPR_HYPRLAND=/etc/yum.repos.d/_copr_nett00n-hyprland.repo
curl -fsSL -o "${COPR_HYPRLAND}" \
    "https://copr.fedorainfracloud.org/coprs/nett00n/hyprland/repo/fedora-${FEDORA}/nett00n-hyprland-fedora-${FEDORA}.repo"

# --- 2. Paquetes --------------------------------------------------------------
mapfile -t PAQUETES < <(
    sed -e 's/#.*//' -e 's/[[:space:]]*$//' "${CTX}/paquetes.txt" "${DIR_VARIANTE}/paquetes.txt" |
        grep -v '^[[:space:]]*$'
)
echo "==> Instalando: ${PAQUETES[*]}"
dnf -y install "${PAQUETES[@]}"

# El COPR no queda habilitado en el sistema final: las actualizaciones llegan con la imagen.
rm -f "${COPR_HYPRLAND}"

# --- 3. Archivos del sistema --------------------------------------------------
cp -a "${CTX}/system_files/." /
if [[ -d "${DIR_VARIANTE}/system_files" ]]; then
    cp -a "${DIR_VARIANTE}/system_files/." /
fi
chmod 0755 /usr/bin/eteros-sesion

# --- 4. eterd en su propio entorno de Python ----------------------------------
cp -a "${CTX}/eterd" /tmp/eterd-src
rm -rf /tmp/eterd-src/.venv
python3 -m venv /usr/lib/eterd/venv
SKIP_CYTHON=1 /usr/lib/eterd/venv/bin/pip install --no-cache-dir --disable-pip-version-check /tmp/eterd-src
install -Dm0644 "${CTX}/eterd/config/eterd.toml" /usr/share/eteros/eterd.toml
ln -sf /usr/lib/eterd/venv/bin/eterd /usr/bin/eterd
ln -sf /usr/lib/eterd/venv/bin/eteros /usr/bin/eteros
rm -rf /tmp/eterd-src

# --- 5. Usuario del greeter ---------------------------------------------------
# En sistemas bootc los usuarios de sistema se declaran con sysusers.d.
if ! grep -rqs '^u[[:space:]]\+greetd[[:space:]]' /usr/lib/sysusers.d/; then
    echo 'u greetd - "Greeter de greetd" /var/lib/greetd' > /usr/lib/sysusers.d/eteros-greetd.conf
fi

# --- 6. Servicios -------------------------------------------------------------
systemctl enable greetd.service
ln -sf /usr/lib/systemd/system/greetd.service /etc/systemd/system/display-manager.service
systemctl enable eteros-ollama.service
# Si el paquete de Fedora trae su propio servicio, queda apagado: usamos eteros-ollama.
systemctl disable ollama.service 2>/dev/null || true
systemctl --global enable eterd.service
systemctl set-default graphical.target

# --- 7. Lo propio de la variante ----------------------------------------------
if [[ -f "${DIR_VARIANTE}/post.sh" ]]; then
    bash "${DIR_VARIANTE}/post.sh"
fi

# --- 8. Nombre del sistema ----------------------------------------------------
sed -i "s/^PRETTY_NAME=.*/PRETTY_NAME=\"eterOS (Fedora ${FEDORA})\"/" /usr/lib/os-release
if grep -q '^VARIANT_ID=' /usr/lib/os-release; then
    sed -i "s/^VARIANT_ID=.*/VARIANT_ID=eteros-${VARIANT}/" /usr/lib/os-release
else
    echo "VARIANT_ID=eteros-${VARIANT}" >> /usr/lib/os-release
fi

dnf clean all
echo "==> Listo"
