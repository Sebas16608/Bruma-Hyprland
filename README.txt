BRUMA · Dotfiles para Fedora 44 / Hyprland 0.57.2 / UWSM

Escritorio oscuro compacto, con acentos lavanda, panel flotante de 24 px,
bordes de 1 px y redondeo de 6 px. Ventana activa opaca; inactivas al 90 %.
Incluye menús flotantes, controles multimedia, ajustes de pantallas, galería
de fondos anime originales y capturas que abren el editor de Spectacle.

ESTRUCTURA

config/hypr/                  Configuración Lua modular y bloqueo/inactividad
config/waybar/                Panel, botones y estilo
config/fuzzel/                Tema del lanzador y menús
config/bruma/bin/             Utilidades, popups y aplicaciones del escritorio
config/bruma/wallpapers/      Dos fondos anime originales incluidos
config/bruma/ATAJOS.txt       Referencia completa de atajos
config/bruma/kitty.conf       Apariencia del terminal Bruma
config/kitty/                 Preferencias de inicio de Kitty
config/uwsm/env-hyprland      Variables exclusivas de la sesión
config/systemd/user/          Servicios de usuario
config/xdg-desktop-portal/    Selección de portales exclusiva de Hyprland

INSTALAR

Desde este directorio:
  python3 install.py plan
  bash install-packages.sh
  bash validate.sh
  python3 install.py apply --activate

El script de paquetes comprueba RPM antes de instalar y solicita sudo solo
para paquetes faltantes. Usa Fedora, updates y el COPR lionheartp/Hyprland
que debe estar habilitado previamente; no añade repositorios. DNF muestra
la transacción antes de confirmarla.

El instalador escribe sin sudo, respalda cada archivo que sustituye y usa
reemplazos atómicos. Despliega dependencias antes del punto de entrada de
Hyprland. No inicia servicios dentro de otra sesión de escritorio.

Si no hay acceso al bus de usuario desde el entorno de instalación:
  python3 install.py apply --activate --offline

Esto habilita los servicios en disco. Al entrar en Hyprland, daemon-reload
carga las unidades antes de uwsm finalize.

Guardar el trabajo y seleccionar “Hyprland (uwsm-managed)” en el SDDM que
ya trae el equipo. No se modifican SDDM, Plasma, VPN, SSH ni las variables
del entorno de desarrollo.

RESPALDOS Y REVERSIÓN

Respaldos: ${XDG_STATE_HOME:-~/.local/state}/bruma/backup-FECHA-HORA/
Cada transacción incluye manifest.json, hashes y los originales sustituidos.
Un archivo nuevo queda registrado para retirarlo durante la restauración.
Se preservan enlaces simbólicos originales de archivos y se rechazan
directorios enlazados para no escribir en otro repositorio.

Desde KDE o una TTY:
  python3 install.py rollback /ruta/al/backup-FECHA-HORA

Sin acceso al bus, añadir --offline, fuera de la sesión Hyprland cuando
haya servicios que deshabilitar. La restauración se detiene si detecta
archivos editados después. Para deshacer varias aplicaciones, restaurar
del respaldo más nuevo al más antiguo. Los respaldos no se borran.

USO Y ATAJOS

Super = tecla Windows.
Super+Enter: terminal. Super+Espacio: aplicaciones. Super+Q: cerrar ventana.
Super+F1: guía de atajos. Super+M: ajustes gráficos de pantallas.
Super+L: bloquear. Super+Escape: menú de sesión.
Super+1…9/0: escritorio 1…10; añadir Shift para enviar una ventana.
Super+V: alternar flotante. Super+F: pantalla completa.
Super+Ctrl+F: maximizar conservando el panel.
Super+Ctrl+Enter: flotante centrada al 75 % del monitor.
Super+Ctrl+flechas: ajustar tamaño en pasos de 30 px.
Mantener Super+X y mover ratón/touchpad: redimensionar; soltar para terminar.
Super+arrastrar: mover con botón izquierdo; tamaño con botón derecho.
Print: región. Shift+Print: monitor activo. Super+Print: ventana activa.
Super+Shift+R: recargar configuración. Ver todos en config/bruma/ATAJOS.txt.

