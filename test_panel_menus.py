import configparser,importlib.util,json,pathlib,subprocess,sys,tempfile
root=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(root/'config/bruma/bin'))
import panel_menus as menus,menu_backend as backend
backend.CONFIG=root/'config'
backend.launcher.query=lambda name:([dict(name='HDMI-A-1',width=1440,height=900,scale=1,x=1920,y=0)] if name=='monitors' else dict(x=2100,y=100))
c=backend.config('Wi-Fi',8)
with tempfile.NamedTemporaryFile(mode='w',suffix='.ini') as f:
 c.write(f);f.flush();subprocess.run(['fuzzel','--check-config','--config='+f.name],check=True)
print('PASS: menú flotante adaptado aceptado por Fuzzel')
# SSID con dos puntos y barras, MAC escapada; nunca se interpreta como shell.
line=r'*:Cafe\:Lab\\Desk:88:WPA2:AA\:BB\:CC\:DD\:EE\:FF'
aps=menus.access_points(line)
assert len(aps)==1 and aps[0]['ssid']=='Cafe:Lab\\Desk' and aps[0]['bssid']=='AA:BB:CC:DD:EE:FF'
assert menus.access_points('bad:fields')==[]
commands=[]
menus.notify=lambda *_:None
menus.password=lambda *_:'test-fixture-password'
def fake_call(*args,**kwargs):
 commands.append((args,kwargs))
 if len(commands)==1:raise RuntimeError('No secrets')
 return ''
original_call=menus.call;menus.call=fake_call
menus.wifi_connect(aps[0])
assert len(commands)==2 and '--ask' in commands[1][0]
assert all('test-fixture-password' not in arg for args,_ in commands for arg in args)
assert commands[1][1]['input']=='test-fixture-password\n'
print('PASS: parseo de redes y contraseña enviada por stdin, nunca como argumento')
with tempfile.TemporaryDirectory() as t:
 battery=pathlib.Path(t)/'BAT1';battery.mkdir()
 for k,v in dict(type='Battery',capacity='75',status='Discharging',charge_full='3600',charge_full_design='4000',charge_now='3000',current_now='1000').items():(battery/k).write_text(v)
 result=menus.battery_lines(pathlib.Path(t));assert any('90%' in x for x in result) and any('3 h 00' in x for x in result)
print('PASS: batería, salud y estimación de autonomía')
# Vista previa de resolución: cancelar o dejar vencer el menú siempre restaura.
monitor=dict(name='HDMI-A-1',width=1440,height=900,refreshRate=59.9,scale=1,x=1920,y=0)
menus.display_model.outputs=lambda:[monitor]
answers=iter([monitor,'mode','preferred',None]);menus.choose=lambda *_args,**_kwargs:next(answers)
applied=[];menus.display_model.apply=lambda spec:applied.append(spec.copy())
menus.screens();assert applied[0]['mode']=='preferred' and applied[-1]['mode']=='1440x900@59.900'
print('PASS: resolución anterior restaurada al no confirmar')
# Cada botón propio abre su menú; teclado y número de escritorio son adyacentes.
b=json.loads((root/'config/waybar/config.jsonc').read_text())
shortcut=b['modules-left'].index('custom/shortcuts')
assert b['modules-left'][shortcut:shortcut+2]==['custom/shortcuts','custom/workspace']
for module in b['modules-left']+b['modules-center']+b['modules-right']:
 if module=='tray':continue
 assert 'on-click' in b[module]
print('PASS: botones del panel y posición del número de escritorio')
