#!/usr/bin/env python3
"""Hyprpaper lee la elección del usuario; el instalador nunca la sobreescribe."""
import os,pathlib
config=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',pathlib.Path.home()/'.config'))
state=pathlib.Path(os.environ.get('XDG_STATE_HOME',pathlib.Path.home()/'.local/state'))/'bruma/wallpaper.conf'
path=state if state.is_file() else config/'hypr/hyprpaper.conf'
os.execv('/usr/bin/hyprpaper',['hyprpaper','--config',str(path)])
