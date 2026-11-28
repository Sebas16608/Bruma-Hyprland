#!/usr/bin/env python3
"""Popup de audio con sliders, anclado al panel mediante Wayland layer-shell."""
import fcntl,os,pathlib,re,subprocess
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0');gi.require_version('GtkLayerShell','0.1')
from gi.repository import Gtk,Gdk,GLib,GtkLayerShell
import launcher
BIN=pathlib.Path(__file__).resolve().parent
CSS=b'''
window#bruma-audio { background: rgba(32,32,39,0.98); border: 1px solid #494153; border-radius: 12px; color: #e8e5f0; }
#bruma-audio label { color: #e8e5f0; font-size: 13px; }
#bruma-audio scale trough { min-height: 6px; background: #494153; border-radius: 6px; }
#bruma-audio scale highlight { background: #c4b5fd; border-radius: 6px; }
#bruma-audio scale slider { background: #e5dbff; min-width: 16px; min-height: 16px; border-radius: 50%; border: 1px solid #c4b5fd; }
#bruma-audio button { border-radius: 7px; }
'''

def volume(target):
    r=subprocess.run(['wpctl','get-volume',target],capture_output=True,text=True,timeout=2)
    match=re.search(r'Volume:\s*([\d.]+)',r.stdout)
    return (min(100,round(float(match[1])*100)),'MUTED' in r.stdout) if match else None

def set_volume(target,value):
    subprocess.run(['wpctl','set-volume','-l','1',target,str(round(value))+'%'],check=True,capture_output=True,timeout=2)

