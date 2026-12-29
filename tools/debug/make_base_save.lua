-- Generate a clean game-written PS1 memory card save (work/saves/base.mcd) from a cold boot.
-- Warps to FUJ01_01 (map 8), opens the real in-game Save screen via NPC03, saves to Slot 1
-- (BISLPS-00346PAL1), and stops once control returns to the field.

local mem = PCSX.getMemPtr()
local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function r16(a) local o = a % 0x200000; return mem[o] + mem[o + 1] * 256 end
local function w16(a, v)
  local o = a % 0x200000
  mem[o] = v % 256
  mem[o + 1] = math.floor(v / 256) % 256
end
local function r32(a)
  local o = a % 0x200000
  return mem[o] + mem[o + 1] * 256 + mem[o + 2] * 65536 + mem[o + 3] * 16777216
end
local function wstr(a, s)
  local o = a % 0x200000
  for i = 1, #s do mem[o + i - 1] = s:byte(i) end
  mem[o + #s] = 0
end

local stage, t0, last_skip = 0, 0, 0
L.on_frame(function(n)
  local mode = peek(0x800B78EC)
  local tsub = r16(0x800B772C)
  local sptr = r32(0x800B72C4)
  local cb = r32(0x800B731C)

  if stage == 0 then
    if mode == 0 and tsub == 0x80 and sptr == 0x80010DE4 then
      wstr(0x80010DE4, "FUJ01_01")
      poke(0x800B772F, 1)
      poke(0x800B772E, 1)
      w16(0x800B772C, 2)
      stage = 1
      L.log("MAKE_BASE warped to FUJ01_01 frame " .. n)
    elseif n >= 1520 and n - last_skip >= 30 and L.route_done() then
      L.press("start", 6)
      last_skip = n
    end
  elseif stage == 1 then
    if mode == 1 and peek(0x800B7E34) == 8 then
      poke(0x800B6F6A, 3) -- NPC03 = in-game Save point
      poke(0x800B7954, 1)
      stage = 2
      t0 = n
      L.log("MAKE_BASE triggered NPC03 SAVE frame " .. n)
    elseif mode == 10 and L.route_done() then
      L.press("circle", 6); L.press("-", 20)
    end
  elseif stage == 2 then
    if cb == 0x80026A24 then
      stage = 3
      t0 = n
      L.log("MAKE_BASE Save screen active frame " .. n)
    elseif n - t0 > 30 and L.route_done() then
      L.press("circle", 6); L.press("-", 25)
    end
  elseif stage == 3 then
    if n - t0 == 180 then
      L.press("circle", 6); L.press("-", 60)
      L.press("circle", 6); L.press("-", 240)
      L.press("circle", 6); L.press("-", 60)
      stage = 4
      t0 = n
    end
  elseif stage == 4 then
    if n - t0 >= 440 and cb == 0 and mode == 1 then
      L.log("MAKE_BASE saved cleanly frame " .. n)
      L.stop()
    end
  end
end)
