#!/usr/bin/env python3
"""Historial de sesión de texto e imágenes; nunca imprime el contenido en logs."""
import os,pathlib,re,signal,subprocess,sys,time
RUNTIME=pathlib.Path(os.environ.get('XDG_RUNTIME_DIR','/run/user/'+str(os.getuid())))/'bruma-clipboard'
DATABASE=RUNTIME/'history.db'
PAUSED=RUNTIME/'paused'
MAX_SIZE=5_000_000
BIN=pathlib.Path(__file__).resolve()

def command(action):return ['cliphist','-db-path',str(DATABASE),'-max-items','100','-config-path','/dev/null','-preview-width','90',action]

def clip(action,data=None):
    env={k:v for k,v in os.environ.items() if not k.startswith('CLIPHIST_')}
    r=subprocess.run(command(action),input=data,capture_output=True,timeout=8,env=env)
    if r.returncode:raise RuntimeError('No se pudo acceder al historial del portapapeles.')
    return r.stdout

def service_active():return subprocess.run(['systemctl','--user','is-active','--quiet','bruma-clipboard.service'],capture_output=True).returncode==0

def marked_sensitive(state,types):
    return state=='sensitive' or any(hint in types for hint in ('x-kde-passwordManagerHint','application/x-keepassxc'))

def store():
    state=os.environ.get('CLIPBOARD_STATE','data')
    if PAUSED.exists() or state in ('sensitive','nil'):return
    if state=='clear':
        if DATABASE.exists():clip('store',b'')
        return
    try:
        types=subprocess.run(['wl-paste','--list-types'],capture_output=True,text=True,timeout=2).stdout
    except (OSError,subprocess.SubprocessError):types=''
    if marked_sensitive(state,types):return
    data=sys.stdin.buffer.read(MAX_SIZE+1)
    if len(data)>MAX_SIZE:
        while sys.stdin.buffer.read(65536):pass
        return
    if data:clip('store',data)

def watch():
    os.umask(0o077);RUNTIME.mkdir(parents=True,exist_ok=True,mode=0o700)
    children=[];stop=False
    def stopping(*_):
        nonlocal stop
        stop=True
    signal.signal(signal.SIGTERM,stopping);signal.signal(signal.SIGINT,stopping)
    try:
        for kind in ('text','image'):
            children.append(subprocess.Popen(['wl-paste','--no-newline','--type',kind,'--watch','python3',str(BIN),'store'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
        while not stop:
            if not stop and any(child.poll() is not None for child in children):raise RuntimeError('El observador Wayland terminó.')
            time.sleep(0.25)
    finally:
        for child in children:
            if child.poll() is None:child.terminate()
        for child in children:
            try:child.wait(timeout=2)
            except subprocess.TimeoutExpired:child.kill()

def entries(data):
    result=[]
    for raw in data.decode('utf-8',errors='replace').splitlines():
        key,separator,preview=raw.partition('\t')
        if separator and key.isdigit():result.append((preview,raw))
    return result

def restore(raw):
    data=clip('decode',(raw+'\n').encode())
    subprocess.run(['wl-copy'],input=data,check=True,capture_output=True,timeout=5)

def menu():
    from menu_backend import choose
    if not service_active():
        if choose('Portapapeles',[('Activar historial de esta sesión','start'),('Cancelar',None)])=='start':
            subprocess.run(['systemctl','--user','start','bruma-clipboard.service'],check=True,capture_output=True)
        return
    rows=entries(clip('list')) if DATABASE.exists() else []
    items=[(('Reanudar' if PAUSED.exists() else 'Pausar')+' historial','pause'),('Eliminar una entrada…','delete'),('Vaciar historial y portapapeles…','clear')]
    items += [(preview,('entry',raw)) for preview,raw in rows]
    if not rows:items.append(('Historial vacío · copia texto o una imagen',None))
    choice=choose('Portapapeles',items)
    if isinstance(choice,tuple):restore(choice[1])
    elif choice=='pause':
        if PAUSED.exists():PAUSED.unlink()
        else:PAUSED.touch(mode=0o600)
    elif choice=='delete':
        raw=choose('Eliminar entrada',[(preview,raw) for preview,raw in rows])
        if raw:clip('delete',(raw+'\n').encode())
    elif choice=='clear' and choose('¿Vaciar historial?',[('Cancelar',None),('Vaciar todo','yes')])=='yes':
        if DATABASE.exists():clip('wipe')
        subprocess.run(['wl-copy','--clear'],check=True,capture_output=True)

if __name__=='__main__':
    os.umask(0o077)
    try:
        action=sys.argv[1] if len(sys.argv)>1 else 'menu'
        {'menu':menu,'watch':watch,'store':store}[action]()
    except (OSError,RuntimeError,ValueError,subprocess.SubprocessError):
        if len(sys.argv)<2 or sys.argv[1]=='menu':subprocess.run(['notify-send','--app-name=Bruma','Portapapeles no disponible','Comprueba bruma-clipboard.service.'],capture_output=True)
        raise SystemExit(1)