class AudioPopup(Gtk.Window):
    def __init__(self):
        super().__init__(title='Audio · Bruma')
        self.set_decorated(False);self.set_name('bruma-audio');self.set_default_size(410,-1);self.set_resizable(False)
        self.pending={};self.flush_timer=None;self.updating=False;self.closed=False;self.had_focus=False;self.mouse_inside=False;self.leave_timer=None
        GtkLayerShell.init_for_window(self);GtkLayerShell.set_namespace(self,'bruma-audio')
        GtkLayerShell.set_layer(self,GtkLayerShell.Layer.TOP);GtkLayerShell.set_exclusive_zone(self,0)
        GtkLayerShell.set_keyboard_mode(self,GtkLayerShell.KeyboardMode.ON_DEMAND)
        GtkLayerShell.set_anchor(self,GtkLayerShell.Edge.TOP,True);GtkLayerShell.set_anchor(self,GtkLayerShell.Edge.RIGHT,True)
        GtkLayerShell.set_margin(self,GtkLayerShell.Edge.TOP,38);GtkLayerShell.set_margin(self,GtkLayerShell.Edge.RIGHT,12)
        try:
            pos=launcher.query('cursorpos');display=Gdk.Display.get_default()
            monitor=display.get_monitor_at_point(int(pos['x']),int(pos['y']))
            if monitor:
                GtkLayerShell.set_monitor(self,monitor)
                if monitor.get_geometry().width<800:self.set_default_size(350,-1)
        except (OSError,ValueError,subprocess.SubprocessError):pass
        provider=Gtk.CssProvider();provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(),provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_app_paintable(True);visual=self.get_screen().get_rgba_visual()
        if visual:self.set_visual(visual)
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
        for side in ('top','bottom','start','end'):getattr(box,'set_margin_'+side)(16)
        self.add(box)
        header=Gtk.Box(spacing=8);box.pack_start(header,False,False,0)
        title=Gtk.Label(xalign=0);title.set_markup('<big><b>Audio</b></big>');header.pack_start(title,True,True,0)
        close=Gtk.Button.new_from_icon_name('window-close-symbolic',Gtk.IconSize.BUTTON);close.set_relief(Gtk.ReliefStyle.NONE);close.set_tooltip_text('Cerrar');close.connect('clicked',lambda *_:self.destroy());header.pack_end(close,False,False,0)
        self.controls={}
        for target,name,icon in [('@DEFAULT_AUDIO_SINK@','Altavoces','audio-volume-high-symbolic'),('@DEFAULT_AUDIO_SOURCE@','Micrófono','audio-input-microphone-symbolic')]:
            row=Gtk.Box(spacing=8);box.pack_start(row,False,False,0)
            label=Gtk.Label(label=name,xalign=0);row.pack_start(label,True,True,0)
            percent=Gtk.Label(label='—');row.pack_end(percent,False,False,0)
            controls=Gtk.Box(spacing=8);box.pack_start(controls,False,False,0)
            mute=Gtk.Button.new_from_icon_name(icon,Gtk.IconSize.BUTTON);mute.set_tooltip_text('Silenciar / activar '+name.lower());mute.connect('clicked',self.mute,target);controls.pack_start(mute,False,False,0)
            slider=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,0,100,1);slider.set_draw_value(False);slider.set_hexpand(True)
            slider.connect('value-changed',self.changed,target);controls.pack_start(slider,True,True,0)
            self.controls[target]=(slider,percent,mute,icon)
        self.status=Gtk.Label(label='Los cambios se aplican mientras mueves los controles.',xalign=0);self.status.set_line_wrap(True);box.pack_start(self.status,False,False,0)
        footer=Gtk.Box(spacing=8);box.pack_start(footer,False,False,0)
        outputs=Gtk.Button(label='Salida de audio…');outputs.connect('clicked',self.outputs);footer.pack_start(outputs,True,True,0)
        advanced=Gtk.Button(label='Más ajustes…');advanced.connect('clicked',self.advanced);footer.pack_end(advanced,False,False,0)
        self.connect('key-press-event',self.key);self.connect('focus-in-event',self.focus_in);self.connect('focus-out-event',self.focus_out);self.connect('destroy',self.on_destroy)
        self.add_events(Gdk.EventMask.ENTER_NOTIFY_MASK|Gdk.EventMask.LEAVE_NOTIFY_MASK)
        self.connect('enter-notify-event',self.pointer_enter);self.connect('leave-notify-event',self.pointer_leave)
        self.refresh();self.refresh_timer=GLib.timeout_add(1000,self.refresh)

    def changed(self,slider,target):
        if self.updating:return
        value=round(slider.get_value());self.controls[target][1].set_text(str(value)+'%')
        self.pending[target]=value
        if self.flush_timer is None:self.flush_timer=GLib.timeout_add(80,self.flush)

    def flush(self):
        self.flush_timer=None;pending,self.pending=self.pending,{}
        for target,value in pending.items():
            try:set_volume(target,value)
            except (OSError,subprocess.SubprocessError):self.status.set_text('No se pudo cambiar este dispositivo de audio.')
        return False

    def refresh(self):
        if self.closed:return False
        self.updating=True
        try:
            for target,(slider,label,button,icon) in self.controls.items():
                try:state=volume(target)
                except (OSError,subprocess.SubprocessError):state=None
                if state is None:slider.set_sensitive(False);label.set_text('No disponible');continue
                slider.set_sensitive(True)
                if target not in self.pending:
                    slider.set_value(state[0]);label.set_text(str(state[0])+'%'+(' · silencio' if state[1] else ''))
                muteicon='microphone-sensitivity-muted-symbolic' if 'SOURCE' in target else 'audio-volume-muted-symbolic'
                button.set_image(Gtk.Image.new_from_icon_name(muteicon if state[1] else icon,Gtk.IconSize.BUTTON))
        finally:self.updating=False
        return True

    def mute(self,_,target):
        try:subprocess.run(['wpctl','set-mute',target,'toggle'],check=True,capture_output=True,timeout=2);self.refresh()
        except (OSError,subprocess.SubprocessError):self.status.set_text('No se pudo cambiar el silencio de este dispositivo.')

    def outputs(self,*_):
        self.destroy();subprocess.Popen(['uwsm','app','--','python3',str(BIN/'panel_menus.py'),'audio-output'])

    def advanced(self,*_):
        self.destroy();subprocess.Popen(['uwsm','app','--','kcmshell6','kcm_pulseaudio'])

    def key(self,_,event):
        if event.keyval==Gdk.KEY_Escape:self.destroy();return True
        return False

    def focus_in(self,*_):self.had_focus=True;return False

    def focus_out(self,*_):
        if self.had_focus:self.destroy()
        return False

    def pointer_enter(self,_,event):
        if event.detail==Gdk.NotifyType.INFERIOR:return False
        self.mouse_inside=True
        if self.leave_timer:GLib.source_remove(self.leave_timer);self.leave_timer=None
        return False

    def pointer_leave(self,_,event):
        if event.detail==Gdk.NotifyType.INFERIOR:return False
        self.mouse_inside=False
        if not event.state&Gdk.ModifierType.BUTTON1_MASK:
            if self.leave_timer:GLib.source_remove(self.leave_timer)
            self.leave_timer=GLib.timeout_add(350,self.close_if_outside)
        return False

    def close_if_outside(self):
        self.leave_timer=None
        if not self.mouse_inside:self.destroy()
        return False

    def on_destroy(self,*_):
        self.closed=True
        if self.leave_timer:GLib.source_remove(self.leave_timer);self.leave_timer=None
        if self.flush_timer is not None:GLib.source_remove(self.flush_timer);self.flush_timer=None
        if self.pending:self.flush()
        if getattr(self,'refresh_timer',None):GLib.source_remove(self.refresh_timer)
        Gtk.main_quit()

if __name__=='__main__':
    runtime=pathlib.Path(os.environ.get('XDG_RUNTIME_DIR','/run/user/'+str(os.getuid())))
    with open(runtime/'bruma-audio.lock','a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise SystemExit(0)
        app=AudioPopup();app.show_all();Gtk.main()
