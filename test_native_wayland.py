"""Probar flags/argumentos sin abrir aplicaciones ni modificar Flatpak."""
import importlib.util
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('native', ROOT/'config/bruma/bin/native-app.py')
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
with patch.dict(os.environ, XDG_CURRENT_DESKTOP='Hyprland'):
    with tempfile.TemporaryDirectory() as tmp, patch.object(native, 'CONFIG', Path(tmp)), patch.object(native, 'fedora_defaults', return_value=['--enable-features=AllowQt,AcceleratedVideoDecodeLinuxGL']):
        Path(tmp, 'chromium-flags.conf').write_text('--enable-features=UseOzonePlatform\n--ozone-platform=wayland\n')
        args = native.command(['chromium-browser', '--enable-features=UserFeature', '--ozone-platform=x11', 'https://example.org/a b', '--incognito'])
        enabled = [a for a in args if a.startswith('--enable-features=')]
        assert len(enabled) == 1
        assert set(enabled[0].split('=',1)[1].split(',')) == {'AllowQt','AcceleratedVideoDecodeLinuxGL','UserFeature','UseOzonePlatform'}
        assert '--ozone-platform=x11' not in args and '--ozone-platform=wayland' in args
        assert 'https://example.org/a b' in args and '--incognito' in args
    code = native.command(['/usr/share/code-insiders/code-insiders', '--new-window', '/tmp/mi proyecto'])
    assert code[-2:] == ['--new-window', '/tmp/mi proyecto'] and '--ozone-platform=wayland' in code
    original = ['/usr/bin/flatpak', 'run', '--branch=stable', '--command=spotify', '--file-forwarding', 'com.spotify.Client', '@@u', 'spotify:track:fixture', '@@']
    with patch.object(native, 'flatpak_defaults', return_value=['--enable-features=ExistingFeature']):
        args = native.command(original)
    index = args.index('com.spotify.Client')
    assert '--socket=wayland' in args[:index]
    assert '--env=ELECTRON_OZONE_PLATFORM_HINT=auto' in args[:index]
    assert '--ozone-platform=wayland' in args[index+1:]
    assert args[-3:] == original[-3:]
    for args in [['firefox','https://example.org'], ['flatpak','update','com.spotify.Client'], ['flatpak','run','io.dbeaver.DBeaverCommunity']]:
        assert native.command(args) == args
    args = native.app_arguments(['--', '--ozone-platform=x11'])
    assert args[-2:] == ['--', '--ozone-platform=x11']
    env_flags = native.app_arguments(['--disable-features=KeepDisabled', '--enable-features=FedoraFeature'])
    assert '--disable-features=KeepDisabled' in env_flags
    assert '--enable-features=FedoraFeature,UseOzonePlatform' in env_flags
with patch.dict(os.environ, XDG_CURRENT_DESKTOP='KDE'):
    args = ['chromium-browser', 'https://example.org']
    assert native.command(args) == args
print('PASS: Chromium/Electron/Flatpak, features de Fedora preservadas, URLs/archivos intactos y KDE sin flags añadidos.')
