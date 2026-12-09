-- eterOS · configuración por defecto de Hyprland (Fase 0)
-- La sesión la arranca /usr/bin/eteros-sesion. Para cambiarla en tu usuario, creá
-- ~/.config/eteros/hyprland.lua (podés empezar con: require("/usr/share/eteros/hypr/hyprland.lua")).

local mod = "SUPER"
local terminal = "foot"
-- eteros-sesion pasa la distribución de teclado del sistema (localectl); si no hay, latam.
local teclado = os.getenv("ETEROS_TECLADO")
if teclado == nil or teclado == "" then
  teclado = "latam"
end

hl.monitor({
  output = "",
  mode = "preferred",
  position = "auto",
  scale = "auto",
})

hl.env("XCURSOR_SIZE", "24")

hl.config({
  general = {
    gaps_in = 6,
    gaps_out = 12,
    border_size = 2,
    layout = "dwindle",
  },
  decoration = {
    rounding = 12,
    blur = { enabled = false }, -- el blur se prueba en la Fase 1, con GPU real
  },
  input = {
    kb_layout = teclado,
    follow_mouse = 1,
  },
  misc = {
    force_default_wallpaper = 0,
    disable_hyprland_logo = true,
  },
})

-- Lo propio de la variante (vm, nvidia).
require("/usr/share/eteros/hypr/variante.lua")

hl.on("hyprland.start", function()
  hl.exec_cmd(terminal)
end)

-- Atajos
hl.bind(mod .. " + RETURN", hl.dsp.exec_cmd(terminal))
hl.bind(mod .. " + Q", hl.dsp.window.close())
hl.bind(mod .. " + V", hl.dsp.window.float({ action = "toggle" }))
hl.bind(mod .. " + SHIFT + E", hl.dsp.exit())

for i = 1, 5 do
  hl.bind(mod .. " + " .. i, hl.dsp.focus({ workspace = i }))
  hl.bind(mod .. " + SHIFT + " .. i, hl.dsp.window.move({ workspace = i }))
end
