"""Validar estados reales de LED y hotplug sin tocar el teclado del usuario."""
from pathlib import Path
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parent/'config/bruma/bin'))
from numlock_state import NumLockState

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    keyboard = root/'input1::numlock/brightness'
    keyboard.parent.mkdir(); keyboard.write_text('0\n')
    state = NumLockState(root)
    assert state.poll() is None
    keyboard.write_text('1\n'); assert state.poll() is True
    assert state.poll() is None
    keyboard.write_text('0\n'); assert state.poll() is False
    extra = root/'input2::numlock/brightness'
    extra.parent.mkdir(); extra.write_text('1\n')
    for _ in range(8): assert state.poll() is None
    extra.write_text('0\n'); assert state.poll() is False
    extra.unlink()
    for _ in range(8): assert state.poll() is None
    keyboard.write_text('invalid'); assert state.poll() is None
print('PASS: Bloq Num activado/desactivado; sin avisos falsos al iniciar, conectar o retirar teclados.')
