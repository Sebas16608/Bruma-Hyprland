#!/usr/bin/env python3
"""Calendario local de Bruma; no modifica la fecha ni gestiona eventos."""
import calendar
import datetime
import fcntl
import os
from pathlib import Path
import subprocess

import gi
gi.require_foreign('cairo')
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
gi.require_version('GtkLayerShell', '0.1')
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell
import launcher

MONTHS = ('enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre')
WEEKDAYS = ('lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo')
CSS = b'''
window#bruma-calendar { background: #202027; color: #e8e5f0; border: 1px solid #494153; border-radius: 12px; }
#bruma-calendar label { color: #e8e5f0; font-size: 13px; }
#bruma-calendar button { background: transparent; color: #e8e5f0; border: none; box-shadow: none; border-radius: 7px; padding: 4px; }
#bruma-calendar button:hover { background: #363043; }
#bruma-calendar button.day { min-width: 30px; min-height: 25px; }
#bruma-calendar button.selected { background: #494153; }
#bruma-calendar button.today { background: #c4b5fd; color: #211a30; font-weight: bold; }
#bruma-calendar button.today label { color: #211a30; }
#bruma-calendar label.weekday { color: #aaa2b7; font-size: 11px; }
#bruma-calendar label.month { font-weight: bold; font-size: 15px; }
#bruma-calendar label.detail { color: #aaa2b7; font-size: 12px; }
'''


def month_shift(year, month, delta):
    value = min(9999*12-1, max(0, (year-1)*12+month-1+delta))
    return value//12+1, value%12+1


def date_label(day):
    return f'{WEEKDAYS[day.weekday()]}, {day.day} de {MONTHS[day.month-1]} de {day.year}'


