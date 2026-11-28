#!/usr/bin/env python3
"""Número del escritorio activo; actualizaciones por eventos, sin sondeo periódico."""
import json,os,pathlib,socket,subprocess

def emit():
    try:
        result=subprocess.run(['hyprctl','-j','activeworkspace'],capture_output=True,text=True,timeout=3,check=True)
        w=json.loads(result.stdout)
        print(json.dumps({'text':str(w.get('id','–')),'tooltip':'Escritorio '+str(w.get('name',w.get('id','–')))+' · clic para cambiar'}),flush=True)
    except (OSError,ValueError,subprocess.SubprocessError):print(json.dumps({'text':'–','tooltip':'Escritorios'}),flush=True)

if __name__=='__main__':
    emit()
    runtime=pathlib.Path(os.environ.get('XDG_RUNTIME_DIR','/run/user/'+str(os.getuid())))
    path=runtime/'hypr'/os.environ.get('HYPRLAND_INSTANCE_SIGNATURE','')/'.socket2.sock'
    try:
        with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
            s.connect(str(path))
            for line in s.makefile('r',encoding='utf-8',errors='replace'):
                if line.startswith(('workspace','focusedmon')):emit()
    except OSError:raise SystemExit(1)
