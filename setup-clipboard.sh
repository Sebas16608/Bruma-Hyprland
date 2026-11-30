#!/usr/bin/env bash
# Revisado: instala faltantes desde repos autorizados y activa historial de sesión.
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
bash install-packages.sh
bash validate.sh
python3 install.py apply --activate
if [[ ":${XDG_CURRENT_DESKTOP:-}:" == *:Hyprland:* ]]; then
    systemctl --user start bruma-clipboard.service
    hyprctl reload config-only
    systemctl --user restart bruma-waybar.service
fi
printf 'Portapapeles listo: Super+Shift+V.\n'
