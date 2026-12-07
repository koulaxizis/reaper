-- @description orOS Studio: restore track heights
-- @version 2.2.0
-- @author Christos Koulaxizis (orOS Studio theme)
-- @about
--   Puts back the track heights that «orOS Studio - colour tracks» changed, on the selected tracks
--   (or, with none selected, on every track). REAPER's undo does not cover track heights, so
--   «colour tracks» keeps each track's previous height in REAPER's ExtState (by track GUID, outside
--   the undo history); this action restores it and
--   forgets it. Tracks that «colour tracks» never changed are left alone. Colours are not touched
--   (use Ctrl+Z for those). One undo step.
-- @changelog
--   2.2.0 (2026-12-07) First version.

local r = reaper
local SECTION = "orOS Studio previous track heights"

local tracks = {}
local n = r.CountSelectedTracks(0)
if n > 0 then
  for i = 0, n - 1 do tracks[#tracks + 1] = r.GetSelectedTrack(0, i) end
else
  for i = 0, r.CountTracks(0) - 1 do tracks[#tracks + 1] = r.GetTrack(0, i) end
end

r.Undo_BeginBlock()
local restored = 0
for _, tr in ipairs(tracks) do
  local guid = r.GetTrackGUID(tr)
  local h = tonumber(r.GetExtState(SECTION, guid))
  if h then
    r.SetMediaTrackInfo_Value(tr, "I_HEIGHTOVERRIDE", h)
    r.DeleteExtState(SECTION, guid, true)
    restored = restored + 1
  end
end
r.Undo_EndBlock("orOS Studio: restore track heights", -1)
r.TrackList_AdjustWindows(false)
r.UpdateArrange()
if restored == 0 then
  r.ShowMessageBox("No track heights to restore: «orOS Studio - colour tracks» has not changed these tracks.",
    "orOS Studio", 0)
end
