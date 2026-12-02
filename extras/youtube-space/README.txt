Bruma · Espacio en YouTube
=========================

Corrección opcional para que Espacio solo pause/reanude el video visible de
YouTube. Respeta búsquedas, comentarios, campos editables, diálogos, composición
de texto y combinaciones con Ctrl/Alt/Super/Shift. Mantener la tecla no alterna
repetidamente. No requiere permisos de red, almacenamiento ni historial.

No se instala automáticamente con los dotfiles. No cambia los perfiles del
navegador ni los atajos de Hyprland. Es una corrección de comportamiento, no un
diagnóstico confirmado del origen del fallo.

Chromium (persistente)
---------------------
1. Abrir chrome://extensions y activar Modo de desarrollador.
2. Pulsar Cargar descomprimida y seleccionar esta carpeta youtube-space.
3. Recargar las pestañas de YouTube.
Conservar esta carpeta. Para deshacerlo, quitar la extensión en esa misma página.

Firefox (prueba temporal)
------------------------
1. Abrir about:debugging#/runtime/this-firefox.
2. Pulsar Cargar complemento temporal y seleccionar manifest.json de esta carpeta.
3. Recargar las pestañas de YouTube.
Firefox quita los complementos temporales al reiniciar. Para distribuir esta
extensión permanentemente en Firefox normal se necesita una firma de Mozilla.
No desactivar la verificación de firmas.

Alternativa si ya usas un gestor de userscripts
---------------------------------------------
Importar youtube-space.user.js en ese gestor. No instalar simultáneamente la
extensión y el userscript, ya que podrían ejecutar dos manejadores de la tecla.

Validación
----------
node test.js
Pruebas aisladas del manejo de eventos. Falta comprobar la reproducción en los
navegadores del usuario con YouTube real; no se afirma que ya esté activado.
