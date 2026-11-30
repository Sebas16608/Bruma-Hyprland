#!/usr/bin/env bash
set -euo pipefail
if [[ ":${XDG_CURRENT_DESKTOP:-}:" != *:Hyprland:* ]]; then
    printf 'Ejecutar dentro de Hyprland.\n' >&2; exit 1
fi
source "$(dirname -- "$(realpath -- "$0")")/../../uwsm/env-hyprland"
systemctl --user import-environment ELECTRON_OZONE_PLATFORM_HINT CHROMIUM_USER_FLAGS
dbus-update-activation-environment --systemd ELECTRON_OZONE_PLATFORM_HINT CHROMIUM_USER_FLAGS
printf 'Variable Electron importada. Guarda tu trabajo y vuelve a abrir las aplicaciones\n'
printf 'desde Super+Espacio para aplicar Wayland. Las ventanas actuales no se cierran.\n'
