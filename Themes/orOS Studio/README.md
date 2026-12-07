# orOS Studio theme for REAPER

**Version 2.3.0 · 2026-12-07 · REAPER 7 (tested on 7.86, Windows; macOS and Linux use the same theme files)**

This theme gives REAPER the look of **orOS Studio**, the DAW in [orOS](https://useoros.online). It is built on REAPER's own Default 7.0 theme, so it stays as stable and complete as Default 7. The changes are the colours, the controls and the layouts of orOS Studio.

![orOS Studio theme in REAPER](docs/screenshot.png)

## What it does

**Colours**
- orOS Studio's palette, with backgrounds `#1b1b1b`, panels `#2a2a2e` and borders `#3a3a3f`.
- The accent is blue `#3584e4`, recording is red `#e01b24`, and meters run from green `#33d17a` to yellow `#f6d32d`.
- In 342 images, Default 7's teal accent becomes Studio's blue, with the shading kept.
- Meters use Studio's colours: green, then yellow, with clips in Studio red.

**Controls**
- Flat M / S / R / FX buttons: mute on is orange `#c64600`, solo on is amber `#e5a50a`.
- R is the record-arm button.
- A for automation: outlined in read mode, amber in touch or latch, red in write.
- IO for routing, and a power icon for FX on and off.
- Thin, round faders, flat knobs with a white pointer, and Studio transport icons.
- Main toolbar: every icon redrawn as an orOS Studio button, with Studio's line icons, a dark rounded button and a blue «on» state. This includes the razor and marquee buttons.

**Contrast**
- Measured with the WCAG formula.
- Every label is at least 4.5:1, including white on blue (4.8:1) and inactive labels (4.9:1).

**Track panel (layout «Studio», the default)**
- Row 1: a 4 px colour strip on the left, the track number, then the name.
- Row 2: M S R FX ⏻ A.
- Row 3: the volume fader and the pan knob.
- A thin meter runs on the right edge.
- Rows 2 and 3 show only when the track is tall enough; Studio's track height is 84 px.

**Mixer (layout «Studio», the default)**
- Strips are 84 px wide.
- From top to bottom: pan, then M S R, then the fader with its meter, then FX IO A, then the name and number.
- A colour strip runs along the foot of each strip.

**MIDI editor (piano roll)**
- Keys like Studio's piano roll: white `#ededed` and black `#26262a`, with grey separators and C labels.
- Rows shaded like Studio: natural notes on the background, sharps a step lighter.
- Faint white grid: bar lines clearest, then beats, then the grid steps.
- Ruler and left panel in Studio's panel grey.
- To match Studio fully, two editor settings (not part of a theme): *View › Piano roll notes › Show note names on notes* (Alt+0) puts the note name on each note, and *Color: Track* at the bottom colours notes by track.

**Windows and dialogs**
- FX chain, Media Explorer and other lists are dark, with blue selection.
- Dialogs (routing, preferences, render) stay light, as in Default 6 and 7: on Windows REAPER cannot recolour their native labels, so a dark dialog would show black labels on a dark background.

**Master**
- The master has its own Studio strip in the mixer and its own Studio panel among the tracks.
- Its background is slightly lighter and its strip is blue.

**Transport**
- Buttons are on the left and the time sits in a dark box in the centre.
- Selection, automation, tempo, time signature and rate are on the right.
- On narrow windows the time moves next to the buttons and the selection hides.

**Scaling and other layouts**
- Every Studio layout also has a 150% and a 200% version for HiDPI screens. REAPER switches to them by itself under Preferences › General › Advanced UI/system tweaks › Scale UI elements; tested at 150% and 200%.
- Default 7's layouts A, B and C stay available for tracks and the mixer.
- To pick one, right-click the track panel or mixer, then Layout.
- The master and the transport always use the Studio layout.

## Installation

### Automatic (Windows)

1. Close any theme dialogs in REAPER.
2. Run **`install.cmd`**. It needs no admin rights and only copies files:
   - `orOS Studio.ReaperThemeZip` goes to `%APPDATA%\REAPER\ColorThemes\`.
   - The four actions go to `%APPDATA%\REAPER\Scripts\orOS Studio\`.
3. In REAPER, choose **Options › Themes › orOS Studio**.
4. Load the actions; see below.

### Automatic (macOS and Linux)

1. Open a terminal in this folder.
2. Run **`sh install.sh`**. It needs no sudo and only copies files:
   - On macOS it installs to `~/Library/Application Support/REAPER`.
   - On Linux it installs to `~/.config/REAPER`.
   - For a portable REAPER, give the folder: `sh install.sh "/path/to/REAPER"`.
3. In REAPER, choose **Options › Themes › orOS Studio**.
4. Load the actions; see below.

### Manual (any system, portable REAPER)

1. In REAPER, open **Options › Show REAPER resource path in explorer/finder**.
2. Copy `orOS Studio.ReaperThemeZip` into the `ColorThemes` folder.
3. Copy the four `.lua` files from `Scripts` into `Scripts/orOS Studio` (create the folder).
4. Choose **Options › Themes › orOS Studio**.

To make it the default theme, keep it selected. REAPER remembers the last theme you chose.

### Loading the actions (once)

1. Open **Actions › Show action list…**.
2. Click **New action… › Load ReaScript…**.
3. Pick the four files in `Scripts/orOS Studio`.

They then appear in the list as `Script: orOS Studio - …`. You can give them a shortcut (**Add…**) or a toolbar button.

## Actions

The first three actions work on the selected tracks. With no tracks selected, they work on every track. Each one is a single undo step. *Auto colour new tracks* is a switch that runs in the background.

| Action | What it does |
|---|---|
| **orOS Studio - colour tracks** | Gives tracks orOS Studio's eight track colours (`#e06c75 #ecc75f #87cf3e #4fc4cf #6d4aff #e09ecf #f28c5a #9aa4b0`) by position: track 1 the first, track 2 the second and so on, so every track has its own colour and neighbours never match, inside folders too. Also sets Studio's track height (84 px, multiplied by REAPER's UI scale). Items then take the track colour, as clips do in Studio. |
| **orOS Studio - restore track heights** | Puts back the track heights that *colour tracks* changed. REAPER's Ctrl+Z undoes the colours but not track heights, so *colour tracks* keeps each track's previous height in REAPER's own settings (by track, outside the undo history), and it still works after Ctrl+Z. Tracks it never changed are left alone. |
| **orOS Studio - auto colour new tracks** | A switch: run it once to turn it on (its toolbar button lights), again to turn it off. While on, every new track without a colour gets its Studio colour, the same one *colour tracks* would give it: tracks you add, tracks made when you drag or insert audio or MIDI files, tracks from templates. Existing tracks, tracks you have coloured and track heights are left alone. When you switch it off, REAPER asks whether to terminate the running script: choose *Terminate instances* (tick *Remember my answer* to skip the question next time). To have it on all the time, add it to REAPER's startup (see below). |
| **orOS Studio - Studio layout on tracks** | Clears the layout a project saved for its tracks, so they follow the theme's default «Studio» layout. Use it on old projects whose tracks were set to layout A, B or C. |

### Auto colour on every start

REAPER runs `Scripts/__startup.lua` when it opens. To start *auto colour new tracks* with REAPER, add these lines to that file (create it if it does not exist):

```lua
-- BEGIN orOS Studio auto colour
do local f = reaper.GetResourcePath() .. "/Scripts/orOS Studio/orOS Studio - auto colour new tracks.lua"; if reaper.file_exists(f) then reaper.Main_OnCommand(reaper.AddRemoveReaScript(true, 0, f, true), 0) end end
-- END orOS Studio auto colour
```

## Notes on older projects

- **Layout:** tracks without a layout of their own open in the Studio layout straight away. Tracks with layout A, B or C keep it until you run *Studio layout on tracks*.
- **Track height:** each project saves its own track heights, so old projects keep theirs. *Colour tracks* sets Studio's height, and *restore track heights* puts the old ones back.
- **Track panel width:** the width of the track panel in the arrange view is a REAPER setting, not part of the theme. Drag the divider to change it.
- **Item tinting:** how strongly items take the track colour is set in REAPER's Preferences (Appearance › Media item), not in the theme.

## Uninstall

1. Choose another theme in **Options › Themes**.
2. Delete `ColorThemes/orOS Studio.ReaperThemeZip` and the `Scripts/orOS Studio` folder.
3. In the action list, select the four actions and click **Delete**.

## Building from source

The `source` folder holds everything needed to rebuild the theme from REAPER's own Default 7.0 theme.

```
python3 source/build_theme.py "<REAPER>/ColorThemes/Default_7.0.ReaperThemeZip" "orOS Studio.ReaperThemeZip"
```

The build needs Python 3.10+, Pillow, NumPy and `rsvg-convert` (librsvg). Button labels use Inter ExtraBold (SIL OFL), or DejaVu Sans Bold when Inter is missing. Both font paths are set at the top of `studio_art.py`.

| File | Contents |
|---|---|
| `build_theme.py` | Copies Default 7, sets the palette, injects the layouts and writes the zip |
| `studio_toolbar.py` | Redraws the main toolbar icons as Studio buttons (needs `rsvg-convert`) |
| `studio_art.py` | Redraws buttons, faders, knobs, badges and transport icons, keeping WALTER's layout pixels |
| `studio_tcp.walter` | Track panel and master track panel |
| `studio_mcp.walter` | Mixer strip and master strip |
| `studio_trans.walter` | Transport bar |

## Credits and licence

- **Base:** REAPER Default 7.0 theme © Cockos Incorporated, LGPL v2 or later. The theme itself (`orOS Studio.ReaperThemeZip`) is a modified Default 7 and is therefore also under the **GNU LGPL v2.1 or later** (`licenses/LGPL-2.1.txt`). Its source is in `source`.
- **Actions and build tools** (`Scripts`, `source/*.py`, `source/*.walter`): **MIT** (`licenses/MIT.txt`), © 2026 Christos Koulaxizis.
- **Design:** orOS Studio, part of [orOS](https://useoros.online) by Christos Koulaxizis ([koulaxizis.gr](https://koulaxizis.gr)).
- Built with the help of Claude (Anthropic).
- REAPER is a trademark of Cockos Incorporated. This theme is not made or endorsed by Cockos.

## Changelog

- **2.3.0 (2026-12-07):**
  - *Colour tracks*: every track gets its own colour, by position. Before, folder children took the folder's colour, so a project inside one folder came out in a single colour.
  - New action *auto colour new tracks*: colours new tracks, including tracks from imported files.
  - MIDI editor like Studio's piano roll: keys, row shading, faint white grid, panel-grey ruler. Resize grips in the accent colour. Dialogs checked: they stay light (see *Windows and dialogs*).
- **2.2.0 (2026-12-07):** from the first test on a real project (all other steps passed, no dropouts).
  - Meters in Studio's colours.
  - New action *restore track heights*, because Ctrl+Z does not undo track heights.
- **2.1.0 (2026-12-07):**
  - Main toolbar icons as orOS Studio buttons.
  - Fixed: at 150% and 200%, REAPER switched to Default's A layout; the Studio layouts now apply at every scale.
  - Track panel rows show only when they fit whole.
  - *Colour tracks* scales the track height with REAPER's UI scale.
- **2.0.1 (2026-12-07):** `install.sh` for macOS and Linux; README notes on the master and transport layouts. The theme file is unchanged.
- **2.0.0 (2026-12-07):**
  - Renamed from «NULL Studio» to «orOS Studio».
  - New: Studio transport.
  - New action: *Studio layout on tracks*.
  - New: `install.cmd`, this README and the licences.
- **1.5.2:** Studio master strip and master panel; 84 px mixer strips; visible track colour strip.
- **1.5.1:** Button contrast to WCAG AA.
- **1.5.0:** Studio layout for the track panel and mixer.
- **1.4.0:** A / IO / FX-power buttons; orange mute indicators.
- **1.3.0:** Studio transport icons and R for record arm.
- **1.2.0:** Flat buttons, faders and knobs.
- **1.1.0:** Teal accent becomes blue.
- **1.0.0:** orOS Studio palette.
