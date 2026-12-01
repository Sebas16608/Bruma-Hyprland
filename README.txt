LICENCIA

Copyright (C) 2026 Sebas16608 y colaboradores de Bruma.
SPDX-License-Identifier: GPL-3.0-or-later

Salvo los archivos que indiquen expresamente otra licencia, Bruma se
puede redistribuir y modificar bajo los términos de la GNU General Public
License publicada por la Free Software Foundation, versión 3 o, a tu
elección, cualquier versión posterior.

Se distribuye sin garantía, incluida la garantía implícita de
comercialización o adecuación a un propósito particular. El texto
completo de GPL v3 está en LICENSE.

La paleta config/bruma/theme/Bruma.colors conserva LGPL-2.0-or-later.
Consulta THIRD_PARTY_NOTICES.md para sus créditos y licencia.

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

INSTALACIÓN AUTOMÁTICA CON CURL

Guía completa: INSTALL.md. Ejecutar desde Plasma/GNOME/TTY, fuera de
Hyprland, con usuario normal. Fedora 44 tradicional, Hyprland 0.57.x.

  bruma_installer=$(mktemp)
  curl --proto '=https' --tlsv1.2 -fsSL https://raw.githubusercontent.com/Sebas16608/Bruma-Hyprland/main/install.sh -o "$bruma_installer"
  less "$bruma_installer"
  bash "$bruma_installer"

El instalador descarga el repositorio por HTTPS, comprueba dependencias,
pide confirmación en DNF, valida la configuración, respalda los archivos
y deja los servicios preparados para el siguiente inicio de Hyprland.
Con --plan muestra el plan; --no-dolphin conserva las preferencias de
Dolphin. No usa curl | bash ni añade repositorios automáticamente.

INSTALACIÓN MANUAL

Desde este directorio:
  python3 install.py plan
  bash install-packages.sh
  bash validate.sh
  python3 install.py apply --activate

El script de paquetes comprueba RPM antes de instalar y solicita sudo solo
para paquetes faltantes. Usa Fedora y updates; incluye el COPR lionheartp/Hyprland
solo si ya está habilitado. No añade repositorios. DNF muestra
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
su configuración de Plasma. Al abrir Spectacle desde Super+Espacio, el prefijo
del lanzador redirige al menú de capturas de Bruma. El ejecutable nativo sigue
siendo el de KDE; no se modifica su entrada .desktop ni la sesión Plasma.
No hay historial persistente de portapapeles.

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

En YouTube, haz clic en la barra de progreso para que Espacio pause o reanude.
K también pausa con el reproductor enfocado.
Mover el cursor a otra ventana cambia dónde llegan las teclas.

UWSM Y MANTENIMIENTO

Autostart de usuario: bruma-waybar, swaync, bruma-idle, bruma-polkit y
bruma-wallpaper y bruma-clipboard. Se ligan a graphical-session.target y a Hyprland.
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
  systemctl --user status bruma-waybar swaync bruma-idle bruma-polkit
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

BATERÍA Y PERFILES DE ENERGÍA
El icono de batería abre un popup con Ahorro, Equilibrado y Rendimiento.
Marca el perfil actual y solo permite los modos que publica el servicio.
Se comunica por la API PowerProfiles con tuned-ppd ya instalado en Fedora.
También admite el nombre anterior de esa API por compatibilidad.
Abrir el popup no cambia el perfil; elegir un botón sí lo solicita al
servicio y respeta la autorización del sistema. No se crean políticas
polkit ni se modifican /etc/tuned, Plasma, perfiles VPN o servicios globales.
Los cambios hechos desde KDE se reflejan en el popup y viceversa.
Equilibrado equivale al modo normal. Rendimiento prioriza velocidad y puede
aumentar consumo; las limitaciones que reporte el sistema se muestran.
Brillo y Más opciones conservan el resto de acciones de la batería.
No necesita reiniciar Waybar: cerrar el menú anterior y pulsar batería.
Prueba aislada sin cambiar la energía real: python3 test_power_profiles.py.

PORTAPAPELES CON HISTORIAL DE SESIÓN

