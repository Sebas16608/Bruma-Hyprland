import importlib.util,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(root/'config/bruma/bin'))
import audio_popup as audio
from gi.repository import Gtk
Gtk.CssProvider().load_from_data(audio.CSS)
original=audio.subprocess.run;calls=[]
def fake(*args,**kwargs):
 calls.append(args[0]);return subprocess.CompletedProcess(args[0],0,'Volume: 0.57 [MUTED]\n','')
audio.subprocess.run=fake
try:
 assert audio.volume('@DEFAULT_AUDIO_SINK@')==(57,True)
 audio.set_volume('@DEFAULT_AUDIO_SINK@',73)
 assert calls[-1]==['wpctl','set-volume','-l','1','@DEFAULT_AUDIO_SINK@','73%']
finally:audio.subprocess.run=original
print('PASS: CSS GTK del popup, volumen/silencio y cambios con límite de 100%')
# Selección de salida mantiene el traslado de streams al dispositivo elegido.
import panel_menus as menus
calls=[]
menus.choose=lambda *args,**kwargs:'sink-test'
def call(*args,**kwargs):
 calls.append(args)
 if args[-1]=='sinks':return '[{"name":"sink-test","description":"Altavoces"}]'
 if args[-1]=='sink-inputs':return '[{"index":42}]'
 return ''
menus.call=call;menus.audio_output()
assert ('pactl','set-default-sink','sink-test') in calls
assert ('pactl','move-sink-input','42','sink-test') in calls
print('PASS: cambio de salida y streams preservados')
