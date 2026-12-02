#!/usr/bin/env python3
"""Centro de ajustes Bruma: controles propios y acceso a los paneles existentes."""
import pathlib,subprocess,threading
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gdk,GLib
import settings_model as model
import doctor

BIN=pathlib.Path(__file__).resolve().parent
CSS=b'''
window#bruma-settings { background: #17171e; color: #e8e5f0; }
#bruma-settings label { color: #e8e5f0; }
#bruma-settings headerbar, #bruma-settings stacksidebar { background: #202027; }
#bruma-settings stacksidebar row { padding: 9px 10px; border-radius: 7px; }
#bruma-settings stacksidebar row:selected { background: #363043; }
#bruma-settings button { border-radius: 7px; padding: 8px 12px; }
#bruma-settings button.suggested-action, #bruma-settings switch:checked { background: #c4b5fd; color: #211a30; }
#bruma-settings .subtitle { color: #aaa2b7; }
#bruma-settings textview text { background: #202027; color: #e8e5f0; }
'''

class Settings(Gtk.Window):
    def __init__(self):
        super().__init__(title='Ajustes · Bruma')
        self.set_name('bruma-settings');self.set_icon_name('preferences-system')
        self.set_default_size(800,510)
        header=Gtk.HeaderBar(title='Bruma',subtitle='Tu escritorio, a tu manera');header.set_show_close_button(True);self.set_titlebar(header)
        provider=Gtk.CssProvider();provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(),provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        outer=Gtk.Box();self.add(outer)
        self.stack=Gtk.Stack();self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        sidebar=Gtk.StackSidebar();sidebar.set_stack(self.stack);sidebar.set_size_request(155,-1)
        outer.pack_start(sidebar,False,False,0);outer.pack_start(self.stack,True,True,0)
        self.status=Gtk.Label(xalign=0);self.status.set_line_wrap(True)
        self.desktop_page();self.displays_page();self.connections_page();self.energy_page();self.diagnostics_page()
        self.connect('key-press-event',self.key)
        self.closed=False;self.connect('destroy',lambda *_:setattr(self,'closed',True))
        GLib.idle_add(self.refresh_presentation)

    def page(self,name,title,subtitle):
        scroll=Gtk.ScrolledWindow();scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16)
        for side in ('top','bottom','start','end'):getattr(box,'set_margin_'+side)(22)
        scroll.add(box);self.stack.add_titled(scroll,name,title)
        label=Gtk.Label(xalign=0);label.set_markup('<big><b>'+title+'</b></big>');box.pack_start(label,False,False,0)
        note=Gtk.Label(label=subtitle,xalign=0);note.set_line_wrap(True);note.get_style_context().add_class('subtitle');box.pack_start(note,False,False,0)
        return box

    def button(self,box,label,callback):
        button=Gtk.Button(label=label);button.connect('clicked',lambda *_:callback());box.pack_start(button,False,False,0);return button

    def launch(self,*args):
        subprocess.Popen([str(BIN/'desktop'),*args],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

    def work(self,function,done):
        def worker():
            try:value=function();error=None
            except Exception as exception:value=None;error=str(exception)
            def finish():
                if not self.closed:done(value,error)
                return False
            GLib.idle_add(finish)
        threading.Thread(target=worker,daemon=True).start()

    def desktop_page(self):
        box=self.page('desktop','Escritorio','Tema oscuro grafito y lavanda. Los cambios se guardan al pulsar Aplicar.')
        self.button(box,'Fondos del escritorio y del bloqueo…',lambda:self.launch('wallpapers'))
        grid=Gtk.Grid(column_spacing=16,row_spacing=12);box.pack_start(grid,False,False,0);self.controls={}
        values=model.appearance()
        for index,(key,title,low,high,step) in enumerate([('rounding','Esquinas',0,16,1),('gaps','Separación exterior',0,20,1),('opacity','Opacidad sin foco',75,100,1)]):
            grid.attach(Gtk.Label(label=title,xalign=0),0,index,1,1)
            scale=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,low,high,step);scale.set_hexpand(True);scale.set_digits(0)
            scale.set_value(values[key]*100 if key=='opacity' else values[key]);grid.attach(scale,1,index,1,1);self.controls[key]=scale
        grid.attach(Gtk.Label(label='Animaciones',xalign=0),0,3,1,1)
        switch=Gtk.Switch();switch.set_halign(Gtk.Align.START);switch.set_active(values['animations']);grid.attach(switch,1,3,1,1);self.controls['animations']=switch
        self.apply=self.button(box,'Aplicar apariencia',self.apply_appearance);self.apply.get_style_context().add_class('suggested-action')
        self.button(box,'Restablecer controles al diseño Bruma',self.defaults)
        box.pack_start(self.status,False,False,0)
        self.button(box,'Ver todos los atajos…',lambda:self.launch('help'))

    def defaults(self):
        for key,value in model.DEFAULTS.items():
            widget=self.controls[key]
            if key=='animations':widget.set_active(value)
            else:widget.set_value(value*100 if key=='opacity' else value)
        self.status.set_text('Valores predeterminados listos; pulsa Aplicar para guardarlos.')

    def apply_appearance(self):
        values={key:(widget.get_active() if key=='animations' else (round(widget.get_value()/100,2) if key=='opacity' else int(widget.get_value()))) for key,widget in self.controls.items()}
        self.apply.set_sensitive(False)
        def done(_,error):
            self.apply.set_sensitive(True);self.status.set_text(error or 'Apariencia guardada. La ventana activa conserva opacidad completa.')
        self.work(lambda:model.apply_appearance(values),done)

    def displays_page(self):
        box=self.page('displays','Pantallas','Resolución y posición con confirmación y reversión si no aceptas el cambio.')
        self.button(box,'Configurar pantallas…',lambda:self.launch('monitors'))
        row=Gtk.Box(spacing=16);box.pack_start(row,False,False,0)
        label=Gtk.Label(label='Usar monitor externo con la tapa cerrada',xalign=0);label.set_line_wrap(True);row.pack_start(label,True,True,0)
        switch=Gtk.Switch();switch.set_valign(Gtk.Align.CENTER);switch.set_active(model.dock_enabled());row.pack_end(switch,False,False,0)
        self.dock_note=Gtk.Label(label='Recupera el panel interno al abrir la tapa o desconectar la pantalla externa.\nSi no hay monitor externo, se conserva el comportamiento de suspensión del sistema.',xalign=0);self.dock_note.set_line_wrap(True);box.pack_start(self.dock_note,False,False,0)
        def changed(widget,_):
            try:model.set_dock(widget.get_active());self.dock_note.set_text('Preferencia guardada; se aplicará en unos segundos.')
            except Exception as error:self.dock_note.set_text(str(error))
        switch.connect('notify::active',changed)

    def connections_page(self):
        box=self.page('connections','Conexiones y sonido','Los controles habituales del panel, reunidos aquí.')
        for label,action in [('Wi-Fi y redes…','wifi'),('Bluetooth…','bluetooth'),('Volumen y micrófono…','audio'),('Brillo…','brightness')]:
            self.button(box,label,lambda action=action:self.launch('panel',action))
        self.button(box,'Centro de notificaciones…',lambda:self.launch('notifications'))

    def energy_page(self):
        box=self.page('energy','Energía y privacidad','El modo presentación evita la suspensión y oculta los avisos hasta desactivarlo.')
        self.button(box,'Batería y perfiles de energía…',lambda:self.launch('panel','battery'))
        self.presentation=self.button(box,'Consultar modo presentación…',lambda:self.launch('panel','presentation'))
        self.presentation_on=self.button(box,'Activar presentación',lambda:self.set_presentation(True))
        self.presentation_off=self.button(box,'Terminar presentación',lambda:self.set_presentation(False))
        self.energy_status=Gtk.Label(label='Al terminar se retira solo la inhibición de Bruma; No molestar conserva tu elección.',xalign=0);self.energy_status.set_line_wrap(True);box.pack_start(self.energy_status,False,False,0)
        self.button(box,'Bloquear sesión ahora',lambda:self.launch('lock'))

    def set_presentation(self,enabled):
        self.presentation_on.set_sensitive(False);self.presentation_off.set_sensitive(False)
        def action():
            result=subprocess.run(['systemctl','--user','start' if enabled else 'stop','bruma-presentation.service'],capture_output=True,text=True,timeout=20)
            if result.returncode:raise RuntimeError('No se pudo cambiar el modo presentación. Revisa el diagnóstico.')
        def done(_,error):
            self.presentation_on.set_sensitive(True);self.presentation_off.set_sensitive(True)
            self.energy_status.set_text(error or ('Presentación activada.' if enabled else 'Presentación terminada.'))
            self.refresh_presentation()
        self.work(action,done)

    def refresh_presentation(self):
        def query():
            return subprocess.run(['systemctl','--user','is-active','--quiet','bruma-presentation.service'],capture_output=True,timeout=4).returncode==0
        self.work(query,lambda value,error:self.presentation.set_label('Presentación '+('activada' if value else 'desactivada')+' · Opciones…'))
        return False

    def diagnostics_page(self):
        box=self.page('diagnostics','Diagnóstico','Comprueba el escritorio sin cambiar ajustes ni recopilar claves, redes o historial.')
        self.check=self.button(box,'Comprobar Bruma',self.diagnose)
        scroll=Gtk.ScrolledWindow();scroll.set_min_content_height(240);box.pack_start(scroll,True,True,0)
        self.report=Gtk.TextView();self.report.set_editable(False);self.report.set_cursor_visible(False);self.report.set_monospace(True);self.report.set_wrap_mode(Gtk.WrapMode.WORD_CHAR);scroll.add(self.report)

    def diagnose(self):
        self.check.set_sensitive(False);self.report.get_buffer().set_text('Comprobando…')
        def done(value,error):
            self.check.set_sensitive(True);self.report.get_buffer().set_text(error or doctor.text(value))
        self.work(doctor.collect,done)

    def key(self,_,event):
        if event.keyval==Gdk.KEY_Escape:self.destroy();return True
        return False

if __name__=='__main__':
    window=Settings();window.connect('destroy',Gtk.main_quit);window.show_all();Gtk.main()