Super+Shift+V o el icono de portapapeles del panel abre un menú con búsqueda.
Seleccionar un elemento lo vuelve a copiar; pegar normalmente con Ctrl+V
o Ctrl+Shift+V en terminales. Super+V conserva su función de ventana flotante.
Texto e imágenes, hasta 100 entradas y 5 MB por elemento. Ctrl+C/Ctrl+V
y la selección primaria con el botón central conservan su comportamiento.
Se puede pausar/reanudar el historial, eliminar una entrada o vaciarlo.

Se necesita cliphist 0.7 de Fedora, además de wl-clipboard ya instalado.
Para activar desde una terminal normal de la sesión:
   bash setup-clipboard.sh
El script comprueba dependencias y solicita sudo para paquetes ausentes,
respalda/aplica configuraciones, habilita el servicio de usuario, lo inicia
y recarga el panel y los atajos. No instala scripts descargados.

Servicio bruma-clipboard: dos observadores wl-paste bajo un supervisor de
usuario, ligado a graphical-session.target y limitado a Hyprland.
El historial se guarda en $XDG_RUNTIME_DIR/bruma-clipboard/history.db, con
directorio 0700 y umask 077; systemd lo retira al detener el servicio o salir
de la sesión. Un reinicio del servicio conserva el historial de esa sesión.
No se guarda en el repositorio ni en un archivo permanente de la cuenta.
Pausar deja de almacenar copias nuevas y conserva las entradas existentes.
Vaciar solicita confirmación y también limpia el portapapeles actual.

Se omiten copias marcadas CLIPBOARD_STATE=sensitive y tipos conocidos de
gestores de contraseñas. Esto depende de que la aplicación marque el dato;
no permite reconocer todas las contraseñas o tokens copiados como texto.
El contenido no se incluye en notificaciones, argumentos de proceso ni logs.
No se lee ni exporta el historial real durante las pruebas del proyecto.

Prueba aislada con datos de ejemplo y una imagen incluida:
   python3 test_clipboard.py
Comprobar servicio desde la sesión:
   systemctl --user status bruma-clipboard.service

FASTFETCH · BRUMA

Ejecutar: fastfetch
Configuración: config/fastfetch/config.jsonc; install.py la instala como
~/.config/fastfetch/config.jsonc con respaldo de cualquier archivo anterior.
Logo pequeño de Fedora en lavanda, etiquetas en español, ancho compacto
y datos de sesión, monitores, CPU, RAM, disco, batería y actividad.
Sin consultas de red, scripts externos ni requisito de Nerd Fonts.
Los datos se detectan al ejecutar; no se fija la versión del sistema ni
la resolución de los monitores. No se modifica el inicio del shell.
Comprobado con Fastfetch 2.68.1.

INDICADORES DE VOLUMEN / BRILLO Y BLOQUEO

Las teclas multimedia conservan sus acciones y muestran una tarjeta Bruma
con icono, porcentaje y barra lavanda durante 1,4 s. Incluye silencio de
altavoces y micrófono. Se muestra en el monitor bajo el cursor, sin foco
de teclado, sin interceptar clics y sin reservar espacio de pantalla.
Servicio de usuario bruma-osd, ligado a graphical-session.target.
Audio y brillo usan eventos por socket Unix privado en XDG_RUNTIME_DIR.
Si el indicador no está activo, los controles siguen funcionando.
Activación tras instalar: bash ~/.config/bruma/bin/refresh-desktop.sh
Prueba sin cambiar audio real: python3 test_feedback.py
Hyprlock muestra anime-lago-nocturno.png en todos los monitores, con
oscurecimiento suave y un pase de desenfoque. La autenticación y los
tiempos de bloqueo/suspensión se conservan. Probar con Super+L.
Durante la suspensión/DPMS la pantalla sigue apagada; la imagen aparece
en la pantalla de bloqueo al despertar. No se cambia SDDM.

GALERÍA: ESCRITORIO Y BLOQUEO

