#!/usr/bin/env python3
"""Copiar únicamente Bruma-fondos a la colección versionable, sin borrar originales."""
import argparse,hashlib,pathlib,re,shutil,subprocess

ROOT=pathlib.Path(__file__).resolve().parent
EXTENSIONS={'.png','.jpg','.jpeg','.webp','.jxl','.avif'}

def image_bytes(image):
    """Validar y normalizar AVIF incluso si tiene extensión JPG."""
    import gi
    gi.require_version('GdkPixbuf','2.0')
    from gi.repository import GdkPixbuf
    data=image.read_bytes()
    avif=data[4:8]==b'ftyp' and (b'avif' in data[8:40] or b'avis' in data[8:40])
    try:
        info=GdkPixbuf.Pixbuf.get_file_info(str(image))
        if not info or not info[0] or info[1]<=0 or info[2]<=0:raise ValueError('Sin decodificador GTK')
        if avif:
            success,data=GdkPixbuf.Pixbuf.new_from_file(str(image)).save_to_bufferv('png',[],[])
            if not success:raise ValueError('No se pudo normalizar la imagen')
    except Exception as error:
        # Glycin requiere el bus de sesión en Fedora. En un sandbox se puede
        # usar ImageMagick si ya está instalado; nunca instalarlo a escondidas.
        if not shutil.which('magick'):raise ValueError('No se pudo validar '+image.name+'. Ejecuta la importación en tu sesión gráfica.') from error
        try:
            subprocess.run(['magick','identify',str(image)],check=True,capture_output=True,timeout=20)
            if avif:data=subprocess.run(['magick',str(image),'-strip','png:-'],check=True,capture_output=True,timeout=20).stdout
        except (OSError,subprocess.SubprocessError) as error:raise ValueError('Imagen inválida: '+image.name) from error
    return data,'.png' if avif else image.suffix.lower()

def default_source():
    result=subprocess.run(['xdg-user-dir','PICTURES'],capture_output=True,text=True,check=True)
    return pathlib.Path(result.stdout.strip())/'Bruma-fondos'

def sync(source,destination,plan=False):
    source=pathlib.Path(source).expanduser().resolve(strict=True)
    destination=pathlib.Path(destination)
    if not source.is_dir():raise ValueError('La carpeta de fondos no existe.')
    if any(p.is_symlink() for p in (destination,*destination.parents)):
        raise ValueError('El destino no puede atravesar directorios enlazados.')
    known={hashlib.sha256(p.read_bytes()).hexdigest() for p in destination.glob('*') if p.is_file()}
    seen=set();copied=[]
    for image in sorted(source.iterdir()):
        if image.is_symlink() or not image.is_file() or image.suffix.lower() not in EXTENSIONS:continue
        if image.stat().st_size>50*1024*1024:raise ValueError('Imagen mayor de 50 MiB: '+image.name)
        data,extension=image_bytes(image)
        digest=hashlib.sha256(data).hexdigest()
        if digest in seen:continue
        seen.add(digest)
        stem=re.sub(r'[^a-zA-Z0-9._-]','-',image.stem)[:60] or 'fondo'
        target=destination/(stem+'-'+digest[:12]+extension)
        if target.exists():
            if hashlib.sha256(target.read_bytes()).hexdigest()!=digest:raise ValueError('Destino modificado: '+str(target))
            continue
        if digest in known:continue
        copied.append((image,target))
        print(('COPIAR ' if not plan else 'PREVISTO ')+image.name+' → '+target.name)
        if plan:continue
        destination.mkdir(parents=True,exist_ok=True)
        # Solo archivos nuevos: nunca reemplazar ni eliminar una imagen.
        with target.open('xb') as output:output.write(data)
        target.chmod(0o644)
    return copied

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=pathlib.Path)
    parser.add_argument('--plan',action='store_true')
    args=parser.parse_args()
    changes=sync(args.source or default_source(),ROOT/'config/bruma/wallpapers/comunidad',args.plan)
    print(f'{len(changes)} fondos nuevos. No se borraron imágenes ni se hizo commit/push.')
