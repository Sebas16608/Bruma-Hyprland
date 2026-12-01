#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Entrada local y bootstrap HTTPS de Bruma. No ejecutar todo el script con sudo.
set -euo pipefail

usage() {
  cat <<'HELP'
Bruma · instalador para Fedora 44 / Hyprland 0.57.x / UWSM
Uso: bash install.sh [--plan] [--no-dolphin] [--directory RUTA] [--ref RAMA_O_TAG]

  --plan          Mostrar dependencias y archivos; no instalar ni aplicar.
  --no-dolphin    Conservar la apariencia y preferencias actuales de Dolphin.
  --directory     Checkout descargado (por defecto ~/.local/share/bruma-dotfiles).
  --ref           Rama o etiqueta de GitHub (por defecto main).
  --help          Mostrar esta ayuda.

La instalación inicial se ejecuta desde Plasma/GNOME/TTY, fuera de Hyprland.
DNF pide confirmación para dependencias faltantes. No se añaden repositorios,
no se eliminan escritorios ni se cambia el gestor de inicio de sesión.
HELP
}

die() { printf 'Bruma: %s\n' "$*" >&2; exit 1; }
bruma_plan=false
bruma_dolphin=true
bruma_dir="${XDG_DATA_HOME:-$HOME/.local/share}/bruma-dotfiles"
bruma_ref=main
while (($#)); do
  case "$1" in
    --plan) bruma_plan=true; shift ;;
    --no-dolphin) bruma_dolphin=false; shift ;;
    --directory|--ref)
      (($# >= 2)) || die "Falta el valor de $1"
      if [[ "$1" == --directory ]]; then bruma_dir=$2; else bruma_ref=$2; fi
      shift 2 ;;
    --help|-h) usage; exit 0 ;;
    *) die "Opción desconocida: $1. Usa --help." ;;
  esac
done
[[ "$bruma_ref" =~ ^[[:alnum:]][[:alnum:]_./-]*$ && "$bruma_ref" != *..* ]] || die 'Rama o etiqueta no válida.'

if ! $bruma_plan && ((EUID == 0)); then
  die 'Ejecuta el instalador con tu usuario normal. Solo DNF usará sudo.'
fi
[[ -r /etc/os-release ]] || die 'No se puede identificar la distribución.'
# Archivo de la distribución, no un script descargado.
source /etc/os-release
[[ "${ID:-}" == fedora && "${VERSION_ID:-}" == 44 ]] || die 'Esta versión se ha preparado para Fedora 44.'
[[ ! -e /run/ostree-booted ]] || die 'Este instalador usa DNF en Fedora tradicional; no se aplica sobre Fedora Atomic.'
bruma_running=false
if [[ ":${XDG_CURRENT_DESKTOP:-}:" == *:Hyprland:* || -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]]; then
  bruma_running=true
elif command -v pgrep >/dev/null && pgrep -u "$(id -u)" -x Hyprland >/dev/null; then
  bruma_running=true
fi
if ! $bruma_plan && $bruma_running; then
  die 'Para instalar, guarda el trabajo y ejecuta desde Plasma, GNOME o una TTY fuera de Hyprland. --plan sí puede usarse aquí.'
fi