Las ventanas usan mosaico. Una sola ocupa el espacio útil; varias se lo
reparten. Para tamaño libre de una ventana aislada, usar Super+V primero.
Kitty no restaura la maximización de sesiones anteriores.
El foco sigue al cursor; touchpad natural, tap y bloqueo al escribir.

PANEL Y MENÚS

A la izquierda: aplicaciones, atajos, número de escritorio y fondos.
El número se actualiza por eventos y abre el selector de escritorios.
Los controles propios abren menús flotantes Fuzzel adaptados al monitor:
red, Bluetooth, brillo, batería, notificaciones, presentación, capturas,
pantallas, calendario y sesión. Los iconos de otras apps de la bandeja
conservan sus menús nativos.

Audio abre un popup Wayland con sliders de altavoces y micrófono, silencio,
selección de salida y acceso al mezclador KDE. Límite de volumen: 100 %.
Cambiar el volumen del micrófono no lo activa si estaba silenciado.
La rueda sobre volumen y brillo sigue ajustando directamente.

Los ajustes avanzados de red, Bluetooth y audio usan módulos KDE instalados.
Las acciones de conexión solo se ejecutan al elegirlas. No se modifican
perfiles VPN. Las contraseñas Wi-Fi se piden ocultas y se pasan a nmcli por
stdin, no en argumentos ni en registros de Bruma. Las gestiona NetworkManager.
El emparejamiento Bluetooth con confirmación abre el diálogo KDE.

El modo presentación inicia bruma-presentation.service bajo demanda e
inhibe el bloqueo por inactividad; sigue disponible el bloqueo manual.
No habilitar este servicio en autostart. Se detiene al cerrar sesión.

Para recargar panel y servicio de fondo después de una actualización:
  bash ~/.config/bruma/bin/refresh-desktop.sh
No cierra las aplicaciones de trabajo.

PANTALLAS

Base: eDP-1 a la izquierda, HDMI-A-1 a la derecha y escala 1.
La regla inicial del externo es 720p; los ajustes confirmados por el usuario
tienen prioridad. Super+M permite resolución, escala y posición. Si no se
confirma en 15 segundos, se restaura el ajuste anterior.
El menú del panel también permite ajustes rápidos y abre el editor completo.
No se apaga el panel interno automáticamente al cerrar la tapa.
Brillo controla la retroiluminación de la laptop, no DDC del monitor externo.

Preferencias: ~/.local/state/bruma/display-settings.json y monitors.lua.
Se respaldan antes de cambiarse y el instalador no las sustituye.

FONDOS

El botón de imagen permite elegir un fondo o abrir una galería de miniaturas.
“Añadir fondos” importa varias imágenes sin borrar originales. Se copian a
~/.config/bruma/wallpapers/importados con nombres por hash para evitar
sobrescrituras. PNG, JPG/JPEG, WebP y JXL; las vistas previas dependen de los
decodificadores del sistema.

Se incluyen anime-pueblo-lavanda.png y anime-lago-nocturno.png, originales
creados con image_gen. Los prompts exactos están en FONDOS-GENERADOS.txt.
El lago es el fondo inicial. Rellenar recorta; Ajustar conserva la imagen.
La selección se guarda en ~/.local/state/bruma/wallpaper.conf y se respalda
antes de sustituirla. Si falla aplicar, se restaura la elección anterior.
El instalador conserva la selección. El texto superpuesto de Hyprpaper está
desactivado con splash=false, también para futuros fondos.

REUNIONES, CAPTURAS Y BLOQUEO

Portales solo para Hyprland: ScreenCast/Screenshot con Hyprland, FileChooser
con KDE y Settings con GTK. Se conserva la configuración de portales de Plasma.
PipeWire y WirePlumber conservan la gestión de la distribución.
Probar compartir pantalla en la aplicación de reuniones antes de depender
de ella para trabajar: cada navegador/Electron puede tener requisitos propios.

