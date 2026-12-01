# Instalar Bruma con curl

Preparado para **Fedora 44 tradicional (DNF), Hyprland 0.57.x y UWSM**.
La configuración se ha probado con Hyprland 0.57.2. Fedora Atomic y otras
distribuciones no están cubiertos por este instalador.

Guarda tu trabajo y ejecuta la instalación desde Plasma, GNOME o una TTY,
fuera de una sesión de Hyprland. El calendario y los demás ajustes ya
instalados pueden actualizarse individualmente sin reinstalar el escritorio.

## Descargar, revisar y ejecutar

No hace falta una cuenta de GitHub ni configurar claves SSH:

```bash
bruma_installer=$(mktemp)
curl --proto '=https' --tlsv1.2 -fsSL https://raw.githubusercontent.com/Sebas16608/Bruma-Hyprland/main/install.sh -o "$bruma_installer"
less "$bruma_installer"
bash "$bruma_installer"
```

En `less`, pulsa `q` para volver a la terminal. El archivo descargado también
está disponible para inspeccionarlo con tu editor. No ejecutes todo el
instalador con `sudo`: solo las transacciones de paquetes lo necesitan.

El script descarga el repositorio público en
`${XDG_DATA_HOME:-~/.local/share}/bruma-dotfiles`. Si ya existe un checkout
del mismo origen, exige que esté limpio y solo permite actualizarlo con
avance rápido. No usa `reset --hard`, no elimina ediciones locales y no
ejecuta hooks de Git durante la descarga.

## Qué hace

1. Comprueba la distribución y el contexto de instalación.
2. Comprueba Git/Python y los paquetes RPM requeridos antes de instalar.
3. Usa Fedora y updates; incluye `lionheartp/Hyprland` únicamente si ese
   COPR ya está habilitado. No añade repositorios. DNF muestra la
   transacción y solicita confirmación; el script no usa `-y`.
4. Verifica que Hyprland sea 0.57.x, que exista la sesión UWSM empaquetada
   y que los dotfiles superen la validación.
5. Copia los archivos con respaldos por archivo y reemplazo atómico.
6. Habilita los servicios de usuario en disco para la próxima sesión
   Hyprland. No inicia un servidor de notificaciones dentro de Plasma/GNOME.
7. Aplica la paleta y las preferencias compactas de Dolphin. Usa
   `--no-dolphin` para conservar sus preferencias actuales.

Si tus repositorios no ofrecen Hyprland 0.57.x, prepara primero una fuente
compatible. El instalador se detiene antes de copiar los dotfiles cuando
encuentra una versión incompatible; no habilita COPR automáticamente.

No elimina KDE/SDDM ni configura VPN, SSH, discos, firewall o herramientas
de desarrollo. Los ajustes propios de Dolphin también se verán al usarlo
desde otro escritorio, mientras que las variables de UWSM y los servicios
Bruma están limitados a Hyprland.

Una instalación anterior con Mako habilitado requiere primero la migración
documentada `setup-notifications.sh` desde esa sesión Hyprland. El instalador
detecta ese caso antes de copiar archivos para evitar dos servidores de
notificaciones compitiendo.

El selector de energía usa el proveedor de perfiles existente de Fedora
(por ejemplo, tuned-ppd o power-profiles-daemon); no lo sustituye.

## Opciones

```bash
# Consultar paquetes y archivos sin modificar el escritorio.
bash "$bruma_installer" --plan

# Conservar el aspecto actual de Dolphin.
bash "$bruma_installer" --no-dolphin

# Elegir directorio y rama/etiqueta del checkout descargado.
bash "$bruma_installer" --directory "$HOME/Bruma-Hyprland" --ref main
```

`--plan` también funciona dentro de Hyprland. Si el script se descargó
aislado, necesita Git/Python para obtener e inspeccionar el repositorio;
en modo plan no instala esas dependencias. Desde un checkout existente:

```bash
bash install.sh --plan
bash install.sh
```

## Después de instalar

Selecciona **Hyprland (uwsm-managed)** en el gestor de sesión que ya usas.
Consulta los atajos con **Super+F1** y configura monitores con **Super+M**.

Los respaldos están en `${XDG_STATE_HOME:-~/.local/state}/bruma/`:

- `manifest.json`: transacción principal de dotfiles y servicios. Se puede
  revertir desde otro escritorio/TTY con `python3 install.py rollback
  /ruta/al/respaldo --offline`, siguiendo el README.
- `appearance-manifest.json`: respaldo adicional de la apariencia de
  Dolphin, la paleta y sus archivos asociados. Sus entradas indican el
  destino original y el nombre del archivo respaldado para restaurarlos.

La instalación con Dolphin genera ambos respaldos. Conserva sus carpetas;
si necesitas volver atrás, restaura primero los archivos de apariencia y
después la transacción principal. No se borran los respaldos ni se
sobrescriben silenciosamente archivos editados tras la instalación principal.
