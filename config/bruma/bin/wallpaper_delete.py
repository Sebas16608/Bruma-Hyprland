"""Quitar copias de la colección mediante la papelera; nunca borrar originales."""
import pathlib
import wallpaper_model as wallpapers

def unavailable(path):
    if path is None:return 'Selecciona una imagen para eliminarla.'
    path=pathlib.Path(path)
    try:
        relative=path.absolute().relative_to(wallpapers.LIBRARY.absolute())
        if path.is_symlink() or not path.is_file():return 'La imagen ya no existe o es un enlace.'
        path.resolve().relative_to(wallpapers.LIBRARY.resolve())
        # No atravesar subdirectorios enlazados hacia otros archivos.
        for parent in relative.parents:
            if (wallpapers.LIBRARY/parent).is_symlink():return 'No se eliminan imágenes a través de enlaces.'
    except (OSError,ValueError):return 'Esta imagen pertenece al sistema; no se puede eliminar desde la galería.'
    for target,label in [('desktop','escritorio'),('lock','bloqueo')]:
        selected,_=wallpapers.current(target)
        if selected and selected.resolve()==path.resolve():
            return 'Primero elige otro fondo para el '+label+'.'
    return None

def send_to_trash(path):
    import gi
    gi.require_version('Gio','2.0')
    from gi.repository import Gio
    return Gio.File.new_for_path(str(pathlib.Path(path).absolute())).trash(None)

def trash(path):
    reason=unavailable(path)
    if reason:raise ValueError(reason)
    if not send_to_trash(path):
        raise RuntimeError('No se pudo enviar la imagen a la papelera. No se ha borrado permanentemente.')
