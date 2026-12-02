#!/usr/bin/env python3
"""Panel interno temporal al usar una pantalla externa con la tapa cerrada."""
import json,os,pathlib,signal,subprocess,time
import display_model as displays
import settings_model as settings

def internal(name):return name.startswith(('eDP-','LVDS-','DSI-'))

def lid_state(root=pathlib.Path('/proc/acpi/button/lid')):
    for path in root.glob('*/state'):
        try:text=path.read_text().strip().lower().split()[-1]
        except (OSError,IndexError):continue
        if text in ('open','closed'):return text
    return None

def usable(m):
    # DPMS apagado por inactividad no equivale a un monitor desconectado.
    return not m.get('disabled',False) and not m.get('isMirror',False) and m.get('width',0)>0

class Dock:
    def __init__(self,runtime):
        self.file=pathlib.Path(runtime)/'bruma/dock.json'
        self.saved={};self.inhibitor=None;self.retry_after=0
        try:self.saved=json.loads(self.file.read_text())
        except (OSError,ValueError):pass

    def persist(self):
        self.file.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        settings.atomic(self.file,json.dumps(self.saved)+'\n')

    def inhibit(self,wanted):
        if not wanted:
            if self.inhibitor is not None:os.close(self.inhibitor);self.inhibitor=None
            return False
        if self.inhibitor is None and time.monotonic()>=self.retry_after:
            try:
                import gi
                gi.require_version('Gio','2.0')
                from gi.repository import Gio,GLib
                bus=Gio.bus_get_sync(Gio.BusType.SYSTEM,None)
                value,fds=bus.call_with_unix_fd_list_sync('org.freedesktop.login1',
                    '/org/freedesktop/login1','org.freedesktop.login1.Manager','Inhibit',
                    GLib.Variant('(ssss)',('handle-lid-switch','Bruma','Monitor externo conectado','block')),
                    GLib.VariantType.new('(h)'),Gio.DBusCallFlags.NONE,3000,None,None)
                # El descriptor confirma que logind concedió el bloqueo.
                self.inhibitor=fds.get(value.unpack()[0])
            except Exception:
                self.retry_after=time.monotonic()+30
                print('No se pudo inhibir la tapa; se conserva el panel interno.',flush=True)
        return self.inhibitor is not None

    def restore(self):
        for name,spec in list(self.saved.items()):
            displays.apply(spec)
            del self.saved[name];self.persist()

    def step(self,monitors,lid,enabled):
        external=any(not internal(m['name']) and usable(m) for m in monitors)
        manage=enabled and lid is not None and external
        if not manage or lid=='open':self.restore()
        acquired=self.inhibit(manage)
        if manage and lid=='closed' and acquired:
            for monitor in monitors:
                name=monitor['name']
                if internal(name) and usable(monitor):
                    if name not in self.saved:
                        self.saved[name]=displays.snapshot(monitor);self.persist()
                    try:displays.apply({'output':name,'disabled':True})
                    except Exception:
                        self.restore();raise

def main():
    if 'Hyprland' not in os.environ.get('XDG_CURRENT_DESKTOP','').split(':'):return
    runtime=os.environ.get('XDG_RUNTIME_DIR')
    if not runtime:raise SystemExit('Falta el directorio de ejecución de la sesión.')
    dock=Dock(runtime);running=True
    def stop(*_):
        nonlocal running
        running=False
    for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,stop)
    try:
        while running:
            try:
                monitors=json.loads(displays.ctl('-j','monitors','all'))
                dock.step(monitors,lid_state(),settings.dock_enabled())
            except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as error:
                print('Bruma tapa: '+str(error),flush=True)
            time.sleep(1)
    finally:
        try:dock.restore()
        finally:dock.inhibit(False)

if __name__=='__main__':main()
