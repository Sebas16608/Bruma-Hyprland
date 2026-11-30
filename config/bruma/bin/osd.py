#!/usr/bin/env python3
"""OSD de Bruma: eventos locales, sin sondeo ni foco de teclado/ratón."""
import json
import math
import os
from pathlib import Path
import socket
import subprocess

import cairo
import gi
gi.require_foreign('cairo')
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
gi.require_version('GtkLayerShell', '0.1')
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell
import launcher

CSS = b'''
window#bruma-osd { background: rgba(32,32,39,0.97); border: 1px solid #494153; border-radius: 14px; }
#bruma-osd label { color: #e8e5f0; font-size: 13px; }
#bruma-osd image { color: #c4b5fd; }
#bruma-osd progressbar trough { min-height: 6px; background: #494153; border-radius: 6px; }
#bruma-osd progressbar progress { min-height: 6px; background: #c4b5fd; border-radius: 6px; border: none; }
'''


def event(data):
    state = json.loads(data)
    if state.get('kind') not in ('volume', 'microphone', 'brightness'):
        raise ValueError('Tipo desconocido')
    value = state.get('value')
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
        raise ValueError('Porcentaje inválido')
    return state['kind'], min(100, max(0, round(value))), state.get('muted') is True


class Indicator(Gtk.Window):
    def __init__(self):
        super().__init__(title='Bruma · Indicador')
        self.set_name('bruma-osd')
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_default_size(280, -1)
        self.set_accept_focus(False)
        self.set_focus_on_map(False)
        self.timer = None
        GtkLayerShell.init_for_window(self)
        GtkLayerShell.set_namespace(self, 'bruma-osd')
        GtkLayerShell.set_layer(self, GtkLayerShell.Layer.TOP)
        GtkLayerShell.set_exclusive_zone(self, 0)
        GtkLayerShell.set_keyboard_mode(self, GtkLayerShell.KeyboardMode.NONE)
        GtkLayerShell.set_anchor(self, GtkLayerShell.Edge.BOTTOM, True)
        GtkLayerShell.set_margin(self, GtkLayerShell.Edge.BOTTOM, 60)
        self.set_app_paintable(True)
        visual = self.get_screen().get_rgba_visual()
        if visual:
            self.set_visual(visual)
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        for side in ('top', 'bottom', 'start', 'end'):
            getattr(box, 'set_margin_'+side)(16)
        self.add(box)
        row = Gtk.Box(spacing=10)
        box.pack_start(row, False, False, 0)
        self.icon = Gtk.Image()
        self.icon.set_pixel_size(20)
        row.pack_start(self.icon, False, False, 0)
        self.title = Gtk.Label(xalign=0)
        row.pack_start(self.title, True, True, 0)
        self.value = Gtk.Label()
        row.pack_end(self.value, False, False, 0)
        self.progress = Gtk.ProgressBar()
        box.pack_start(self.progress, False, False, 0)
        self.connect('realize', lambda *_: self.get_window().input_shape_combine_region(cairo.Region(), 0, 0))

    def update(self, kind, value, muted):
        if self.timer:
            GLib.source_remove(self.timer)
        try:
            pos = launcher.query('cursorpos')
            monitor = Gdk.Display.get_default().get_monitor_at_point(int(pos['x']), int(pos['y']))
            if monitor:
                # Algunos compositores no permiten mover una superficie mapeada.
                if GtkLayerShell.get_monitor(self) != monitor:
                    self.hide()
                    GtkLayerShell.set_monitor(self, monitor)
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        title, icon = {
            'volume': ('Volumen', 'audio-volume-muted-symbolic' if muted else 'audio-volume-high-symbolic'),
            'microphone': ('Micrófono', 'microphone-sensitivity-muted-symbolic' if muted else 'audio-input-microphone-symbolic'),
            'brightness': ('Brillo', 'display-brightness-symbolic'),
        }[kind]
        self.title.set_text(title)
        self.value.set_text('Silenciado' if muted else str(value)+'%')
        self.icon.set_from_icon_name(icon, Gtk.IconSize.LARGE_TOOLBAR)
        self.progress.set_fraction(0 if muted else value/100)
        self.show_all()
        self.timer = GLib.timeout_add(1400, self.dismiss)

    def dismiss(self):
        self.timer = None
        self.hide()
        return False


def main():
    runtime = Path(os.environ['XDG_RUNTIME_DIR'])/'bruma-osd'
    runtime.mkdir(mode=0o700, exist_ok=True)
    path = runtime/'events.sock'
    path.unlink(missing_ok=True)
    connection = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    connection.bind(str(path))
    path.chmod(0o600)
    connection.setblocking(False)
    indicator = Indicator()

    def receive(*_):
        latest = None
        while True:
            try:
                data = connection.recv(1024)
            except BlockingIOError:
                break
            try:
                latest = event(data)
            except (ValueError, TypeError, AttributeError, UnicodeError):
                continue
        if latest:
            indicator.update(*latest)
        return True

    GLib.io_add_watch(connection.fileno(), GLib.IO_IN, receive)
    try:
        Gtk.main()
    finally:
        connection.close()
        path.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
