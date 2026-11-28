import contextlib,importlib.util,io,json,os,pathlib,runpy,sys,tempfile,subprocess
root=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('launcher',root/'config/bruma/bin/launcher.py');launcher=importlib.util.module_from_spec(spec);spec.loader.exec_module(launcher)
laptop=dict(name='eDP-1',width=1920,height=1080,scale=1,x=0,y=0,focused=True)
external=dict(name='HDMI-A-1',width=1440,height=900,scale=1,x=1920,y=0,focused=False)
assert launcher.choose([laptop,external],{'x':2100,'y':100})==external
assert launcher.options(laptop)==['--output=eDP-1']
for width,height in [(1440,900),(1280,720),(800,600)]:
 m=dict(external,width=width,height=height)
 opts=launcher.options(m);assert '--font=Adwaita Sans:size=14' in opts and '--dpi-aware=no' in opts
 import configparser
 config=configparser.ConfigParser(interpolation=None);config.read(root/'config/fuzzel/fuzzel.ini')
 for argument in opts:
  key,value=argument[2:].split('=',1);config['main'][key]=value
 with tempfile.NamedTemporaryFile(mode='w',suffix='.ini') as f:
  config.write(f);f.flush();subprocess.run(['fuzzel','--check-config','--config='+f.name],check=True)
print('PASS: monitor bajo cursor, laptop sin cambiar tamaño, 3 tamaños pequeños aceptados por Fuzzel')
with tempfile.TemporaryDirectory() as t:
 t=pathlib.Path(t).resolve();os.environ['XDG_CONFIG_HOME']=str(t/'config');os.environ['XDG_STATE_HOME']=str(t/'state');sys.argv=['install.py','plan']
 with contextlib.redirect_stdout(io.StringIO()):ns=runpy.run_path(str(root/'install.py'))
 copy=ns['atomic_copy'];a=t/'from.lua';b=t/'to.lua';a.write_text('complete-new');b.write_text('complete-old')
 # Confirmar que el destino existente sigue intacto hasta os.replace.
 real_replace=ns['os'].replace
 def checked_replace(src,dst):
  if pathlib.Path(dst)==b:assert b.read_text()=='complete-old' and pathlib.Path(src).read_text()=='complete-new'
  return real_replace(src,dst)
 ns['os'].replace=checked_replace
 try:copy(a,b)
 finally:ns['os'].replace=real_replace
 assert b.read_text()=='complete-new'
 assert ns['sources']()[-1]==root/'config/hypr/hyprland.lua'
print('PASS: reemplazo atómico sin desaparición del destino; punto de entrada desplegado al final')
