local home = os.getenv("HOME")
local config = os.getenv("XDG_CONFIG_HOME") or (home .. "/.config")
local ctl = "'" .. config .. "/bruma/bin/desktop' "
local function run(keys, command, description, opts)
 opts = opts or {}; opts.description = description
 hl.bind(keys, hl.dsp.exec_cmd(command), opts)
end
run("SUPER + Return", "uwsm app -- kitty --start-as=normal --config '" .. config .. "/bruma/kitty.conf'", "Terminal")
run("SUPER + Space", ctl .. "launcher", "Aplicaciones")
run("SUPER + E", "uwsm app -- dolphin", "Archivos")
run("SUPER + B", ctl .. "browser", "Navegador")
hl.bind("SUPER + Q", hl.dsp.window.close(), { description = "Cerrar ventana" })
hl.bind("SUPER + V", hl.dsp.window.float({ action = "toggle" }), { description = "Ventana flotante" })
hl.bind("SUPER + F", hl.dsp.window.fullscreen({ mode = "fullscreen", action = "toggle" }), { description = "Pantalla completa" })
hl.bind("SUPER + P", hl.dsp.window.pseudo(), { description = "Pseudomosaico" })
hl.bind("SUPER + J", hl.dsp.layout("togglesplit"), { description = "Alternar división" })
for _, d in ipairs({"left", "right", "up", "down"}) do
 hl.bind("SUPER + " .. d, hl.dsp.focus({ direction = d }), { description = "Enfocar " .. d })
 hl.bind("SUPER + SHIFT + " .. d, hl.dsp.window.move({ direction = d }), { description = "Mover " .. d })
end
-- Ajustar el reparto del mosaico o el tamaño de una ventana flotante.
for _, spec in ipairs({{"left", -30, 0}, {"right", 30, 0}, {"up", 0, -30}, {"down", 0, 30}}) do
 hl.bind("SUPER + CTRL + " .. spec[1], hl.dsp.window.resize({ x = spec[2], y = spec[3], relative = true }),
  { repeating = true, description = "Ajustar tamaño " .. spec[1] })
end
hl.bind("SUPER + CTRL + F", hl.dsp.window.fullscreen({ mode = "maximized", action = "toggle" }), { description = "Maximizar conservando la barra" })
hl.bind("SUPER + CTRL + Return", function()
 local m = hl.get_active_monitor()
 if not m or not hl.get_active_window() then return end
 hl.dispatch(hl.dsp.window.float({ action = "set" }))
 hl.dispatch(hl.dsp.window.resize({ x = math.floor(m.width / m.scale * 0.75), y = math.floor(m.height / m.scale * 0.75), relative = false }))
 hl.dispatch(hl.dsp.window.center())
end, { description = "Ventana flotante centrada al 75%" })
for i = 1, 10 do
 local key = tostring(i % 10)
 hl.bind("SUPER + " .. key, hl.dsp.focus({ workspace = i }), { description = "Escritorio " .. i })
 hl.bind("SUPER + SHIFT + " .. key, hl.dsp.window.move({ workspace = i }), { description = "Enviar a escritorio " .. i })
end
hl.bind("SUPER + S", hl.dsp.workspace.toggle_special("scratch"), { description = "Bloc temporal" })
hl.bind("SUPER + SHIFT + S", hl.dsp.window.move({ workspace = "special:scratch" }), { description = "Enviar al bloc" })
hl.bind("SUPER + mouse:272", hl.dsp.window.drag(), { mouse = true, description = "Arrastrar ventana" })
hl.bind("SUPER + mouse:273", hl.dsp.window.resize(), { mouse = true, description = "Redimensionar ventana" })
hl.bind("SUPER + X", hl.dsp.window.resize(), { mouse = true, description = "Mantener para redimensionar con el cursor" })
hl.bind("SUPER + Tab", hl.dsp.focus({ monitor = "+1" }), { description = "Siguiente monitor" })
hl.bind("SUPER + SHIFT + Tab", hl.dsp.window.move({ monitor = "+1" }), { description = "Enviar al siguiente monitor" })
run("SUPER + L", ctl .. "lock", "Bloquear")
run("SUPER + Escape", ctl .. "menu", "Menú de sesión")
run("SUPER + N", ctl .. "dnd", "No molestar")
run("SUPER + SHIFT + N", "makoctl restore", "Recuperar notificación")
run("SUPER + M", ctl .. "monitors", "Ajustes de pantalla")
run("SUPER + F1", ctl .. "help", "Atajos")
run("SUPER + SHIFT + R", "hyprctl reload", "Recargar configuración")
run("Print", ctl .. "shot region", "Región → editor Spectacle")
run("SHIFT + Print", ctl .. "shot screen", "Monitor → editor Spectacle")
run("SUPER + Print", ctl .. "shot window", "Ventana → editor Spectacle")
-- Teclas multimedia estándar, para todos los teclados conectados.
-- Fn lo procesa el firmware; aceptar modificadores de teclados que los añadan.
local function media_key(key, command, description, repeat_key)
 run(key, command, description, {
  locked = true, ignore_mods = true, dont_inhibit = true,
  repeating = repeat_key or false,
 })
end
media_key("XF86AudioRaiseVolume", "wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+", "Subir volumen", true)
media_key("XF86AudioLowerVolume", "wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-", "Bajar volumen", true)
media_key("XF86AudioMute", "wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle", "Silenciar audio")
media_key("XF86AudioMicMute", "wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle", "Silenciar micrófono")
media_key("XF86MonBrightnessUp", "brightnessctl -e4 -n2 set 5%+", "Subir brillo", true)
media_key("XF86MonBrightnessDown", "brightnessctl -e4 -n2 set 5%-", "Bajar brillo", true)
media_key("XF86AudioPlay", "playerctl play-pause", "Reproducir o pausar")
media_key("XF86AudioPause", "playerctl play-pause", "Reproducir o pausar")
media_key("XF86AudioMedia", "playerctl play-pause", "Controlar reproducción")
media_key("XF86AudioStop", "playerctl stop", "Detener reproducción")
media_key("XF86AudioNext", "playerctl next", "Siguiente pista o video")
media_key("XF86AudioPrev", "playerctl previous", "Pista o video anterior")
media_key("XF86AudioForward", "playerctl position 10+", "Avanzar 10 segundos")
media_key("XF86AudioRewind", "playerctl position 10-", "Retroceder 10 segundos")
run("SUPER + ALT + Space", "playerctl play-pause", "Reproducir o pausar desde cualquier ventana")
