"""Fondos persistentes: transición circular con awww y respaldo Hyprpaper."""
import datetime,hashlib,json,os,pathlib,re,shutil,subprocess,uuid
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

def animated_backend():
    return bool(shutil.which('awww') and shutil.which('awww-daemon'))

def animated_command(path,fit,animate=True):
    # Normalizar JXL solo para el motor: awww no admite este formato.
    path=pathlib.Path(path).resolve()
    if path.suffix.lower()=='.jxl':
        STATE.mkdir(parents=True,exist_ok=True,mode=0o700)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        normalized=STATE/('desktop-'+digest+'.png')
        if not normalized.exists():
            temporary=STATE/('.bruma-image-'+uuid.uuid4().hex+'.png')
            try:
                encode_lock_image(path,temporary)
                temporary.chmod(0o600);os.replace(temporary,normalized)
            finally:temporary.unlink(missing_ok=True)
        path=normalized
    return ['awww','img','--namespace','bruma','--resize',{'cover':'crop','contain':'fit'}[fit],
            '--fill-color','17171e','--transition-type','grow' if animate else 'none',
            '--transition-pos','0.5,0.5','--transition-duration','0.65',
            '--transition-fps','60','--transition-bezier','0.22,1,0.36,1',str(path)]

def apply(path,fit):
    text=render(path,fit);STATE.mkdir(parents=True,exist_ok=True,mode=0o700)
    previous,previous_fit=current('desktop');animated=animated_backend()
    config=STATE/'wallpaper.conf';old=config.read_text() if config.exists() else None
    if old is not None:shutil.copy2(config,STATE/('wallpaper.conf.backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')))
    atomic_write(config,text)
    try:
        command=animated_command(path,fit) if animated else ['systemctl','--user','restart','bruma-wallpaper.service']
        subprocess.run(command,check=True,timeout=15,capture_output=True,text=True)
    except Exception:
        if old is None:config.unlink(missing_ok=True)
        else:atomic_write(config,old)
        try:
            command=animated_command(previous,previous_fit,False) if animated and previous and previous.is_file() else ['systemctl','--user','restart','bruma-wallpaper.service']
            subprocess.run(command,timeout=15,capture_output=True)
        except (OSError,subprocess.SubprocessError):pass
        raise RuntimeError('No se pudo aplicar el fondo. Se restauró la selección anterior; revisa bruma-wallpaper.service.')

def current(target):
    """Selecciones independientes; consultar no modifica preferencias."""
    if target=='lock':
        try:
            data=json.loads((STATE/'lock-wallpaper.json').read_text())
            return pathlib.Path(data['source']), 'cover'
        except (OSError,ValueError,KeyError,TypeError):
            return LIBRARY/'anime-lago-nocturno.png', 'cover'
    if target!='desktop':raise ValueError('Destino no válido.')
    config=STATE/'wallpaper.conf'
    if not config.is_file():config=CONFIG/'hypr/hyprpaper.conf'
    try:text=config.read_text()
    except OSError:return None,'cover'
    image=re.search(r'^\s*path\s*=\s*(.+?)\s*$',text,re.M)
    fit=re.search(r'^\s*fit_mode\s*=\s*(cover|contain)\s*$',text,re.M)
    return (pathlib.Path(os.path.expandvars(image[1])).expanduser() if image else None), (fit[1] if fit else 'cover')

def encode_lock_image(source,destination):
    # La galería ya usa GdkPixbuf: normalizar también JXL/WebP a PNG para Hyprlock.
    import gi
    gi.require_version('GdkPixbuf','2.0')
    from gi.repository import GdkPixbuf
    image=GdkPixbuf.Pixbuf.new_from_file_at_scale(str(source),3840,2160,True)
    image.savev(str(destination),'png',[],[])

def apply_lock(path):
    path=pathlib.Path(path).resolve()
    if not path.is_file() or path.suffix.lower() not in EXTENSIONS:
        raise ValueError('La imagen seleccionada no existe o no es compatible.')
    STATE.mkdir(parents=True,exist_ok=True,mode=0o700)
    image=STATE/'lock-wallpaper.png';selection=STATE/'lock-wallpaper.json'
    temporary=STATE/('.bruma-lock-'+uuid.uuid4().hex+'.png')
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backups={};committing=False
    try:
        encode_lock_image(path,temporary)
        temporary.chmod(0o600)
        if temporary.read_bytes()[:8]!=b'\x89PNG\r\n\x1a\n':
            raise ValueError('No se pudo preparar la imagen del bloqueo.')
        for file in (image,selection):
            backup=STATE/(file.name+'.backup-'+stamp) if file.exists() else None
            if backup:shutil.copy2(file,backup)
            backups[file]=backup
        committing=True
        os.replace(temporary,image)
        atomic_write(selection,json.dumps({'source':str(path)},ensure_ascii=False)+'\n')
    except Exception:
        if committing:
            for file,backup in backups.items():
                if backup:
                    restore=STATE/('.bruma-restore-'+uuid.uuid4().hex)
                    try:shutil.copy2(backup,restore);os.replace(restore,file)
                    finally:restore.unlink(missing_ok=True)
                else:file.unlink(missing_ok=True)
        raise
    finally:temporary.unlink(missing_ok=True)

def lock_configuration(base):
    """Modificar solo la ruta del fondo; conservar autenticación y widgets."""
    image=STATE/'lock-wallpaper.png'
    try:
        with image.open('rb') as file:valid=file.read(8)==b'\x89PNG\r\n\x1a\n'
    except OSError:valid=False
    if not valid:return base
    if any(c in str(image) for c in '\n\r#'):raise ValueError('Ruta de estado no compatible.')
    block=re.search(r'(?m)^background\s*\{[^}]*\}',base)
    if not block:raise ValueError('Falta el bloque de fondo en hyprlock.conf.')
    replacement,count=re.subn(r'(?m)^(\s*path\s*=)[^\n]*',lambda m:m[1]+' '+str(image),block[0],count=1)
    if count!=1:raise ValueError('Falta la ruta del fondo en hyprlock.conf.')
    return base[:block.start()]+replacement+base[block.end():]
