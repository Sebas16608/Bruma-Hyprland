"""Preferencias de Bruma: validación, respaldo, escritura atómica y rollback."""
import datetime,json,os,pathlib,shutil,subprocess,uuid

STATE=pathlib.Path(os.environ.get('XDG_STATE_HOME',pathlib.Path.home()/'.local/state'))/'bruma'
DEFAULTS=dict(rounding=6,gaps=6,opacity=0.90,animations=True)

def read(name,default):
    try:return json.loads((STATE/name).read_text())
    except (OSError,ValueError):return default.copy()

def atomic(path,text):
    temp=path.parent/('.bruma-'+uuid.uuid4().hex)
    try:
        temp.write_text(text);temp.chmod(0o600);os.replace(temp,path)
    finally:temp.unlink(missing_ok=True)

def save_many(values):
    STATE.mkdir(parents=True,exist_ok=True,mode=0o700)
    original={}
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    for name in values:
        path=STATE/name
        if path.is_symlink():raise ValueError('Preferencia enlazada: '+name)
        original[name]=path.read_text() if path.exists() else None
        if original[name] is not None:shutil.copy2(path,STATE/(name+'.backup-'+stamp))
    try:
        for name,text in values.items():atomic(STATE/name,text)
    except Exception:
        restore(original);raise
    return original

def restore(original):
    for name,text in original.items():
        if text is None:(STATE/name).unlink(missing_ok=True)
        else:atomic(STATE/name,text)

def validate(values):
    if set(values)!=set(DEFAULTS):raise ValueError('Preferencias incompletas.')
    for name,low,high in [('rounding',0,16),('gaps',0,20),('opacity',0.75,1.0)]:
        value=values[name]
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not low<=value<=high:
            raise ValueError('Valor inválido: '+name)
    if any(type(values[k]) is not int for k in ('rounding','gaps')) or type(values['animations']) is not bool:
        raise ValueError('Tipo de preferencia inválido.')
    return values.copy()

def appearance():
    try:return validate(read('appearance-settings.json',DEFAULTS))
    except (TypeError,ValueError):return DEFAULTS.copy()

def lua(values):
    v=validate(values)
    return ('hl.config({general={gaps_out='+str(v['gaps'])+'},decoration={rounding='+str(v['rounding'])+
            ',active_opacity=1.0,inactive_opacity='+str(v['opacity'])+'},animations={enabled='+
            str(v['animations']).lower()+'}})')

def apply_appearance(values):
    code=lua(values);before=appearance()
    original=save_many({'appearance-settings.json':json.dumps(values,indent=2)+'\n',
                        'appearance.lua':'-- Generado por Ajustes Bruma.\n'+code+'\n'})
    try:
        result=subprocess.run(['hyprctl','eval',code],check=True,capture_output=True,text=True,timeout=6)
        if any(word in result.stdout.lower() for word in ('error','invalid','failed')):raise RuntimeError(result.stdout)
    except Exception:
        restore(original)
        try:subprocess.run(['hyprctl','eval',lua(before)],capture_output=True,timeout=6)
        except (OSError,subprocess.SubprocessError):pass
        raise RuntimeError('No se pudo aplicar la apariencia. Se restauraron los ajustes anteriores.')

def dock_enabled():
    data=read('dock-settings.json',{'enabled':True})
    return data.get('enabled',True) if isinstance(data,dict) and type(data.get('enabled',True)) is bool else True

def set_dock(enabled):
    if type(enabled) is not bool:raise ValueError('Estado inválido.')
    save_many({'dock-settings.json':json.dumps({'enabled':enabled})+'\n'})
