"""Detectar cambios del LED Num Lock, sin leer eventos ni modificar teclados."""
from pathlib import Path


class NumLockState:
    def __init__(self, root=Path('/sys/class/leds')):
        self.root = Path(root)
        self.paths = self.scan()
        self.previous = self.read()
        self.ticks = 0

    def scan(self):
        return sorted(self.root.glob('*::numlock/brightness'))

    def read(self):
        values = {}
        for path in self.paths:
            try:
                raw = path.read_text().strip()
                if raw in ('0', '1'):
                    values[path] = raw == '1'
            except OSError:
                continue
        return values

    def poll(self):
        # 250 ms por lectura; descubrir teclados nuevos solo cada dos segundos.
        self.ticks += 1
        if self.ticks % 8 == 0:
            self.paths = self.scan()
        current = self.read()
        changes = {value for path, value in current.items()
                   if path in self.previous and self.previous[path] != value}
        self.previous = current
        # Conectar/desconectar un dispositivo no se interpreta como pulsación.
        return next(iter(changes)) if len(changes) == 1 else None
