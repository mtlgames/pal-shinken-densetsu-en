-- Steps one real scene through every one of its boxes: the game loads the scene from the disc, then each time its
-- script interpreter is about to read an opcode (0x80015164, a1 = index) this sends it to the next box. The box is
-- printed by the game's own print opcode, with the scene's own strings, variables and window.
--   --var "SCENE='EV_001'" --var "OPS=<opcodes in the scene>" --var "JOBS={{{{first op, last op}, ..}, 'name'}, ..}"
-- (tools/tour.py boxes writes them). A job is the opcode ranges to run, in order: one for a box, one per option and
-- one for the call that opens it for a list. Every stop of the window is shot as <name>_p<page>.png. Needs --debugger.

local mem = PCSX.getMemPtr()
local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function r16(a) return peek(a) + peek(a + 1) * 256 end
local function r32(a) return r16(a) + r16(a + 2) * 65536 end
local function w32(a, v)
  for i = 0, 3 do poke(a + i, math.floor(v / 256 ^ i) % 256) end
end

local PC, SP, CODE = 0x800B800C, 0x800B8068, 0x800B806C
local WIN = 0x800D7420
local warped, at, inside, idle, page, last = false, 0, false, 0, 0, -1
local base_sp, skip, started, step = nil, 0, 0, 1

L.on_exec(0x80015164, function()
  if not warped then return end
  local regs = PCSX.getRegisters()
  local pc = regs.GPR.n.a1
  if base_sp == nil then
    if r32(CODE) ~= OPS then return end
    base_sp = r32(SP)
    L.log("BOXES " .. #JOBS .. " frame " .. L.frame)
  end
  local steps = inside and JOBS[at][1]
  if inside and pc >= steps[step][1] and pc <= steps[step][2] then return end
  if inside and step < #steps then
    step = step + 1
    w32(SP, base_sp)
    w32(PC, steps[step][1])
    regs.GPR.n.a1 = steps[step][1]
    return
  end
  inside = false
  if at < #JOBS then
    at = at + 1
    inside, step, page, idle, last, started = true, 1, 0, 0, -1, L.frame
    local first = JOBS[at][1][1][1]
    w32(SP, base_sp)
    w32(PC, first)
    regs.GPR.n.a1 = first
    L.log("BOX " .. JOBS[at][2] .. " frame " .. L.frame)
  else
    L.log("BOXES_DONE frame " .. L.frame)
    L.stop()
  end
end)

-- A box without a button wait returns at once (a list usually opens over it): give it one, so there is a stop to shoot.
L.on_exec(0x8001C4F8, function()
  if not inside then return end
  local a = PCSX.getRegisters().GPR.n.a0
  local n = 0
  while peek(a + n) ~= 0 and n < 1000 do
    local b = peek(a + n)
    if b == 7 then return end
    n = n + ((b >= 0x81 and b <= 0x9F or b >= 0xE0 and b <= 0xFC) and 2 or b == 0x1A and 3 or 1)
  end
  while n > 0 and (peek(a + n - 1) == 0x0C or peek(a + n - 1) == 0x1B) do n = n - 1 end
  for i = 3, 1, -1 do poke(a + n + i, peek(a + n + i - 1)) end
  poke(a + n, 7)
end)

L.on_frame(function(n)
  if not warped then
    if peek(0x800B78EC) == 0 and r16(0x800B772C) == 0x80 and r32(0x800B72C4) == 0x80010DE4 then
      for i = 1, #SCENE do poke(0x80010DE4 + i - 1, SCENE:byte(i)) end
      poke(0x80010DE4 + #SCENE, 0)
      poke(0x800B772F, 1); poke(0x800B772E, 1); poke(0x800B772C, 2); poke(0x800B772D, 0)
      warped = true
      L.log("WARP " .. SCENE .. " frame " .. n)
    elseif n >= 1520 and n - skip >= 30 and L.route_done() then
      L.press("start", 6)
      skip = n
    end
    return
  end
  if not inside then return end
  poke(0x800B7891, 0)
  if JOBS[at][2]:sub(-1) == "m" then -- a list: let it fade in, then take the option the cursor is on
    local open = n - started
    local rows = #JOBS[at][1] - 1
    if open >= 45 and L.route_done() and (page == 0 or page * 8 < rows) then -- eight rows show at a time
      page = page + 1
      L.shot(string.format("%s_p%02d.png", JOBS[at][2], page))
      L.log("SHOT " .. JOBS[at][2] .. " " .. page .. " list frame " .. n)
      if page * 8 < rows then
        for _ = 1, page == 1 and 15 or 8 do L.press("down", 4); L.press("-", 6) end
        L.press("-", 12)
      end
    elseif open >= 45 and open % 15 == 0 and L.route_done() then L.press("circle", 4); L.press("-", 3) end
    if open > 1500 then L.fail("stuck in " .. JOBS[at][2] .. " since frame " .. started) end
    return
  end
  local cur, total, wait = r32(WIN + 0x1C), r32(WIN + 0x20), peek(WIN + 4)
  local key = cur * 4096 + total * 4 + wait
  if key ~= last then last, idle = key, 0; return end
  idle = idle + 1
  if idle == 4 and total > 0 and L.route_done() then
    page = page + 1
    L.shot(string.format("%s_p%02d.png", JOBS[at][2], page))
    L.log(string.format("SHOT %s %d at=%d of=%d wait=%d frame %d", JOBS[at][2], page, cur, total, wait, n))
    L.press("circle", 4); L.press("-", 3)
  elseif idle > 40 and page > 0 and at == #JOBS and JOBS[at][1][1][2] == OPS - 1 then
    -- The scene's last opcode: the interpreter has left, so the hook above will not fire again.
    L.log("BOXES_DONE frame " .. n)
    L.stop()
  elseif idle > 60 and idle % 20 == 0 and L.route_done() then
    L.press("circle", 4); L.press("-", 6)
  end
  if n - started > 1500 then
    L.fail("stuck in " .. JOBS[at][2] .. " since frame " .. started)
  end
end)
