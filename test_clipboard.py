import importlib.util,pathlib,shutil,subprocess,tempfile
root=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('bruma_clipboard',root/'config/bruma/bin/clipboard.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert m.marked_sensitive('sensitive','text/plain')
assert m.marked_sensitive('data','text/plain\nx-kde-passwordManagerHint\n')
assert not m.marked_sensitive('data','text/plain\nimage/png\n')
assert m.entries(b'12\ttexto de prueba\ninvalid\n13\t[[ binary data ]]\n')==[('texto de prueba','12\ttexto de prueba'),('[[ binary data ]]','13\t[[ binary data ]]')]
original_clip=m.clip;original_run=m.subprocess.run;calls=[]
def fake_clip(action,data=None):
 assert action=='decode' and data==b'12\ttexto de prueba\n';return b'  demo\ntexto\tcon espacios  '
def fake_run(args,**kwargs):calls.append((args,kwargs));return subprocess.CompletedProcess(args,0,b'',b'')
m.clip=fake_clip;m.subprocess.run=fake_run
try:m.restore('12\ttexto de prueba')
finally:m.clip=original_clip;m.subprocess.run=original_run
assert calls[-1][0]==['wl-copy'] and calls[-1][1]['input']==b'  demo\ntexto\tcon espacios  '
print('PASS: marca sensible, lista segura y restauración de bytes sin alterarlos')
if shutil.which('cliphist'):
 with tempfile.TemporaryDirectory() as t:
  m.DATABASE=pathlib.Path(t)/'test.db'
  text=b'  demo\ntexto\tcon espacios  ';image=(root/'config/bruma/wallpapers/anime-lago-nocturno.png').read_bytes()
  for data in (text,image):
   m.clip('store',data);row=m.entries(m.clip('list'))[0][1]
   assert m.clip('decode',(row+'\n').encode())==data
  assert len(m.entries(m.clip('list')))==2
  m.clip('delete',(row+'\n').encode());assert len(m.entries(m.clip('list')))==1
  m.clip('wipe');assert m.entries(m.clip('list'))==[]
 print('PASS: cliphist nativo: texto, imagen, borrado y vaciado en base temporal')
else:print('PENDIENTE: instalar cliphist para probar el binario en una base temporal')
