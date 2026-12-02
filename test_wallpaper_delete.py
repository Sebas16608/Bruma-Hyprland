import pathlib,shutil,sys,tempfile
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'config/bruma/bin'))
import wallpaper_delete as removal

with tempfile.TemporaryDirectory() as directory:
    t=pathlib.Path(directory);library=t/'gallery';library.mkdir()
    original=t/'original.png';original.write_bytes(b'original')
    copy=library/'copy.png';shutil.copy2(original,copy)
    active=library/'active.png';active.write_bytes(b'active')
    linked=library/'link.png';linked.symlink_to(original)
    folder=library/'linked-folder';folder.symlink_to(t,target_is_directory=True)
    with patch.object(removal.wallpapers,'LIBRARY',library),patch.object(removal.wallpapers,'current',return_value=(active,'cover')):
        assert removal.unavailable(copy) is None
        for protected in (None,original,active,linked,folder/'original.png'):
            assert removal.unavailable(protected)
            with patch.object(removal,'send_to_trash') as send:
                try:removal.trash(protected);raise AssertionError('Debe proteger la imagen')
                except ValueError:pass
                send.assert_not_called()
        with patch.object(removal,'send_to_trash',return_value=False):
            try:removal.trash(copy);raise AssertionError('Debe informar fallo')
            except RuntimeError:pass
            assert copy.exists()
        trash=t/'trash';trash.mkdir()
        def move(path):shutil.move(str(path),str(trash/path.name));return True
        with patch.object(removal,'send_to_trash',side_effect=move):removal.trash(copy)
        assert not copy.exists() and (trash/'copy.png').read_bytes()==original.read_bytes()
        assert original.exists() and active.exists()
print('PASS: papelera recuperable, originales intactos, fondo activo protegido y sin borrado si falla la papelera')
