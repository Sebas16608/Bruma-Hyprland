#!/usr/bin/env python3
"""Ajustes gráficos de pantallas Hyprland, con confirmación y reversión."""
import sys
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk, GLib
import display_model as model

class Displays(Gtk.Window):
    def __init__(self):
        super().__init__(title='Pantallas · Bruma')
        self.set_default_size(620,430)
        self.set_border_width(24)
        self.set_icon_name('preferences-desktop-display')
        self.pending=None;self.timer=None;self.confirm=None
        self.connect('delete-event',self.close)
        self.connect('destroy',Gtk.main_quit)
        outer=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16);self.add(outer)
        heading=Gtk.Label();heading.set_markup('<big><b>Pantallas</b></big>');heading.set_xalign(0);outer.pack_start(heading,False,False,0)
        subtitle=Gtk.Label(label='Resolución, tamaño y posición de tus monitores.');subtitle.set_xalign(0);outer.pack_start(subtitle,False,False,0)
        grid=Gtk.Grid(column_spacing=18,row_spacing=14);outer.pack_start(grid,False,False,0)
        self.output=Gtk.ComboBoxText();self.mode=Gtk.ComboBoxText();self.scale=Gtk.ComboBoxText();self.position=Gtk.ComboBoxText()
        for i,(name,widget) in enumerate([('Pantalla',self.output),('Resolución',self.mode),('Escala',self.scale),('Posición',self.position)]):
            label=Gtk.Label(label=name,xalign=0);grid.attach(label,0,i,1,1);widget.set_hexpand(True);grid.attach(widget,1,i,1,1)
        for id,label in [('current','Conservar posición'),('auto-right','A la derecha de las demás'),('auto-left','A la izquierda de las demás'),('auto-up','Encima de las demás'),('auto-down','Debajo de las demás')]:self.position.append(id,label)
        self.status=Gtk.Label(xalign=0);self.status.set_line_wrap(True);outer.pack_start(self.status,False,False,0)
        note=Gtk.Label(label='Si no confirmas en 15 segundos, se restaurará el ajuste anterior.\n“Preferida” usa el modo anunciado por la pantalla.',xalign=0);note.set_line_wrap(True);outer.pack_start(note,False,False,0)
        buttons=Gtk.Box(spacing=10);outer.pack_end(buttons,False,False,0)
        refresh=Gtk.Button(label='Detectar pantallas');refresh.connect('clicked',lambda *_:self.refresh());buttons.pack_start(refresh,False,False,0)
        self.test=Gtk.Button(label='Probar y aplicar');self.test.get_style_context().add_class('suggested-action');self.test.connect('clicked',self.preview);buttons.pack_end(self.test,False,False,0)
        self.output.connect('changed',self.selected)
        self.monitors=[];self.refresh()

    def error(self,text):
        dialog=Gtk.MessageDialog(transient_for=self,modal=True,message_type=Gtk.MessageType.ERROR,buttons=Gtk.ButtonsType.CLOSE,text=text)
        dialog.run();dialog.destroy()

    def refresh(self):
        if self.pending:return
        try:self.monitors=model.outputs()
        except Exception as error:self.error(str(error));return
        self.output.remove_all()
        for m in self.monitors:self.output.append(m['name'],m['name']+' · '+m.get('description','Monitor'))
        # Seleccionar el externo por defecto; nunca cambiarlo automáticamente.
        selected=next((i for i,m in enumerate(self.monitors) if not m['name'].startswith('eDP')),0)
        if self.monitors:self.output.set_active(selected)
        self.test.set_sensitive(bool(self.monitors))

    def monitor(self):return next(m for m in self.monitors if m['name']==self.output.get_active_id())

    def selected(self,*_):
        if not self.output.get_active_id():return
        m=self.monitor();self.mode.remove_all()
        for mode in model.modes(m):self.mode.append(mode,'Preferida por el monitor' if mode=='preferred' else mode.replace('@',' · ')+' Hz')
        current=model.snapshot(m)['mode'];self.mode.set_active_id(current)
        if self.mode.get_active()<0:self.mode.set_active(0)
        self.scale.remove_all()
        for scale in sorted({1,1.25,1.5,1.75,2,m['scale']}):self.scale.append(format(scale,'g'),str(round(scale*100))+' %')
        self.scale.set_active_id(format(m['scale'],'g'));self.position.set_active_id('current')
        self.status.set_text(f"Actual: {m['width']} × {m['height']} · {m['refreshRate']:.2f} Hz · escala {m['scale']}\nSi la imagen se estira, prueba un modo con la proporción de tu panel.")

    def preview(self,*_):
        if self.pending:return
        old=model.snapshot(self.monitor());new=dict(old)
        new.update(mode=self.mode.get_active_id(),scale=float(self.scale.get_active_id()))
        if self.position.get_active_id()!='current':new['position']=self.position.get_active_id()
        self.pending=(old,new)
        try:model.apply(new)
        except Exception as error:
            self.revert();self.error(str(error));return
        self.test.set_sensitive(False);self.seconds=15
        self.confirm=Gtk.MessageDialog(transient_for=self,modal=True,message_type=Gtk.MessageType.QUESTION,buttons=Gtk.ButtonsType.NONE,text='¿Se ve bien la pantalla?')
        self.confirm.add_button('Revertir',Gtk.ResponseType.CANCEL);self.confirm.add_button('Conservar',Gtk.ResponseType.OK)
        self.confirm.set_default_response(Gtk.ResponseType.CANCEL);self.confirm.connect('response',self.respond)
        self.confirm.format_secondary_text('Se restaurará el ajuste anterior en 15 segundos.');self.confirm.show_all()
        self.timer=GLib.timeout_add_seconds(1,self.tick)

    def tick(self):
        self.seconds-=1
        if self.seconds<=0:
            self.timer=None;self.respond(self.confirm,Gtk.ResponseType.CANCEL);return False
        self.confirm.format_secondary_text(f'Se restaurará el ajuste anterior en {self.seconds} segundos.');return True

    def respond(self,dialog,response):
        if self.timer:GLib.source_remove(self.timer);self.timer=None
        dialog.destroy();self.confirm=None
        if response==Gtk.ResponseType.OK:
            try:model.save(self.pending[1]);self.pending=None;self.status.set_text('Ajuste guardado para los próximos inicios de Hyprland.')
            except Exception as error:self.revert();self.error('No se pudo guardar: '+str(error))
        else:self.revert()
        self.test.set_sensitive(True);self.refresh()

    def revert(self):
        if not self.pending:return
        old,_=self.pending;self.pending=None
        try:model.apply(old)
        except Exception as error:self.error('No se pudo restaurar automáticamente: '+str(error))

    def close(self,*_):
        if self.confirm:self.respond(self.confirm,Gtk.ResponseType.CANCEL)
        else:self.revert()
        return False

if __name__=='__main__':
    app=Displays();app.show_all();Gtk.main()
