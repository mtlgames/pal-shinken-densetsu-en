-- Starts one scene from the title and plays it by pressing circle, so its own pictures, maps and transitions show.
--   --var "SCENE='EV_001'" --var "MAXSHOTS=8" --var "LENGTH=4000"   (tools/tour.py play)
-- A shot (p<nn>.png) is taken when a page of text is complete, at most one every 200 frames, or after 400 frames
-- without text. Load after textlog.lua.

local mem = PCSX.getMemPtr()
local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function r16(a) return peek(a) + peek(a + 1) * 256 end
local function r32(a) return r16(a) + r16(a + 2) * 65536 end

local WIN = 0x800D7420
local warped, begin, last, shots, waiting = false, 0, 0, 0, 0

-- STEPS={{first op, last op}, ..} with OPS=opcode count, AFTER=the opcode the scene first runs to by itself: go
-- to these opcodes of SCENE, then on as the game does.
-- For a picture that another scene draws over this one's map: the map, the place, the call.
if STEPS then
  local PC, SP, step, base_sp = 0x800B800C, 0x800B8068, 0, nil
  local function w32(a, v) for i = 0, 3 do poke(a + i, math.floor(v / 256 ^ i) % 256) end end
  L.on_exec(0x80015164, function()
    if not warped or step > #STEPS or r32(0x800B806C) ~= OPS then return end
    local r = PCSX.getRegisters().GPR.n
    if step == 0 and r.a1 ~= AFTER then return end
    if step > 0 and r.a1 >= STEPS[step][1] and r.a1 <= STEPS[step][2] then return end
    base_sp = base_sp or r32(SP)
    step = step + 1
    if step > #STEPS then return end
    w32(SP, base_sp); w32(PC, STEPS[step][1])
    r.a1 = STEPS[step][1]
    L.log("STEP " .. step .. " frame " .. L.frame)
  end)
end

L.on_frame(function(n)
  if not warped then
    if peek(0x800B78EC) == 0 and r16(0x800B772C) == 0x80 and r32(0x800B72C4) == 0x80010DE4 then
      for i = 1, #SCENE do poke(0x80010DE4 + i - 1, SCENE:byte(i)) end
      poke(0x80010DE4 + #SCENE, 0)
      poke(0x800B772F, 1); poke(0x800B772E, 1); poke(0x800B772C, 2); poke(0x800B772D, 0)
      warped, begin, last = true, n, n + 60
      L.log("PLAY " .. SCENE .. " frame " .. n)
    elseif n >= 1520 and n - last >= 30 and L.route_done() then
      L.press("start", 6)
      last = n
    end
    if n > 4000 then L.fail("title not reached") end
    return
  end
  waiting = peek(WIN + 4) ~= 0 and waiting + 1 or 0
  if n - begin >= (FROM or 0) and ((waiting == 4 and n - last >= (EVERY or 200)) or n - last >= (EVERY or 400)) then
    shots = shots + 1
    last = n
    L.shot(string.format("p%02d.png", shots))
    L.log("SHOT " .. shots .. " frame " .. n)
  elseif waiting > 8 and L.route_done() then
    L.press("circle", 4); L.press("-", 6)
  elseif waiting == 0 and n % 40 == 0 and L.route_done() then
    L.press("circle", 4); L.press("-", 6)
  end
  if shots >= MAXSHOTS or n - begin >= LENGTH then
    L.log("PLAY_DONE frame " .. n)
    L.stop()
  end
end)