class CalendarPopup(Gtk.Window):
    def __init__(self):
        super().__init__(title='Calendario · Bruma')
        self.set_name('bruma-calendar'); self.set_decorated(False)
        self.set_default_size(320, -1); self.set_resizable(False)
        self.today = datetime.date.today(); self.selected = self.today
        self.year, self.month = self.today.year, self.today.month
        GtkLayerShell.init_for_window(self)
        GtkLayerShell.set_namespace(self, 'bruma-calendar')
        GtkLayerShell.set_layer(self, GtkLayerShell.Layer.TOP)
        GtkLayerShell.set_exclusive_zone(self, 0)
        GtkLayerShell.set_keyboard_mode(self, GtkLayerShell.KeyboardMode.ON_DEMAND)
        GtkLayerShell.set_anchor(self, GtkLayerShell.Edge.TOP, True)
        GtkLayerShell.set_margin(self, GtkLayerShell.Edge.TOP, 38)
        try:
            pos = launcher.query('cursorpos')
            monitor = Gdk.Display.get_default().get_monitor_at_point(int(pos['x']), int(pos['y']))
            if monitor: GtkLayerShell.set_monitor(self, monitor)
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        self.set_app_paintable(True)
        visual = self.get_screen().get_rgba_visual()
        if visual: self.set_visual(visual)
        self.connect('draw', self.draw_background)
        provider = Gtk.CssProvider(); provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        for side in ('top', 'bottom', 'start', 'end'): getattr(box, 'set_margin_'+side)(14)
        self.add(box)
        top = Gtk.Box(spacing=8); box.pack_start(top, False, False, 0)
        title = Gtk.Label(label='Calendario', xalign=0)
        top.pack_start(title, True, True, 0)
        close = Gtk.Button.new_from_icon_name('window-close-symbolic', Gtk.IconSize.BUTTON)
        close.set_tooltip_text('Cerrar'); close.connect('clicked', lambda *_: self.destroy())
        top.pack_end(close, False, False, 0)
        nav = Gtk.Box(spacing=8); box.pack_start(nav, False, False, 0)
        previous = Gtk.Button.new_from_icon_name('go-previous-symbolic', Gtk.IconSize.BUTTON)
        previous.set_tooltip_text('Mes anterior'); previous.connect('clicked', self.navigate, -1)
        nav.pack_start(previous, False, False, 0)
        self.heading = Gtk.Label(); self.heading.get_style_context().add_class('month')
        nav.pack_start(self.heading, True, True, 0)
        following = Gtk.Button.new_from_icon_name('go-next-symbolic', Gtk.IconSize.BUTTON)
        following.set_tooltip_text('Mes siguiente'); following.connect('clicked', self.navigate, 1)
        nav.pack_end(following, False, False, 0)
        self.grid = Gtk.Grid(column_spacing=3, row_spacing=3, column_homogeneous=True, row_homogeneous=True)
        box.pack_start(self.grid, False, False, 0)
        self.detail = Gtk.Label(xalign=0); self.detail.get_style_context().add_class('detail')
        self.detail.set_line_wrap(True); box.pack_start(self.detail, False, False, 0)
        footer = Gtk.Box(spacing=8); box.pack_start(footer, False, False, 0)
        today = Gtk.Button(label='Hoy'); today.connect('clicked', self.go_today)
        footer.pack_start(today, False, False, 0)
        self.time = Gtk.Label(xalign=1); self.time.get_style_context().add_class('detail')
        footer.pack_end(self.time, True, True, 0)
        self.connect('key-press-event', self.key)
        self.connect('destroy', self.closed)
        self.render(); self.refresh()
        self.timer = GLib.timeout_add_seconds(30, self.refresh)

    def draw_background(self, _, context):
        style = self.get_style_context()
        width, height = self.get_allocated_width(), self.get_allocated_height()
        Gtk.render_background(style, context, 0, 0, width, height)
        Gtk.render_frame(style, context, 0, 0, width, height)
        return False

    def render(self):
        self.heading.set_text(f'{MONTHS[self.month-1].capitalize()} {self.year}')
        for child in self.grid.get_children(): self.grid.remove(child)
        for column, name in enumerate(('L', 'M', 'X', 'J', 'V', 'S', 'D')):
            label = Gtk.Label(label=name); label.set_tooltip_text(WEEKDAYS[column].capitalize())
            label.get_style_context().add_class('weekday'); self.grid.attach(label, column, 0, 1, 1)
        weeks = calendar.Calendar(firstweekday=calendar.MONDAY).monthdayscalendar(self.year, self.month)
        weeks += [[0]*7 for _ in range(6-len(weeks))]
        for row, week in enumerate(weeks, 1):
            for column, day in enumerate(week):
                if not day:
                    self.grid.attach(Gtk.Label(), column, row, 1, 1); continue
                date = datetime.date(self.year, self.month, day)
                button = Gtk.Button(label=str(day)); style = button.get_style_context(); style.add_class('day')
                if date == self.selected: style.add_class('selected')
                if date == self.today: style.add_class('today')
                button.set_tooltip_text(date_label(date)); button.connect('clicked', self.select, date)
                self.grid.attach(button, column, row, 1, 1)
        self.detail.set_text(date_label(self.selected))
        self.grid.show_all()

    def navigate(self, _, delta):
        self.year, self.month = month_shift(self.year, self.month, delta)
        self.render()

    def select(self, _, date):
        self.selected = date; self.render()

    def go_today(self, *_):
        self.today = self.selected = datetime.date.today()
        self.year, self.month = self.today.year, self.today.month; self.render()

    def refresh(self):
        now = datetime.datetime.now(); self.time.set_text(now.strftime('%H:%M'))
        if now.date() != self.today:
            self.today = now.date(); self.render()
        return True

    def key(self, _, event):
        if event.keyval == Gdk.KEY_Escape: self.destroy(); return True
        return False

    def closed(self, *_):
        if getattr(self, 'timer', None): GLib.source_remove(self.timer)
        Gtk.main_quit()


if __name__ == '__main__':
    runtime = Path(os.environ.get('XDG_RUNTIME_DIR', '/run/user/'+str(os.getuid())))
    with (runtime/'bruma-calendar.lock').open('a') as lock:
        try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: raise SystemExit(0)
        app = CalendarPopup(); app.show_all(); Gtk.main()
