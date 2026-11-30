"""Cliente de la API PowerProfiles compartida por KDE y TuneD/PPD."""
import gi
from gi.repository import Gio,GLib
ORDER=('power-saver','balanced','performance')
LABELS={'power-saver':'Ahorro','balanced':'Equilibrado','performance':'Rendimiento'}
ENDPOINTS=(('org.freedesktop.UPower.PowerProfiles','/org/freedesktop/UPower/PowerProfiles'),('net.hadess.PowerProfiles','/net/hadess/PowerProfiles'))

def normalize(active,profiles,degraded=''):
    available={row.get('Profile') for row in profiles if isinstance(row,dict)}
    return dict(active=active,available=[p for p in ORDER if p in available],degraded=degraded or '')

class PowerProfiles:
    def __init__(self):
        self.proxy=None
        for interface,path in ENDPOINTS:
            try:
                proxy=Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SYSTEM,Gio.DBusProxyFlags.NONE,None,interface,path,interface,None)
                if proxy.get_cached_property('Profiles') is not None:self.proxy=proxy;self.interface=interface;break
            except GLib.Error:continue
        if self.proxy is None:raise RuntimeError('No se pudo consultar el servicio de perfiles de energía.')

    def value(self,name,default):
        variant=self.proxy.get_cached_property(name)
        return variant.unpack() if variant is not None else default

    def snapshot(self):return normalize(self.value('ActiveProfile',''),self.value('Profiles',[]),self.value('PerformanceDegraded',''))

    def change(self,profile,callback):
        if profile not in self.snapshot()['available']:raise ValueError('Ese perfil no está disponible en este equipo.')
        params=GLib.Variant('(ssv)',(self.interface,'ActiveProfile',GLib.Variant('s',profile)))
        def finished(proxy,result,*_):
            try:proxy.call_finish(result)
            except GLib.Error:callback(False,'No se pudo cambiar el perfil. Comprueba la autorización o el servicio TuneD.');return
            callback(True,None)
        self.proxy.call('org.freedesktop.DBus.Properties.Set',params,Gio.DBusCallFlags.ALLOW_INTERACTIVE_AUTHORIZATION,15000,None,finished,None)
