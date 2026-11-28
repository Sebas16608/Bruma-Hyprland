-- Panel interno a la izquierda; externo 720p a la derecha, escala 1.
-- No se desactiva el panel al cerrar la tapa: evita quedarse sin pantalla.
hl.monitor({ output = "eDP-1", mode = "preferred", position = "0x0", scale = 1 })
hl.monitor({ output = "HDMI-A-1", mode = "1280x720@60", position = "auto-right", scale = 1 })
hl.monitor({ output = "", mode = "preferred", position = "auto-right", scale = 1 })

-- Preferencias confirmadas en la ventana Pantallas; el instalador las conserva.
local state = os.getenv("XDG_STATE_HOME") or (os.getenv("HOME") .. "/.local/state")
local path = state .. "/bruma/monitors.lua"
local file = io.open(path, "r")
if file then file:close(); dofile(path) end
