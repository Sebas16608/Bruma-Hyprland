"""Transacciones de apariencia y seguridad de los cambios de tapa."""
import json,pathlib,subprocess,sys,tempfile
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'config/bruma/bin'))
import settings_model as model
import dock,doctor

with tempfile.TemporaryDirectory() as directory:
    t=pathlib.Path(directory);model.STATE=t/'state'
    initial=dict(model.DEFAULTS)
    with patch.object(model.subprocess,'run',return_value=subprocess.CompletedProcess([],0,'ok','')):
        model.apply_appearance(initial)
    saved=(model.STATE/'appearance-settings.json').read_text();lua=(model.STATE/'appearance.lua').read_text()
    new=dict(initial,rounding=12)
    with patch.object(model.subprocess,'run',side_effect=[subprocess.TimeoutExpired('hyprctl',6),None]):
        try:model.apply_appearance(new);raise AssertionError('Debe informar fallo')
        except RuntimeError:pass
    assert (model.STATE/'appearance-settings.json').read_text()==saved
    assert (model.STATE/'appearance.lua').read_text()==lua
    assert list(model.STATE.glob('appearance.lua.backup-*'))
    for bad in [dict(initial,opacity=0.2),dict(initial,rounding='6'),dict(initial,animations='true')]:
        try:model.lua(bad);raise AssertionError('Debe rechazar valores inválidos')
        except ValueError:pass
    model.set_dock(False);assert model.dock_enabled() is False
    assert model.appearance()==initial
    closed=t/'lid/LID0';closed.mkdir(parents=True);(closed/'state').write_text('state: closed\n')
    assert dock.lid_state(t/'lid')=='closed' and dock.lid_state(t/'missing') is None
    laptop=dict(name='eDP-1',width=1920,height=1080,refreshRate=60,scale=1,x=0,y=0)
    external=dict(name='HDMI-A-1',width=1440,height=900,refreshRate=59.9,scale=1,x=1920,y=0)
    calls=[];controller=dock.Dock(t/'runtime')
    controller.inhibit=lambda wanted:wanted
    with patch.object(dock.displays,'apply',side_effect=lambda spec:calls.append(spec.copy())):
        controller.step([laptop],'closed',True);assert calls==[]
        controller.step([laptop,external],'open',True);assert calls==[]
        controller.step([laptop,external],'closed',True)
        assert calls[-1]==dict(output='eDP-1',disabled=True)
        original=controller.saved['eDP-1'].copy()
        # Preferencias de monitores en disco nunca se modifican.
        assert not (model.STATE/'monitors.lua').exists()
        disabled=dict(laptop,disabled=True)
        controller.step([disabled,external],'closed',True);assert len(calls)==1
        # Una pantalla en reposo DPMS continúa conectada.
        controller.step([disabled,dict(external,dpmsStatus=False)],'closed',True);assert len(calls)==1
        controller.step([disabled],'closed',True)
        assert calls[-1]==original and controller.saved=={}
        controller.step([laptop,external],'closed',True)
        controller.step([disabled,external],'open',True)
        assert calls[-1]==original and controller.saved=={}
        controller.step([laptop,external],'closed',True)
        controller.step([disabled,external],'closed',False)
        assert calls[-1]==original and controller.saved=={}
        controller.inhibit=lambda wanted:False
        count=len(calls);controller.step([laptop,external],'closed',True);assert len(calls)==count
    # El diagnóstico tolera que el bus y el compositor no sean accesibles.
    with patch.object(doctor,'run',side_effect=subprocess.TimeoutExpired('prueba',1)):
        rows=doctor.collect()
    assert any(r['name']=='Servicios' and r['status']=='aviso' for r in rows)
    assert 'No se modificó' in doctor.text(rows)
    assert all(set(row)=={'status','name','detail'} for row in rows)
print('PASS: apariencia con rollback, tapa sin pantalla externa, reconexión, DPMS, denegación y diagnóstico sin bus')

unit=(ROOT/'config/systemd/user/bruma-presentation.service').read_text()
assert '--what=idle:sleep' in unit
assert '--inhibitor-add bruma-presentation' in unit and '--inhibitor-remove bruma-presentation' in unit
assert '--toggle-dnd' not in unit and '--dnd-off' not in unit
print('PASS: presentación retira solo su inhibición y conserva No molestar')
