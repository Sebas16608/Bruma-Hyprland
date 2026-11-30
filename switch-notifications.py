#!/usr/bin/env python3
"""Migración de Mako al centro Bruma, con recuperación si falla el arranque."""
import contextlib
from datetime import datetime
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
OLD = 'bruma-mako.service'
NEW = 'swaync.service'


def run(*args, check=True):
    try:
        return subprocess.run(args, check=check, capture_output=True, text=True, timeout=20)
    except subprocess.CalledProcessError as error:
        raise RuntimeError(error.stderr.strip() or str(error)) from error


def systemctl(*args, check=True):
    return run('systemctl', '--user', *args, check=check)


def wait_ready():
    for _ in range(30):
        result = run('swaync-client', '--get-dnd', '--skip-wait', check=False)
        if result.returncode == 0 and result.stdout.strip() in ('true', 'false') and systemctl('is-active', '--quiet', NEW, check=False).returncode == 0:
            return
        time.sleep(0.2)
    raise RuntimeError('El centro de notificaciones no respondió.')


def activate(installer, backup, state):
    try:
        systemctl('daemon-reload')
        systemctl('disable', '--now', OLD)
        systemctl('enable', NEW)
        systemctl('restart', NEW)
        wait_ready()
        if state['dnd']:
            run('swaync-client', '--dnd-on', '--skip-wait')
        run('hyprctl', 'reload', 'config-only')
        systemctl('restart', 'bruma-waybar.service')
    except Exception as error:
        systemctl('disable', '--now', NEW, check=False)
        installer['rollback'](backup)
        systemctl('daemon-reload')
        if state['enabled']:
            systemctl('enable', OLD)
        if state.get('native_active'):
            if state.get('native_enabled'):
                systemctl('enable', NEW)
            systemctl('start', NEW)
            if state['dnd']:
                run('swaync-client', '--dnd-on', '--skip-wait', check=False)
        elif state['active']:
            systemctl('start', OLD)
            if state['dnd']:
                run('makoctl', 'mode', '-a', 'do-not-disturb', check=False)
        run('hyprctl', 'reload', 'config-only', check=False)
        systemctl('restart', 'bruma-waybar.service', check=False)
        raise RuntimeError('Falló el cambio; se restauraron los archivos y el servicio anterior. Causa: '+str(error)) from error


def main():
    if 'Hyprland' not in os.environ.get('XDG_CURRENT_DESKTOP', '').split(':'):
        raise SystemExit('Ejecutar desde una terminal de Hyprland.')
    # Solo lee estado de servicio/modo, nunca el contenido de las notificaciones.
    systemctl('show', '--property=Version')
    state = {
        'enabled': systemctl('is-enabled', OLD, check=False).stdout.strip() in ('enabled', 'enabled-runtime'),
        'active': systemctl('is-active', '--quiet', OLD, check=False).returncode == 0,
        'native_enabled': systemctl('is-enabled', NEW, check=False).stdout.strip() in ('enabled', 'enabled-runtime'),
        'native_active': systemctl('is-active', '--quiet', NEW, check=False).returncode == 0,
        'dnd': False,
    }
    if state['native_active']:
        state['dnd'] = run('swaync-client', '--get-dnd', '--skip-wait', check=False).stdout.strip() == 'true'
    elif state['active']:
        state['dnd'] = 'do-not-disturb' in run('makoctl', 'mode', check=False).stdout.splitlines()
    original = sys.argv
    try:
        sys.argv = [str(ROOT/'install.py'), 'plan']
        with contextlib.redirect_stdout(io.StringIO()):
            installer = runpy.run_path(str(ROOT/'install.py'))
    finally:
        sys.argv = original
    backup = installer['apply'](False)
    (backup/'notification-migration.json').write_text(json.dumps(state, indent=2)+'\n')
    activate(installer, backup, state)
    print('Centro de notificaciones activo. Respaldo:', backup)
    print('Campana: abrir historial. Clic derecho o Super+N: No molestar.')
    print('Super+Shift+N: abrir/cerrar el centro. Esc o clic fuera: cerrar.')
    print('El historial nuevo empieza con las notificaciones recibidas desde este cambio.')


if __name__ == '__main__':
    main()
