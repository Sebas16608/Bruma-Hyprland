#!/usr/bin/env python3
"""Instalación por archivo, copias antes de cambios y reversión sin borrar ediciones."""
import argparse, datetime, hashlib, json, os, pathlib, shutil, subprocess, sys, uuid
ROOT = pathlib.Path(__file__).resolve().parent
CONFIG = pathlib.Path(os.environ.get("XDG_CONFIG_HOME", pathlib.Path.home()/".config"))
STATE = pathlib.Path(os.environ.get("XDG_STATE_HOME", pathlib.Path.home()/".local/state"))/"bruma"
SERVICES = ["bruma-"+s+".service" for s in ("waybar", "idle", "polkit", "wallpaper", "clipboard", "theme", "osd", "dock")] + ["swaync.service"]
COMMANDS = "Hyprland hyprctl uwsm hyprpaper spectacle playerctl waybar fuzzel swaync swaync-client hyprlock hypridle kitty grim slurp wpctl brightnessctl jq wl-copy wl-paste cliphist notify-send dolphin blueman-manager pavucontrol nmtui nmcli bluetoothctl pactl systemd-inhibit xdg-user-dir xdg-settings less".split()

def lexists(p): return os.path.lexists(p)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def unit_path(unit):
    return pathlib.Path('/usr/lib/systemd/user/swaync.service') if unit == 'swaync.service' else CONFIG/'systemd/user'/unit
def unit_link(unit):
    return str(unit_path(unit)) if unit == 'swaync.service' else '../'+unit
