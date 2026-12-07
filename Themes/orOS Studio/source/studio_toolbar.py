#!/usr/bin/env python3
"""orOS Studio theme: main toolbar icons in orOS Studio's look (2.1.0, 2026-12-07).

Every toolbar_*.png of REAPER's Default 7 (at 100/150/200 %) is redrawn as an orOS Studio «.tbtn»:
a rounded button with a 1 px border on Studio's dark background and a line icon (24-unit grid,
round 2-unit strokes). The icons are orOS Studio's own (studio/studio.js ICON set, MIT) where Studio
has one; the rest are drawn in the same line style. Each image keeps REAPER's three frames
(normal, hover, pressed); a frame that Default 7 draws as highlighted is drawn as Studio's «on» button.
Rendering needs rsvg-convert (librsvg).
"""
import io
import os
import subprocess

from PIL import Image, ImageDraw

BG, BORDER, TEXT, DIM = (27, 27, 27), (92, 92, 100), (255, 255, 255), (168, 168, 172)
ACCENT, ACCENT_FILL, HOVER = (53, 132, 228), (28, 113, 216), (98, 160, 234)
SS = 4

# Studio's own icons (orOS studio/studio.js ICON) ...
STUDIO = {
    "undo": '<path d="M9 14L4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>',
    "redo": '<path d="M15 14l5-5-5-5"/><path d="M20 9H9a5 5 0 0 0 0 10h3"/>',
    "import": '<path d="M12 3v12M7 10l5 5 5-5"/><path d="M5 21h14"/>',
    "dock": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 13h18"/>',
    "piano": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M8 4v16M12 4v16M16 4v16"/>'
             '<path d="M6.5 4h3v8h-3zM14.5 4h3v8h-3z" fill="currentColor"/>',
    "cursor": '<path d="M5 3l14 8-6 2-3 6z"/>',
    "list": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "notes": '<path d="M4 7h7M9 12h9M6 17h6"/>',
}
# ... and new ones in the same line style.
OWN = {
    "file": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6"/><path d="M12 7.5v.01" stroke-width="2.6"/>',
    "revert": '<path d="M4 12a8 8 0 1 0 2.4-5.7L4 8.5"/><path d="M4 4v4.5h4.5"/>',
    "metro": '<path d="M8 21l3-17h2l3 17z"/><path d="M12 15l5-7"/><path d="M6.5 17h11"/>',
    "env": '<path d="M3 17l5-6 4 3 5-8 4 4"/><circle cx="8" cy="11" r="1.4" fill="currentColor"/>'
           '<circle cx="17" cy="6" r="1.4" fill="currentColor"/>',
    "filter": '<path d="M4 5h16l-6 7.5V18l-4 2v-7.5z"/>',
    "grid": '<path d="M6 4v16M12 4v16M18 4v16" stroke-dasharray="2.2 2.6"/>',
    "group": '<rect x="3.5" y="3.5" width="11" height="11" rx="2"/><rect x="9.5" y="9.5" width="11" height="11" rx="2"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7.5a4 4 0 0 1 8 0V11"/>',
    "itemsel": '<rect x="3" y="7" width="12" height="10" rx="2"/><path d="M13 12l8 4.5-3.5 1-1.8 3.5z"/>',
    "tracksel": '<path d="M3 6h12M3 12h12M3 18h12"/><path d="M16 9l5 3-5 3z" fill="currentColor"/>',
    "notation": '<path d="M9 18V6l11-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
    "step": '<path d="M3 19h4v-4h4v-4h4V7h4V3"/>',
    "quant": '<path d="M20 3v18"/><path d="M4 7h12M8 12h8M6 17h10"/>',
    "magnet": '<path d="M6 4v8a6 6 0 0 0 12 0V4"/><path d="M6 8h3.5M14.5 8H18"/>',
    "relsnap": '<path d="M5 5v6a5 5 0 0 0 10 0V5"/><path d="M5 8h3M12 8h3"/><path d="M18 14h4M20 12l2 2-2 2"/>',
    "replace": '<path d="M7 3L3 7l4 4"/><path d="M3 7h14"/><path d="M17 13l4 4-4 4"/><path d="M21 17H7"/>',
    "ripple_off": '<rect x="3" y="8" width="8" height="8" rx="1.5"/><rect x="13" y="8" width="8" height="8" rx="1.5"/>',
    "ripple_one": '<rect x="3" y="8" width="8" height="8" rx="1.5"/><path d="M14 12h7M18 9l3 3-3 3"/>',
    "ripple_all": '<rect x="3" y="3.5" width="6" height="5" rx="1"/><rect x="3" y="9.5" width="6" height="5" rx="1"/>'
                  '<rect x="3" y="15.5" width="6" height="5" rx="1"/><path d="M12 12h9M18 9l3 3-3 3"/>',
    "xfade": '<path d="M3 19L21 5M3 5l18 14"/>',
    "marquee": '<rect x="3.5" y="5.5" width="17" height="13" rx="2" stroke-dasharray="3 2.4"/>',
    "razor": '<rect x="3.5" y="7" width="17" height="10" rx="2" stroke-dasharray="3 2.4"/><path d="M15 3L9 21"/>',
}
ICONS = {**STUDIO, **OWN}

