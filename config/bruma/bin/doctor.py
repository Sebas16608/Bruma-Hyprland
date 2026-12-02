#!/usr/bin/env python3
"""Diagnóstico local de Bruma, sin reparaciones ni lectura de datos personales."""
import argparse,json,os,pathlib,shutil,subprocess

CONFIG=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',pathlib.Path.home()/'.config'))
REQUIRED='Hyprland hyprctl uwsm waybar fuzzel swaync swaync-client hyprlock hypridle hyprpaper wl-copy wl-paste cliphist grim slurp wpctl playerctl'.split()
SERVICES=['bruma-'+name+'.service' for name in ('waybar','idle','polkit','wallpaper','clipboard','theme','osd','dock')]+['swaync.service']

def run(*args,timeout=5):
    return subprocess.run(args,capture_output=True,text=True,timeout=timeout)

def collect():
    rows=[]
    def add(status,name,detail):rows.append(dict(status=status,name=name,detail=detail))
    missing=[name for name in REQUIRED if not shutil.which(name)]
    add('error' if missing else 'ok','Dependencias','Faltan: '+', '.join(missing) if missing else 'Comandos principales disponibles.')
    add('ok' if shutil.which('awww') else 'aviso','Transición de fondos',
        'Motor circular disponible.' if shutil.which('awww') else 'Hyprpaper disponible como alternativa sin transición.')
    try:
        result=run('Hyprland','--version')
        version=next((line.strip() for line in (result.stdout+result.stderr).splitlines() if 'Hyprland' in line),'No identificada')
        add('ok' if result.returncode==0 else 'aviso','Hyprland',version[:180])
    except (OSError,subprocess.SubprocessError):add('aviso','Hyprland','No se pudo consultar la versión.')
    try:
        result=run('Hyprland','--verify-config','-c',str(CONFIG/'hypr/hyprland.lua'),timeout=10)
        valid=result.returncode==0 and 'config ok' in result.stdout+result.stderr
        add('ok' if valid else 'error','Configuración','Sintaxis válida.' if valid else 'Falló la validación; ejecutar Hyprland --verify-config para ver el detalle.')
    except (OSError,subprocess.SubprocessError):add('aviso','Configuración','No se pudo ejecutar la validación.')
    try:
        result=run('hyprctl','-j','monitors')
        if result.returncode:raise ValueError('IPC no disponible')
        monitors=json.loads(result.stdout)
        add('ok' if monitors else 'error','Pantallas',str(len(monitors))+' salidas activas; IPC accesible.')
    except (OSError,ValueError,subprocess.SubprocessError):add('aviso','Pantallas','Sin acceso al socket de la sesión; repetir dentro de Hyprland.')
    try:
        result=run('systemctl','--user','show','--property=Id,LoadState,ActiveState,Result',*SERVICES,timeout=7)
        if result.returncode:raise ValueError('Bus no disponible')
        for block in result.stdout.strip().split('\n\n'):
            data=dict(line.split('=',1) for line in block.splitlines() if '=' in line)
            name=data.get('Id','Servicio')
            state=data.get('ActiveState','desconocido')
            status='ok' if state=='active' else ('error' if state=='failed' else 'aviso')
            add(status,name,state+' · '+data.get('LoadState','desconocido'))
    except (OSError,ValueError,subprocess.SubprocessError):add('aviso','Servicios','Sin acceso al bus de usuario; repetir en una terminal de Hyprland.')
    for command,name in [(('wpctl','status'),'Audio PipeWire'),(('systemctl','--user','is-active','xdg-desktop-portal.service'),'Portal para compartir pantalla')]:
        try:
            result=run(*command)
            add('ok' if result.returncode==0 else 'aviso',name,'Disponible.' if result.returncode==0 else 'No disponible o todavía no activado.')
        except (OSError,subprocess.SubprocessError):add('aviso',name,'No se pudo consultar.')
    try:
        from dock import lid_state
        state=lid_state()
        add('ok' if state else 'aviso','Sensor de tapa',{'open':'Abierta.','closed':'Cerrada.'}.get(state,'El kernel no expone un sensor compatible.'))
    except (OSError,ImportError):add('aviso','Sensor de tapa','No se pudo consultar.')
    return rows

def text(rows):
    labels={'ok':'OK','aviso':'AVISO','error':'ERROR'}
    return 'BRUMA · Diagnóstico local\n\n'+'\n'.join(f"[{labels[r['status']]}] {r['name']}: {r['detail']}" for r in rows)+'\n\nNo se modificó ningún ajuste. No se leyeron redes, claves ni historial.\n'

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--json',action='store_true')
    args=parser.parse_args();rows=collect()
    print(json.dumps(rows,ensure_ascii=False,indent=2) if args.json else text(rows))
    return int(any(r['status']=='error' for r in rows))

if __name__=='__main__':raise SystemExit(main())