Hyprland captura mediante grim/slurp, guarda en Imágenes/Capturas, copia al
portapapeles y abre Spectacle con --edit-existing para anotar/copiar/guardar.
Spectacle 6.8.3 depende de KWin para captura nativa Wayland; no se sustituye
su configuración de Plasma. No hay historial persistente de portapapeles.

Bloqueo a los 10 minutos; DPMS a los 11; sin suspensión automática añadida.
hypridle respeta inhibidores y espera confirmación de bloqueo antes de
suspender. hyprlock usa PAM y --no-fade-in.

MULTIMEDIA

Atajos XF86 estándar, aplicables a todos los teclados conectados: volumen,
silencio, micrófono, brillo, reproducir/pausar, detener, siguiente/anterior
y avance/retroceso de 10 segundos. Super+Alt+Espacio queda como alternativa.
Fn depende del firmware del teclado. No se ocupan F1–F12 normales ni se
modifica keyd. Diagnóstico: Super+F1 → Probar teclas multimedia.
Solo lee teclas en su propia ventana y registra el último símbolo XF86/Fn;
no registra letras ni texto de otras ventanas.

En YouTube, Espacio depende del foco dentro del reproductor; K también pausa.
Mover el cursor a otra ventana cambia dónde llegan las teclas.

UWSM Y MANTENIMIENTO

Autostart de usuario: bruma-waybar, bruma-mako, bruma-idle, bruma-polkit y
bruma-wallpaper. Se ligan a graphical-session.target y a Hyprland.
Bloqueo y presentación son bajo demanda. Las apps se lanzan con uwsm app.
Las variables GTK_THEME y del cursor solo se aplican en la sesión Hyprland.
Se reutilizan el tema oscuro y los módulos KDE sin reescribir kdeglobals.
Apps libadwaita, navegadores y editores pueden conservar sus propios temas.

Este repositorio es la fuente; el instalador copia archivos. Editar aquí,
validar y ejecutar apply para desplegar. Los ajustes locales de pantallas,
la elección de fondo, las importaciones, caches y respaldos están fuera del
repositorio. No contiene credenciales, perfiles de red ni configuraciones
personales de editores. No hay remoto configurado por defecto.

VALIDAR

  bash validate.sh
  python3 test_install.py
  python3 test_adaptive.py
  python3 test_wallpapers.py
  python3 test_panel_menus.py
  python3 test_audio_popup.py

En una sesión real:
  hyprctl configerrors
  systemctl --user --failed
  systemctl --user status bruma-waybar bruma-mako bruma-idle bruma-polkit
  journalctl --user -b -u bruma-waybar -u bruma-idle

El sandbox de Codex no tiene acceso al bus/IPC gráfico. Algunas pruebas
requieren ejecutarse en la terminal de la sesión. VALIDACION.txt conserva
el registro de pruebas y confirmaciones reales del usuario.

RECUPERACIÓN

Si los atajos dejan de responder, no reiniciar primero. Entrar en una TTY
con Ctrl+Alt+F4, iniciar sesión con el usuario normal y ejecutar:
  bash ~/.config/bruma/bin/recover-input.sh
Recarga la configuración, cierra solo un posible lanzador atascado y libera
capturas de entrada. No cierra aplicaciones de trabajo. Volver a la VT de
Hyprland; en la instalación comprobada era Ctrl+Alt+F3.

REFERENCIAS

https://wiki.hypr.land/0.57.0/configuring/core/config-options/
https://wiki.hypr.land/0.57.0/configuring/core/dispatchers/
https://wiki.hypr.land/0.57.0/configuring/core/monitors/
https://wiki.hypr.land/configuring/core/binds/devices/touchpad/
https://wiki.hypr.land/hypr-ecosystem/user/hyprpaper/
https://github.com/Vladimir-csp/uwsm
https://support.google.com/youtube/answer/7631406?hl=es
/usr/share/hypr/hyprland.lua y stubs/hl.meta.lua del paquete instalado.
