-- Debug warp for Pal: Shinken Densetsu (PS1, SLPS-00346).
-- From a cold boot, skips logos/attract to the safe title screen, writes the target scenario/RAM
-- state, and drives any follow-up menu/NPC triggers needed to land on the exact scene.
--
-- Usage:
--   python -X utf8 tools/skill.py emu.py "rom/Pal - Shinken Densetsu (Japan).cue" --out work/qa/warp \
--       --script tools/debug/warp.lua --var "SCENE='menu_items'" --frames 2500 --sheet
--
-- Options (--var NAME=1):
--   GOD=1    pin party HP/MP to max (both main & combat copies)
--   NOENC=1  disable random encounters (0x800B7904 = 0, 0x800B7908 = 0)
--   FAST=1   instant dialogue text (0x800B7891 = 0, 0x800D7428 = 0xFF) + max stats/money
--
-- scene_states.py regen passes SCENE_FLAG / SCENE_VAL: this script logs
-- "SCENE_OK <scene>" / "SCENE_FAIL <scene>" whenever that check flips.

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
local function w32(a, v)
  local o = a % 0x200000
  mem[o] = v % 256
  mem[o + 1] = math.floor(v / 256) % 256
  mem[o + 2] = math.floor(v / 65536) % 256
  mem[o + 3] = math.floor(v / 16777216) % 256
