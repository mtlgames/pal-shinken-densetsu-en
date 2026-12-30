-- Loads any map in place of one scene's own and slides the camera over it, one shot (m<row>_<column>.png) a screen.
--   --var "SCENE='HKD01_01'" --var OPS=1789 --var "MAPOPS={..}" --var MAPID=38 --var "SIZE={6,6}"
--   (screens across and down; tools/tour.py maps). Needs --debugger.
-- The camera (halfwords 800B81D8 x, 800B81E0 y) moves 8 pixels a frame, so the map's row loader keeps up.

local mem = PCSX.getMemPtr()
local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function r16(a) return peek(a) + peek(a + 1) * 256 end
local function r32(a) return r16(a) + r16(a + 2) * 65536 end
local function s16(a) local v = r16(a); return v >= 32768 and v - 65536 or v end
local function w16(a, v) v = v % 65536; poke(a, v); poke(a + 1, math.floor(v / 256)) end

local CX, CY = 0x800B81D8, 0x800B81E0
local warped, skip, begin, col, row, settle, x, y = false, 0, 0, 0, 0, 0, nil, nil

-- The scene's own map number (operands MAPOPS of its bytecode, 800B806C = its length) is replaced before it runs.
local patched = false
L.on_exec(0x80015164, function()
  if patched or not warped or r32(0x800B806C) ~= OPS then return end
  patched = true
  for _, at in ipairs(MAPOPS) do w16(0x801B9A7C + 4 * at, MAPID) end
  -- The player must stand inside the map, or it stays black: near the top left corner fits the smallest.
  for _, at in ipairs(POSOPS) do w16(0x801B9A7C + 4 * at, 10); w16(0x801B9A7C + 4 * (at + 1), 8) end
end)

local function towards(from, to)
  if from < to then return math.min(from + 8, to) end
  return math.max(from - 8, to)
end

L.on_frame(function(n)
  if not warped then
    if peek(0x800B78EC) == 0 and r16(0x800B772C) == 0x80 and r32(0x800B72C4) == 0x80010DE4 then
      for i = 1, #SCENE do poke(0x80010DE4 + i - 1, SCENE:byte(i)) end
      poke(0x80010DE4 + #SCENE, 0)
      poke(0x800B772F, 1); poke(0x800B772E, 1); poke(0x800B772C, 2); poke(0x800B772D, 0)
      warped, begin = true, n
    elseif n >= 1520 and n - skip >= 30 and L.route_done() then
      L.press("start", 6)
      skip = n
    end
    return
  end
  if n < begin + 420 then return end
  if not x then
    x, y = s16(CX), s16(CY)
    L.log(string.format("MAP %d camera %d,%d", r16(0x800B7E34), x, y))
    if peek(0x800B7E34) ~= MAPID % 256 then L.fail("map " .. peek(0x800B7E34) .. " instead of " .. MAPID) return end
  end
  if n % 40 == 0 and L.route_done() then L.press(n % 80 == 0 and "left" or "right", 2) end -- no idle party menu
  local tx, ty = col * 320, row * 232
  x, y = towards(x, tx), towards(y, ty)
  w16(CX, x); w16(CY, y)
  if x ~= tx or y ~= ty then settle = 0; return end
  settle = settle + 1
  if settle == 4 then
    L.shot(string.format("m%02d_%02d.png", row, col))
  elseif settle > 5 then
    settle = 0
    local right = row % 2 == 0
    if right and col < SIZE[1] - 1 then col = col + 1
    elseif not right and col > 0 then col = col - 1
    else row = row + 1 end
    if row >= SIZE[2] then L.stop() end
  end
end)
