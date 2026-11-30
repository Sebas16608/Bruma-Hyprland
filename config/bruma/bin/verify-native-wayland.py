#!/usr/bin/env python3
"""Mostrar solo clase/backend de ventanas objetivo, sin títulos ni contenido."""
import json
import subprocess
clients = json.loads(subprocess.check_output(['hyprctl', '-j', 'clients'], text=True, timeout=5))
found = False
for client in clients:
    name = client.get('class', '')
    if any(app in name.lower() for app in ('chromium', 'spotify', 'discord', 'code', 'postman', 'obsidian')):
        print(name+': '+('Xwayland' if client.get('xwayland') else 'Wayland nativo'))
        found = True
if not found:
    print('Abre una aplicación objetivo desde Super+Espacio y vuelve a comprobar.')
