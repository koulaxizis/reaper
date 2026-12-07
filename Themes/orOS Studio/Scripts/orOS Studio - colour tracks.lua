-- @description orOS Studio: colour tracks with orOS Studio track colours
-- @version 2.3.0
-- @author Christos Koulaxizis (orOS Studio theme)
-- @about
--   Gives the selected tracks (or, with none selected, every track) orOS Studio's eight track colours
--   by position in the project, so each track gets its own colour and neighbours never share one
--   (folder children too); items take the colour as clips do in Studio. Tracks also get Studio's lane height (84 px, scaled to REAPER's UI scale). REAPER's undo
--   does not cover track heights, so each track's previous height is kept in REAPER's ExtState (by track GUID) and
--   «orOS Studio - restore track heights» puts it back.
--   One undo step.
-- @changelog
--   2.3.0 (2026-12-07) Each track its own colour, by its position in the project: folder children no longer take
--         the folder's colour (a folder holding the whole project made every track the same colour), and colouring
--         a few selected tracks keeps them in step with the rest.
--   2.2.0 (2026-12-07) Keeps each track's previous height for «restore track heights» (Ctrl+Z does not undo heights).
--   2.1.0 (2026-12-07) Lane height follows REAPER's UI scale (84 px × scale), so Studio rows show at 150/200 %.
--   2.0.0 (2026-12-07) Part of the orOS Studio theme (renamed from NULL Studio).
--   1.1.0 (2026-12-07) Studio lane height (84 px) for the tracks.
--   1.0.0 (2026-12-07) First version.

local r = reaper
local LANE_H = 84
local SECTION = "orOS Studio previous track heights"

-- REAPER's «Scale UI elements» factor (Preferences › General › Advanced UI/system tweaks); 1 when unset
local function ui_scale()
  if r.get_config_var_string then
    local ok, v = r.get_config_var_string("uiscale")
    local s = ok and tonumber(v)
    if s and s >= 0.3 and s <= 3 then return s end
  end
  return 1
end
local height = math.floor(LANE_H * ui_scale() + 0.5)
local PALETTE = { "#e06c75", "#ecc75f", "#87cf3e", "#4fc4cf", "#6d4aff", "#e09ecf", "#f28c5a", "#9aa4b0" }

local function native(hex)
  local rr, gg, bb = tonumber(hex:sub(2, 3), 16), tonumber(hex:sub(4, 5), 16), tonumber(hex:sub(6, 7), 16)
  return r.ColorToNative(rr, gg, bb) | 0x1000000
end

local tracks = {}
local n = r.CountSelectedTracks(0)
if n > 0 then
  for i = 0, n - 1 do tracks[#tracks + 1] = r.GetSelectedTrack(0, i) end
else
  for i = 0, r.CountTracks(0) - 1 do tracks[#tracks + 1] = r.GetTrack(0, i) end
end

r.Undo_BeginBlock()
for _, tr in ipairs(tracks) do
  -- IP_TRACKNUMBER is the track's 1-based position, so the colour depends on where the track is, not on the selection
  local pos = math.floor(r.GetMediaTrackInfo_Value(tr, "IP_TRACKNUMBER"))
  r.SetMediaTrackInfo_Value(tr, "I_CUSTOMCOLOR", native(PALETTE[(pos - 1) % #PALETTE + 1]))
  -- remember the height before the first change only, so running it twice keeps the original.
  -- Kept in REAPER's ExtState (by track GUID), not in the project, so Ctrl+Z cannot erase it.
  local guid = r.GetTrackGUID(tr)
  if r.GetExtState(SECTION, guid) == "" then
    local prev = math.floor(r.GetMediaTrackInfo_Value(tr, "I_HEIGHTOVERRIDE"))
    r.SetExtState(SECTION, guid, tostring(prev), true)
  end
  r.SetMediaTrackInfo_Value(tr, "I_HEIGHTOVERRIDE", height)
end
r.Undo_EndBlock("orOS Studio: colour tracks", -1)
r.TrackList_AdjustWindows(false)
r.UpdateArrange()
