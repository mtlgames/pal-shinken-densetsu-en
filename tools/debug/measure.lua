-- Optional cold-boot text trace. Set WARP_PATH to the absolute path to warp.lua.
dofile(WARP_PATH)
local mem = PCSX.getMemPtr()
local seen = {}
local frame = 0
local function trace(pc, reg)
  L.on_exec(pc, function()
    local r = PCSX.getRegisters().GPR.n
    local ptr = tonumber(r[reg]) % 0x200000
    local bytes = {}
    for i = ptr, ptr+96 do
      local c = mem[i]
      if c == 0 then break end
      bytes[#bytes+1] = c >= 32 and c < 127 and string.char(c) or string.format("<%02x>", c)
    end
    local caller = tonumber(r.ra)%0x200000
    local tag = string.format("TEXT %05x %05x %d %d %d %05x %s", pc, caller,
      tonumber(r.a0), tonumber(r.a1), tonumber(r.a2), ptr, table.concat(bytes))
    if not seen[tag] then seen[tag] = true; L.log(tag) end
    -- Exercise the last cell without growing printf buffers or static pools.
    -- Use the viewer scratch gap, only for these non-overlapping prompts.
    local test
    if STRESS and caller == 0x47794 then
      test = "[8I] The quick brown fox jumps overW"
    elseif STRESS and caller == 0x270ac then
      test = "[19] " .. string.rep("W",35) .. "\n" .. string.rep("Z",40)
    elseif STRESS and caller == 0x281e0 and frame >= 2450 and frame < 2500 then
      test = ""
      for i = 32, 126 do
        if i > 32 and (i-32)%20 == 0 then test = test .. string.char(0x89,0xfc) end
        test = test .. string.char(i)
      end
    end
    if test then
      for i = 1, #test do mem[0x1f6fff+i] = test:byte(i) end
      mem[0x1f7000+#test] = 0
      r[reg] = 0x801f7000
      L.log("STRESS " .. #test)
    end
  end)
end
trace(0x80039140, "a3")
trace(0x800805f0, "a2")

L.on_frame(function(n)
  frame = n
  if SCENE == "travel" and n == 2480 then
    L.shot("atlas.png")
  elseif SCENE == "battle_cmd" then
    if n == 2300 then
      L.press("up", 6); L.press("-", 20)
      L.press("circle", 6); L.press("-", 45)
    end
    if n >= 2400 and n <= 3200 and n % 50 == 0 then
      L.shot("battle"..n..".png")
      L.press("circle", 6)
    end
  elseif SCENE == "menu_save" then
    if n == 2550 then L.press("circle", 6) end
    if n >= 2570 and n <= 2800 and n % 30 == 0 then L.shot("card"..n..".png") end
  end
end)
