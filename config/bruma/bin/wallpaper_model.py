"""Colección local de fondos y preferencias persistentes de Hyprpaper 0.8.x."""
import datetime,hashlib,os,pathlib,re,shutil,subprocess,uuid
CONFIG=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',pathlib.Path.home()/'.config'))
STATE=pathlib.Path(os.environ.get('XDG_STATE_HOME',pathlib.Path.home()/'.local/state'))/'bruma'
LIBRARY=CONFIG/'bruma/wallpapers'
EXTENSIONS={'.png','.jpg','.jpeg','.webp','.jxl'}

def collection():
    built=sorted(p for p in LIBRARY.rglob('*') if p.is_file() and p.suffix.lower() in EXTENSIONS) if LIBRARY.exists() else []
    distro=pathlib.Path('/usr/share/backgrounds/f44/default/f44-01-night.jxl')
    return built+([distro] if distro.exists() else [])

def import_image(source):
    source=pathlib.Path(source).resolve()
    if not source.is_file() or source.suffix.lower() not in EXTENSIONS:raise ValueError('Selecciona una imagen PNG, JPG, WebP o JXL.')
    folder=LIBRARY/'importados';folder.mkdir(parents=True,exist_ok=True)
    # Nombre estable por contenido; no sobreescribir imágenes anteriores.
    digest=hashlib.sha256(source.read_bytes()).hexdigest()[:12]
    stem=re.sub(r'[^a-zA-Z0-9._-]','-',source.stem)[:70] or 'fondo'
    target=folder/(stem+'-'+digest+source.suffix.lower())
    if not target.exists():shutil.copy2(source,target)
    return target

def render(path,fit):
    path=pathlib.Path(path).resolve()
    if not path.is_file() or path.suffix.lower() not in EXTENSIONS:raise ValueError('La imagen seleccionada no existe o no es compatible.')
    if any(c in str(path) for c in '\n\r#'):raise ValueError('Importa la imagen para usar un nombre compatible con Hyprpaper.')
    if fit not in ('cover','contain'):raise ValueError('Modo de ajuste no válido.')
    return '# Generado por Fondos Bruma; preferencias fuera del repositorio.\nsplash = false\nwallpaper {\n    monitor = *\n    path = '+str(path)+'\n    fit_mode = '+fit+'\n}\n'

def atomic_write(path,text):
    tmp=path.parent/('.bruma-'+uuid.uuid4().hex)
    try:tmp.write_text(text);os.replace(tmp,path)
    finally:tmp.unlink(missing_ok=True)

def apply(path,fit):
    text=render(path,fit);STATE.mkdir(parents=True,exist_ok=True,mode=0o700)
    config=STATE/'wallpaper.conf';old=config.read_text() if config.exists() else None
    if old is not None:shutil.copy2(config,STATE/('wallpaper.conf.backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')))
    atomic_write(config,text)
    try:subprocess.run(['systemctl','--user','restart','bruma-wallpaper.service'],check=True,timeout=15,capture_output=True,text=True)
    except Exception:
        if old is None:config.unlink(missing_ok=True)
        else:atomic_write(config,old)
        subprocess.run(['systemctl','--user','restart','bruma-wallpaper.service'],timeout=15,capture_output=True)
        raise RuntimeError('No se pudo aplicar el fondo. Se restauró la selección anterior; revisa bruma-wallpaper.service.')
