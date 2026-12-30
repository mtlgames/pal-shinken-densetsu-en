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
    if swap and r.a0 == 0 then
      r.a2 = 0x801F7000
      L.log("T W " .. L.frame .. " " .. PROMPTS[prompt]) -- textlog.lua saw the string before the swap
    end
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

-- Five enemies of one kind (FIVE = number of the kind): the game gives them letters as it writes the names of a fight
-- (0x800320C4, kinds at 0x800B761C).
if FIVE then
  L.on_exec(0x800320C4, function()
    for place = 0, 4 do poke(0x800B761C + place, FIVE) end
  end)
end

-- Every item found once (byte 5 of each row of the item table): opens CONGRATULATION on the settings screen.
function PATCH.found()
  local a = 0x80089195
  while peek(a) ~= 0xFF do
    if peek(a) == 0 then poke(a, 1) end
    a = a + 8
  end
end

-- Names no save holds: every row of a table of string pointers shows the string of one row, the next SWAPS row a step.
-- SWAPS = {{table address, bytes a row, rows, row to show}, ..}
local swap_at, kept = 0, {}
function PATCH.swap()
  swap_at = swap_at + 1
  local s = SWAPS[swap_at]
  if not s then return end
  local base, stride, rows, show = s[1], s[2], s[3], s[4]
  if not kept[base] then
    kept[base] = {}
    for i = 0, rows - 1 do
      kept[base][i] = {}
      for b = 0, 3 do kept[base][i][b] = peek(base + i * stride + b) end
    end
  end
  for i = 0, rows - 1 do
    for b = 0, 3 do poke(base + i * stride + b, kept[base][show][b]) end
  end
end

-- Who is in the party: the four bytes of the present chapter at 0x8008C43C, the next PARTIES row a step.
local party_at = 0
function PATCH.party()
  party_at = party_at + 1
  local chapter = peek(0x800B6F30)
  for i, who in ipairs(PARTIES[party_at] or {}) do poke(0x8008C43C + chapter * 4 + i - 1, who) end
end

-- The chapter (CHAPTER = its number), set before the game asks whether Pal is a dog in it (0x8004AD98: chapters 0, 1, 14).
-- Then the diamond holds the four dog commands instead of the usual ones, in the field and in battle.
if CHAPTER then
  L.on_exec(0x8004AD98, function() poke(0x800B6F30, CHAPTER) end)
  -- Bark, sniff and tail have three outcomes each (strings at 0x80091C84), picked at random (a1): show them in turn,
  -- so both discs show the same one.
  local outcome = -1
  L.on_exec(0x8004BC28, function()
    local r = PCSX.getRegisters().GPR.n
    outcome = outcome + 1
    r.a1 = r.a1 - r.a1 % 3 + outcome % 3
  end)
end

-- The power of a summoned god ends with the next step: its counter (halfwords at 0x800885C8) stands at one.
local god = 0
function PATCH.god()
  local gods = { 0, 2, 3, 5 }
  god = god + 1
  if gods[god] then poke(0x800885C8 + 2 * gods[god], 1); poke(0x800885C9 + 2 * gods[god], 0) end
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
