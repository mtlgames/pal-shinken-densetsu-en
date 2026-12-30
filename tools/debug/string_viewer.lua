-- String viewer for Pal: Shinken Densetsu (PS1, SLPS-00346).
-- Cold-boots to FUJ01_01 (field), hooks 0x8002D060 (dialogue box loader) via L.on_exec (--debugger),
-- triggers Examine (circle) repeatedly, swaps $a0 to each requested string ID / page in turn,
-- shoots every page in the game's own dialogue box, and logs "TEXT <id>" for textcover.py.
--
-- Usage:
--   python -X utf8 tools/skill.py emu.py "rom/Pal - Shinken Densetsu (Japan).cue" --out work/qa/sv \
--       --debugger --script tools/debug/string_viewer.lua --var "STRINGS_FILE='work/qa/sv/strings.bin'" --frames 6000
--   or with direct RAM addresses:
--       --var "ADDRS={0x80010E20, 0x80010E38}"
--
-- STRINGS_FILE binary format (written by tools/debug/view_strings.py):
--   repeated: [u32_le id_len][id_utf8][u32_le raw_len][raw_bytes]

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

local ADDR_MODE      = 0x800B78EC
local ADDR_TITLE_BRI = 0x800B772C
local ADDR_TITLE_OK  = 0x800B772E
local ADDR_TITLE_CUR = 0x800B772F
local ADDR_SCEN_PTR  = 0x800B72C4
local ADDR_SCEN_STR  = 0x80010DE4
local ADDR_MAP_ID    = 0x800B7E34
local ADDR_SUB_FN    = 0x800B81F4
local ADDR_TXT_SPD   = 0x800B7891
local ADDR_WIN0_SPD  = 0x800D7428
local ADDR_WIN0_CUR  = 0x800D743C
local ADDR_WIN0_TOT  = 0x800D7440
local ADDR_WIN0_ACK  = 0x800D7424 -- 1: printing stopped at a wait; 2: acknowledged
local SCRATCH_BUF   = 0x801F7000 -- 2 KB inside unused BSS-to-stack gap (0x801F6CF4..0x801F7FEF)

