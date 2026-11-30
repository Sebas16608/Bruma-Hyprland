#!/usr/bin/env python3
"""Popup de batería con selector de perfiles de energía, sin cambios al abrir."""
import fcntl,os,pathlib,subprocess,threading
import gi
gi.require_foreign('cairo')
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0');gi.require_version('GtkLayerShell','0.1')
from gi.repository import Gtk,Gdk,GLib,GtkLayerShell
from power_profiles import PowerProfiles,ORDER,LABELS
from panel_menus import battery_lines
import launcher
BIN=pathlib.Path(__file__).resolve().parent
CSS=b'''
window#bruma-battery { background: #202027; border: 1px solid #494153; border-radius: 12px; color: #e8e5f0; }
#bruma-battery label { color: #e8e5f0; font-size: 13px; }
#bruma-battery button { border-radius: 7px; }
#bruma-battery button:checked { background: #c4b5fd; color: #211a30; }
#bruma-battery button:checked label { color: #211a30; }
#bruma-battery button:disabled { opacity: 0.45; }
'''
DESCRIPTIONS={'power-saver':'Prioriza la autonomía y reduce el consumo.','balanced':'Normal: equilibrio entre rendimiento y batería.','performance':'Prioriza el rendimiento; puede consumir más batería.'}

class BatteryPopup(Gtk.Window):
    def __init__(self):
        super().__init__(title='Batería y energía · Bruma')
        self.set_decorated(False);self.set_name('bruma-battery');self.set_default_size(430,-1);self.set_resizable(False)
        self.client=None;self.updating=True;self.busy=False;self.closed=False
        GtkLayerShell.init_for_window(self);GtkLayerShell.set_namespace(self,'bruma-battery')
        GtkLayerShell.set_layer(self,GtkLayerShell.Layer.TOP);GtkLayerShell.set_exclusive_zone(self,0)
        GtkLayerShell.set_keyboard_mode(self,GtkLayerShell.KeyboardMode.ON_DEMAND)
        for edge in (GtkLayerShell.Edge.TOP,GtkLayerShell.Edge.RIGHT):GtkLayerShell.set_anchor(self,edge,True)
        GtkLayerShell.set_margin(self,GtkLayerShell.Edge.TOP,38);GtkLayerShell.set_margin(self,GtkLayerShell.Edge.RIGHT,12)
        try:
            pos=launcher.query('cursorpos');monitor=Gdk.Display.get_default().get_monitor_at_point(int(pos['x']),int(pos['y']))
            if monitor:GtkLayerShell.set_monitor(self,monitor)
        except (OSError,ValueError,subprocess.SubprocessError):pass
        provider=Gtk.CssProvider();provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(),provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_app_paintable(True);visual=self.get_screen().get_rgba_visual()
        if visual:self.set_visual(visual)
        self.connect('draw',self.draw_background)
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=14)
        for side in ('top','bottom','start','end'):getattr(box,'set_margin_'+side)(16)
        self.add(box)
        header=Gtk.Box(spacing=10);box.pack_start(header,False,False,0)
        title=Gtk.Label(xalign=0);title.set_markup('<big><b>Batería y energía</b></big>');header.pack_start(title,True,True,0)
        close=Gtk.Button.new_from_icon_name('window-close-symbolic',Gtk.IconSize.BUTTON);close.set_relief(Gtk.ReliefStyle.NONE);close.connect('clicked',lambda *_:self.destroy());header.pack_end(close,False,False,0)
        self.details=Gtk.Label(xalign=0);self.details.set_line_wrap(True);box.pack_start(self.details,False,False,0)
        self.current=Gtk.Label(label='Consultando perfil actual…',xalign=0);box.pack_start(self.current,False,False,0)
        row=Gtk.Box(spacing=6);row.set_homogeneous(True);box.pack_start(row,False,False,0)
        self.buttons={};group=None
        for profile in ORDER:
            button=Gtk.RadioButton.new_with_label_from_widget(group,LABELS[profile])
            if group is None:group=button
            button.set_mode(False);button.set_sensitive(False);button.set_tooltip_text(DESCRIPTIONS[profile])
            button.connect('toggled',self.selected,profile);row.pack_start(button,True,True,0);self.buttons[profile]=button
        self.message=Gtk.Label(label='Los perfiles disponibles dependen del servicio de energía del sistema.',xalign=0);self.message.set_line_wrap(True);self.message.set_max_width_chars(50);box.pack_start(self.message,False,False,0)
        footer=Gtk.Box(spacing=8);box.pack_start(footer,False,False,0)
        for label,action in [('Brillo…','brightness'),('Más opciones…','battery-options')]:
            button=Gtk.Button(label=label);button.connect('clicked',self.open_menu,action);footer.pack_start(button,True,True,0)
        self.connect('key-press-event',self.key);self.connect('destroy',self.on_destroy)
        self.refresh_timer=GLib.timeout_add_seconds(10,self.refresh_battery);self.refresh_battery()
        threading.Thread(target=self.load_profiles,daemon=True).start()

    def draw_background(self,_,context):
        # app_paintable evita el fondo automático de Gtk.Window en layer-shell.
        style=self.get_style_context()
        width,height=self.get_allocated_width(),self.get_allocated_height()
        Gtk.render_background(style,context,0,0,width,height)
        Gtk.render_frame(style,context,0,0,width,height)
        return False

    def refresh_battery(self):
        if self.closed:return False
        self.details.set_text('\n'.join(battery_lines()));return True

    def load_profiles(self):
        try:client=PowerProfiles();GLib.idle_add(self.ready,client,None)
        except Exception as error:GLib.idle_add(self.ready,None,str(error))

    def ready(self,client,error):
        if self.closed:return False
        if error:self.current.set_text('Perfil no disponible');self.message.set_text(error);return False
        self.client=client;client.proxy.connect('g-properties-changed',lambda *_:self.render())
        self.render();return False

    def render(self):
        if self.closed or not self.client:return
        state=self.client.snapshot();self.updating=True
        try:
            for profile,button in self.buttons.items():
                button.set_sensitive(profile in state['available'] and not self.busy)
                button.set_tooltip_text(DESCRIPTIONS[profile] if profile in state['available'] else 'Este perfil no está disponible en el equipo.')
                if profile==state['active']:button.set_active(True)
            self.current.set_text('Perfil actual: '+LABELS.get(state['active'],state['active'] or 'No disponible'))
            text=DESCRIPTIONS.get(state['active'],'Selecciona uno de los perfiles disponibles.')
            if state['degraded']:
                reasons={'high-operating-temperature':'temperatura elevada','lap-detected':'límite del modo sobre las piernas'}
                text+=' Rendimiento limitado: '+reasons.get(state['degraded'],'restricción indicada por el sistema')+'.'
            self.message.set_text(text)
        finally:self.updating=False

    def selected(self,button,profile):
        if self.updating or self.busy or self.closed or not button.get_active() or not self.client:return
        if self.client.snapshot()['active']==profile:return
        self.busy=True
        for control in self.buttons.values():control.set_sensitive(False)
        self.message.set_text('Aplicando '+LABELS[profile]+'…')
        try:self.client.change(profile,self.changed)
        except Exception as error:self.changed(False,str(error))

    def changed(self,success,error):
        if self.closed:return
        self.busy=False;self.render()
        if not success:self.message.set_text(error or 'No se pudo cambiar el perfil.')

    def open_menu(self,_,action):
        self.destroy();subprocess.Popen(['uwsm','app','--','python3',str(BIN/'panel_menus.py'),action])

    def key(self,_,event):
        if event.keyval==Gdk.KEY_Escape:self.destroy();return True
        return False
    def on_destroy(self,*_):
        self.closed=True
        if self.refresh_timer:GLib.source_remove(self.refresh_timer)
        Gtk.main_quit()

if __name__=='__main__':
    runtime=pathlib.Path(os.environ.get('XDG_RUNTIME_DIR','/run/user/'+str(os.getuid())))
    with open(runtime/'bruma-battery.lock','a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise SystemExit(0)
        app=BatteryPopup();app.show_all();Gtk.main()
