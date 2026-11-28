#!/usr/bin/env bash
# La corrección de terminales fue revertida. Solo recargar el estado restaurado.
set -euo pipefail
hyprctl reload config-only
printf 'Configuración anterior recargada.\n'
