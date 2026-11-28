-- Bruma · Hyprland 0.57.2 (Lua)
local base = (os.getenv("XDG_CONFIG_HOME") or (os.getenv("HOME") .. "/.config")) .. "/hypr/"
for _, module in ipairs({"appearance", "input", "monitors", "bindings", "session"}) do
    dofile(base .. "modules/" .. module .. ".lua")
end
-- Ajustes personales versionables, cargados al final.
dofile(base .. "local.lua")
