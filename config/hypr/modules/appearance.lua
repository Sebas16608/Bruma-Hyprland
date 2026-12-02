hl.config({
 general = {
  gaps_in = 3, gaps_out = 6, border_size = 1, layout = "dwindle",
  resize_on_border = true, allow_tearing = false,
  col = { active_border = "rgb(c4b5fd)", inactive_border = "rgb(353541)" },
 },
 decoration = {
  rounding = 6, active_opacity = 1.0, inactive_opacity = 0.90,
  blur = { enabled = false },
  shadow = { enabled = true, range = 6, render_power = 3, color = "rgba(00000030)" },
 },
 dwindle = { preserve_split = true },
 misc = {
  disable_hyprland_logo = true, disable_splash_rendering = true,
  background_color = "rgb(17171e)", force_default_wallpaper = 0,
  focus_on_activate = false,
 },
 animations = { enabled = true },
})
hl.curve("bruma", { type = "bezier", points = {{0.2, 0.8}, {0.2, 1.0}} })
hl.animation({ leaf = "global", enabled = true, speed = 3, bezier = "bruma" })
hl.animation({ leaf = "windows", enabled = true, speed = 3, bezier = "bruma", style = "popin 98%" })
hl.animation({ leaf = "workspaces", enabled = true, speed = 2.5, bezier = "bruma", style = "fade" })
hl.animation({ leaf = "border", enabled = false })

-- Preferencias gráficas; local.lua conserva la última palabra.
local state = os.getenv("XDG_STATE_HOME") or (os.getenv("HOME") .. "/.local/state")
local path = state .. "/bruma/appearance.lua"
local file = io.open(path, "r")
if file then file:close(); dofile(path) end
