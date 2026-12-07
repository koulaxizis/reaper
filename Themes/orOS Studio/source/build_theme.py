#!/usr/bin/env python3
"""orOS Studio theme for REAPER 2.3.0 (2026-12-07): the look of orOS Studio, built on REAPER's Default 7.0 theme.
Usage: python3 build_theme.py <Default_7.0.ReaperThemeZip> <out.ReaperThemeZip>
Copies the Default 7.0 theme (Cockos, LGPL v2 or later), sets orOS Studio's palette (.ReaperTheme colours and the
colour defaults of rtconfig's define_parameter lines), redraws buttons, faders, knobs and badges (studio_art.py) and
adds Studio layouts for the track panel, mixer, master and transport (studio_*.walter). Default 7's layouts A/B/C stay.

Changelog
  2.3.0 (2026-12-07) MIDI editor like Studio's piano roll (keys #ededed/#26262a, row shading, key separators, panel
        ruler, beat lines a little brighter); resize grip in the accent colour. Dialogs stay light like
        Default 6/7, since REAPER cannot recolour native Windows labels.
  2.2.0 (2026-12-07) Meters in Studio's colours: green #33d17a, yellow #f6d32d, clip red #e01b24 (meter_strip_* colour
        maps were the Default teal recoloured to blue). Found in the real-project test.
  2.1.0 (2026-12-07) Main toolbar icons as orOS Studio buttons (studio_toolbar.py): Studio's line icons, dark
        button with border, blue «on» state; 43 images at 100/150/200 %.
        Fix: at 150 % and 200 % REAPER switched tracks, mixer and master to Default's A layout (layout_dpi_translate);
        the default and «Studio» now translate to 150%_Studio / 200%_Studio, and the master has Studio layouts too. Track panel rows show only when they fit whole.
  2.0.0 (2026-12-07) Renamed «NULL Studio» → «orOS Studio» (theme, image folder, scripts); Studio transport
        layout (studio_trans.walter): buttons left, time centred in a dark box, tempo/signature/rate right.
  1.5.2 (2026-12-07) Master strip and master track panel in the Studio layout; mixer strips 84 px so names fit;
        track colour strip now visible (panel background declared after it, WALTER draws it underneath).
  1.5.1 (2026-12-07) Button contrast: borders #5c5c64, inactive labels #88888e (4.9:1), white labels on
        blue #1c71d8 (4.8:1) instead of #3584e4 (3.8:1); master panels slightly lighter (#323237).
  1.5.0 (2026-12-07) Track panel and mixer strip in Studio's layout (studio_tcp/mcp.walter): new default layouts «Studio»;
                     Default 7's A/B/C stay selectable.
  1.4.0 (2026-12-07) Automation «A», routing «IO» and FX power buttons flat; mute indicators in Studio orange.
  1.3.0 (2026-12-07) Transport and record-arm buttons in Studio's .tbtn look (R for record arm).
  1.2.0 (2026-12-07) Flat M/S/FX buttons, fader and pan thumbs, knob stacks in Studio's look (studio_art.py);
                     light waveforms on coloured items.
  1.1.0 (2026-12-07) Teal accent in 344 images → Studio blue (#3584e4); colour maps left alone.
  1.0.0 (2026-12-07) Palette: 97 .ReaperTheme colours + 7 panel colours.
"""
import os, re, shutil, sys, zipfile

