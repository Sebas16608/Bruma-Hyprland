#!/usr/bin/env bash
# Revisado localmente: instala faltantes, valida, respalda y activa el fondo.
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
bash install-packages.sh
bash validate.sh
python3 install.py apply --activate
if [[ ":${XDG_CURRENT_DESKTOP:-}:" == *:Hyprland:* ]]; then
    systemctl --user start bruma-wallpaper.service
    hyprctl reload config-only
fi
printf 'Fondo preparado; enfoque por cursor activado.\n'