end
local function wstr(a, s)
  local o = a % 0x200000
  for i = 1, #s do mem[o + i - 1] = s:byte(i) end
  mem[o + #s] = 0
end

-- Key verified RAM addresses (SLPS_003.46)
local ADDR_MODE      = 0x800B78EC -- u8: 0=title, 1=field, 2=battle, 9=config, 10=event/menu
local ADDR_TITLE_BRI = 0x800B772C -- u16: 0x80 at full title brightness
local ADDR_TITLE_OK  = 0x800B772E -- u8: 1 = title option confirmed
local ADDR_TITLE_CUR = 0x800B772F -- u8: 1=START, 2=CONTINUE(SELECT), 3=CONFIG
local ADDR_SCEN_PTR  = 0x800B72C4 -- u32: ptr to initial scenario string (0x80010DE4 = "KMS01_01")
local ADDR_SCEN_STR  = 0x80010DE4 -- char[12]: initial scenario name buffer
local ADDR_EXIT_CODE = 0x800B6F28 -- u32: 10=exit/gameover, 0x64(100)=LoadExec MOVIE.EXE
local ADDR_GAMEOVER  = 0x800B7614 -- s16: -1 with exit_code=10 triggers Game Over lines
local ADDR_MAP_ID    = 0x800B7E34 -- u8: current map ID
local ADDR_SUB_FN    = 0x800B81F4 -- u32: active field/menu/battle sub-handler function ptr
local ADDR_CB_FN     = 0x800B731C -- u32: active overlay callback (0x80026A24 = save/load)
local ADDR_NPC_TRIG  = 0x800B6F6A -- u8: trigger NPCxx handler on field
local ADDR_GATE_TRIG = 0x800B6F6B -- u8: trigger GATExx handler on field
local ADDR_BUSY_FLAG = 0x800B7954 -- u8: input/event busy flag
local ADDR_MONEY     = 0x800B7870 -- u32: yen
local ADDR_PARTY     = 0x800D8648 -- u8[4], stride 4: active party member presence
local ADDR_STATS     = 0x8008B1EC -- 4 * 0x48 party stats
local ADDR_STATS_BTL = 0x801BE6DC -- 4 * 0x48 combat stats copy
local ADDR_INV_QTY   = 0x8008918D -- u8[284], stride 8: item quantities (0xFF = sentinel)
local ADDR_SCR_UNLK  = 0x8008A474 -- u8[6]: magic scrolls unlocked
local ADDR_SCR_LV    = 0x8008A45C -- u8[6]: magic scroll levels
local ADDR_GOD_LV    = 0x800B75A4 -- u8[6]: summon god levels
local ADDR_MONS_A    = 0x800B7904 -- u32: random encounter enable A
local ADDR_MONS_B    = 0x800B7908 -- u32: random encounter enable B
local ADDR_TXT_SPD   = 0x800B7891 -- u8: config text speed (0 = fastest)
local ADDR_WIN0_SPD  = 0x800D7428 -- s8: window 0 typing speed (<0 = instant)

local function give_full_party_and_gear()
  w32(ADDR_MONEY, 999999)
  for i = 0, 283 do
    if i ~= 0 and i ~= 201 and i ~= 283 then
      local a = ADDR_INV_QTY + i * 8
      if peek(a) ~= 0xFF then poke(a, 5) end
    end
  end
  for i = 0, 5 do
    poke(ADDR_SCR_UNLK + i, 1)
    poke(ADDR_SCR_LV + i, 5)
    poke(ADDR_GOD_LV + i, 3)
  end
  for p = 0, 3 do
    poke(ADDR_PARTY + p * 4, 1)
    local c = ADDR_STATS + p * 0x48
    w16(c + 0x00, 999); w16(c + 0x0C, 999)
    w16(c + 0x02, 500); w16(c + 0x0E, 500)
    w16(c + 0x04, 500); w16(c + 0x10, 500)
    w16(c + 0x06, 500); w16(c + 0x12, 500)
    w16(c + 0x08, 500); w16(c + 0x14, 500)
    w16(c + 0x0A, 500); w16(c + 0x16, 500)
  end
end

-- PROJECT 2: scene table. Each entry specifies:
--   kind: "title", "attract", "config", "load", "ending_movie", or "scenario" (default)
--   scenario: scenario name in A/SN.A (without .BIN)
--   gear: true -> populate full party, max stats, all items/scrolls/gods
--   post: optional post-load action ("save", "stall", "shop_equip", "shop_food",
--         "field_diamond", "items", "equip", "status", "magic",
--         "battle_cmd", "battle_dog", "battle_magic", "battle_items", "gameover")
local SCENES = {
  travel = { scenario = "USI_MENU", gear = true },
  -- Title & Attract
  title               = { kind = "title" },
  attract_demo        = { kind = "attract" },

  -- Menus & Submenus
  menu_config         = { kind = "config" },
  menu_load           = { kind = "load" },
  menu_save           = { scenario = "FUJ01_01", gear = true, post = "save" },
  menu_field_diamond  = { scenario = "FUJ01_01", gear = true, post = "field_diamond" },
  menu_items          = { scenario = "FUJ01_01", gear = true, post = "items" },
  menu_equip          = { scenario = "FUJ01_01", gear = true, post = "equip" },
  menu_status         = { scenario = "FUJ01_01", gear = true, post = "status" },
  menu_magic          = { scenario = "FUJ01_01", gear = true, post = "magic" },

  -- Shops & Services
  shop_stall          = { scenario = "FUJ01_01", gear = true, post = "stall" },
  shop_equip          = { scenario = "ALM02_01", gear = true, post = "shop_equip" },
  shop_food           = { scenario = "MNT01_01", gear = true, post = "shop_food" },

  -- Battles, Commands, Skills, Bosses, Game Over
  battle_party        = { scenario = "EV_B02",   gear = true },
  battle_cmd          = { scenario = "EV_B02",   gear = true, post = "battle_cmd" },
  battle_dog_skills   = { scenario = "EV_B02",   gear = true, post = "battle_dog" },
  battle_magic        = { scenario = "EV_B02",   gear = true, post = "battle_magic" },
  battle_items        = { scenario = "EV_B02",   gear = true, post = "battle_items" },
  battle_boss         = { scenario = "EV_B63",   gear = true },
  battle_late_boss    = { scenario = "EV_B80",   gear = true },
  game_over           = { scenario = "FUJ01_01", gear = true, post = "gameover" },

  -- Minigames
  mg04_scale          = { scenario = "EV_MG04",  gear = true },
  mg11_clock          = { scenario = "EV_MG11",  gear = true },
  mg15_game           = { scenario = "EV_MG15",  gear = true },
  mg22_game           = { scenario = "EV_MG22",  gear = true },
  mg30_game           = { scenario = "EV_MG30",  gear = true },

  -- Chapters / Story Regions
  ch01_kamishima_intro = { scenario = "KMS01_01" },
  ch02_kamishima_town  = { scenario = "KMS02_01", gear = true },
  ch03_fuji_village    = { scenario = "FUJ01_01", gear = true },
  ch04_arman_island    = { scenario = "ALM01_01", gear = true },
  ch05_anesca_city     = { scenario = "ANS01_01", gear = true },
  ch06_animal_town     = { scenario = "DBM01_01", gear = true },
  ch07_haruma          = { scenario = "HAL01_01", gear = true },
  ch08_hyakudachi      = { scenario = "HKD01_01", gear = true },
  ch09_ice_factory     = { scenario = "ICE01_01", gear = true },
  ch10_inba            = { scenario = "INB01_01", gear = true },
  ch11_kami_no_kuni    = { scenario = "KKO01_01", gear = true },
  ch12_pirate_ship     = { scenario = "KZS01_01", gear = true },
  ch13_port_town       = { scenario = "MNT01_01", gear = true },
  ch14_piro_land       = { scenario = "PLD01_01", gear = true },
  ch15_sakuran         = { scenario = "SKR01_01", gear = true },
  ch16_zassho_desert   = { scenario = "ZAS01_01", gear = true },
  ch17_shumisen        = { scenario = "SMS01_01", gear = true },

  -- Ending & Credits
  ending_epilogue      = { scenario = "END01_01", gear = true },
  ending_credits       = { kind = "ending_movie" },
}

-- PROJECT 4: opt-in cheats applied every frame (skipped once MOVIE.EXE replaces SLPS_003.46)
local function cheats()
  if peek(0x8001B1C4) == 0x03 then return end -- MOVIE.EXE loaded
  if GOD then
    for p = 0, 3 do
      for _, base in ipairs({ADDR_STATS, ADDR_STATS_BTL}) do
        local c = base + p * 0x48
        local mhp = r16(c + 0x00)
        local mmp = r16(c + 0x02)
        if mhp > 0 then w16(c + 0x0C, mhp) end
        if mmp > 0 then w16(c + 0x0E, mmp) end
      end
    end
  end
  if NOENC then
    w32(ADDR_MONS_A, 0)
    w32(ADDR_MONS_B, 0)
  end
  if FAST then
    poke(ADDR_TXT_SPD, 0)
    poke(ADDR_WIN0_SPD, 0xFF)
    w32(ADDR_MONEY, 999999)
  end
end

local warped = SCENE == nil or SCENE == "" -- no SCENE: cheats + flag check only (scene_states.py --sav-cases)
local spec = not warped and SCENES[SCENE] or nil
if not warped and not spec then error("warp.lua: no scene " .. tostring(SCENE)) end

local last_flag
local last_skip = 0
local post_stage = 0
local post_t0 = 0
local movie_triggered = false

local function trigger_scene(n)
  local k = spec.kind or "scenario"
  if spec.gear then give_full_party_and_gear() end
  if k == "title" then
    -- Already on the safe title screen; wait for intro buttons to settle.
  elseif k == "config" then
    poke(ADDR_TITLE_CUR, 3)
    poke(ADDR_TITLE_OK, 1)
    w16(ADDR_TITLE_BRI, 2)
  elseif k == "load" then
    poke(ADDR_TITLE_CUR, 2)
    poke(ADDR_TITLE_OK, 1)
    w16(ADDR_TITLE_BRI, 2)
  elseif k == "ending_movie" then
    poke(ADDR_TITLE_CUR, 1)
    poke(ADDR_TITLE_OK, 1)
    w16(ADDR_TITLE_BRI, 2)
  else
    wstr(ADDR_SCEN_STR, spec.scenario)
    poke(ADDR_TITLE_CUR, 1)
    poke(ADDR_TITLE_OK, 1)
    w16(ADDR_TITLE_BRI, 2)
  end
  warped = true
  post_stage = 1
  post_t0 = n
  L.log("WARP " .. SCENE .. " frame " .. n)
end

local function drive_post(n)
  if not spec then return end
  local k = spec.kind or "scenario"
  local mode = peek(ADDR_MODE)
  local sub = r32(ADDR_SUB_FN)
  local map = peek(ADDR_MAP_ID)

  if k == "ending_movie" and not movie_triggered and mode == 1 and r32(ADDR_EXIT_CODE) == 0 then
    w32(ADDR_EXIT_CODE, 0x64)
    movie_triggered = true
    L.log("TRIGGER_MOVIE frame " .. n)
    return
  end

  local post = spec.post
  if not post then return end

  -- Field menus / NPC triggers on FUJ01_01 (map 8)
  if post == "save" and post_stage == 1 and mode == 1 and map == 8 then
    poke(ADDR_NPC_TRIG, 3)
    poke(ADDR_BUSY_FLAG, 1)
    post_stage = 2; post_t0 = n
  elseif post == "save" and post_stage == 2 and r32(ADDR_CB_FN) == 0 and n - post_t0 > 30 and L.route_done() then
    L.press("circle", 6); L.press("-", 25)
  elseif post == "stall" and post_stage == 1 and mode == 1 and map == 8 and n >= 2200 then
    give_full_party_and_gear()
    poke(ADDR_NPC_TRIG, 9)
    poke(ADDR_BUSY_FLAG, 1)
    post_stage = 2; post_t0 = n
  elseif post == "stall" and post_stage == 2 and n == post_t0 + 130 then
    L.press("circle", 6); L.press("-", 30)
    post_stage = 3
  elseif post == "shop_equip" and post_stage == 1 and mode == 1 and map ~= 35 and n - post_t0 > 240 then
    give_full_party_and_gear()
    poke(ADDR_GATE_TRIG, 6)
    poke(ADDR_BUSY_FLAG, 1)
    post_stage = 2; post_t0 = n
  elseif post == "shop_food" and post_stage == 1 and mode == 1 and map ~= 35 and n - post_t0 > 240 then
    give_full_party_and_gear()
    poke(ADDR_GATE_TRIG, 5)
    poke(ADDR_BUSY_FLAG, 1)
    post_stage = 2; post_t0 = n
  elseif post == "gameover" and post_stage == 1 and mode == 1 and map == 8 then
    w16(ADDR_GAMEOVER, 0xFFFF)
    w32(ADDR_EXIT_CODE, 10)
    post_stage = 2; post_t0 = n
  elseif (post == "field_diamond" or post == "items" or post == "equip" or post == "status" or post == "magic")
         and post_stage == 1 and mode == 1 and map == 8 and n >= 2200 then
    give_full_party_and_gear()
    L.press("cross", 6); L.press("-", 25)
    if post == "items" or post == "equip" or post == "status" then
      L.press("left", 6); L.press("-", 15)
      L.press("circle", 6); L.press("-", 35)
      if post == "items" then
        L.press("circle", 6); L.press("-", 35)
      elseif post == "equip" then
        L.press("right", 6); L.press("-", 20)
        L.press("circle", 6); L.press("-", 35)
      elseif post == "status" then
        L.press("left", 6); L.press("-", 25)
      end
    elseif post == "magic" then
      L.press("right", 6); L.press("-", 15)
      L.press("circle", 6); L.press("-", 35)
      L.press("circle", 6); L.press("-", 35)
    end
    post_stage = 2; post_t0 = n
  elseif (post == "battle_cmd" or post == "battle_dog" or post == "battle_magic" or post == "battle_items")
         and post_stage == 1 and mode == 2 and sub == 0x8002E668 then
    -- Battle party select (誰が？): Pal is up (0), companions left/right/down.
    if post == "battle_dog" then
      -- Default cursor is top (Pal) or move up to Pal, then confirm to open Pal's command diamond
      L.press("-", 30)
      L.press("up", 6); L.press("-", 15)
      L.press("circle", 6); L.press("-", 35)
      L.press("right", 6); L.press("-", 15) -- dog special skills
      L.press("circle", 6); L.press("-", 35)
    elseif post == "battle_cmd" then
      L.press("-", 30)
      L.press("circle", 6); L.press("-", 35)
    elseif post == "battle_magic" then
      -- Move left in party diamond (誰が？) to select Yukito (magic user) -> right (術) -> scroll list
      L.press("-", 30)
      L.press("left", 6); L.press("-", 15)
      L.press("circle", 6); L.press("-", 35)
      L.press("right", 6); L.press("-", 15)
      L.press("circle", 6); L.press("-", 35)
    elseif post == "battle_items" then
      L.press("-", 30)
      L.press("circle", 6); L.press("-", 35)
      L.press("left", 6); L.press("-", 15)
      L.press("circle", 6); L.press("-", 35)
    end
    post_stage = 2; post_t0 = n
  elseif (post == "shop_equip" or post == "shop_food") and post_stage == 1 and mode == 10 and n - post_t0 > 60 and L.route_done() then
    L.press("circle", 6); L.press("-", 15)
  end
end

L.on_frame(function(n)
  cheats()
  if not warped then
    local mode = peek(ADDR_MODE)
    local tsub = r16(ADDR_TITLE_BRI)
    local sptr = r32(ADDR_SCEN_PTR)
    if spec.kind == "attract" then
      -- Let logos finish and attract demo (EV_OP01) run naturally without pressing Start.
      if peek(ADDR_MAP_ID) == 35 and mode == 10 then
        warped = true
        L.log("WARP " .. SCENE .. " frame " .. n)
      end
    elseif mode == 0 and tsub == 0x80 and sptr == ADDR_SCEN_STR then
      trigger_scene(n)
    elseif n >= 1520 and n - last_skip >= 30 and L.route_done() then
      L.press("start", 6)
      last_skip = n
    end
  else
    drive_post(n)
  end

  if SCENE_FLAG then
    local ok = warped and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last_flag then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last_flag = ok
    end
  end
end)