import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
NAME = "orOS Studio"
FOLDER = "orOS_Studio"
# orOS Studio tokens (studio/studio.css)
BG, BGD, PANEL, BORDER = "#1b1b1b", "#232225", "#2a2a2e", "#3a3a3f"
TEXT, DIM, FAINT = "#ffffff", "#a8a8ac", "#6e6e74"
ACCENT, ACCENT2, SELBG = "#3584e4", "#62a0ea", "#26303f"
REC, GREEN, GREEN2, YELLOW = "#e01b24", "#33d17a", "#2ec27e", "#f6d32d"
COLOURS = {
    "col_main_bg2": BGD, "col_main_text2": DIM, "col_main_textshadow": BG, "col_main_3dhl": BORDER, "col_main_3dsh": BG,
    "col_transport_editbk": BG, "col_toolbar_text": DIM, "col_toolbar_text_on": ACCENT, "col_toolbar_frame": BORDER,
    "toolbararmed_color": REC,
    "genlist_bg": BG, "genlist_fg": TEXT, "genlist_grid": PANEL, "genlist_selbg": ACCENT, "genlist_selfg": TEXT,
    "genlist_seliabg": BORDER, "genlist_seliafg": TEXT, "genlist_hilite": ACCENT2,
    "col_tcp_text": TEXT, "col_tcp_textsel": TEXT, "col_seltrack": ACCENT, "tcplocked_color": PANEL,
    "col_tracklistbg": BG, "col_mixerbg": BG, "col_arrangebg": BG, "arrange_vgrid": PANEL,
    "col_tl_fg": DIM, "col_tl_fg2": FAINT, "col_tl_bg": BGD, "col_tl_bgsel": ACCENT2,
    "col_trans_bg": BGD, "col_trans_fg": TEXT,
    "col_mi_label": TEXT, "col_mi_label_sel": TEXT, "col_mi_bg": BORDER, "col_mi_bg2": BORDER,
    "col_tr1_itembgsel": "#4a4a52", "col_tr2_itembgsel": "#4a4a52", "col_tr1_peaks": "#d0d0d4", "col_tr2_peaks": "#c8c8cc",
    "col_tr1_bg": "#202022", "col_tr2_bg": BG, "selcol_tr1_bg": SELBG, "selcol_tr2_bg": "#232c3a",
    "col_tr1_divline": PANEL, "col_tr2_divline": PANEL, "col_cursor": TEXT,
    "col_vutop": YELLOW, "col_vumid": GREEN, "col_vubot": GREEN2, "col_vuclip": REC, "col_vuintcol": BG, "col_vuind1": BG,
    # MIDI editor like Studio's piano roll (2.3.0): natural rows = bg, sharp rows = text 7% on bg, keys #ededed/#26262a
    "midi_trackbg1": BG, "midi_trackbg2": "#2c2c2c", "midi_trackbg_outer1": "#151515", "midi_trackbg_outer2": "#1f1f1f",
    "midioct": BORDER, "midi_inline_trackbg1": BG, "midi_inline_trackbg2": "#2c2c2c", "midioct_inline": BORDER,
    "midi_rulerbg": PANEL, "midi_rulerfg": DIM, "midi_leftbg": PANEL,
    "midi_pkey1": "#ededed", "midi_pkey2": "#26262a", "midi_pkey3": "#c2c2c2",
    "midi_grid1": TEXT, "midi_grid2": TEXT, "midi_grid3": TEXT,
    "midi_ccbut": BORDER, "midi_ccbut_text": DIM, "midi_ccbut_arrow": DIM,
    # dialogs stay light like Default 6/7: on Windows REAPER cannot recolour native labels, so dark dialogs leave
    # black labels on a dark background (checked on screen in the routing window). Lists inside them are dark (genlist_*).
    "col_main_resize2": ACCENT, "midi_selpitch1": SELBG, "midi_selpitch2": "#2a364a",
    "midi_endpt": ACCENT, "midi_editcurs": ACCENT, "midi_ofsnsel": ACCENT,
    "midieditorlist_bg": BG, "midieditorlist_fg": TEXT, "midieditorlist_grid": PANEL, "midieditorlist_selbg": ACCENT,
    "midieditorlist_selfg": TEXT, "midieditorlist_seliabg": BORDER, "midieditorlist_seliafg": TEXT,
    "midieditorlist_bg2": BGD, "midieditorlist_fg2": DIM, "midieditorlist_selbg2": BORDER, "midieditorlist_selfg2": TEXT,
    "docker_shadow": BG, "docker_selface": PANEL, "docker_unselface": BG, "docker_text": DIM, "docker_text_sel": TEXT,
    "docker_bg": BGD, "windowtab_bg": BGD,
    "mcp_fx_normal": PANEL, "mcp_fxparm_normal": PANEL, "mcp_sends_levels": SELBG,
    "tcp_list_scrollbar": BORDER, "tcp_list_scrollbar_mouseover": ACCENT,
    "mcp_list_scrollbar": BORDER, "mcp_list_scrollbar_mouseover": ACCENT,
    "region_edge": ACCENT2, "marker_edge": REC, "pinned_track_gap": BG,
}
PARAMS = {  # rtconfig define_parameter defaults (R G B)
    "tcpBgCol": (42, 42, 46), "masterTcpBgCol": (50, 50, 55), "envcpBgCol": (35, 34, 37),
    "mcpBgCol": (42, 42, 46), "masterMcpBgCol": (50, 50, 55), "transBgCol": (35, 34, 37), "transStatusCol": (27, 27, 27),
}


# Raw values: blend modes that are not plain colours. MIDI grid blend = 0x20000 | alpha << 8,
# alpha 0..255; Default 7's light/dark line scheme kept, beats a little brighter (checked on screen).
RAW = {
    "midi_griddm1": 0x20000 | (22 << 8), "midi_griddm2": 0x20000 | (40 << 8), "midi_griddm3": 0x20000 | (22 << 8),
}


