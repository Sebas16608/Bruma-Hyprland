"""Controles intactos aunque falle el indicador, sin tocar audio/brillo reales."""
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

BIN = Path(__file__).resolve().parent/'config/bruma/bin'
sys.path.insert(0, str(BIN))
import feedback
import osd

assert feedback.audio_state('Volume: 0.45 [MUTED]', 'volume') == dict(kind='volume', value=45, muted=True)
assert feedback.audio_state('Volume: 1.25', 'volume')['value'] == 100
assert feedback.brightness_state('amdgpu_bl1,backlight,52,43%,120')['value'] == 43
for action, command in feedback.ACTIONS.items():
    with patch.object(feedback.subprocess, 'run', return_value=SimpleNamespace(returncode=0)) as run:
        with patch.object(feedback.subprocess, 'check_output', side_effect=OSError('OSD no disponible')):
            assert feedback.main(action) == 0
        assert run.call_args.args[0] == command
assert osd.event(b'{"kind":"volume","value":72,"muted":true}') == ('volume', 72, True)
for bad in [b'[]', b'{"kind":"volume","value":true}', b'{"kind":"brightness","value":NaN}', b'{}', b'invalid']:
    try:
        osd.event(bad)
    except (ValueError, TypeError, AttributeError):
        pass
    else:
        raise AssertionError(bad)
from gi.repository import Gtk
provider = Gtk.CssProvider()
provider.load_from_data(osd.CSS)
print('PASS: seis controles, fallo visual sin bloquear controles, porcentajes, silencio, eventos y CSS.')
