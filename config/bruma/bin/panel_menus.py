#!/usr/bin/env python3
"""Controles del panel: solo las acciones elegidas por el usuario cambian estado."""
import calendar,datetime,json,os,pathlib,re,subprocess,sys
from menu_backend import choose,password,clean,CONFIG
import display_model,wallpaper_model
BIN=pathlib.Path(__file__).resolve().parent

def call(*args,input=None,timeout=12,check=True):
    r=subprocess.run(list(args),input=input,capture_output=True,text=True,timeout=timeout,env=dict(os.environ,LC_ALL='C'))
    if check and r.returncode:raise RuntimeError(r.stderr.strip() or r.stdout.strip() or 'La operación no pudo completarse.')
    return r.stdout.strip()

def launch(*args):subprocess.Popen(['uwsm','app','--',*map(str,args)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def desktop(*args):launch(str(BIN/'desktop'),*args)
def kde(module):launch('kcmshell6',module)
def notify(message):subprocess.run(['notify-send','--app-name=Bruma',message],capture_output=True)
def info(title,lines):choose(title,[(clean(x),None) for x in lines]+[('Cerrar',None)])

def split_nm(line):
    values=[];part=[];escape=False
    for char in line:
        if escape:part.append(char);escape=False
        elif char=='\\':escape=True
        elif char==':':values.append(''.join(part));part=[]
        else:part.append(char)
    if escape:part.append('\\')
    return values+[''.join(part)]

def access_points(text):
    result=[];seen=set()
    for line in text.splitlines():
        row=split_nm(line)
        if len(row)!=5:continue
        active,ssid,signal,security,bssid=row
        if not ssid or ssid in seen or not re.fullmatch(r'(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}',bssid):continue
        seen.add(ssid);result.append(dict(active=active=='*',ssid=ssid,signal=signal,security=security,bssid=bssid))
    return result

def wifi_connect(ap):
    if '802.1X' in ap['security'] or 'EAP' in ap['security']:kde('kcm_mobile_wifi');return
    args=['nmcli','--wait','15','device','wifi','connect',ap['bssid']]
    try:call(*args,timeout=20);notify('Wi-Fi conectado');return
    except (RuntimeError,subprocess.SubprocessError):pass
    if not ap['security'] or ap['security']=='--':raise RuntimeError('No se pudo conectar a esa red.')
    secret=password('Contraseña Wi-Fi')
    if secret is None:return
    # --ask lee por stdin; la contraseña no se pone en argumentos ni registros.
    try:call('nmcli','--ask','--wait','20','device','wifi','connect',ap['bssid'],input=secret+'\n',timeout=25)
    except (RuntimeError,subprocess.SubprocessError):raise RuntimeError('No se pudo conectar. Comprueba la contraseña o abre los ajustes avanzados.')
    finally:secret=None
    notify('Wi-Fi conectado')

def wifi():
    powered=call('nmcli','radio','wifi')=='enabled'
    text=call('nmcli','--terse','--escape','yes','--fields','IN-USE,SSID,SIGNAL,SECURITY,BSSID','device','wifi','list','--rescan','no')
    aps=access_points(text)
    rows=[(('Apagar' if powered else 'Encender')+' Wi-Fi','power'),('Buscar redes de nuevo','scan')]
    rows += [(('✓ ' if ap['active'] else '  ')+clean(ap['ssid'])+' · '+ap['signal']+'%'+(' · protegida' if ap['security'] not in ('','--') else ''),ap) for ap in aps]
    rows += [('Opciones avanzadas KDE','advanced')]
    selected=choose('Wi-Fi',rows)
    if selected=='power':call('nmcli','radio','wifi','off' if powered else 'on')
    elif selected=='scan':call('nmcli','device','wifi','rescan',timeout=15);return wifi()
    elif selected=='advanced':kde('kcm_mobile_wifi')
    elif isinstance(selected,dict):
        if selected['active']:
            action=choose('Red conectada',[(clean(selected['ssid'])+' · conexión activa',None),('Volver','back'),('Opciones avanzadas','advanced')])
            if action=='back':return wifi()
            if action=='advanced':kde('kcm_networkmanagement')
        else:wifi_connect(selected)

def bluetooth():
    state=call('bluetoothctl','show',check=False);powered='Powered: yes' in state
    rows=[(('Apagar' if powered else 'Encender')+' Bluetooth','power'),('Buscar dispositivos','scan')]
    for line in call('bluetoothctl','devices',check=False).splitlines():
        m=re.match(r'Device ((?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}) (.*)',line)
        if m:rows.append((clean(m[2]),m[1]))
    rows.append(('Emparejar / opciones avanzadas KDE','advanced'))
    choice=choose('Bluetooth',rows)
    if choice=='power':call('bluetoothctl','power','off' if powered else 'on')
    elif choice=='scan':notify('Buscando dispositivos Bluetooth…');call('bluetoothctl','--timeout','5','scan','on',timeout=8,check=False);return bluetooth()
    elif choice=='advanced':kde('kcm_bluetooth')
    elif choice:
        data=call('bluetoothctl','info',choice,check=False);connected='Connected: yes' in data;paired='Paired: yes' in data
        action=choose('Dispositivo',[(('Desconectar' if connected else 'Conectar'),'connect'),('Emparejar / detalles KDE','advanced')])
        if action=='advanced' or (action=='connect' and not paired):kde('kcm_bluetooth')
        elif action=='connect':call('bluetoothctl','--timeout','15','disconnect' if connected else 'connect',choice,timeout=18)

def audio():
    volume=call('wpctl','get-volume','@DEFAULT_AUDIO_SINK@',check=False)
    m=re.search(r'Volume:\s*([\d.]+)',volume);value=round(float(m[1])*100) if m else '?'
    rows=[(f'Volumen actual: {value}%'+(' · silenciado' if 'MUTED' in volume else ''),None),('Subir 5%','up'),('Bajar 5%','down'),('Silenciar / activar sonido','mute')]
    rows += [(f'Volumen {i}%',i) for i in (25,50,75,100)]
    rows += [('Elegir salida de audio','output'),('Silenciar / activar micrófono','mic'),('Mezclador avanzado KDE','advanced')]
    action=choose('Audio',rows)
    if action=='up':call('wpctl','set-volume','-l','1','@DEFAULT_AUDIO_SINK@','5%+')
    elif action=='down':call('wpctl','set-volume','@DEFAULT_AUDIO_SINK@','5%-')
    elif action=='mute':call('wpctl','set-mute','@DEFAULT_AUDIO_SINK@','toggle')
    elif action=='mic':call('wpctl','set-mute','@DEFAULT_AUDIO_SOURCE@','toggle')
    elif isinstance(action,int):call('wpctl','set-volume','@DEFAULT_AUDIO_SINK@',str(action)+'%')
    elif action=='advanced':kde('kcm_pulseaudio')
    elif action=='output':audio_output()

def audio_output():
    sinks=json.loads(call('pactl','--format=json','list','sinks'))
    target=choose('Salida de audio',[(clean(s.get('description',s['name'])),s['name']) for s in sinks])
    if target:
        call('pactl','set-default-sink',target)
        for stream in json.loads(call('pactl','--format=json','list','sink-inputs')):call('pactl','move-sink-input',str(stream['index']),target,check=False)
def brightness():
    current=call('brightnessctl','-m',check=False).split(',')
    action=choose('Brillo',[(('Actual: '+current[3]) if len(current)>3 else 'Retroiluminación de la laptop',None),('Subir 5%','5%+'),('Bajar 5%','5%-')]+[(f'{v}%',f'{v}%') for v in (20,40,60,80,100)])
    if action:call('brightnessctl','-e4','-n2','set',action)

def battery_lines(root=pathlib.Path('/sys/class/power_supply')):
    result=[]
    for battery in root.iterdir():
        def read(name):
            try:return (battery/name).read_text().strip()
            except OSError:return ''
        if read('type')!='Battery':continue
        result += [f'{battery.name}: {read("capacity")}% · '+{'Charging':'Cargando','Discharging':'Con batería','Full':'Carga completa','Not charging':'Conectada, sin cargar'}.get(read('status'),read('status'))]
        try:
            full=float(read('energy_full') or read('charge_full'));design=float(read('energy_full_design') or read('charge_full_design'))
            if design:result.append(f'Salud de la batería: {min(100,round(full/design*100))}%')
        except ValueError:pass
        try:
            energy=read('energy_now');power=read('power_now')
            remaining=float(energy if energy and power else read('charge_now'));rate=float(power if energy and power else read('current_now'))
            if rate and read('status')=='Discharging':
                minutes=round(remaining/rate*60);result.append(f'Tiempo estimado: {minutes//60} h {minutes%60:02d} min')
        except ValueError:pass
    return result or ['No se detectó una batería']

def battery():
    action=choose('Batería',[(line,None) for line in battery_lines()]+[('Ajustar brillo','brightness'),('Modo presentación','presentation'),('Bloquear sesión','lock'),('Suspender','suspend')])
    if action=='brightness':brightness()
    elif action=='presentation':presentation()
    elif action=='lock':desktop('lock')
    elif action=='suspend':call('systemctl','suspend')

def presentation_active():return subprocess.run(['systemctl','--user','is-active','--quiet','bruma-presentation.service']).returncode==0

def presentation():
    active=presentation_active()
    action=choose('Presentación',[(('Activado: no bloquear por inactividad' if active else 'Desactivado: bloqueo automático normal'),None),(('Desactivar' if active else 'Activar')+' modo presentación','toggle'),('Bloquear ahora','lock')])
    if action=='toggle':call('systemctl','--user','stop' if active else 'start','bruma-presentation.service')
    elif action=='lock':desktop('lock')

def dnd():
    active='do-not-disturb' in call('makoctl','mode').splitlines()
    choice=choose('Notificaciones',[(('Desactivar' if active else 'Activar')+' no molestar','toggle'),('Restaurar última notificación','restore'),('Descartar notificaciones visibles','dismiss')])
    if choice=='toggle':call('makoctl','mode','-t','do-not-disturb')
    elif choice=='restore':call('makoctl','restore')
    elif choice=='dismiss':call('makoctl','dismiss','--all')

def shortcuts():
    text=(CONFIG/'bruma/ATAJOS.txt').read_text()
    rows=[(line,None) for line in text.splitlines() if line.startswith(('Super','Print','Shift + Print','3 dedos','Fn +','Teclas multimedia'))]
    rows += [('Ver guía completa con búsqueda','full'),('Probar teclas multimedia','test')]
    choice=choose('Atajos',rows)
    if choice=='full':desktop('help')
    elif choice=='test':launch('python3',BIN/'media-keys.py')

def wallpapers():
    rows=[('Añadir imágenes…','add'),('Abrir galería de miniaturas','gallery')]
    rows += [(p.stem.replace('-',' ').replace('_',' ').capitalize(),p) for p in wallpaper_model.collection()]
    selected=choose('Fondos',rows)
    if selected=='gallery':desktop('wallpapers')
    elif selected=='add':launch('python3',BIN/'panels.py','wallpapers-add')
    elif isinstance(selected,pathlib.Path):wallpaper_model.apply(selected,'cover')

def screenshot():
    choice=choose('Captura', [('Seleccionar región → Spectacle','region'),('Monitor activo → Spectacle','screen'),('Ventana activa → Spectacle','window')])
    if choice:desktop('shot',choice)

def screens():
    monitors=display_model.outputs()
    selected=choose('Pantallas',[(clean(m['name'])+' · '+str(m['width'])+'×'+str(m['height']),m) for m in monitors]+[('Editor gráfico completo','advanced')])
    if selected=='advanced':desktop('monitors');return
    if not isinstance(selected,dict):return
    old=display_model.snapshot(selected);new=dict(old)
    action=choose(selected['name'],[('Cambiar resolución','mode'),('Cambiar escala','scale'),('Cambiar posición','position')])
    if action=='mode':
        value=choose('Resolución', [('Preferida por la pantalla' if x=='preferred' else x,x) for x in display_model.modes(selected)])
        if value:new['mode']=value
    elif action=='scale':
        value=choose('Escala',[(f'{int(x*100)}%',x) for x in (1,1.25,1.5,1.75,2)])
        if value:new['scale']=value
    elif action=='position':
        value=choose('Posición',[('Derecha','auto-right'),('Izquierda','auto-left'),('Arriba','auto-up'),('Abajo','auto-down')])
        if value:new['position']=value
    if new==old:return
    try:
        display_model.apply(new)
        if choose('¿Se ve bien? · 15 segundos',[('Revertir','no'),('Conservar y guardar','yes')],timeout=15)=='yes':display_model.save(new)
        else:display_model.apply(old)
    except Exception:
        display_model.apply(old);raise

def workspaces():
    values=json.loads(call('hyprctl','-j','workspaces'));existing={int(x['id']):x for x in values if int(x['id'])>0}
    ids=sorted(set(existing)|set(range(1,6)))
    chosen=choose('Escritorios',[(f'Escritorio {i}'+(' · '+str(existing[i].get('windows',0))+' ventanas' if i in existing else ''),i) for i in ids])
    if chosen:call('hyprctl','eval',f'hl.dispatch(hl.dsp.focus({{workspace={chosen}}}))')

def clock():
    now=datetime.datetime.now()
    info(now.strftime('%d/%m/%Y · %H:%M'),calendar.month(now.year,now.month).splitlines())

def session():
    action=choose('Sesión',[('Bloquear','lock'),('Suspender','suspend'),('Cerrar sesión','logout')])
    if action=='lock':desktop('lock')
    elif action=='suspend':call('systemctl','suspend')
    elif action=='logout' and choose('¿Cerrar sesión?',[('Cancelar',None),('Cerrar sesión','yes')])=='yes':call('uwsm','stop')

HANDLERS=dict(wifi=wifi,bluetooth=bluetooth,audio=lambda:launch('python3',BIN/'audio_popup.py'),**{'audio-output':audio_output},brightness=brightness,battery=battery,presentation=presentation,dnd=dnd,shortcuts=shortcuts,wallpapers=wallpapers,screenshot=screenshot,screens=screens,workspaces=workspaces,clock=clock,session=session)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='presentation-status':
        active=presentation_active();print(json.dumps({'text':'\uf06e' if active else '\uf070','class':'active' if active else 'inactive','tooltip':'Presentación: evita el bloqueo por inactividad' if active else 'Bloqueo automático normal'}))
    else:
        try:HANDLERS[sys.argv[1]]()
        except (RuntimeError,OSError,ValueError,subprocess.SubprocessError) as error:notify('No se pudo completar: '+str(error)[:200])
