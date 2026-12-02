#!/usr/bin/env python3
"""Un solo motor supervisado por systemd; restaurar sin animar al iniciar."""
import os,pathlib,subprocess,sys,time
import wallpaper_model as wallpapers
config=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',pathlib.Path.home()/'.config'))
state=pathlib.Path(os.environ.get('XDG_STATE_HOME',pathlib.Path.home()/'.local/state'))/'bruma/wallpaper.conf'
path=state if state.is_file() else config/'hypr/hyprpaper.conf'
if '--restore' in sys.argv:
    if not wallpapers.animated_backend():sys.exit(0)
    for _ in range(40):
        result=subprocess.run(['awww','query','--namespace','bruma'],capture_output=True,timeout=2)
        if result.returncode==0:break
        time.sleep(0.1)
    else:sys.exit('awww no inició su socket de Bruma.')
    image,fit=wallpapers.current('desktop')
    if not image or not image.is_file():
        image=wallpapers.LIBRARY/'anime-lago-nocturno.png';fit='cover'
    subprocess.run(wallpapers.animated_command(image,fit,False),check=True,timeout=15)
elif wallpapers.animated_backend():
    os.execvp('awww-daemon',['awww-daemon','--namespace','bruma','--no-cache'])
else:
    os.execv('/usr/bin/hyprpaper',['hyprpaper','--config',str(path)])
