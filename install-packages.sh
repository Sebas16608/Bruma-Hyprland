#!/usr/bin/env bash
# DNF muestra la transacción y pide confirmación. No añade repositorios.
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"
plan=false
case "${1:-}" in
  --plan) plan=true ;;
  '') ;;
  *) printf 'Uso: bash install-packages.sh [--plan]\n' >&2; exit 2 ;;
esac
missing=()
while IFS= read -r package || [[ -n "$package" ]]; do
  [[ -n "$package" && "$package" != \#* ]] || continue
  if ! rpm -q "$package" >/dev/null 2>&1; then missing+=("$package"); fi
done < packages.txt
if ((${#missing[@]} == 0)); then printf 'Todas las dependencias están instaladas.\n'; exit 0; fi
printf 'Paquetes faltantes: %s\n' "${missing[*]}"
repos=(--repo=fedora --repo=updates)
copr=copr:copr.fedorainfracloud.org:lionheartp:Hyprland
enabled=$(LC_ALL=C dnf --cacheonly repolist --enabled)
if awk -v id="$copr" '$1 == id {found=1} END {exit !found}' <<< "$enabled"; then
  repos+=("--repo=$copr")
fi
printf 'Repositorios de esta transacción: %s\n' "${repos[*]}"
if $plan; then exit 0; fi
printf 'DNF pedirá autorización antes de instalar los paquetes.\n'
exec sudo dnf "${repos[@]}" install "${missing[@]}"
