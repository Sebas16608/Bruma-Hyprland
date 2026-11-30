#!/usr/bin/env python3
"""Preferencia oscura del portal GTK, restaurada al terminar Hyprland."""
import json
import os
from pathlib import Path
import subprocess
import sys

KEY = '/org/gnome/desktop/interface/color-scheme'
VALUE = "'prefer-dark'"


def command(*args):
    return subprocess.check_output(args, text=True, timeout=10).strip()


def apply(state):
    state.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not state.exists():
        original = command('dconf', 'read', KEY)
        temporary = state.with_suffix('.tmp')
        temporary.write_text(json.dumps({'original': original})+'\n')
        temporary.chmod(0o600)
        temporary.replace(state)
    command('gsettings', 'set', 'org.gnome.desktop.interface', 'color-scheme', 'prefer-dark')
    if command('gsettings', 'get', 'org.gnome.desktop.interface', 'color-scheme') != VALUE:
        raise RuntimeError('No se pudo activar la preferencia oscura')


def restore(state):
    if not state.exists():
        return
    original = json.loads(state.read_text())['original']
    # Conservar una elección posterior hecha por el usuario.
    if command('dconf', 'read', KEY) == VALUE:
        if original:
            command('dconf', 'write', KEY, original)
        else:
            command('dconf', 'reset', KEY)
    state.unlink()


if __name__ == '__main__':
    state = Path(os.environ.get('XDG_STATE_HOME', Path.home()/'.local/state'))/'bruma/theme-session.json'
    if sys.argv[1:] == ['start']:
        apply(state)
    elif sys.argv[1:] == ['stop']:
        restore(state)
    else:
        sys.exit('Uso: theme-session.py start|stop')
