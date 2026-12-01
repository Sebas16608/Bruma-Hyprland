"""Probar instalación y descarga con comandos simulados, sin sudo ni red reales."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
COPR = 'copr:copr.fedorainfracloud.org:lionheartp:Hyprland'


def script(path, text):
    path.write_text(text); path.chmod(0o755)


with tempfile.TemporaryDirectory() as folder:
    temp = Path(folder); tools = temp/'tools'; tools.mkdir()
    calls = temp/'sudo.json'; python_calls = temp/'python.jsonl'
    env = dict(os.environ, PATH=str(tools)+':'+os.environ['PATH'], TEST_CALLS=str(calls),
               TEST_PYTHON_CALLS=str(python_calls), TEST_MISSING='fuzzel',
               XDG_CONFIG_HOME=str(temp/'config'), XDG_STATE_HOME=str(temp/'state'),
               XDG_DATA_HOME=str(temp/'data'), XDG_CURRENT_DESKTOP='KDE')
    env.pop('HYPRLAND_INSTANCE_SIGNATURE', None)
    script(tools/'rpm', '#!/bin/bash\n[[ "${@: -1}" != "${TEST_MISSING:-}" ]]\n')
    script(tools/'dnf', '#!/bin/bash\nprintf "fedora Fedora\\nupdates Updates\\n"\n[[ "${TEST_COPR:-0}" == 1 ]] && printf "%s COPR\\n" "'+COPR+'"\nexit 0\n')
    script(tools/'sudo', '#!/usr/bin/python3\nimport json,os,sys\nopen(os.environ["TEST_CALLS"],"w").write(json.dumps(sys.argv[1:]))\n')
    script(tools/'pgrep', '#!/bin/bash\nexit 1\n')
    subprocess.run(['bash', str(ROOT/'install-packages.sh'), '--plan'], env=env, check=True, capture_output=True)
    assert not calls.exists()
    subprocess.run(['bash', str(ROOT/'install-packages.sh')], env=env, check=True, capture_output=True)
    args = json.loads(calls.read_text())
    assert args == ['dnf', '--repo=fedora', '--repo=updates', 'install', 'fuzzel']
    assert '-y' not in args
    env['TEST_COPR'] = '1'
    subprocess.run(['bash', str(ROOT/'install-packages.sh')], env=env, check=True, capture_output=True)
    assert '--repo='+COPR in json.loads(calls.read_text())
    calls.unlink(); env['TEST_MISSING'] = ''
    subprocess.run(['bash', str(ROOT/'install-packages.sh')], env=env, check=True, capture_output=True)
    assert not calls.exists()
    print('PASS: solo paquetes faltantes, plan sin sudo y COPR únicamente cuando está habilitado.')

    result = subprocess.run(['bash', str(ROOT/'install.sh'), '--ref', '-malformed'], env=env, capture_output=True)
    assert result.returncode != 0 and not calls.exists()
    result = subprocess.run(['bash', str(ROOT/'install.sh')], env=dict(env, XDG_CURRENT_DESKTOP='Hyprland'), capture_output=True, text=True)
    assert result.returncode != 0 and not calls.exists()
    print('PASS: argumentos inválidos e instalación desde Hyprland rechazados antes de modificar archivos.')

    # El resto requiere las precondiciones del sistema soportado. Todos los
    # comandos con efectos están sustituidos por registros dentro del temporal.
    supported = 'VERSION_ID=44' in Path('/etc/os-release').read_text().replace('"', '')
    if supported and os.geteuid() != 0 and Path('/usr/share/wayland-sessions/hyprland-uwsm.desktop').is_file():
        payload = temp/'payload'; payload.mkdir()
        (payload/'config/hypr').mkdir(parents=True)
        (payload/'config/hypr/hyprland.lua').touch()
        (payload/'.git').mkdir()
        for name in ['install.sh', 'install-packages.sh', 'packages.txt']:
            shutil.copy2(ROOT/name, payload/name)
        for name in ['install.py', 'setup-appearance.py', 'test_notifications.py']:
            (payload/name).touch()
        script(payload/'validate.sh', '#!/bin/bash\nexit 0\n')
        script(tools/'Hyprland', '#!/bin/bash\nprintf "Hyprland 0.57.2\\n"\n')
        script(tools/'python3', '#!/usr/bin/python3\nimport json,os,sys\nwith open(os.environ["TEST_PYTHON_CALLS"],"a") as f:f.write(json.dumps(sys.argv[1:])+"\\n")\n')
        env['TEST_PAYLOAD'] = str(payload)
        script(tools/'git', '''#!/usr/bin/python3
import os,shutil,sys
args=sys.argv[1:]
if 'clone' in args:
    shutil.copytree(os.environ['TEST_PAYLOAD'],args[-1])
elif 'get-url' in args:
    print('https://github.com/Sebas16608/Bruma-Hyprland.git')
elif 'status' in args:
    print(' M personal' if os.environ.get('TEST_DIRTY') else '',end='')
elif 'rev-parse' in args:
    print('fixture')
''')
        download = temp/'download'; download.mkdir()
        shutil.copy2(ROOT/'install.sh', download/'install.sh')
        destination = temp/'clone con espacios'
        subprocess.run(['bash', str(download/'install.sh'), '--directory', str(destination)], env=env, check=True, capture_output=True)
        commands = [json.loads(line) for line in python_calls.read_text().splitlines()]
        assert ['install.py', 'apply', '--activate', '--offline'] in commands
        assert ['setup-appearance.py'] in commands
        assert not calls.exists() and (destination/'install.sh').is_file()
        python_calls.unlink()
        subprocess.run(['bash', str(destination/'install.sh'), '--no-dolphin'], env=env, check=True, capture_output=True)
        commands = [json.loads(line) for line in python_calls.read_text().splitlines()]
        assert ['setup-appearance.py'] not in commands
        python_calls.unlink()
        legacy = Path(env['XDG_CONFIG_HOME'])/'systemd/user/graphical-session.target.wants/mako.service'
        legacy.parent.mkdir(parents=True); legacy.symlink_to('../mako.service')
        result = subprocess.run(['bash', str(destination/'install.sh')], env=env, capture_output=True)
        assert result.returncode != 0 and not python_calls.exists() and not calls.exists()
        legacy.unlink()
        (destination/'personal').write_text('conservar\n')
        result = subprocess.run(['bash', str(download/'install.sh'), '--directory', str(destination)], env=dict(env, TEST_DIRTY='1'), capture_output=True)
        assert result.returncode != 0 and (destination/'personal').read_text() == 'conservar\n'
        assert not python_calls.exists()
        print('PASS: bootstrap descargado, rutas con espacios, pipeline offline, opción Dolphin, Mako antiguo y checkout editado.')
    else:
        print('SKIP: pipeline completo simulado requiere Fedora 44 tradicional y sesión UWSM instalada.')