def bgr(hexcol):
    r, g, b = int(hexcol[1:3], 16), int(hexcol[3:5], 16), int(hexcol[5:7], 16)
    return r | (g << 8) | (b << 16)


tmp = os.path.join(os.path.dirname(OUT) or ".", "build-tmp")
shutil.rmtree(tmp, ignore_errors=True)
with zipfile.ZipFile(SRC) as z:
    z.extractall(tmp)
os.rename(os.path.join(tmp, "Default_7.0_unpacked"), os.path.join(tmp, FOLDER))
theme_in = os.path.join(tmp, "Default_7.0_unpacked.ReaperTheme")
lines, seen = [], set()
for l in open(theme_in, encoding="utf-8", newline="").read().splitlines():
    k, sep, v = l.partition("=")
    if sep and k in COLOURS:
        l = f"{k}={bgr(COLOURS[k])}"; seen.add(k)
    elif sep and k in RAW:
        l = f"{k}={RAW[k]}"; seen.add(k)
    elif k == "ui_img":
        l = f"ui_img={FOLDER}"
    lines.append(l)
missing = (set(COLOURS) | set(RAW)) - seen
assert not missing, missing
os.remove(theme_in)
open(os.path.join(tmp, NAME + ".ReaperTheme"), "w", encoding="utf-8", newline="\r\n").write("\n".join(lines) + "\n")

rt = os.path.join(tmp, FOLDER, "rtconfig.txt")
txt = open(rt, encoding="utf-8", newline="").read()
for base, rgb in PARAMS.items():
    for ch, val in zip("RGB", rgb):
        pat = re.compile(rf"^(define_parameter\s+{base}{ch}\s+'[^']*'\s+)(\d+)", re.M)
        txt, n = pat.subn(rf"\g<1>{val}", txt)
        assert n == 1, (base, ch, n)
studio_tcp = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "studio_tcp.walter"), encoding="utf-8").read()
anchor = "drawTcp A 1\r\nLayout \"A\"" if "\r\n" in txt else "drawTcp A 1\nLayout \"A\""
assert txt.count(anchor) == 1, "TCP anchor"
eol = "\r\n" if "\r\n" in txt else "\n"
layouts = eol.join(['Layout "Studio"', "drawStudioTcp 1", "endLayout", "", 'Layout "150%_Studio" "150"',
                    "drawStudioTcp 1.5", "endLayout", "", 'Layout "200%_Studio" "200"', "drawStudioTcp 2", "endLayout", "", ""])
txt = txt.replace(anchor, studio_tcp.replace("\n", eol) + eol + "drawStudioTcp 1" + eol + layouts + 'Layout "A"', 1)
studio_mcp = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "studio_mcp.walter"), encoding="utf-8").read()
anchor = "drawMcp A 1" + eol + 'Layout "A"'
assert txt.count(anchor) == 1, "MCP anchor"
layouts = eol.join(['Layout "Studio"', "drawStudioMcp 1", "endLayout", "", 'Layout "150%_Studio" "150"',
                    "drawStudioMcp 1.5", "endLayout", "", 'Layout "200%_Studio" "200"', "drawStudioMcp 2", "endLayout", "", ""])
txt = txt.replace(anchor, studio_mcp.replace("\n", eol) + eol + "drawStudioMcp 1" + eol + layouts + 'Layout "A"', 1)
for macro, call in (("drawMasterMcp", "drawStudioMasterMcp"), ("drawMasterTcp", "drawStudioMasterTcp")):
    for sc in ("1", "1.5", "2"):
        a = f"{macro} {sc}" + eol + "endLayout"
        assert txt.count(a) == 1, a
        txt = txt.replace(a, f"{call} {sc}" + eol + "endLayout", 1)
    a = f"{macro} 1" + eol + 'Layout "A"'
    assert txt.count(a) == 1, a
    mlay = eol.join(['Layout "Studio"', f"{call} 1", "endLayout", "", 'Layout "150%_Studio" "150"', f"{call} 1.5",
                     "endLayout", "", 'Layout "200%_Studio" "200"', f"{call} 2", "endLayout", "", ""])
    txt = txt.replace(a, f"{call} 1" + eol + mlay + 'Layout "A"', 1)
studio_trans = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "studio_trans.walter"), encoding="utf-8").read()
anchor = "drawTrans 1" + eol + 'Layout "A"'
assert txt.count(anchor) == 1, "transport anchor"
layouts = eol.join(['Layout "Studio"', "drawStudioTrans 1", "endLayout", "", 'Layout "150%_Studio" "150"',
                    "drawStudioTrans 1.5", "endLayout", "", 'Layout "200%_Studio" "200"', "drawStudioTrans 2", "endLayout", "", ""])