En la galería hay dos destinos: Escritorio y Bloqueo / suspensión.
Comparten miniaturas y el botón Añadir fondos; cada destino conserva su
propia elección. Elegir destino o miniatura no aplica cambios por sí solo.
El botón indica Aplicar al escritorio o Aplicar al bloqueo.
El escritorio conserva Rellenar/Ajustar. El bloqueo usa Rellenar.
La elección de bloqueo aparece al bloquear o despertar; mientras el equipo
está suspendido la pantalla permanece apagada.
Selección del bloqueo: ~/.local/state/bruma/lock-wallpaper.json.
Imagen preparada: ~/.local/state/bruma/lock-wallpaper.png, normalizada
a PNG con lado máximo 3840×2160 para aceptar la misma colección local.
Las selecciones se respaldan antes de reemplazar y sobreviven a actualizar
dotfiles. El archivo original de la imagen no se modifica.
El cargador de Hyprlock conserva la configuración base (autenticación,
hora y contraseña) y cambia solo la ruta del fondo al iniciar el bloqueo.
Si falta la imagen preparada se usa el lago nocturno predeterminado.
Tras actualizar: cerrar la galería, ejecutar refresh-desktop.sh y abrirla
de nuevo. Probar el bloqueo con Super+L.

FASTFETCH Y POWERLEVEL10K
Si se desea Fastfetch al abrir la terminal, ejecutar una vez:
   python3 setup-zsh-fastfetch.py
El script mueve una invocación simple existente antes del preámbulo de
instant prompt en ~/.zshrc, la limita a terminales interactivas y comprueba
que Fastfetch exista. Respalda .zshrc y valida con zsh -n antes de aplicar.
No desactiva instant prompt ni silencia sus advertencias. Conserva aliases,
PATH, NVM y plugins existentes. Si la estructura difiere, se detiene para
revisión. Abrir una terminal nueva después de aplicarlo.

CENTRO DE NOTIFICACIONES

Instalar/migrar desde una terminal de Hyprland, previa autorización del
paquete SwayNotificationCenter y sus dependencias oficiales de Fedora:
   bash setup-notifications.sh
El script comprueba si está instalado antes de usar sudo dnf, muestra
la transacción, valida el tema y la configuración, respalda los cambios
y cambia Mako por swaync.service solo en Hyprland.
No desinstala Mako ni cambia Plasma/SDDM. Si el arranque del centro falla,
restaura los archivos y reactiva el servicio anterior según su estado.
Conserva el estado de No molestar al migrar. El historial anterior de
Mako no se importa; el centro comienza con las notificaciones nuevas.
Campana del panel: abrir/cerrar centro; contador actualizado por eventos.
Clic derecho o Super+N: alternar No molestar.
Super+Shift+N: abrir/cerrar centro. Esc o clic fuera: cerrar.
Panel flotante de 400×680, limitado por el monitor, con lista desplazable,
Limpiar todo, cierre individual y acciones de las aplicaciones.
Caben aproximadamente ocho avisos compactos; texto largo, imágenes y
pantallas pequeñas reducen esa cantidad. No se recorta el historial a ocho.
Las notificaciones críticas conservan su tratamiento especial.
Config: config/swaync/config.json y style.css (GTK4).
Servicio: swaync.service nativo de Fedora, ligado a graphical-session.target.
Drop-in Bruma restringido a Hyprland, con rutas de configuración explícitas
y conflicto solo con bruma-mako. D-Bus y autostart usan la misma unidad.
Mako se conserva en el repositorio como alternativa de recuperación.
Pruebas sin enviar notificaciones reales: python3 test_notifications.py
Fuentes revisadas: configuración y estilos upstream v0.12.6, y metadatos
DNF Fedora/updates. No se ejecutan scripts externos descargados.

WAYLAND NATIVO · CHROMIUM / ELECTRON

Variable de compatibilidad ELECTRON_OZONE_PLATFORM_HINT=auto en
config/uwsm/env-hyprland (esta sesión usa Hyprland Lua y UWSM; no utiliza
hyprland.conf de sintaxis antigua). Electron 38+ ya selecciona Wayland
en una sesión Wayland; las versiones recientes ignoran esta variable.
chromium-flags.conf contiene UseOzonePlatform y ozone-platform=wayland.
El wrapper de Chromium de Fedora no lee ese archivo: native-app.py lo
conecta con CHROMIUM_USER_FLAGS y los lanzadores de Bruma. Combina las
features y flags existentes de Fedora, sin reemplazar sus ajustes de vídeo.
UseOzonePlatform se conserva por compatibilidad solicitada, aunque Ozone
ya viene habilitado en Chromium/Electron modernos.

