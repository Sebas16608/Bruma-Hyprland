#!/usr/bin/env python3
"""Desplegar ajustes, presentación, tapa y diagnóstico con el respaldo de Bruma."""
import argparse,os
import install as installer

FILES='''bruma/ATAJOS.txt
bruma/bin/desktop
bruma/bin/refresh-desktop.sh
bruma/bin/panel_menus.py
bruma/bin/settings_model.py
bruma/bin/settings.py
bruma/bin/panels.py
bruma/bin/wallpaper_delete.py
bruma/bin/dock.py
bruma/bin/doctor.py
bruma/bin/bruma-doctor
hypr/modules/appearance.lua
hypr/modules/bindings.lua
waybar/config.jsonc
waybar/style.css
systemd/user/bruma-presentation.service
systemd/user/bruma-dock.service'''.splitlines()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--plan',action='store_true');args=parser.parse_args()
    if os.geteuid()==0:raise SystemExit('Ejecutar con tu usuario normal, sin sudo.')
    sources=[installer.ROOT/'config'/file for file in FILES]
    if args.plan:
        for path in FILES:print('RESPALDAR Y ACTUALIZAR',installer.CONFIG/path)
        return
    installer.sources=lambda:sources
    installer.SERVICES=['bruma-dock.service']
    installer.apply(True,offline=True)
    print('Para activar en Hyprland: bash ~/.config/bruma/bin/refresh-desktop.sh')

if __name__=='__main__':main()
