"""Menús Fuzzel privados, adaptados al monitor y al tema de Bruma."""
import configparser,os,pathlib,subprocess,tempfile
import launcher
CONFIG=pathlib.Path(os.environ.get('XDG_CONFIG_HOME',pathlib.Path.home()/'.config'))

def clean(text):return str(text).replace('\n',' ↵ ').replace('\r',' ').replace('\t','  ')

def config(title,count):
    c=configparser.ConfigParser(interpolation=None);c.read(CONFIG/'fuzzel/fuzzel.ini')
    if not c.has_section('main'):c.add_section('main')
    try:m=launcher.choose(launcher.query('monitors'),launcher.query('cursorpos'))
    except (OSError,ValueError,subprocess.SubprocessError):m=None
    for arg in launcher.options(m):
        k,v=arg[2:].split('=',1);c['main'][k]=v
    c['main'].update({'prompt':clean(title)+'  ','anchor':'top-right','x-margin':'12','y-margin':'38',
                      'width':'46','lines':str(min(10,count)),'icons-enabled':'no','namespace':'bruma-panel'})
    return c

def run(title,labels,secret=False,timeout=None):
    c=config(title,0 if secret else len(labels));runtime=os.environ.get('XDG_RUNTIME_DIR') or None
    with tempfile.NamedTemporaryFile(mode='w',prefix='bruma-menu-',suffix='.ini',dir=runtime,delete=False) as f:c.write(f);path=f.name
    args=['fuzzel','--config='+path,'--dmenu']+(['--password'] if secret else ['--index','--only-match'])
    try:
        try:r=subprocess.run(args,input='\n'.join(clean(x) for x in labels),capture_output=True,text=True,timeout=timeout)
        except subprocess.TimeoutExpired:return None
        return r.stdout.rstrip('\n') if r.returncode==0 else None
    finally:pathlib.Path(path).unlink(missing_ok=True)

def choose(title,items,timeout=None):
    if not items:return None
    result=run(title,[x[0] for x in items],timeout=timeout)
    try:return items[int(result)][1] if result is not None and 0<=int(result)<len(items) else None
    except ValueError:return None

def password(title):return run(title,[],secret=True)
