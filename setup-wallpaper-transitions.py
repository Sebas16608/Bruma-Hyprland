#!/usr/bin/env python3
"""Instalación acotada con respaldo y rollback; ejecutarla en la sesión Hyprland."""
import datetime,json,os,pathlib,shutil,subprocess,uuid

ROOT=pathlib.Path(__file__).resolve().parent
CONFIG=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',pathlib.Path.home()/'.config'))
STATE=pathlib.Path(os.environ.get('XDG_STATE_HOME',pathlib.Path.home()/'.local/state'))/'bruma'

def run(*args):
    return subprocess.run(args,check=True,capture_output=True,text=True,timeout=30)

def main():
    if os.geteuid()==0:raise SystemExit('Ejecutar con tu usuario normal, sin sudo.')
    if 'Hyprland' not in os.environ.get('XDG_CURRENT_DESKTOP','').split(':'):
        raise SystemExit('Ejecutar desde una terminal dentro de Hyprland.')
    if not all(shutil.which(c) for c in ('awww','awww-daemon')):
        raise SystemExit('Falta awww; ejecutar setup-wallpaper-transitions.sh.')
    run('systemctl','--user','show-environment')
    paths=[pathlib.Path(p) for p in ('bruma/bin/wallpaper_model.py','bruma/bin/wallpaper-daemon.py','systemd/user/bruma-wallpaper.service')]
    paths+=sorted(p.relative_to(ROOT/'config') for p in (ROOT/'config/bruma/wallpapers/comunidad').glob('*') if p.is_file())
    for rel in paths:
        dst=CONFIG/rel
        for parent in (CONFIG,*dst.parents):
            if parent==CONFIG.parent:break
            if parent.is_symlink():raise SystemExit('Directorio enlazado: '+str(parent))
        if dst.is_dir():raise SystemExit('El destino es un directorio: '+str(dst))
    backup=STATE/('backup-transitions-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    backup.mkdir(parents=True,mode=0o700)
    records=[]
    for rel in paths:
        dst=CONFIG/rel
        if dst.is_file() and not dst.is_symlink() and dst.read_bytes()==(ROOT/'config'/rel).read_bytes():continue
        existed=os.path.lexists(dst)
        if existed:
            saved=backup/rel;saved.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(dst,saved,follow_symlinks=False)
        records.append((rel,existed))
    (backup/'manifest.json').write_text(json.dumps([{'path':str(p),'existed':e} for p,e in records],indent=2)+'\n')
    changed=[]
    try:
        for rel,existed in records:
            dst=CONFIG/rel;dst.parent.mkdir(parents=True,exist_ok=True)
            temp=dst.parent/('.bruma-'+uuid.uuid4().hex)
            try:shutil.copy2(ROOT/'config'/rel,temp);os.replace(temp,dst)
            finally:temp.unlink(missing_ok=True)
            changed.append((rel,existed))
        run('systemctl','--user','daemon-reload')
        run('systemctl','--user','restart','bruma-wallpaper.service')
        print('Transición circular activada. Cierra y vuelve a abrir la galería.')
        print('Respaldo:',backup)
    except Exception as error:
        for rel,existed in reversed(changed):
            dst=CONFIG/rel
            if existed:
                temp=dst.parent/('.bruma-restore-'+uuid.uuid4().hex)
                shutil.copy2(backup/rel,temp,follow_symlinks=False);os.replace(temp,dst)
            else:dst.unlink(missing_ok=True)
        for command in [('systemctl','--user','daemon-reload'),('systemctl','--user','restart','bruma-wallpaper.service')]:
            try:run(*command)
            except subprocess.SubprocessError:pass
        details=getattr(error,'stderr','') or str(error)
        raise SystemExit('Se restauró la configuración anterior. '+details)

if __name__=='__main__':main()