def sources():
    files=[p for p in (ROOT/"config").rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    # Instalar dependencias antes del punto de entrada observado por Hyprland.
    return sorted(files,key=lambda p:(p.relative_to(ROOT/"config").as_posix()=="hypr/hyprland.lua",str(p)))

def atomic_copy(src,dst):
    temporary=dst.parent/(".bruma-"+uuid.uuid4().hex)
    try:
        shutil.copy2(src,temporary,follow_symlinks=False)
        os.replace(temporary,dst)
    finally:
        if lexists(temporary):temporary.unlink()
def missing(): return [c for c in COMMANDS if not shutil.which(c)]
def validate():
    env = dict(os.environ, XDG_CONFIG_HOME=str(ROOT/"config"))
    result = subprocess.run(["Hyprland", "--verify-config", "-c", str(ROOT/"config/hypr/hyprland.lua")], env=env, capture_output=True, text=True)
    if result.returncode or "config ok" not in result.stdout+result.stderr:
        sys.exit(result.stdout+result.stderr)

def save_manifest(folder, data):
    tmp=folder/"manifest.tmp"
    tmp.write_text(json.dumps(data,indent=2)+"\n"); tmp.replace(folder/"manifest.json")

def apply(activate, offline=False):
    if missing(): sys.exit("Faltan comandos: "+", ".join(missing())+". Instala las dependencias autorizadas primero.")
    validate()
    # No atravesar directorios enlazados hacia otra configuración/repositorio.
    for src in sources():
        dst=CONFIG/src.relative_to(ROOT/"config")
        for parent in [CONFIG, *dst.parents]:
            if parent == CONFIG.parent: break
            if parent.is_symlink(): sys.exit(f"Directorio enlazado: {parent}; revisar manualmente antes de continuar.")
        if dst.is_dir() and not dst.is_symlink(): sys.exit(f"El destino es un directorio: {dst}")
    if activate and offline:
        for unit in SERVICES:
            link=CONFIG/"systemd/user/graphical-session.target.wants"/unit
            if lexists(link) and (not link.is_symlink() or link.resolve() != unit_path(unit).resolve()):
                sys.exit(f"Habilitación previa no gestionada: {link}")
    STATE.mkdir(parents=True,exist_ok=True,mode=0o700)
    folder=STATE/("backup-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    folder.mkdir(mode=0o700)
    data={"config":str(CONFIG),"entries":[],"enabled_by_us":[],"status":"applying"}
    save_manifest(folder,data)
    try:
        for src in sources():
            rel=src.relative_to(ROOT/"config"); dst=CONFIG/rel
            if dst.is_file() and not dst.is_symlink() and digest(dst)==digest(src): continue
            record={"path":str(rel),"existed":lexists(dst),"installed_sha256":digest(src)}
            if record["existed"]:
                backup=folder/"files"/rel; backup.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(dst,backup,follow_symlinks=False)
            data["entries"].append(record); save_manifest(folder,data)
            dst.parent.mkdir(parents=True,exist_ok=True)
            atomic_copy(src,dst)
        if activate:
            if offline:
                wants=CONFIG/"systemd/user/graphical-session.target.wants"
                wants.mkdir(parents=True,exist_ok=True)
                for unit in SERVICES:
                    link=wants/unit
                    if not lexists(link):
                        data["enabled_by_us"].append(unit);save_manifest(folder,data)
                        link.symlink_to(unit_link(unit))
                data["activation_mode"]="offline"
                print("Unidades habilitadas en disco; Hyprland recargará systemd antes de uwsm finalize.")
            else:
                subprocess.run(["systemctl","--user","daemon-reload"],check=True)
                for unit in SERVICES:
                    result=subprocess.run(["systemctl","--user","is-enabled",unit],capture_output=True,text=True)
                    if result.returncode:
                        data["enabled_by_us"].append(unit); save_manifest(folder,data)
                        subprocess.run(["systemctl","--user","enable",unit],check=True)
        data["status"]="applied";save_manifest(folder,data)
    except BaseException:
        print(f"Instalación interrumpida; registro recuperable: {folder}",file=sys.stderr)
        raise
    print(f"Instalado. Respaldo y manifiesto: {folder}")
    print("Los servicios arrancarán al entrar en Hyprland (uwsm-managed); No se han arrancado servicios con este instalador.")
    return folder

def rollback(folder, offline=False):
    folder=folder.resolve(); data=json.loads((folder/"manifest.json").read_text())
    if pathlib.Path(data["config"]) != CONFIG: sys.exit("El manifiesto corresponde a otro XDG_CONFIG_HOME.")
    if data["status"]=="restored":sys.exit("Este respaldo ya fue restaurado.")
    # Comprobar todo antes de tocar nada; no sobreescribir cambios posteriores.
    for item in data["entries"]:
        dst=CONFIG/item["path"]
        if lexists(dst) and (dst.is_symlink() or not dst.is_file() or digest(dst)!=item["installed_sha256"]):
            sys.exit(f"Archivo modificado desde la instalación: {dst}; respáldalo y revísalo antes de restaurar.")
    if offline and data["enabled_by_us"] and os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        sys.exit("Para restauración offline, salir primero de Hyprland y usar KDE o TTY.")
    for unit in data["enabled_by_us"]:
        link=CONFIG/"systemd/user/graphical-session.target.wants"/unit
        if offline and lexists(link) and (not link.is_symlink() or os.readlink(link)!=unit_link(unit)):
            sys.exit(f"Habilitación modificada: {link}")
    for unit in data["enabled_by_us"]:
        if offline:
            link=CONFIG/"systemd/user/graphical-session.target.wants"/unit
            if lexists(link):link.unlink()
        else:
            subprocess.run(["systemctl","--user","disable","--now",unit],check=True)
    # Primero restaurar dependencias, después el punto de entrada; por último
    # retirar módulos nuevos que la configuración anterior ya no referencia.
    for item in sorted(data["entries"],key=lambda i:i["path"]=="hypr/hyprland.lua"):
        if item["existed"]:
            dst=CONFIG/item["path"]
            atomic_copy(folder/"files"/item["path"],dst)
    for item in data["entries"]:
        if not item["existed"]:
            dst=CONFIG/item["path"]
            if lexists(dst):dst.unlink()
    if data["enabled_by_us"] and not offline:subprocess.run(["systemctl","--user","daemon-reload"],check=True)
    data["status"]="restored";save_manifest(folder,data)
    print("Restauración completada; se conservaron los respaldos.")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["plan","apply","rollback"])
    parser.add_argument("backup",nargs="?",type=pathlib.Path)
    parser.add_argument("--activate",action="store_true",help="Habilitar servicios para la próxima sesión, sin arrancarlos ahora")
    parser.add_argument("--offline",action="store_true",help="Gestionar enlaces de habilitación sin acceder al bus; restaurar solo fuera de Hyprland")
    args=parser.parse_args()
    if args.action=="plan":
        print("Destino:", CONFIG, "\nRespaldos:", STATE)
        print("Faltan comandos:", ", ".join(missing()) or "ninguno")
        for src in sources():
            dst=CONFIG/src.relative_to(ROOT/"config")
            print("RESPALDAR Y ESCRIBIR" if lexists(dst) else "CREAR",dst)
    elif args.action=="apply": apply(args.activate,args.offline)
    elif args.backup: rollback(args.backup,args.offline)
    else:parser.error("rollback necesita la ruta del respaldo")

if __name__ == "__main__": main()
