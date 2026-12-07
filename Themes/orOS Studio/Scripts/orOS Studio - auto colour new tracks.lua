-- @description orOS Studio: auto colour new tracks (toggle)
-- @version 2.3.0
-- @author Christos Koulaxizis (orOS Studio theme)
-- @about
--   While on, every new track without a colour gets its orOS Studio track colour, the same one
--   «orOS Studio - colour tracks» would give it (by position in the project). This covers tracks you add,
--   tracks made by dragging or inserting media files, and tracks from templates.
--   Tracks that already have a colour, and every track that existed when it was switched on, are left alone.
--   It does not change track heights. Run the action again to switch it off; its toolbar button lights while on.
--   No undo points: the colour arrives with the track's own undo step or right after it.
-- @changelog
--   2.3.0 (2026-12-07) First version.

local r = reaper
local PALETTE = { "#e06c75", "#ecc75f", "#87cf3e", "#4fc4cf", "#6d4aff", "#e09ecf", "#f28c5a", "#9aa4b0" }
local _, _, section, cmd = r.get_action_context()

local function native(hex)
  local rr, gg, bb = tonumber(hex:sub(2, 3), 16), tonumber(hex:sub(4, 5), 16), tonumber(hex:sub(6, 7), 16)
  return r.ColorToNative(rr, gg, bb) | 0x1000000
end

-- Track GUIDs already seen. Only tracks that appear later in the same project get a colour.
-- REAPER hands Lua a new project object on every call, so a project is recognised by its file name and its tracks:
-- after opening a project or switching tabs, the track list shares no track with the one before (or the name changed),
-- and everything in it counts as existing.
local seen, last_guids, last_name = {}, {}, nil

local next_check = 0

local function tick()
  -- look about three times a second: quick enough to colour an import before you notice, light on big projects
  local now = r.time_precise()
  if now < next_check then r.defer(tick) return end
  next_check = now + 0.3
  local proj = r.EnumProjects(-1)
  local name = r.GetProjectName(proj, "")
  local count = r.CountTracks(proj)
  local guids, overlap = {}, false
  for i = 0, count - 1 do
    local g = r.GetTrackGUID(r.GetTrack(proj, i))
    guids[i + 1] = g
    if last_guids[g] then overlap = true end
  end
  local switched = (last_name == nil) or (name ~= last_name) or (next(last_guids) ~= nil and count > 0 and not overlap)
  local changed = false
  for i, g in ipairs(guids) do
    if not seen[g] then
      seen[g] = true
      if not switched then
        local tr = r.GetTrack(proj, i - 1)
        -- a track has a colour only when bit 0x1000000 is set; new tracks can carry a leftover value without it
        if math.floor(r.GetMediaTrackInfo_Value(tr, "I_CUSTOMCOLOR")) & 0x1000000 == 0 then
          r.SetMediaTrackInfo_Value(tr, "I_CUSTOMCOLOR", native(PALETTE[(i - 1) % #PALETTE + 1]))
          changed = true
        end
      end
    end
  end
  last_name, last_guids = name, {}
  for _, g in ipairs(guids) do last_guids[g] = true end
  if changed then r.UpdateArrange() end
  r.defer(tick)
end

r.SetToggleCommandState(section, cmd, 1)
r.RefreshToolbar2(section, cmd)
r.atexit(function()
  r.SetToggleCommandState(section, cmd, 0)
  r.RefreshToolbar2(section, cmd)
end)
tick()
