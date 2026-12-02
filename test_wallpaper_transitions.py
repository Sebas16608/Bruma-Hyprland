import importlib.util,pathlib,shutil,subprocess,tempfile
from unittest.mock import patch

ROOT=pathlib.Path(__file__).resolve().parent
def load(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/file)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

m=load('wallpaper_model','config/bruma/bin/wallpaper_model.py')
sync=load('sync_wallpapers','sync-wallpapers.py')
setup=load('setup_transitions','setup-wallpaper-transitions.py')
with tempfile.TemporaryDirectory() as directory:
    t=pathlib.Path(directory);m.STATE=t/'state';m.CONFIG=t/'config'
    a=t/'uno.png';b=t/'dos.png'
    shutil.copy2(ROOT/'config/bruma/wallpapers/anime-lago-nocturno.png',a)
    shutil.copy2(ROOT/'config/bruma/wallpapers/anime-pueblo-lavanda.png',b)
    with patch.object(m,'animated_backend',return_value=True),patch.object(m.subprocess,'run') as run:
        m.apply(a,'cover')
        command=run.call_args.args[0]
        assert command[:4]==['awww','img','--namespace','bruma']
        assert command[command.index('--transition-type')+1]=='grow'
        assert command[command.index('--resize')+1]=='crop'
        assert 'systemctl' not in command and '60' in command
        before=(m.STATE/'wallpaper.conf').read_text()
        with patch.object(m.subprocess,'run',side_effect=[subprocess.TimeoutExpired('awww',15),None]) as failed:
            try:m.apply(b,'contain');raise AssertionError('Debe informar fallo')
            except RuntimeError:pass
            assert (m.STATE/'wallpaper.conf').read_text()==before
            restore=failed.call_args_list[-1].args[0]
            assert restore[-1]==str(a) and restore[restore.index('--transition-type')+1]=='none'
    # JXL usa copia PNG de estado; no reemplaza el archivo de origen.
    jxl=t/'test.jxl';jxl.write_bytes(b'fixture')
    with patch.object(m,'encode_lock_image',side_effect=lambda src,dst:shutil.copy2(a,dst)) as encoder:
        command=m.animated_command(jxl,'contain')
        assert command[command.index('--resize')+1]=='fit'
        assert pathlib.Path(command[-1]).suffix=='.png'
        m.animated_command(jxl,'cover');assert encoder.call_count==1
        assert jxl.read_bytes()==b'fixture'
    source=t/'Bruma-fondos';source.mkdir();shutil.copy2(a,source/'fondo.png')
    shutil.copy2(a,source/'duplicado.jpeg');(source/'enlace.png').symlink_to(b)
    (source/'privado').mkdir();shutil.copy2(b,source/'privado/no-importar.png')
    dest=t/'repo'
    assert len(sync.sync(source,dest,True))==1 and not dest.exists()
    assert len(sync.sync(source,dest))==1
    assert sync.sync(source,dest)==[]
    assert len(list(dest.iterdir()))==1 and (source/'fondo.png').exists()
    (source/'invalida.png').write_text('no es imagen')
    try:sync.sync(source,dest);raise AssertionError('Debe rechazar imágenes inválidas')
    except ValueError:pass
    # La instalación acotada restaura archivos al fallar el servicio.
    setup.CONFIG=t/'installed';setup.STATE=t/'install-state'
    old=setup.CONFIG/'bruma/bin/wallpaper_model.py';old.parent.mkdir(parents=True)
    old.write_text('configuración anterior\n')
    def fail_restart(*args):
        if 'restart' in args:raise subprocess.CalledProcessError(1,args,stderr='prueba')
    with patch.dict('os.environ',{'XDG_CURRENT_DESKTOP':'Hyprland'}),patch.object(setup.os,'geteuid',return_value=1000),patch.object(setup.shutil,'which',return_value='/usr/bin/awww'),patch.object(setup,'run',side_effect=fail_restart):
        try:setup.main();raise AssertionError('Debe informar fallo')
        except SystemExit:pass
    assert old.read_text()=='configuración anterior\n'
    assert not (setup.CONFIG/'systemd/user/bruma-wallpaper.service').exists()
    assert list(setup.STATE.glob('backup-transitions-*/manifest.json'))
print('PASS: transición sin reinicio, rollback, JXL, importación idempotente y activación recuperable')
