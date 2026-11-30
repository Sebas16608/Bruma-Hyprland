"""Comprobar configuración, CSS GTK4 y recuperación ante fallo de migración."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

ROOT = Path(__file__).resolve().parent
config = json.loads((ROOT/'config/swaync/config.json').read_text())
assert config['widgets'] == ['title', 'dnd', 'notifications']
assert config['widget-config']['title']['clear-all-button'] is True
assert config['notification-grouping'] is False
assert config['timeout-critical'] == 0 and config['control-center-height'] == 680
provider = Gtk.CssProvider()
errors = []
provider.connect('parsing-error', lambda _p, _s, error: errors.append(str(error)))
provider.load_from_path(str(ROOT/'config/swaync/style.css'))
assert not errors, errors
bar = json.loads((ROOT/'config/waybar/config.jsonc').read_text())['custom/dnd']
assert 'interval' not in bar and '--subscribe-waybar' in bar['exec']
assert 'notifications' in bar['on-click'] and ' dnd' in bar['on-click-right']
spec = importlib.util.spec_from_file_location('switch', ROOT/'switch-notifications.py')
switch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(switch)
assert switch.NEW == 'swaync.service'
assert not (ROOT/'config/systemd/user/bruma-notifications.service').exists()
dropin=(ROOT/'config/systemd/user/swaync.service.d/bruma.conf').read_text()
assert 'Conflicts=swaync.service' not in dropin and 'Conflicts=bruma-mako.service' in dropin
activation=Path('/usr/share/dbus-1/services/org.erikreider.swaync.cc.service')
if activation.exists():
    assert 'SystemdService='+switch.NEW in activation.read_text()
calls = []
def record(*args, **kwargs):
    calls.append(args)
    return SimpleNamespace(returncode=0, stdout='')
restored = []
with patch.object(switch, 'systemctl', side_effect=record), patch.object(switch, 'run', side_effect=record), patch.object(switch, 'wait_ready', side_effect=RuntimeError('fixture')):
    try:
        switch.activate({'rollback': lambda backup: restored.append(backup)}, ROOT/'fixture-backup', dict(active=True, enabled=True, dnd=True))
    except RuntimeError:
        pass
    else:
        raise AssertionError('Debe informar fallo de migración')
assert restored == [ROOT/'fixture-backup']
assert ('disable', '--now', switch.NEW) in calls
assert ('enable', switch.OLD) in calls and ('start', switch.OLD) in calls
assert not any('plasma' in str(arg).lower() for args in calls for arg in args)
calls.clear();restored.clear()
with patch.object(switch, 'systemctl', side_effect=record), patch.object(switch, 'run', side_effect=record), patch.object(switch, 'wait_ready', side_effect=RuntimeError('fixture')):
    try:
        switch.activate({'rollback': lambda backup: restored.append(backup)}, ROOT/'fixture-backup', dict(active=False, enabled=True, dnd=True, native_active=True, native_enabled=False))
    except RuntimeError:
        pass
    else:
        raise AssertionError('Debe informar fallo de migración')
assert ('start', switch.NEW) in calls and ('start', switch.OLD) not in calls
assert ('restart', switch.NEW) in calls
print('PASS: JSON, CSS GTK4, controles del panel y recuperación ante fallo sin tocar Plasma.')
