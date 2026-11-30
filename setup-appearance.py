#!/usr/bin/env python3
"""Instalar solo la apariencia, con respaldo previo y cambios atómicos."""
import configparser
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent
CONFIG = Path(os.environ.get('XDG_CONFIG_HOME', Path.home()/'.config'))
DATA = Path(os.environ.get('XDG_DATA_HOME', Path.home()/'.local/share'))
STATE = Path(os.environ.get('XDG_STATE_HOME', Path.home()/'.local/state'))/'bruma'
FILES = ['uwsm/env-hyprland', 'bruma/bin/launch-app', 'bruma/bin/desktop',
         'bruma/bin/theme-session.py', 'bruma/bin/apply-appearance.sh',
         'bruma/theme/Bruma.colors', 'bruma/theme/dolphin.ini',
         'hypr/modules/bindings.lua', 'systemd/user/bruma-theme.service']


def apply():
    for tool in ['kwriteconfig6', 'gsettings', 'dconf']:
        if not shutil.which(tool):
            raise SystemExit('Falta dependencia: '+tool)
    with tempfile.TemporaryDirectory() as folder:
        merged = Path(folder)/'dolphinrc'
        if (CONFIG/'dolphinrc').exists():
            shutil.copy2(CONFIG/'dolphinrc', merged)
        else:
            merged.touch()
        settings = configparser.ConfigParser(interpolation=None)
        settings.optionxform = str
        settings.read(ROOT/'config/bruma/theme/dolphin.ini')
        for section in settings.sections():
            for key, value in settings[section].items():
                args = ['kwriteconfig6', '--file', str(merged)]
                for group in section.split(']['):
                    args += ['--group', group]
                subprocess.run([*args, '--key', key, value], check=True, timeout=10)
        entries = [(ROOT/'config'/p, CONFIG/p) for p in FILES]
        entries += [(ROOT/'config/bruma/theme/Bruma.colors', DATA/'color-schemes/Bruma.colors'),
                    (merged, CONFIG/'dolphinrc')]
        link = CONFIG/'systemd/user/graphical-session.target.wants/bruma-theme.service'
        for target in [p for _, p in entries]+[link]:
            for parent in target.parents:
                if parent.is_symlink():
                    raise SystemExit('Revisar directorio enlazado: '+str(parent))
            if target.is_dir():
                raise SystemExit('El destino es un directorio: '+str(target))
        if os.path.lexists(link) and (not link.is_symlink() or os.readlink(link) != '../bruma-theme.service'):
            raise SystemExit('Revisar habilitación existente: '+str(link))
        backup = STATE/('backup-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-appearance')
        backup.mkdir(parents=True, mode=0o700)
        records = []
        for index, (source, target) in enumerate(entries):
            existed = os.path.lexists(target)
            record = {'path': str(target), 'existed': existed}
            if existed:
                name = str(index)+'-'+target.name
                shutil.copy2(target, backup/name, follow_symlinks=False)
                record['backup'] = name
            records.append(record)
        records.append({'path': str(link), 'existed': os.path.lexists(link), 'symlink': '../bruma-theme.service'})
        (backup/'appearance-manifest.json').write_text(json.dumps(records, indent=2)+'\n')
        for source, target in entries:
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name('.bruma-'+uuid.uuid4().hex)
            try:
                shutil.copy2(source, temporary)
                os.replace(temporary, target)
            finally:
                temporary.unlink(missing_ok=True)
        link.parent.mkdir(parents=True, exist_ok=True)
        if not os.path.lexists(link):
            link.symlink_to('../bruma-theme.service')
        print('Apariencia instalada. Respaldo:', backup)
        print('Activar en Hyprland: bash ~/.config/bruma/bin/apply-appearance.sh')


if __name__ == '__main__':
    apply()
