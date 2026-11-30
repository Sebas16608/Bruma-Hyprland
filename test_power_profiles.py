import pathlib,sys
root=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(root/'config/bruma/bin'))
import power_profiles as power,battery_popup
from gi.repository import GLib,Gtk
Gtk.CssProvider().load_from_data(battery_popup.CSS)
assert hasattr(Gtk.RadioButton,'set_mode')
class Proxy:
 def __init__(self):self.calls=[];self.fail=False
 def get_cached_property(self,name):
  if name=='Profiles':return GLib.Variant('aa{sv}',[{'Profile':GLib.Variant('s',x)} for x in ('power-saver','balanced')])
  if name=='ActiveProfile':return GLib.Variant('s','balanced')
  if name=='PerformanceDegraded':return GLib.Variant('s','')
 def call(self,method,params,flags,timeout,cancellable,callback,data):
  self.calls.append((method,params.unpack(),flags));callback(self,object(),data)
 def call_finish(self,result):
  if self.fail:raise GLib.Error.new_literal(GLib.quark_from_string('test-power'),'Denied',1)
proxy=Proxy();client=power.PowerProfiles.__new__(power.PowerProfiles);client.proxy=proxy;client.interface='org.freedesktop.UPower.PowerProfiles'
state=client.snapshot();assert state['active']=='balanced' and state['available']==['power-saver','balanced'] and not proxy.calls
try:client.change('performance',lambda *_:None);raise AssertionError('No debe forzar perfil no disponible')
except ValueError:pass
assert not proxy.calls
results=[];client.change('power-saver',lambda *r:results.append(r))
assert results[-1]==(True,None)
assert proxy.calls[-1][0]=='org.freedesktop.DBus.Properties.Set'
assert proxy.calls[-1][1]==('org.freedesktop.UPower.PowerProfiles','ActiveProfile','power-saver')
proxy.fail=True;client.change('balanced',lambda *r:results.append(r));assert results[-1][0] is False
print('PASS: perfil actual consultado sin cambiar, disponibilidad respetada, cambio explícito y rechazo de autorización tratado')
print('PASS: CSS del popup y selector de botones GTK')
