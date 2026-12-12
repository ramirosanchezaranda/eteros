#!/usr/bin/bash
# Checklist de humo automático de eterOS.
# Uso (en eterOS, con tu usuario, por SSH o en foot):
#   bash image/pruebas/humo.sh | tee ~/humo.txt
# Lo visual (login, Hyprland, teclado) se revisa a mano: ver image/pruebas/checklist-humo.md.
set -u

OK=0
FALLAS=0

chequear() {
    local descripcion="$1"
    shift
    local salida
    if salida="$("$@" 2>&1)"; then
        echo "OK     ${descripcion}"
        OK=$((OK + 1))
    else
        echo "FALLA  ${descripcion}"
        echo "${salida}" | head -n 5 | sed 's/^/         /'
        FALLAS=$((FALLAS + 1))
    fi
}

ollama_solo_local() {
    local escuchas
    escuchas="$(ss -ltnH 'sport = :11434' | awk '{print $4}')"
    [[ -n "${escuchas}" ]] || { echo "nadie escucha en el puerto 11434"; return 1; }
    if grep -qv '^127\.0\.0\.1:' <<<"${escuchas}"; then
        echo "escucha fuera de 127.0.0.1: ${escuchas}"
        return 1
    fi
}

echo "eterOS · checklist de humo · $(date -Iseconds)"
grep '^PRETTY_NAME=' /etc/os-release
rpm-ostree status --booted 2>/dev/null | grep -E 'Container|Digest|ostree-' | head -n 3
VARIANTE="$(sed -n 's/^VARIANT_ID=//p' /etc/os-release)"
echo

chequear "El sistema se llama eterOS" grep -q 'eterOS' /etc/os-release
chequear "Hay red" ping -c1 -W3 fedoraproject.org
chequear "eteros-ollama activo" systemctl is-active --quiet eteros-ollama
chequear "Ollama escucha solo en 127.0.0.1" ollama_solo_local
chequear "eterd responde por D-Bus" \
    busctl --user call com.etercore.Eter1 /com/etercore/Eter1 com.etercore.Eter1 Status
chequear "eterd activo" systemctl --user is-active --quiet eterd
chequear "Ollama disponible según eterd" bash -c 'eteros estado | grep -q "Ollama disponible: sí"'
chequear "Modelo local descargado" bash -c 'eteros estado | grep -q "Modelo descargado: sí"'
chequear "eterd responde una pregunta" timeout 300 eteros preguntar "Respondé solo con la palabra: hola"

if [[ "${VARIANTE}" == "eteros-vm" ]]; then
    case "$(systemd-detect-virt 2>/dev/null)" in
        oracle) chequear "(vm) vboxservice activo (VirtualBox)" systemctl is-active --quiet vboxservice ;;
        vmware) chequear "(vm) vmtoolsd activo (VMware)" systemctl is-active --quiet vmtoolsd ;;
    esac
    chequear "(vm) sshd activo" systemctl is-active --quiet sshd
fi

echo
echo "Errores del arranque (journalctl -b -p err): $(journalctl -b -p err --no-pager -q 2>/dev/null | wc -l) líneas"
echo "Resultado: ${OK} OK, ${FALLAS} con falla"
[[ "${FALLAS}" -eq 0 ]]
