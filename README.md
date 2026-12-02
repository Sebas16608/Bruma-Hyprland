# Bruma

Dotfiles para **Fedora 44, Hyprland 0.57.2 y UWSM**. Un escritorio oscuro,
compacto y cómodo para programar y trabajar: grafito, lavanda, panel flotante
de 24 px y animaciones suaves.

![Fondo anime incluido en Bruma](config/bruma/wallpapers/anime-neon-lluvia.png)

*Uno de los fondos de la colección; no es una captura del escritorio.*

## Qué incluye

- Hyprland con configuración Lua modular, mosaico, monitores y gestos.
- Waybar flotante con menús de red, Bluetooth, volumen, brillo y batería.
- Ajustes Bruma para apariencia y acceso a los controles del escritorio.
- Lanzador Fuzzel, terminal Kitty y tema oscuro para Dolphin.
- Centro de notificaciones con historial, limpiar y No molestar.
- Galería con miniaturas, añadir/eliminar imágenes y fondos independientes
  para escritorio y bloqueo. Transición circular con awww.
- Capturas con grim/slurp y edición en Spectacle.
- Portapapeles de sesión, controles multimedia e indicadores de volumen,
  brillo y Bloq Num.
- Perfiles de energía, modo presentación, gestión de tapa con monitor
  externo y diagnóstico local.

## Antes de instalar

Preparado para **Fedora 44 tradicional con DNF**, arquitectura compatible
con los paquetes de tus repositorios y **Hyprland 0.57.x con Lua**.
Fedora Atomic, otras distribuciones y Fedora 45 aún no están cubiertos
por el instalador.

Guarda tu trabajo y realiza la instalación **fuera de Hyprland**, desde
Plasma, GNOME o una TTY, con tu usuario normal. No ejecutes todo el
instalador como root.

