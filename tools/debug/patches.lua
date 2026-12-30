-- RAM writes for the routes of tools/tour.py screens (steps "@name" of screens.lua). Load before screens.lua.

local mem = PCSX.getMemPtr()
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function peek(a) return mem[a % 0x200000] end
local function put(a, hex)
  for i = 1, #hex, 2 do poke(a + (i - 1) / 2, tonumber(hex:sub(i, i + 1), 16)) end
end

PATCH = {}

-- Enemy names: the records of all six enemy places, one NAMES entry (19 bytes, hex) a step.
local name = 0
function PATCH.name()
  name = name + 1
  for place = 4, 9 do
    if NAMES[name] then put(0x8008B08D + place * 19, NAMES[name]) end
  end
end

-- Four people in the party with the longest numbers the status screen has room for.
function PATCH.max()
  for p = 0, 3 do
    poke(0x800D8648 + p * 4, 1)
    local c = 0x8008B1EC + p * 0x48
    for _, o in ipairs({ 0x00, 0x02, 0x0C, 0x0E, 0x04, 0x06, 0x08, 0x0A, 0x10, 0x12, 0x14, 0x16 }) do
      poke(c + o, 999 % 256); poke(c + o + 1, math.floor(999 / 256))
    end
    poke(c + 0x29, 99)
    for i = 0, 3 do poke(c + 0x2C + i, math.floor(9999999 / 256 ^ i) % 256) end
  end
end

-- One hit left on every enemy, so the next attack ends the fight: experience, money and level-up follow.
function PATCH.weak()
  for p = 4, 9 do
    local c = 0x8008B1EC + p * 0x48
    if peek(c) + peek(c + 1) > 0 then poke(c + 0x0C, 1); poke(c + 0x0D, 0) end
  end
end

-- The party one point short of its next level.
function PATCH.level()
  for p = 0, 3 do
    local c = 0x8008B1EC + p * 0x48
    for i = 0, 3 do poke(c + 0x30 + i, i == 0 and 1 or 0) end
  end
end