Fuzzel usa launch-app → native-app.py para Chromium, Code/Insiders/Codium,
Discord, Spotify, Postman y Obsidian conocidos. Para Flatpak, las opciones
de socket/entorno van antes del ID y los flags Chromium después del ID,
conservando el reenvío de URLs/archivos. Los permisos Wayland detectados
ya estaban habilitados en Spotify/Postman/Obsidian. No se modifican
overrides persistentes de Flatpak, archivos .desktop globales, perfiles,
claves, extensiones ni ajustes de desarrollo. No se instala Discord.
Los lanzadores de KDE y Xwayland para otras aplicaciones se conservan.
Para una ejecución manual con flags Bruma se puede usar:
   python3 ~/.config/bruma/bin/native-app.py code-insiders
   python3 ~/.config/bruma/bin/native-app.py flatpak run com.spotify.Client
Activar en la sesión actual:
   bash ~/.config/bruma/bin/apply-native-wayland.sh
Guardar el trabajo y cerrar por completo las aplicaciones objetivo antes
de reabrirlas desde Super+Espacio. Abrir una terminal nueva para heredar
CHROMIUM_USER_FLAGS actualizado. No se cierran procesos automáticamente.
Verificar desde una terminal real de Hyprland:
   python3 ~/.config/bruma/bin/verify-native-wayland.py
Solo muestra clase de ventana y Wayland/Xwayland, sin títulos ni contenido.
Pruebas sin abrir aplicaciones: python3 test_native_wayland.py
Fuentes: https://www.electronjs.org/blog/electron-38-0
https://www.electron.build/docs/migration/v27-runtime-changes/
Además se revisaron el wrapper y chromium.conf locales de Fedora y los
wrappers Flatpak instalados de Spotify/Obsidian.

El popup de batería permanece abierto al pasar el cursor por él o perder
el foco. Cerrar con su botón X o Escape; Brillo/Más opciones lo sustituyen
por el menú elegido. No captura el teclado de forma exclusiva.

El menú de volumen, igual que el de batería, permanece abierto al mover
el cursor o cambiar el foco. Se cierra con X/Escape; elegir salida o
ajustes avanzados lo sustituye por la opción elegida.

Steam abierto desde el lanzador de Bruma recibe
STEAM_FORCE_DESKTOPUI_SCALING=1 para mostrar su interfaz al 100 %.
Se conservan las URIs steam:// y argumentos. No cambia el DPI global,
los ajustes gráficos de juegos ni los lanzadores de KDE. Para aplicarlo,
terminar los juegos y salir de Steam mediante Steam → Salir; después
abrir Steam de nuevo desde Super+Espacio. Cerrar solo la ventana puede
dejar el cliente en la bandeja con la escala anterior.

CALENDARIO DEL PANEL
Clic en el reloj abre un calendario gráfico flotante centrado bajo el
panel, en el monitor del cursor. Semana de lunes a domingo, meses y
fechas en español, día actual resaltado, selección de día y botón Hoy.
Flechas para cambiar mes, X/Escape para cerrar. Permanece abierto al
mover el cursor, sin captura exclusiva de teclado. No modifica la hora
del sistema ni añade cuentas, eventos o sincronización externa.

Los popups de volumen y batería usan fondo sólido #202027, borde fino y
esquinas redondeadas. El fondo se pinta explícitamente en la superficie
GTK layer-shell para evitar que app_paintable deje el interior transparente.
Cerrar y volver a abrir los menús para cargar un cambio de estilo.

Los indicadores inferiores de volumen, micrófono y brillo comparten el
fondo sólido grafito de los menús. Tras actualizar osd.py, recargar con:
   systemctl --user restart bruma-osd.service
Conservan cierre tras 1,4 segundos, teclado NONE y clics transparentes.

BLOQ NUM
El OSD muestra un aviso compacto (aprox. 230×54) con candado cerrado/abierto,
un 1 y Activado/Desactivado al cambiar Bloq Num. Dura 1,1 segundos.
Lee solo /sys/class/leds/*::numlock/brightness cada 250 ms y detecta
teclados nuevos cada dos segundos. No intercepta pulsaciones, no lee
/dev/input ni escribe LEDs. Conectar/desconectar teclados no genera avisos.
No cambia la configuración de Hyprland ni el funcionamiento de Bloq Num.
Activar: systemctl --user restart bruma-osd.service
Prueba aislada con LEDs ficticios: python3 test_numlock.py

El calendario también usa fondo sólido grafito con pintado explícito
GTK, igual que volumen y batería. Cerrar y reabrir desde el reloj para
cargar el estilo nuevo.