-- Split a raw game string into individual pages so 0x8002CE9C (which closes cleanly when no 0x07
-- wait code is pending) renders and closes every page deterministically.
-- Respects 2-byte Shift-JIS leads (0x81..0x9F, 0xE0..0xFC) and 3-byte 0x1A <b1> <b2> callbacks.
local function split_pages(raw)
  local pages, cur = {}, {}
  local i, len = 1, #raw
  while i <= len do
    local b = raw:byte(i)
    if (b >= 0x81 and b <= 0x9F) or (b >= 0xE0 and b <= 0xFC) then
      cur[#cur + 1] = raw:sub(i, math.min(i + 1, len))
      i = i + 2
    elseif b == 0x1A then
      -- skip 2-byte SE/anim trigger callback inside static viewer
      i = i + 3
    elseif b == 0x07 or b == 0x0C or b == 0x1B then
      if #cur > 0 then
        pages[#pages + 1] = table.concat(cur)
        cur = {}
      end
      i = i + 1
    else
      cur[#cur + 1] = string.char(b)
      i = i + 1
    end
  end
  if #cur > 0 then pages[#pages + 1] = table.concat(cur) end
  if #pages == 0 then pages[1] = " " end
  return pages
end

-- WHOLE=true hands each string to the game in one load, waits and resets included: what the game itself does.
-- A page is shot each time the window stops printing, then circle advances past the wait.
local function u32_from(s, pos)
  local b1, b2, b3, b4 = s:byte(pos, pos + 3)
  return b1 + b2 * 256 + b3 * 65536 + b4 * 16777216
end

local raw_queue = {}
if STRINGS_FILE then
  local f = assert(io.open(STRINGS_FILE, "rb"), "cannot open STRINGS_FILE: " .. tostring(STRINGS_FILE))
  local blob = f:read("*a")
  f:close()
  local p = 1
  while p <= #blob do
    local id_len = u32_from(blob, p); p = p + 4
    local id = blob:sub(p, p + id_len - 1); p = p + id_len
    local raw_len = u32_from(blob, p); p = p + 4
    local raw = blob:sub(p, p + raw_len - 1); p = p + raw_len
    raw_queue[#raw_queue + 1] = { id = id, raw = raw }
  end
elseif ADDRS then
  for _, a in ipairs(ADDRS) do
    raw_queue[#raw_queue + 1] = { id = string.format("0x%08X", a), addr = a }
  end
else
  error("string_viewer.lua: pass --var STRINGS_FILE=... or --var ADDRS={0x...}")
end

if #raw_queue == 0 then error("string_viewer.lua: empty string queue") end
L.log("STRING_VIEWER loaded " .. #raw_queue .. " strings")

-- Expand into page entries once RAM is loaded (so ADDRS can read live RAM)
local page_queue = {}
local function build_page_queue()
  for idx, item in ipairs(raw_queue) do
    local raw = item.raw
    if not raw and item.addr then
      local bytes = {}
      local o = item.addr % 0x200000
      for i = 0, 1020 do
        local b = mem[o + i]
        if b == 0 then break end
        bytes[#bytes + 1] = string.char(b)
      end
      raw = table.concat(bytes)
    end
    local pages = WHOLE and { raw } or split_pages(raw)
    for pno, ptext in ipairs(pages) do
      page_queue[#page_queue + 1] = {
        str_idx = idx,
        id = item.id,
        page = pno,
        is_first = (pno == 1),
        text = ptext,
      }
    end
  end
end

local ready = false
local last_cur, still, stops = -1, 0, 0
local next_idx = 1
local active_page = nil
local page_shot = false
local box_settled = 0
local shown_pages = 0

-- Must register exec hook at script load on PCSX-Redux
L.on_exec(0x8002D060, function()
  if not ready or next_idx > #page_queue then return end
  local entry = page_queue[next_idx]
  next_idx = next_idx + 1
  active_page = entry
  page_shot = false
  box_settled = 0

  local payload = entry.text
  if #payload > 1020 then payload = payload:sub(1, 1020) end
  wstr(SCRATCH_BUF, payload)

  local regs = PCSX.getRegisters()
  regs.GPR.n.a0 = SCRATCH_BUF
  if not WHOLE then poke(ADDR_TXT_SPD, 0) end
  if entry.is_first then
    L.log("TEXT " .. entry.id)
  end
end)

local warped = false
local last_skip = 0
local last_press = 0
local wait_close_frames = 0

L.on_frame(function(n)
  local mode = peek(ADDR_MODE)
  local tsub = r16(ADDR_TITLE_BRI)
  local sptr = r32(ADDR_SCEN_PTR)
  local sub = r32(ADDR_SUB_FN)
  local map = peek(ADDR_MAP_ID)

  if not warped then
    if mode == 0 and tsub == 0x80 and sptr == ADDR_SCEN_STR then
      wstr(ADDR_SCEN_STR, "FUJ01_01")
      poke(ADDR_TITLE_CUR, 1)
      poke(ADDR_TITLE_OK, 1)
      w16(ADDR_TITLE_BRI, 2)
      warped = true
      L.log("SV_WARP FUJ01_01 frame " .. n)
    elseif n >= 1520 and n - last_skip >= 30 and L.route_done() then
      L.press("start", 6)
      last_skip = n
    end
    return
  end

  if not ready then
    if mode == 1 and map == 8 and sub == 0x8002C8B4 and n >= 2200 then
      build_page_queue()
      ready = true
      L.log("SV_READY pages=" .. #page_queue .. " frame " .. n)
    end
    return
  end

  if not WHOLE then -- instant printing also jumps over waits
    poke(ADDR_TXT_SPD, 0)
    poke(ADDR_WIN0_SPD, 0xFF)
  end

  if sub == 0x8002CE9C and active_page then
    wait_close_frames = 0
    local cur = r32(ADDR_WIN0_CUR)
    local tot = r32(ADDR_WIN0_TOT)
    if WHOLE then
      if cur ~= last_cur then
        last_cur, still = cur, 0
        return
      end
      still = still + 1
      if still == 30 then
        stops = stops + 1
        L.shot(string.format("sv_%04d_whole_p%02d.png", active_page.str_idx, stops))
        L.log(string.format("SV_STOP %s stop=%d at=%d of=%d frame=%d", active_page.id, stops, cur, tot, n))
        -- At a {wait} the examine box never answers: do what the game's own text loops do (8008203C).
        if cur < tot and peek(ADDR_WIN0_ACK) == 1 then
          poke(ADDR_WIN0_ACK, 2)
        else
          L.press("circle", 6)
          L.press("-", 10)
        end
        still = 0
        last_cur = -1
      end
    elseif tot == 0 or cur >= tot then
      box_settled = box_settled + 1
      if not page_shot and box_settled >= 6 then
        local safe_id = active_page.id:gsub("[^%w_%-]", "_")
        local sname = string.format("sv_%04d_%s_p%d.png", active_page.str_idx, safe_id, active_page.page)
        L.shot(sname)
        L.log(string.format("SV_SHOT %s %s page=%d frame=%d", active_page.id, sname, active_page.page, n))
        page_shot = true
        L.press("circle", 6)
        L.press("-", 10)
        last_press = n
      elseif page_shot and n - last_press >= 20 and L.route_done() then
        L.press("circle", 6)
        L.press("-", 10)
        last_press = n
      end
    end
  elseif sub == 0x8002C8B4 then
    if active_page then
      shown_pages = shown_pages + 1
      active_page = nil
    end
    if next_idx > #page_queue then
      wait_close_frames = wait_close_frames + 1
      if wait_close_frames >= 8 then
        L.log("SV_DONE strings=" .. #raw_queue .. " pages=" .. shown_pages .. "/" .. #page_queue .. " frame " .. n)
        L.stop()
      end
    elseif n - last_press >= 14 and L.route_done() then
      L.press("circle", 6)
      L.press("-", 10)
      last_press = n
    end
  end
end)