txt = txt.replace(anchor, studio_trans.replace("\n", eol) + eol + "drawStudioTrans 1" + eol + layouts + 'Layout "A"', 1)
# HiDPI: with no layout chosen REAPER translates '' to 150%_A / 200%_A; send it (and «Studio») to the Studio layouts.
for a, b in (("'' \t\t\t1.34 \t'150%_A'", "'' \t\t\t1.34 \t'150%_Studio'"),
             ("'' \t\t\t1.74 \t'200%_A'", "'' \t\t\t1.74 \t'200%_Studio'")):
    a2, b2 = "layout_dpi_translate \t" + a, "layout_dpi_translate \t" + b
    assert txt.count(a2) == 1, a2
    txt = txt.replace(a2, b2, 1)
studio_dpi = eol.join(["", "; -- orOS Studio layouts", "layout_dpi_translate \t'Studio' \t1.34 \t'150%_Studio'",
                       "layout_dpi_translate \t'150%_Studio' \t1.34 \t'200%_Studio'",
                       "layout_dpi_translate \t'Studio' \t1.74 \t'200%_Studio'",
                       "layout_dpi_translate \t'150%_Studio' \t1.74 \t'200%_Studio'", ""])
anchor = "; -- no layout chosen, dpi_translate as A"
assert txt.count(anchor) == 1, anchor
txt = txt.replace(anchor, studio_dpi + eol + "; -- no layout chosen: Studio (orOS Studio theme)", 1)
txt = txt.replace("; LICENSE: LGPL v2 or later", "; Modified for «orOS Studio» (palette, images, Studio layouts), 2026-12-07.\n; LICENSE: LGPL v2 or later", 1)
open(rt, "w", encoding="utf-8", newline="").write(txt)

ACCENT_HUE = 213.0  # hue of #3584e4


def recolour(path):
    im = Image.open(path)
    mode = im.mode
    a = np.asarray(im.convert("RGBA")).astype(np.float64) / 255
    rgb, al = a[..., :3], a[..., 3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn
    m = d > 1e-6
    sd = np.where(m, d, 1)
    rc, gc, bc = [(mx - rgb[..., i]) / sd for i in range(3)]
    h = np.where(mx == rgb[..., 0], bc - gc, np.where(mx == rgb[..., 1], 2 + rc - bc, 4 + gc - rc))
    h = (h / 6) % 1 * 360
    s = np.where(mx > 0, d / np.where(mx > 0, mx, 1), 0)
    sel = m & (h > 145) & (h < 195) & (s > 0.35) & (mx > 0.3) & (al > 0.05)
    if sel.sum() <= 3:
        return False
    hh = np.where(sel, ACCENT_HUE, h) / 60
    v = mx
    c = v * s
    x = c * (1 - np.abs(hh % 2 - 1))
    z = np.zeros_like(c)
    k = np.floor(hh).astype(int) % 6
    kk = k[..., None]
    out = np.select([kk == 0, kk == 1, kk == 2, kk == 3, kk == 4, kk == 5],
                    [np.stack([c, x, z], -1), np.stack([x, c, z], -1), np.stack([z, c, x], -1),
                     np.stack([z, x, c], -1), np.stack([x, z, c], -1), np.stack([c, z, x], -1)])
    out = out + (v - c)[..., None]
    rgb2 = np.where(sel[..., None], out, rgb)
    res = np.concatenate([rgb2, al[..., None]], -1)
    Image.fromarray((res * 255 + 0.5).astype(np.uint8), "RGBA").convert(mode if mode in ("RGBA", "RGB") else "RGBA").save(path)
    return True


changed = 0
for root, _, files in os.walk(os.path.join(tmp, FOLDER)):
    for f in files:
        if f.lower().endswith(".png") and "colormap" not in f.lower():
            changed += recolour(os.path.join(root, f))
print("recoloured images:", changed)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_art  # noqa: E402
import studio_toolbar
print("toolbar icons:", studio_toolbar.apply_toolbar(os.path.join(tmp, FOLDER)))
print("redrawn images:", studio_art.apply(os.path.join(tmp, FOLDER)) + studio_art.apply_transport(os.path.join(tmp, FOLDER))
      + studio_art.apply_badges(os.path.join(tmp, FOLDER)) + studio_art.apply_layout_art(os.path.join(tmp, FOLDER))
      + studio_art.apply_meters(os.path.join(tmp, FOLDER)))

if os.path.exists(OUT):
    os.remove(OUT)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(tmp):
        for f in files:
            p = os.path.join(root, f)
            z.write(p, os.path.relpath(p, tmp))
shutil.rmtree(tmp)
print(OUT, os.path.getsize(OUT) // 1024, "KB;", len(COLOURS), "colours,", len(PARAMS), "panel colours")
