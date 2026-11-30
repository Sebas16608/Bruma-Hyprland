#!/usr/bin/env python3
"""Hyprlock conserva su configuración base y usa el fondo elegido en la galería."""
import os
from pathlib import Path
import wallpaper_model

if __name__ == '__main__':
    base=(wallpaper_model.CONFIG/'hypr/hyprlock.conf').read_text()
    runtime=Path(os.environ['XDG_RUNTIME_DIR'])/'bruma-lock'
    runtime.mkdir(mode=0o700,exist_ok=True)
    config=runtime/'hyprlock.conf'
    try:
        text=wallpaper_model.lock_configuration(base)
    except (OSError,ValueError):
        text=base
    wallpaper_model.atomic_write(config,text)
    config.chmod(0o600)
    os.execv('/usr/bin/hyprlock',['hyprlock','--no-fade-in','--config',str(config)])