# REAPER toolbar image (without .png) -> icon (None: an empty button)
MAP = {
    "toolbar_blank": None,
    "toolbar_new": "file", "toolbar_load": "folder", "toolbar_save": "import", "toolbar_projprop": "info",
    "toolbar_undo": "undo", "toolbar_redo": "redo", "toolbar_revert": "revert",
    "toolbar_metro_off": "metro", "toolbar_metro_on": "metro",
    "toolbar_dock_off": "dock", "toolbar_dock_on": "dock",
    "toolbar_envitem_off": "env", "toolbar_envitem_on": "env",
    "toolbar_filter_off": "filter", "toolbar_filter_on": "filter",
    "toolbar_grid_off": "grid", "toolbar_grid_on": "grid",
    "toolbar_group_off": "group", "toolbar_group_on": "group",
    "toolbar_lock_off": "lock", "toolbar_lock_on": "lock",
    "toolbar_midi_itemsel_off": "itemsel", "toolbar_midi_itemsel_on": "itemsel",
    "toolbar_midi_tracksel_off": "tracksel", "toolbar_midi_tracksel_on": "tracksel",
    "toolbar_midi_mode_event_list": "list", "toolbar_midi_mode_musical_notation": "notation",
    "toolbar_midi_mode_named_notes": "notes", "toolbar_midi_mode_piano_roll": "piano",
    "toolbar_midi_step": "step",
    "toolbar_quant_off": "quant", "toolbar_quant_on": "quant",
    "toolbar_relsnap_off": "relsnap", "toolbar_relsnap_on": "relsnap",
    "toolbar_snap_off": "magnet", "toolbar_snap_on": "magnet",
    "toolbar_replacemode": "replace",
    "toolbar_ripple_off": "ripple_off", "toolbar_ripple_one": "ripple_one", "toolbar_ripple_all": "ripple_all",
    "toolbar_xfade_off": "xfade", "toolbar_xfade_on": "xfade",
}


def _glyph(name, px, ink):
    """Render one icon at px×px in ink colour (RGBA)."""
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#{0:02x}{1:02x}{2:02x}" '
           'color="#{0:02x}{1:02x}{2:02x}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
           .format(*ink) + ICONS[name].replace('"currentColor"', '"#{:02x}{:02x}{:02x}"'.format(*ink)) + '</svg>')
    png = subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px)], input=svg.encode(), capture_output=True,
                         check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


def _highlighted(frame):
    """Default 7 draws an 'on' frame with an opaque tinted background."""
    w, h = frame.size
    a = [frame.getpixel((x, y))[3] for x, y in ((3, h // 2), (w - 4, h // 2), (w // 2, 3), (w // 2, h - 4))]
    return min(a) > 200


def _frame(size, icon, state):
    """state: normal | hover | pressed | on | on_hover | on_pressed"""
    w, h = size
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    on = state.startswith("on")
    fill, edge, ink = (ACCENT_FILL, ACCENT_FILL, TEXT) if on else (BG, BORDER, TEXT)
    if state in ("hover", "on_hover"):
        edge = HOVER
    if state == "pressed":
        fill, edge, ink = (45, 45, 50), ACCENT, ACCENT
    if state == "on_pressed":
        fill = tuple(min(255, c + 18) for c in fill)
    pad = max(1, round(min(w, h) * 0.06)) * SS
    d.rounded_rectangle([pad, pad, w * SS - pad - 1, h * SS - pad - 1], radius=round(min(w, h) * 0.24) * SS,
                        fill=fill + (255,), outline=edge + (255,), width=max(1, round(min(w, h) / 30)) * SS)
    out = big.resize((w, h), Image.LANCZOS)
    if icon:
        g = round(min(w, h) * 0.56)
        out.alpha_composite(_glyph(icon, g, ink), ((w - g) // 2, (h - g) // 2))
    return out


def redraw(path, icon):
    src = Image.open(path).convert("RGBA")
    W, H = src.size
    fw = W // 3
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    blank = icon is None
    for i in range(3):
        fr = src.crop((i * fw, 0, (i + 1) * fw, H))
        if blank:
            state = ("normal", "hover", "on")[i]
        elif _highlighted(fr):
            state = ("on", "on_hover", "on_pressed")[i]
        else:
            state = ("normal", "hover", "pressed")[i]
        out.alpha_composite(_frame((fw, H), icon, state), (i * fw, 0))
    out.save(path)


# Main-toolbar icons that REAPER takes from Data/toolbar_icons; the theme folder overrides them by name.
EXTRA = {
    "toolbar_marquee_cursor_selection_off": ("marquee", False), "toolbar_marquee_cursor_selection_on": ("marquee", True),
    "toolbar_razor_off": ("razor", False), "toolbar_razor_on": ("razor", True),
}


def make(path, icon, on, frame_px):
    out = Image.new("RGBA", (frame_px * 3, frame_px), (0, 0, 0, 0))
    states = ("on", "on_hover", "pressed") if on else ("normal", "hover", "pressed")
    for i, st in enumerate(states):
        out.alpha_composite(_frame((frame_px, frame_px), icon, st), (i * frame_px, 0))
    out.save(path)


def apply_toolbar(folder):
    done = 0
    for sub, px in (("", 30), ("150", 45), ("200", 60)):
        if os.path.isdir(os.path.join(folder, sub)):
            for name, (icon, on) in EXTRA.items():
                make(os.path.join(folder, sub, name + ".png"), icon, on, px)
                done += 1
    for sub in ("", "150", "200"):
        for name, icon in MAP.items():
            p = os.path.join(folder, sub, name + ".png")
            if os.path.exists(p):
                redraw(p, icon)
                done += 1
    return done


if __name__ == "__main__":
    import sys
    print(apply_toolbar(sys.argv[1]))