El instalador usa Fedora y updates. Puede usar el
[COPR lionheartp/Hyprland](https://copr.fedorainfracloud.org/coprs/lionheartp/Hyprland/)
si ya lo tienes habilitado; **no añade repositorios**. Se detiene si no
puede obtener la versión compatible y la sesión UWSM.

No elimina Plasma ni modifica SDDM, VPN, claves SSH o herramientas de
desarrollo. La apariencia de Dolphin sí se configura por defecto;
puedes conservarla con `--no-dolphin`.

## Instalación con curl

Descarga primero el instalador, revísalo y después ejecútalo:

```bash
bruma_installer=$(mktemp)
curl --proto '=https' --tlsv1.2 -fsSL \
  https://raw.githubusercontent.com/Sebas16608/Bruma-Hyprland/main/install.sh \
  -o "$bruma_installer"
less "$bruma_installer"
bash "$bruma_installer"
```

Pulsa `q` para salir de `less`. Solo la instalación de paquetes faltantes
solicita sudo. DNF muestra la transacción y pide confirmación.

El script descarga el repositorio en
`${XDG_DATA_HOME:-~/.local/share}/bruma-dotfiles`, comprueba dependencias,
valida Hyprland, respalda los archivos y habilita los servicios para la
próxima sesión. No inicia los servicios de Hyprland dentro de Plasma.

Opciones útiles:

```bash
# Consultar el plan sin instalar paquetes ni copiar la configuración.
bash "$bruma_installer" --plan

# Instalar conservando la apariencia actual de Dolphin.
bash "$bruma_installer" --no-dolphin
```

La guía de [instalación detallada](INSTALL.md) explica las opciones,
los repositorios y los respaldos.

## Instalación desde Git

Si ya tienes Git instalado:

```bash
git clone https://github.com/Sebas16608/Bruma-Hyprland.git
cd Bruma-Hyprland
bash install.sh --plan
bash install.sh
```

Para revisar cada fase manualmente desde el checkout:

```bash
python3 install.py plan
bash install-packages.sh
bash validate.sh
python3 install.py apply --activate --offline
```

La instalación manual de dotfiles no ejecuta automáticamente la adaptación
opcional de Dolphin de `setup-appearance.py`. El flujo con `install.sh`
sí la ejecuta salvo que uses `--no-dolphin`.

## Primer inicio

1. Selecciona **Hyprland (uwsm-managed)** en tu gestor de sesión.
2. Abre una terminal con **Super+Enter** y consulta los atajos con **Super+F1**.
3. Abre **Super+M** para confirmar resolución, escala y posición de pantallas.
4. Usa el engranaje del panel o **Super+,** para abrir Ajustes Bruma.

`Super` es la tecla Windows. La resolución del monitor externo debe
confirmarse en tu equipo; no todos los monitores anuncian correctamente
su modo preferido. Los cambios de pantalla vuelven al estado anterior
si no los confirmas.

## Atajos principales

| Atajo | Acción |
| --- | --- |
| Super+Espacio | Lanzador de aplicaciones |
| Super+Enter | Terminal |
| Super+Q | Cerrar ventana |
| Super+E | Dolphin |
| Super+, | Ajustes Bruma |
| Super+M | Ajustes de pantalla |
| Super+F1 | Todos los atajos |
| Super+1…9 / 0 | Escritorios 1…10 |
| Super+Shift+1…9 / 0 | Mover ventana al escritorio |
| Super+V | Alternar ventana flotante |
| Super+X y mover el ratón | Redimensionar ventana |
| Super+Shift+V | Historial del portapapeles |
| Super+L | Bloquear sesión |
| Super+Shift+N | Centro de notificaciones |
| Print | Seleccionar región para capturar |
| Super+Shift+R | Recargar Hyprland |

Referencia completa: [ATAJOS.txt](config/bruma/ATAJOS.txt).

## Fondos y personalización

Desde el icono de imagen o Ajustes Bruma puedes abrir la galería. Elige
**Escritorio** o **Bloqueo / suspensión** y aplica una miniatura. Cada
destino conserva su elección por separado.

**Añadir fondos** copia imágenes a la colección. **Eliminar** mueve la
copia seleccionada a la papelera tras confirmarlo; no borra el original
de Imágenes ni el archivo del repositorio. Para quitar un fondo activo,
elige primero otro para ese destino.

Los fondos originales generados para Bruma incluyen paisajes y chicas
anime. Las imágenes aportadas por el usuario están en `comunidad/`.
Los créditos y la procedencia se documentan aparte.

Para importar más fondos al repositorio desde tu carpeta
`$(xdg-user-dir PICTURES)/Bruma-fondos`:

```bash
python3 sync-wallpapers.py --plan
python3 sync-wallpapers.py
```

No hace commit ni push. Conserva los originales y evita duplicados.
Consulta [FONDOS.txt](FONDOS.txt) para importación y transición circular,
y [AJUSTES.txt](AJUSTES.txt) para apariencia, presentación y tapa.

## Servicios y mantenimiento

Los servicios de Bruma se gestionan con systemd de usuario dentro de la
sesión UWSM. No necesitan sudo. El modo presentación se activa desde el
ojo del panel: inhibe inactividad/suspensión y oculta avisos sin cambiar
tu elección de No molestar. Desactívalo antes de suspender manualmente.

Con un externo habilitado, la gestión de tapa puede apagar temporalmente
el panel interno y recuperarlo al abrir la tapa o desconectar el externo.
No cambia la configuración global de logind ni la sesión Plasma.

Después de desplegar cambios de configuración, activa los paneles desde
una terminal de Hyprland:

```bash
bash ~/.config/bruma/bin/refresh-desktop.sh
```

Para diagnosticar:

```bash
~/.config/bruma/bin/bruma-doctor
~/.config/bruma/bin/bruma-doctor --json
```

También puedes hacerlo desde Ajustes > Diagnóstico. El diagnóstico no
repara ni modifica ajustes y no recopila claves, redes o historial.

La configuración principal está en `config/hypr/hyprland.lua`, dividida
en `config/hypr/modules/`. Los cambios manuales propios van en
`config/hypr/local.lua`. Las elecciones de fondos, apariencia y monitores
se guardan fuera del repo, en `~/.local/state/bruma/`.

## Respaldos y restauración

Antes de sustituir archivos, el instalador crea una carpeta
`~/.local/state/bruma/backup-FECHA-HORA/` con los originales y un
`manifest.json`. Conserva esas carpetas.

Para revertir una transacción, sal de Hyprland y, desde Plasma o una TTY,
reemplaza `/ruta/al/respaldo` por la carpeta correspondiente:

```bash
python3 install.py rollback /ruta/al/respaldo --offline
```

La restauración se detiene si encuentra archivos editados después de
instalar, para no sobrescribirlos. La adaptación de Dolphin tiene un
respaldo adicional `appearance-manifest.json`; sus destinos y archivos
están documentados en [INSTALL.md](INSTALL.md).

## Dependencias y comprobaciones

La lista completa está en [packages.txt](packages.txt). Entre los
componentes principales están Hyprland, UWSM, Waybar, Fuzzel, SwayNC,
Hyprlock, Hypridle, awww, PipeWire/WirePlumber, Cliphist y los portales
de escritorio. Hyprpaper queda disponible como alternativa sin animación.

Spectacle se usa para **editar** capturas hechas con grim/slurp: su
captura nativa Wayland requiere KWin. Compartir pantalla utiliza
PipeWire y el portal de Hyprland.

```bash
bash validate.sh
python3 test_install.py
python3 test_desktop_features.py
python3 test_wallpapers.py
python3 test_wallpaper_transitions.py
python3 test_wallpaper_delete.py
```

Las pruebas automatizadas cubren lógica y restauración. La apariencia,
los permisos de sesión, compartir pantalla y los cambios físicos de
tapa/monitores requieren comprobarse en el equipo real.

Más información en la [referencia técnica](docs/REFERENCIA.txt).

## Licencia

Código bajo **GPL-3.0-or-later**: [aviso del proyecto](COPYING) y
[texto completo](LICENSE). Los activos con términos propios se detallan
en [avisos y créditos de terceros](THIRD_PARTY_NOTICES.md).
