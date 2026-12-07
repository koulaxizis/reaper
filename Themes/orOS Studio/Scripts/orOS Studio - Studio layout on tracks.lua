-- @description orOS Studio: put the Studio layout on tracks
-- @version 2.0.0
-- @author Christos Koulaxizis (orOS Studio theme)
-- @about
--   Clears the track panel and mixer layout that a project saved for its tracks, so the selected tracks
--   (or, with none selected, every track) follow the theme's default layout: «Studio» in the orOS Studio
--   theme. Use it on old projects whose tracks were set to layout A, B or C. Nothing else changes.
--   One undo step.
-- @changelog
--   2.0.0 (2026-12-07) First version.

local r = reaper

local tracks = {}
local n = r.CountSelectedTracks(0)
if n > 0 then
  for i = 0, n - 1 do tracks[#tracks + 1] = r.GetSelectedTrack(0, i) end
else
  for i = 0, r.CountTracks(0) - 1 do tracks[#tracks + 1] = r.GetTrack(0, i) end
end

r.Undo_BeginBlock()
for _, tr in ipairs(tracks) do
  r.GetSetMediaTrackInfo_String(tr, "P_TCP_LAYOUT", "", true)
  r.GetSetMediaTrackInfo_String(tr, "P_MCP_LAYOUT", "", true)
end
r.Undo_EndBlock("orOS Studio: Studio layout on tracks", -1)
r.TrackList_AdjustWindows(false)
r.UpdateArrange()
