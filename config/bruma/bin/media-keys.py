#!/usr/bin/env python3
"""Diagnóstico explícito en su propia ventana; solo registra teclas Fn/multimedia."""
import json,os,pathlib,re
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0')
from gi.repository import Gtk,Gdk

class KeyTest(Gtk.Window):
    def __init__(self):
        super().__init__(title='Probar teclas multimedia · Bruma')
        self.set_default_size(600,300);self.set_border_width(24)
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=18);self.add(box)
        info=Gtk.Label(label='Pulsa aquí las teclas de reproducción de tu teclado.\nPrueba Fn+F7 y después la tecla de pausa que tenga dibujada tu teclado.',xalign=0)
        info.set_line_wrap(True);box.pack_start(info,False,False,0)
        self.result=Gtk.Label(label='Esperando una tecla multimedia o F1–F35…',xalign=0);self.result.set_line_wrap(True);self.result.set_selectable(True);box.pack_start(self.result,True,True,0)
        note=Gtk.Label(label='Si el video pausa, Hyprland ya reconoció la tecla y puede que no aparezca aquí.\nSi aparece F7 en vez de XF86AudioPlay/Pause, Fn no está enviando una tecla multimedia.\nEste diagnóstico solo lee teclas con esta ventana enfocada; no guarda letras ni contraseñas.',xalign=0)
        note.set_line_wrap(True);box.pack_start(note,False,False,0)
        close=Gtk.Button(label='Cerrar');close.connect('clicked',lambda *_:self.destroy());box.pack_end(close,False,False,0)
        self.connect('key-press-event',self.key);self.connect('destroy',Gtk.main_quit)

    def key(self,_,event):
        name=Gdk.keyval_name(event.keyval) or ''
        if not (name.startswith('XF86') or re.fullmatch(r'F(?:[1-9]|[12][0-9]|3[0-5])',name)):return False
        record=dict(key=name,keycode=int(event.hardware_keycode),modifiers=int(event.state))
        text=f"Recibido: {name} · código {record['keycode']} · modificadores {record['modifiers']}"
        if name.startswith('F') and not name.startswith('XF86'):text+='\nEl teclado envía una tecla F normal, no un control multimedia.'
        self.result.set_text(text)
        state=pathlib.Path(os.environ.get('XDG_STATE_HOME',pathlib.Path.home()/'.local/state'))/'bruma'
        try:
            state.mkdir(parents=True,exist_ok=True)
            temporary=state/'media-key-test.tmp';temporary.write_text(json.dumps(record)+'\n');temporary.replace(state/'media-key-test.json')
        except OSError:pass
        return True

if __name__=='__main__':
    app=KeyTest();app.show_all();Gtk.main()
