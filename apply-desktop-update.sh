#!/usr/bin/env bash
# Aplicar configuraciones ya respaldadas y recargar solo la sesión Hyprland.
set -euo pipefail
if [[ ":${XDG_CURRENT_DESKTOP:-}:" != *:Hyprland:* ]]; then
 printf 'Ejecutar desde una terminal de Hyprland.\n' >&2; exit 1
fi
hyprctl reload config-only
systemctl --user restart bruma-waybar.service
printf 'Atajos, capturas y barra actualizados.\n'