bruma_script=${BASH_SOURCE[0]:-}
[[ -n "$bruma_script" && -f "$bruma_script" ]] || die 'Descarga install.sh a un archivo antes de ejecutarlo.'
bruma_root=$(cd -- "$(dirname -- "$(realpath -- "$bruma_script")")" && pwd)
if [[ ! -f "$bruma_root/install.py" || ! -f "$bruma_root/config/hypr/hyprland.lua" ]]; then
  # Descargar solo el repositorio conocido; no ejecutar hooks ni sobrescribir trabajos.
  bruma_bootstrap=()
  command -v git >/dev/null || bruma_bootstrap+=(git)
  command -v python3 >/dev/null || bruma_bootstrap+=(python3)
  if ((${#bruma_bootstrap[@]})); then
    if $bruma_plan; then die "Para descargar la fuente hacen falta: ${bruma_bootstrap[*]}"; fi
    printf 'Dependencias del bootstrap: %s\n' "${bruma_bootstrap[*]}"
    sudo dnf --repo=fedora --repo=updates install "${bruma_bootstrap[@]}"
  fi
  [[ ! -L "$bruma_dir" ]] || die 'El directorio de descarga es un enlace simbólico.'
  bruma_dir=$(realpath -m -- "$bruma_dir")
  bruma_url=https://github.com/Sebas16608/Bruma-Hyprland.git
  [[ ! -L "$bruma_dir" ]] || die 'El directorio de descarga es un enlace simbólico.'
  if [[ -e "$bruma_dir" ]]; then
    [[ -d "$bruma_dir/.git" ]] || die "El destino ya existe y no es un checkout: $bruma_dir"
    bruma_origin=$(git -C "$bruma_dir" remote get-url origin)
    [[ "$bruma_origin" == "$bruma_url" ]] || die 'El destino pertenece a otro repositorio.'
    [[ -z "$(git -C "$bruma_dir" status --porcelain)" ]] || die 'El checkout tiene cambios locales; se conservaron. Revísalos antes de actualizar.'
    git -C "$bruma_dir" fetch origin "$bruma_ref"
    git -C "$bruma_dir" -c core.hooksPath=/dev/null merge --ff-only FETCH_HEAD
  else
    mkdir -p -- "$(dirname -- "$bruma_dir")"
    bruma_download=$(mktemp -d "$(dirname -- "$bruma_dir")/.bruma-clone.XXXXXX")
    git -c core.hooksPath=/dev/null clone --depth=1 --branch "$bruma_ref" -- "$bruma_url" "$bruma_download/repo"
    mv -T -- "$bruma_download/repo" "$bruma_dir"
    rmdir -- "$bruma_download"
  fi
  bruma_args=()
  if $bruma_plan; then bruma_args+=(--plan); fi
  if ! $bruma_dolphin; then bruma_args+=(--no-dolphin); fi
  exec bash "$bruma_dir/install.sh" "${bruma_args[@]}"
fi

cd -- "$bruma_root"
command -v python3 >/dev/null || die 'Falta python3 para comprobar y aplicar los dotfiles.'
printf 'Fuente: %s\n' "$bruma_root"
git -C "$bruma_root" rev-parse --short HEAD 2>/dev/null || true
if $bruma_plan; then
  bash install-packages.sh --plan
  python3 install.py plan
  printf 'Dolphin: %s\n' "$bruma_dolphin"
  exit 0
fi

# Evitar dos servidores de notificaciones en una instalación anterior a Bruma.
for bruma_old in bruma-mako.service mako.service; do
  for bruma_target in graphical-session.target default.target; do
    bruma_link="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/$bruma_target.wants/$bruma_old"
    if [[ -e "$bruma_link" || -L "$bruma_link" ]]; then
      die "Hay un servicio Mako habilitado ($bruma_link). Migra primero con setup-notifications.sh desde esa sesión Hyprland. No se han aplicado cambios."
    fi
  done
done

bash install-packages.sh
bruma_version=$(Hyprland --version)
[[ "$bruma_version" =~ Hyprland[[:space:]]+0\.57\. ]] || die 'Se requiere Hyprland 0.57.x con configuración Lua. No se modificaron los dotfiles.'
[[ -f /usr/share/wayland-sessions/hyprland-uwsm.desktop ]] || die 'Falta la sesión hyprland-uwsm.desktop del paquete de Hyprland; no se modifica SDDM para crearla.'
bash validate.sh
python3 test_notifications.py
python3 install.py apply --activate --offline
if $bruma_dolphin; then python3 setup-appearance.py; fi

printf '\nBruma instalado. Los respaldos están en %s/bruma/\n' "${XDG_STATE_HOME:-$HOME/.local/state}"
printf 'Guarda tu trabajo y selecciona Hyprland (uwsm-managed) al iniciar sesión.\n'
printf 'Las aplicaciones de la sesión actual no se han cerrado.\n'
