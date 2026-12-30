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

-- Memory card prompts: the dialogue window's loader (0x800805F0, a2 = string) gets the next PROMPTS entry (hex) instead.
if PROMPTS then
  local prompt, swap = 0, false
  function PATCH.prompt()
    prompt = prompt + 1
    swap = PROMPTS[prompt] ~= nil
    if swap then put(0x801F7000, PROMPTS[prompt] .. "00") end
  end
  L.on_exec(0x800805F0, function() -- both messages of one load: the progress line and its result. Windows 1-3: the slots
    local r = PCSX.getRegisters().GPR.n
    if swap and r.a0 == 0 then r.a2 = 0x801F7000 end
  end)
end

-- The scales minigame (gp = 800B6E60): show the weights of both pans, one and two digits.
local weigh = 0
function PATCH.weigh()
  local pans = { { 7, 23 }, { 10, 0 }, { 48, 9 } }
  weigh = weigh % #pans + 1
  poke(0x800B7324, 0x40)
  poke(0x800B6E60 + 0xB78, 0)
  poke(0x800B6E60 + 0xB79, pans[weigh][1])
  poke(0x800B6E60 + 0xB7A, pans[weigh][2])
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
