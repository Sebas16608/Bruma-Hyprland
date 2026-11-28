#!/usr/bin/env bash
# Revisado, escrito localmente. Nunca se ejecuta automáticamente.
# DNF muestra la transacción y pide confirmación. No añade repositorios.
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
missing=()
while IFS= read -r package; do
  if ! rpm -q "$package" >/dev/null 2>&1; then missing+=("$package"); fi
done < packages.txt
if ((${#missing[@]} == 0)); then printf 'Todas las dependencias están instaladas.\n'; exit 0; fi
printf 'Paquetes faltantes: %s\n' "${missing[*]}"
exec sudo dnf --repo=fedora --repo=updates --repo=copr:copr.fedorainfracloud.org:lionheartp:Hyprland install "${missing[@]}"
