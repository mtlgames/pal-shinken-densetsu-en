-- Plays a short route once warp.lua has reached its scene (tools/tour.py screens writes both).
--   --var "START=2350"  frame the scene stands at        --var "STEPS='left circle !'"
-- Steps: a button (held 5 frames, then a gap of GAP frames), button*N, w60 (wait), ! (shot s<nn>.png), @name (run
-- PATCH[name] from tools/debug/patches.lua: RAM writes). Load after warp.lua.

local todo, shots, wait = {}, 0, 0
for word in STEPS:gmatch("%S+") do
  local key, count = word:match("^(%a[%w]*)%*(%d+)$")
  for _ = 1, tonumber(count or 1) do todo[#todo + 1] = key or word end
end
local at = 1

L.on_frame(function(n)
  if n < START or not L.route_done() then return end
  if wait > 0 then wait = wait - 1; return end
  local step = todo[at]
  if not step then L.stop(); return end
  at = at + 1
  if step == "!" then
    shots = shots + 1
    L.shot(string.format("s%03d.png", shots))
    L.log("SHOT " .. shots .. " frame " .. n)
  elseif step:sub(1, 1) == "@" then
    PATCH[step:sub(2)](n)
  elseif step:match("^w%d+$") then
    wait = tonumber(step:sub(2))
  else
    L.press(step, 5); L.press("-", GAP or 9)
  end
end)
