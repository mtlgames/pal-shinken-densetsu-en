-- Logs every text the game loads or draws, once per run, for tools/tour.py (text coverage).
-- Needs --debugger. Lines: "T <W|M> <frame> <hex bytes>"
--   W: a dialogue-window load (0x800805F0, a2 = text after macro and $variable expansion)
--   M: a small-font draw (0x80039140, a3 = text)

do
  local mem = PCSX.getMemPtr()
  local seen = {}
  local function log(kind, addr, limit)
    local o, bytes = addr % 0x200000, {}
    for i = 0, limit - 1 do
      local b = mem[(o + i) % 0x200000]
      if b == 0 then break end
      bytes[#bytes + 1] = string.format("%02x", b)
    end
    local key = kind .. " " .. table.concat(bytes)
    if #bytes > 0 and not seen[key] then
      seen[key] = true
      L.log("T " .. kind .. " " .. L.frame .. " " .. table.concat(bytes))
    end
  end
  L.on_exec(0x800805F0, function() log("W", PCSX.getRegisters().GPR.n.a2, 1100) end)
  L.on_exec(0x80039140, function() log("M", PCSX.getRegisters().GPR.n.a3, 400) end)
end
