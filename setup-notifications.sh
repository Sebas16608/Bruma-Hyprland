#!/usr/bin/env bash
# Script local revisado. Solo instala el paquete autorizado desde Fedora.
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
if [[ ":${XDG_CURRENT_DESKTOP:-}:" != *:Hyprland:* ]]; then
    printf 'Ejecutar desde una terminal de Hyprland.\n' >&2; exit 1
fi
if ! rpm -q SwayNotificationCenter >/dev/null 2>&1; then
    sudo dnf --repo=fedora --repo=updates install SwayNotificationCenter
fi
command -v swaync >/dev/null
command -v swaync-client >/dev/null
python3 test_notifications.py
bash validate.sh
python3 switch-notifications.py
