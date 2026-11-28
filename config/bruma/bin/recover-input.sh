#!/usr/bin/env bash
# Recuperación no destructiva desde TTY. No cierra apps de trabajo ni la sesión.
set -u
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
report="$XDG_RUNTIME_DIR/bruma-input-recovery.txt"
ctl=(hyprctl -i 0)
{
 printf '=== Errores de configuración ===\n'
 "${ctl[@]}" configerrors
 printf '\n=== Reiniciar estado de entrada ===\n'
 # Fuzzel no contiene documentos: cerrarlo libera su posible foco exclusivo.
 pkill -u "$(id -u)" -x fuzzel || true
 "${ctl[@]}" eval 'hl.dispatch(hl.dsp.submap("reset"))'
 "${ctl[@]}" eval 'hl.dispatch(hl.dsp.release_input_capture())'
 "${ctl[@]}" reload config-only
 printf '\n=== Errores después de recargar ===\n'
 "${ctl[@]}" configerrors
 printf '\n=== Atajos registrados ===\n'
 "${ctl[@]}" -j binds | python3 -c 'import json,sys; b=json.load(sys.stdin); print("Cantidad:",len(b)); print("Teclas:",", ".join(str(x.get("key","?")) for x in b[:15]))'
} 2>&1 | tee "$report"
printf '\nRegistro: %s\nVuelve al escritorio con Ctrl+Alt+F3 y prueba Super+Enter.\n' "$report"
