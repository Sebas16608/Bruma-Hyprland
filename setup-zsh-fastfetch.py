#!/usr/bin/env python3
"""Mover Fastfetch antes de instant prompt, conservando el resto de .zshrc."""
from datetime import datetime
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

BLOCK = '''# Bruma: mostrar Fastfetch antes del prompt instantáneo de Powerlevel10k.
if [[ -o interactive && -t 1 ]] && (( $+commands[fastfetch] )); then
  command fastfetch
fi

'''


def transform(text):
    if text.startswith(BLOCK):
        return text
    lines = text.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if re.fullmatch(r'\s*(?:command\s+)?fastfetch\s*', line)]
    if len(matches) != 1:
        raise ValueError('Se esperaba una sola invocación simple de Fastfetch; revisar .zshrc antes de cambiarlo.')
    if 'p10k-instant-prompt-' not in text:
        raise ValueError('No se encontró el bloque de instant prompt.')
    del lines[matches[0]]
    return BLOCK+''.join(lines)


def main():
    target = Path.home()/'.zshrc'
    if target.is_symlink():
        raise SystemExit('Revisar el destino enlazado de .zshrc antes de modificarlo.')
    before = target.read_text()
    after = transform(before)
    if before == after:
        print('Fastfetch ya está antes del prompt instantáneo.')
        return
    with tempfile.NamedTemporaryFile(mode='w', suffix='.zsh') as test:
        test.write(after); test.flush()
        subprocess.run(['zsh', '-n', test.name], check=True)
    state = Path(os.environ.get('XDG_STATE_HOME', Path.home()/'.local/state'))/'bruma'
    backup = state/('backup-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-zsh-fastfetch')
    backup.mkdir(parents=True, mode=0o700)
    shutil.copy2(target, backup/'zshrc')
    if target.read_text() != before:
        raise SystemExit('.zshrc cambió durante la preparación; no se modificó.')
    temporary = target.with_name('.bruma-zshrc.tmp')
    try:
        shutil.copy2(target, temporary)
        temporary.write_text(after)
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)
    print('Corregido. Respaldo:', backup/'zshrc')


if __name__ == '__main__':
    main()
