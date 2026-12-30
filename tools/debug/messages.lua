-- With boxes.lua: replaces the text of each box by one battle or system message, and has the game's own macro expander
-- (0x80031300, mode -2) fill in names, numbers and items before its own print call shows it.
--   --var "MSGS='abs/path'"  one line per job of boxes.lua: hex bytes of the message, then, if they matter, the number
--                            of the spell, the number of the element and the hex name record of the actor
--   --var "ENEMY='hex'"      name record of the target
-- The expander's inputs are set wide: actor Yamanokami, a long enemy name, a 5-digit number.
-- Load it after boxes.lua. Needs --debugger.

local mem = PCSX.getMemPtr()
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function w32(a, v)
  for i = 0, 3 do poke(a + i, math.floor(v / 256 ^ i) % 256) end
end

local lines = {}
for line in io.lines(MSGS) do lines[#lines + 1] = line end

local GP, BUF, SRC, STUB = 0x800B6E60, 0x80082CF0, 0x801F7000, 0x801F7400
local CODE = { -- called instead of 0x8001C4F8 (print a0 and wait)
  0x27BDFFE0, 0xAFBF0018,             -- addiu sp,-0x20; sw ra,0x18(sp)
  0x3C048008, 0x24842CF0,             -- a0 = BUF
  0x3C05801F, 0x34A57000,             -- a1 = SRC
  0x0C00C4C0, 0x2406FFFE,             -- jal 0x80031300; a2 = -2
  0x3C048008, 0x24842CF0,             -- a0 = BUF
  0x0C00713E, 0x34050001,             -- jal 0x8001C4F8; a1 = 1
  0x8FBF0018, 0x00000000, 0x03E00008, 0x27BD0020,
}
local at, ready = 0, false

-- On the title screen, before the call has ever run.
L.on_frame(function()
  if ready or mem[0x1C6D0] + mem[0x1C6D3] * 256 ~= 0x0C3E then return end -- jal 0x8001C4F8, once the game is loaded
  for i, word in ipairs(CODE) do w32(STUB + 4 * (i - 1), word) end
  w32(0x8001C6D0, 0x0C07DD00) -- jal STUB
  PCSX.invalidateCache()
  ready = true
end)

L.on_exec(0x8001C6C8, function()
  at = at + 1
  local hex, spell, element, actor = (lines[at] or "2e"):match("^(%x+) ?(%d*) ?(%d*) ?(%x*)")
  for i = 0, 1023 do poke(BUF + i, 0) end
  for i = 1, #hex, 2 do poke(SRC + (i - 1) / 2, tonumber(hex:sub(i, i + 1), 16)) end
  poke(SRC + #hex / 2, 0)
  -- Names in battle: 19 bytes each at 0x8008B08D, four of the party, then the enemies of this fight.
  for i = 1, #ENEMY, 2 do poke(0x8008B08D + 4 * 19 + (i - 1) / 2, tonumber(ENEMY:sub(i, i + 1), 16)) end
  poke(GP + 0x7F0, 2) -- who acts, who receives
  poke(GP + 0x7F1, 4)
  w32(GP + 0x7F8, 99999)
  w32(GP + 0x7FC, ITEM or 10)
  poke(GP + 0x7F2, tonumber(spell) or 0); poke(GP + 0x7F3, 1); poke(GP + 0x7F4, tonumber(element) or 4)
  for i = 1, #actor, 2 do poke(0x8008B08D + 2 * 19 + (i - 1) / 2, tonumber(actor:sub(i, i + 1), 16)) end
end)
