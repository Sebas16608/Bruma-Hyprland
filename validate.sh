#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
repo=$PWD
XDG_CONFIG_HOME="$repo/config" Hyprland --verify-config -c "$repo/config/hypr/hyprland.lua" | tee /dev/stderr | grep -q 'config ok'
bash -n config/bruma/bin/desktop install-packages.sh
python3 - <<'PYCHECK'
import ast,json,pathlib
for file in [pathlib.Path('install.py'),*pathlib.Path('config/bruma/bin').glob('*.py')]:ast.parse(file.read_text())
json.loads(pathlib.Path('config/waybar/config.jsonc').read_text())
PYCHECK
# La verificación de unidades requiere un user manager accesible y sus binarios.
if command -v waybar >/dev/null && command -v hypridle >/dev/null && command -v hyprlock >/dev/null && command -v swaync >/dev/null; then
    fuzzel --config="$repo/config/fuzzel/fuzzel.ini" --check-config
    if systemctl --user show-environment >/dev/null 2>&1; then
        systemd-analyze --user verify config/systemd/user/*.service
    else
        printf 'PENDIENTE: verificación systemd requiere acceso al bus de usuario fuera del sandbox.\n'
    fi
else
    printf 'PENDIENTE: verificar unidades al instalar los binarios faltantes.\n'
fi
printf 'Validación disponible terminada; revisar cualquier PENDIENTE anterior.\n'
