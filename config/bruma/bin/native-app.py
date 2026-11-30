#!/usr/bin/env python3
"""Wayland para aplicaciones Chromium/Electron conocidas en Bruma/Hyprland."""
import os
from pathlib import Path
import shlex
import subprocess
import sys

CONFIG = Path(os.environ.get('XDG_CONFIG_HOME', Path.home()/'.config'))
CHROMIUM = {'chromium', 'chromium-browser'}
ELECTRON = {'code', 'code-insiders', 'codium', 'discord', 'Discord', 'spotify', 'postman', 'Postman', 'obsidian'}
FLATPAKS = {'com.spotify.Client', 'com.discordapp.Discord', 'com.visualstudio.code',
            'com.vscodium.codium', 'com.getpostman.Postman', 'md.obsidian.Obsidian'}
FLAGS = ['--enable-features=UseOzonePlatform', '--ozone-platform=wayland']


def read_flags(path):
    try:
        return shlex.split(path.read_text(), comments=True)
    except FileNotFoundError:
        return []


def fedora_defaults():
    if os.environ.get('CHROMIUM_USER_FLAGS'):
        return shlex.split(os.environ['CHROMIUM_USER_FLAGS'])
    if not Path('/etc/chromium/chromium.conf').is_file():
        return []
    # Archivo local de Fedora revisado; no scripts de internet ni cambios en /etc.
    result = subprocess.run(['/bin/bash', '--noprofile', '--norc', '-c',
        'source /etc/chromium/chromium.conf; printf "%s" "$CHROMIUM_FLAGS"'],
        capture_output=True, text=True, timeout=5, check=True,
        env=dict(os.environ, WAYLAND_DISPLAY=os.environ.get('WAYLAND_DISPLAY') or 'wayland-0'))
    return shlex.split(result.stdout)


def extract(args):
    """Separar features y backend sin consumir URLs, archivos ni el delimitador --."""
    rest = []; features = []; index = 0
    while index < len(args):
        arg = args[index]
        if arg == '--':
            rest += args[index:]; break
        if arg.startswith('--enable-features='):
            features += arg.split('=', 1)[1].split(',')
        elif arg == '--enable-features' and index+1 < len(args):
            index += 1; features += args[index].split(',')
        elif arg.startswith(('--ozone-platform=', '--ozone-platform-hint=')):
            pass
        elif arg in ('--ozone-platform', '--ozone-platform-hint') and index+1 < len(args) and args[index+1] in ('x11', 'wayland', 'auto'):
            index += 1
        else:
            rest.append(arg)
        index += 1
    return rest, features


def app_arguments(args, requested=FLAGS, defaults=()):
    rest, features = extract(list(args))
    wanted, extra = extract(list(requested))
    _, inherited = extract(list(defaults))
    enabled = list(dict.fromkeys(feature for feature in [*inherited, *features, *extra] if feature))
    return ([('--enable-features='+','.join(enabled))] if enabled else []) + ['--ozone-platform=wayland', *wanted, *rest]


def flatpak_defaults(app):
    config = Path.home()/'.var/app'/app/'config'
    if app == 'com.spotify.Client':
        return read_flags(config/'spotify-flags.conf')
    if app == 'md.obsidian.Obsidian':
        # Feature presente en el wrapper instalado de Flathub, antes de "$@".
        return ['--enable-features=WaylandWindowDecorations', *read_flags(config/'obsidian/user-flags.conf')]
    return []


def command(args):
    if not args or 'Hyprland' not in os.environ.get('XDG_CURRENT_DESKTOP', '').split(':'):
        return args
    binary = Path(args[0]).name
    if binary in ('steam', 'steam-runtime', 'steam-native'):
        # Solo escala la interfaz de Steam; conservar URIs y argumentos de juegos.
        return ['env', 'STEAM_FORCE_DESKTOPUI_SCALING=1', *args]
    if binary in CHROMIUM:
        requested = read_flags(CONFIG/'chromium-flags.conf') or FLAGS
        return [args[0], *app_arguments(args[1:], requested, fedora_defaults())]
    if binary in ELECTRON:
        return [args[0], *app_arguments(args[1:])]
    if binary == 'flatpak' and len(args) > 2 and args[1] == 'run':
        for index in range(2, len(args)):
            app = args[index]
            if app in FLATPAKS:
                # Opciones de Flatpak ANTES del ID; flags de la aplicación DESPUÉS.
                prefix = args[:index]
                return [*prefix, '--socket=wayland', '--env=ELECTRON_OZONE_PLATFORM_HINT=auto', app,
                        *app_arguments(args[index+1:], defaults=flatpak_defaults(app))]
    return args


if __name__ == '__main__':
    if sys.argv[1:] == ['--chromium-env']:
        # Fedora expande CHROMIUM_USER_FLAGS como una lista de flags sin shell eval.
        flags=app_arguments(fedora_defaults(), read_flags(CONFIG/'chromium-flags.conf') or FLAGS)
        print(' '.join(flags))
        sys.exit(0)
    args = command(sys.argv[1:])
    if not args:
        sys.exit('Uso: native-app.py comando [argumentos…]')
    os.execvpe(args[0], args, dict(os.environ, ELECTRON_OZONE_PLATFORM_HINT='auto'))
