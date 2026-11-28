import contextlib, io, os, pathlib, runpy, sys, tempfile
root=pathlib.Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
 tmp=pathlib.Path(tmp).resolve(); os.environ['XDG_CONFIG_HOME']=str(tmp/'config'); os.environ['XDG_STATE_HOME']=str(tmp/'state')
 sys.argv=['install.py','plan']
 with contextlib.redirect_stdout(io.StringIO()): ns=runpy.run_path(str(root/'install.py'))
 g=ns['apply'].__globals__;g['missing']=lambda:[];g['validate']=lambda:None
 config=tmp/'config';(config/'fuzzel').mkdir(parents=True)
 (config/'fuzzel/fuzzel.ini').write_text('original launcher\n')
 (config/'mako').mkdir(); target=tmp/'original-mako';target.write_text('original notifications\n');(config/'mako/config').symlink_to(target)
 with contextlib.redirect_stdout(io.StringIO()):ns['apply'](False)
 backups=list((tmp/'state/bruma').glob('backup-*'));assert len(backups)==1
 assert not (config/'mako/config').is_symlink();assert target.read_text()=='original notifications\n'
 edited=config/'hypr/local.lua';saved=edited.read_text();edited.write_text('edited\n')
 try:ns['rollback'](backups[0]);raise AssertionError('Should refuse edited file')
 except SystemExit as e:assert 'modificado' in str(e)
 assert (config/'fuzzel/fuzzel.ini').read_text()!='original launcher\n'
 edited.write_text(saved)
 with contextlib.redirect_stdout(io.StringIO()):ns['rollback'](backups[0])
 assert (config/'fuzzel/fuzzel.ini').read_text()=='original launcher\n'
 assert (config/'mako/config').is_symlink();assert (config/'mako/config').read_text()=='original notifications\n'
 assert not edited.exists()
 # Existing symlinked config directories must never be traversed by apply.
 (config/'hypr').rmdir() if not list((config/'hypr').iterdir()) else None
 # Remove leftover empty modules first.
 import shutil
 shutil.rmtree(config/'hypr');outside=tmp/'outside';outside.mkdir();(config/'hypr').symlink_to(outside,target_is_directory=True)
 try:ns['apply'](False);raise AssertionError('Should refuse symlink directory')
 except SystemExit as e:assert 'Directorio enlazado' in str(e)
 assert not list(outside.iterdir())
 print('PASS: backup, restoration, symlinks, refusal of modified files and directory symlinks')
