#!/usr/bin/env python3
"""Perfiles temporales; primero habilita destinos y después deshabilita salidas."""
import json, subprocess, sys

def ctl(*args):
    return subprocess.check_output(["hyprctl", *args], text=True)
monitors = json.loads(ctl("-j", "monitors", "all"))
internal = next((m["name"] for m in monitors if m["name"].startswith("eDP")), None)
external = next((m["name"] for m in monitors if not m["name"].startswith("eDP")), None)
if not internal:
    sys.exit("No se encontró el panel interno; no se cambiarán las pantallas.")
profile = sys.argv[1]
specs = [dict(output=internal, mode="preferred", position="0x0", scale=1, disabled=False)]
if profile != "Solo laptop" and not external:
    sys.exit("Conecta un monitor externo antes de seleccionar este perfil.")
if external:
    if profile == "Solo laptop":
        specs += [dict(output=m["name"], disabled=True) for m in monitors if m["name"] != internal]
    elif profile == "Duplicar 720p":
        specs[0]["mode"] = "1280x720@60"
        specs.append(dict(output=external, mode="1280x720@60", position="auto-right", scale=1, mirror=internal))
    else:
        specs.append(dict(output=external, mode="1280x720@60", position="auto-right", scale=1, mirror=""))
def lua(value):
    if isinstance(value, bool): return str(value).lower()
    if isinstance(value, int): return str(value)
    return json.dumps(value)
for spec in specs:
    ctl("eval", "hl.monitor({" + ",".join(k+"="+lua(v) for k,v in spec.items()) + "})")
