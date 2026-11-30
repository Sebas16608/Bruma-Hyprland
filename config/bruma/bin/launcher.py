#!/usr/bin/env python3
"""Fuzzel ajustado al área lógica del monitor bajo el cursor, sin DPI EDID."""
import configparser,json,os,pathlib,shlex,subprocess,sys,tempfile

def query(command):
    return json.loads(subprocess.check_output(['hyprctl','-j',command],text=True,timeout=3))

def dimensions(monitor):
    width,height=monitor['width'],monitor['height']
    if monitor.get('transform',0) in (1,3,5,7):width,height=height,width
    scale=monitor.get('scale',1) or 1
    return width/scale,height/scale

def choose(monitors,cursor):
    for m in monitors:
        w,h=dimensions(m)
        if m['x']<=cursor.get('x',-1)<m['x']+w and m['y']<=cursor.get('y',-1)<m['y']+h:return m
    return next((m for m in monitors if m.get('focused')),monitors[0] if monitors else None)

def options(monitor):
    if not monitor:return ['--dpi-aware=no']
    w,h=dimensions(monitor)
    args=['--output='+monitor['name']]
    compact=w<=1600 or h<=900
    if compact:
        args += ['--dpi-aware=no']
        font=14 if h<=900 else 13
        pad=22 if w>=1000 else 12
        target=min(640,w*0.48)
        chars=max(20,min(60,int((target-2*pad)/(font*96/72*0.6))))
        line=max(25,round(font*96/72*1.4))
        rows=max(3,min(8,int((h*0.50-70)/line)))
        args += ['--font=Adwaita Sans:size='+str(font),'--width='+str(chars),'--lines='+str(rows),
                 '--line-height='+str(line),'--horizontal-pad='+str(pad),'--vertical-pad=16']
    # La laptop conserva el tamaño del tema; el render no depende de un EDID falso.
    return args

def application_prefix():
    # Fuzzel entrega la identidad del .desktop al prefijo de lanzamiento.
    helper=pathlib.Path(__file__).resolve().with_name('launch-app')
    return shlex.join([str(helper)])

def main():
    try:
        monitors=query('monitors')
        try:cursor=query('cursorpos')
        except (OSError,ValueError,subprocess.SubprocessError):cursor={}
        monitor=choose(monitors,cursor)
    except (OSError,ValueError,subprocess.SubprocessError):monitor=None
    # Fuzzel 1.14 falla en --check-config al sobrescribir font/output por CLI.
    # Usar un INI por invocación conserva el tema y evita esos overrides.
    base=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',pathlib.Path.home()/'.config'))/'fuzzel/fuzzel.ini'
    config=configparser.ConfigParser(interpolation=None)
    config.read(base)
    if not config.has_section('main'):config.add_section('main')
    for argument in options(monitor):
        key,value=argument[2:].split('=',1)
        config['main'][key]=value
    config['main']['launch-prefix']=application_prefix()
    runtime=os.environ.get('XDG_RUNTIME_DIR') or None
    with tempfile.NamedTemporaryFile(mode='w',prefix='bruma-fuzzel-',suffix='.ini',dir=runtime,delete=False) as file:
        config.write(file);path=file.name
    try:
        return subprocess.run(['fuzzel','--config='+path,*sys.argv[1:]]).returncode
    finally:
        pathlib.Path(path).unlink(missing_ok=True)

if __name__=='__main__':sys.exit(main())
