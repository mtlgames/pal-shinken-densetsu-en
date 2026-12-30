-- Which code draws which part of an atlas, on any warp scene. Set WARP_PATH to the absolute path of warp.lua.
--
--   python -X utf8 tools/skill.py emu.py "rom/Pal - Shinken Densetsu (Japan).cue" --out work/qa/sprites/battle_cmd \
--       --debugger --script tools/debug/sprites.lua --var "WARP_PATH='<repo>/tools/debug/warp.lua'" \
--       --var "SCENE='battle_cmd'" --frames 2350
--
-- Logs one line per distinct source rectangle and caller: SPR <drawer> <caller> u v w h -> x y [w h]. Drawers:
--   37930 and 6E7A4: SPRT (u, v, w, h, x, y, ...); 6DB44: scaled quad (u, v, w, h, drawn w, drawn h, x, y, ...).
dofile(WARP_PATH)
local mem = PCSX.getMemPtr()
local seen = {}
local function s16(a)
  local o = a % 0x200000
  local v = mem[o] + mem[o + 1] * 256
  return v >= 0x8000 and v - 0x10000 or v
end
local function hook(pc, quad)
  L.on_exec(pc, function()
    local r = PCSX.getRegisters().GPR.n
    local sp = tonumber(r.sp)
    local u, v = tonumber(r.a0) % 0x10000, tonumber(r.a1) % 0x10000
    local w, h = tonumber(r.a2) % 0x10000, tonumber(r.a3) % 0x10000
    local key = string.format("SPR %05x %05x %3d %3d %3d %3d", pc % 0x200000, tonumber(r.ra) % 0x200000 - 8, u, v, w, h)
    if not seen[key] then
      seen[key] = true
      if quad then
        L.log(key .. string.format(" -> %d %d %d %d", s16(sp + 24), s16(sp + 28), s16(sp + 16), s16(sp + 20)))
      else
        L.log(key .. string.format(" -> %d %d", s16(sp + 16), s16(sp + 20)))
      end
    end
  end)
end
hook(0x80037930, false)
hook(0x8006DF98, false) -- the shared SPRT builder; 37930 clips and calls it
hook(0x8006E7A4, false)
hook(0x8006DB44, true)
