#!/usr/bin/bash
# Variante vm: lo que se habilita además de lo común.
set -euo pipefail

systemctl enable sshd.service
systemctl enable vmtoolsd.service
systemctl enable vboxservice.service
