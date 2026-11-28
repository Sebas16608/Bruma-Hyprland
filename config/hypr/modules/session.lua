-- UWSM finaliza el entorno antes de arrancar graphical-session.target.
-- Los daemons los gestiona systemd, sin procesos duplicados en exec-once.
hl.on("hyprland.start", function()
 hl.exec_cmd("systemctl --user daemon-reload && uwsm finalize")
end)
