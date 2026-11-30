#!/usr/bin/env python3
"""Controles multimedia con aviso visual opcional; sin capturar teclas."""
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys

SINK = '@DEFAULT_AUDIO_SINK@'
SOURCE = '@DEFAULT_AUDIO_SOURCE@'
ACTIONS = {
    'volume-up': ['wpctl', 'set-volume', '-l', '1', SINK, '5%+'],
    'volume-down': ['wpctl', 'set-volume', SINK, '5%-'],
    'volume-mute': ['wpctl', 'set-mute', SINK, 'toggle'],
    'mic-mute': ['wpctl', 'set-mute', SOURCE, 'toggle'],
    'brightness-up': ['brightnessctl', '-e4', '-n2', 'set', '5%+'],
    'brightness-down': ['brightnessctl', '-e4', '-n2', 'set', '5%-'],
}


def audio_state(text, kind):
    match = re.search(r'Volume:\s*([\d.]+)', text)
    if not match:
        raise ValueError('Volumen no disponible')
    return dict(kind=kind, value=min(100, max(0, round(float(match[1])*100))), muted='MUTED' in text)


def brightness_state(text):
    for row in text.splitlines():
        fields = row.split(',')
        if len(fields) >= 4 and fields[3].endswith('%'):
            return dict(kind='brightness', value=min(100, max(0, round(float(fields[3][:-1])))), muted=False)
    raise ValueError('Brillo no disponible')


def notify(state):
    runtime = os.environ.get('XDG_RUNTIME_DIR')
    if not runtime:
        return
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as connection:
            connection.settimeout(0.1)
            connection.sendto(json.dumps(state).encode(), str(Path(runtime)/'bruma-osd/events.sock'))
    except OSError:
        # El control sigue funcionando aunque el indicador no esté activo.
        pass


def main(action):
    if action not in ACTIONS:
        return 2
    result = subprocess.run(ACTIONS[action], capture_output=True, timeout=3)
    if result.returncode:
        sys.stderr.buffer.write(result.stderr)
        return result.returncode
    try:
        if action.startswith('brightness-'):
            text = subprocess.check_output(['brightnessctl', '-e4', '-m', 'info'], text=True, timeout=2)
            state = brightness_state(text)
        else:
            kind = 'microphone' if action == 'mic-mute' else 'volume'
            text = subprocess.check_output(['wpctl', 'get-volume', SOURCE if kind == 'microphone' else SINK], text=True, timeout=2)
            state = audio_state(text, kind)
        notify(state)
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) == 2 else ''))
