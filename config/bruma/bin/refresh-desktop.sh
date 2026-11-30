#!/usr/bin/env bash
# Recarga unidades y panel; no modifica redes ni cierra aplicaciones de trabajo.
set -euo pipefail
if [[ ":${XDG_CURRENT_DESKTOP:-}:" != *:Hyprland:* ]]; then
 printf 'Ejecutar dentro de la sesión Hyprland.\n' >&2; exit 1
fi
systemctl --user daemon-reload
systemctl --user start bruma-osd.service
hyprctl reload config-only
systemctl --user restart bruma-waybar.service bruma-wallpaper.service
printf 'Panel, ajustes y galería de fondos listos.\n'
