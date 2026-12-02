#!/usr/bin/env bash
# Instalar solo el motor faltante; no añadir repositorios ni eliminar Hyprpaper.
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
if ! rpm -q awww >/dev/null 2>&1; then
    repos=(--repo=fedora --repo=updates)
    copr=copr:copr.fedorainfracloud.org:lionheartp:Hyprland
    enabled=$(LC_ALL=C dnf --cacheonly repolist --enabled)
    if awk -v id="$copr" '$1 == id {found=1} END {exit !found}' <<< "$enabled"; then
        repos+=("--repo=$copr")
    fi
    printf 'Se necesita awww. DNF mostrará la transacción antes de confirmarla.\n'
    sudo dnf "${repos[@]}" install awww
fi
command -v awww >/dev/null
command -v awww-daemon >/dev/null
python3 setup-wallpaper-transitions.py
