#!/usr/bin/env bash
# Activar desde una terminal de Hyprland; no cierra aplicaciones.
set -euo pipefail
if [[ ":${XDG_CURRENT_DESKTOP:-}:" != *:Hyprland:* ]]; then
    printf 'Ejecutar dentro de Hyprland.\n' >&2; exit 1
fi
source "$(dirname -- "$(realpath -- "$0")")/../../uwsm/env-hyprland"
variables=(GTK_THEME QT_QPA_PLATFORMTHEME QT_STYLE_OVERRIDE QT_QUICK_CONTROLS_STYLE XCURSOR_THEME XCURSOR_SIZE HYPRCURSOR_SIZE)
systemctl --user import-environment "${variables[@]}"
dbus-update-activation-environment --systemd "${variables[@]}"
systemctl --user daemon-reload
systemctl --user start bruma-theme.service
hyprctl reload config-only
printf 'Modo oscuro activado. Vuelve a abrir Dolphin con Super+E.\n'
printf 'Para Chromium, guarda tu trabajo, ciérralo por completo y ábrelo desde Super+Espacio.\n'
