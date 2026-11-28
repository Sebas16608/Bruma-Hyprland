"""Preferencias de pantallas para Hyprland; sin dependencia de la interfaz GTK."""
import datetime, json, os, pathlib, re, shutil, subprocess
STATE = pathlib.Path(os.environ.get('XDG_STATE_HOME', pathlib.Path.home()/'.local/state'))/'bruma'

def ctl(*args):
    result=subprocess.run(['hyprctl',*args],text=True,capture_output=True,timeout=8)
    if result.returncode:raise RuntimeError(result.stderr.strip() or result.stdout.strip() or 'No se pudo contactar con Hyprland.')
    return result.stdout

def outputs():
    data=json.loads(ctl('-j','monitors'))
    return [m for m in data if not m.get('isMirror',False)]

def modes(monitor):
    found=['preferred']
    for value in monitor.get('availableModes',[]):
        match=re.fullmatch(r'(\d+x\d+@\d+(?:\.\d+)?)(?:Hz)?',value)
        if match and match[1] not in found:found.append(match[1])
    return found

def snapshot(monitor):
    # hyprctl expresa refreshRate en Hz, y posición en coordenadas lógicas.
    return dict(output=monitor['name'], mode=f"{monitor['width']}x{monitor['height']}@{monitor['refreshRate']:.3f}",
                position=f"{monitor['x']}x{monitor['y']}",scale=monitor['scale'],
                transform=monitor.get('transform',0),mirror='',disabled=False)

def rule(spec):
    def value(v):
        if isinstance(v,bool):return str(v).lower()
        return json.dumps(v,ensure_ascii=True)
    return 'hl.monitor({' + ', '.join(k+'='+value(v) for k,v in spec.items()) + '})'

def apply(spec):
    reply=ctl('eval',rule(spec))
    if re.search(r'\b(error|invalid|failed)\b',reply,re.I):raise RuntimeError(reply)

def save(spec):
    STATE.mkdir(parents=True,exist_ok=True,mode=0o700)
    datafile=STATE/'display-settings.json'; luafile=STATE/'monitors.lua'
    data=json.loads(datafile.read_text()) if datafile.exists() else {}
    data[spec['output']]=spec
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    for file in [datafile,luafile]:
        if file.exists():shutil.copy2(file,STATE/(file.name+'.backup-'+stamp))
    jsontext=json.dumps(data,indent=2)+'\n'
    luatext='-- Generado por Pantallas Bruma. Originales respaldados en este directorio.\n'+'\n'.join(rule(v) for v in data.values())+'\n'
    for file,text in [(datafile,jsontext),(luafile,luatext)]:
        tmp=file.with_suffix(file.suffix+'.tmp');tmp.write_text(text);tmp.replace(file)
