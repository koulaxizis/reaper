"""Flat, orOS-Studio-style replacements for some REAPER Default 7.0 images (orOS Studio colours 1.2.0).

Redraws, at every DPI folder and at the image's own size:
  - M / S / FX track buttons (3 frames: normal, hover, pressed), Studio's .ms look:
    6 px radius, 1 px border #3a3a3f on #1b1b1b, bold dim letter; on = #c64600 (M), #e5a50a (S), accent (FX);
  - volume / pan thumbs: Studio's .ru-knob (light grey gradient, dark centre line) or a flat round thumb;
  - knob stacks: flat dark disc with a white pointer, -135° .. +135°.
WALTER marker pixels (pure magenta / yellow) are kept exactly where they are.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
if not os.path.exists(FONT):
    FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SS = 4  # supersampling
BG, BORDER, DIM, TEXT, ACCENT = (27, 27, 27), (92, 92, 100), (168, 168, 172), (255, 255, 255), (53, 132, 228)
# 1.5.1 contrast: white text sits on ACCENT_FILL (4.8:1), inactive ink is FAINT (4.9:1 on BG)
ACCENT_FILL, FAINT = (28, 113, 216), (136, 136, 142)
HOVER = (98, 160, 234)
ON = {"M": ((198, 70, 0), (255, 255, 255)), "S": ((229, 165, 10), (17, 17, 17)), "FX": (ACCENT_FILL, (255, 255, 255))}
MARK = {(255, 0, 255), (255, 255, 0)}


def _markers(im):
    px = im.load()
    return [(x, y, px[x, y]) for x in range(im.size[0]) for y in range(im.size[1])
            if px[x, y][3] == 255 and px[x, y][:3] in MARK]


def _put_markers(im, marks):
    px = im.load()
    for x, y, c in marks:
        px[x, y] = c


def _button(size, label, state, frame):
    """One button frame. state: off, on, empty, dis. frame: 0 normal, 1 hover, 2 pressed."""
    w, h = size
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    pad = max(1, round(w * 0.06)) * SS
    r = round(min(w, h) * 0.3) * SS
    if state == "on":
        fill, ink = ON[label]
        edge = fill
    elif state == "dis":
        fill, ink, edge = (42, 42, 46), FAINT, BORDER
    elif state == "empty":
        fill, ink, edge = BG, FAINT, BORDER
    else:
        fill, ink, edge = BG, DIM, BORDER
    if frame == 1:
        edge = HOVER if state != "on" else tuple(min(255, c + 30) for c in fill)
    if frame == 2:
        fill = tuple(min(255, c + 18) for c in fill)
    d.rounded_rectangle([pad, pad, w * SS - pad - 1, h * SS - pad - 1], radius=r, fill=fill + (255,),
                        outline=edge + (255,), width=max(1, round(SS * w / 20)))
    fs = round(h * (0.5 if len(label) == 1 else 0.42)) * SS
    font = ImageFont.truetype(FONT, fs)
    bb = d.textbbox((0, 0), label, font=font)
    d.text(((w * SS - (bb[2] - bb[0])) / 2 - bb[0], (h * SS - (bb[3] - bb[1])) / 2 - bb[1]), label, font=font,
           fill=ink + (255,))
    if state == "dis":
        y = h * SS // 2
        d.line([w * SS * 0.25, y, w * SS * 0.75, y], fill=ink + (255,), width=SS)
    return big.resize((w, h), Image.LANCZOS)


def redraw_button(path, label, state, base):
    """base: True for the plain state image (frames start at 0,0), False for an _ol overlay (1 px inset)."""
    im = Image.open(path).convert("RGBA")
    marks = _markers(im)
    W, H = im.size
    if base:
        fw, fh, ox, oy = W // 3, H, 0, 0
    else:
        fw = (W - 2) // 3
        fh = fw  # square frames, as the base images
        ox, oy = 1, 1
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for i in range(3):
        out.alpha_composite(_button((fw, fh), label, state, i), (ox + i * fw, oy))
    _put_markers(out, marks)
    out.save(path)


def _bbox(im, marks):
    m = {(x, y) for x, y, _ in marks}
    px = im.load()
    pts = [(x, y) for x in range(im.size[0]) for y in range(im.size[1]) if px[x, y][3] > 60 and (x, y) not in m]
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def redraw_thumb(path, round_=False, horizontal=False):
    im = Image.open(path).convert("RGBA")
    marks = _markers(im)
    bb = _bbox(im, marks)
    if not bb:
        return
    x0, y0, x1, y1 = bb
    w, h = x1 - x0, y1 - y0
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    if round_:
        s = min(w, h) * SS
        ox, oy = (w * SS - s) / 2, (h * SS - s) / 2
        d.ellipse([ox + SS, oy + SS, ox + s - SS - 1, oy + s - SS - 1], fill=(230, 230, 230, 255),
                  outline=(169, 169, 169, 255), width=SS)
    else:
        # vertical gradient #e6e6e6 -> #a9a9a9 inside a rounded rectangle, dark centre line
        grad = Image.new("RGBA", (w * SS, h * SS))
        gd = ImageDraw.Draw(grad)
        for yy in range(h * SS):
            t = yy / max(1, h * SS - 1)
            c = tuple(round(230 + (169 - 230) * t) for _ in range(3))
            gd.line([0, yy, w * SS, yy], fill=c + (255,))
        mask = Image.new("L", (w * SS, h * SS), 0)
        ImageDraw.Draw(mask).rounded_rectangle([SS, SS, w * SS - SS - 1, h * SS - SS - 1],
                                               radius=round(min(w, h) * 0.25) * SS, fill=255)
        big.paste(grad, (0, 0), mask)
        if horizontal:
            x = w * SS // 2
            d.line([x, h * SS * 0.2, x, h * SS * 0.8], fill=(51, 51, 51, 255), width=max(SS, round(SS * w / 12)))
        else:
            y = h * SS // 2
            d.line([w * SS * 0.18, y, w * SS * 0.82, y], fill=(51, 51, 51, 255), width=max(SS, round(SS * h / 14)))
    small = big.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(small, (x0, y0))
    _put_markers(out, marks)
    out.save(path)


def redraw_knob_stack(path):
    im = Image.open(path).convert("RGBA")
    W, H = im.size
    n = H // W
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for i in range(n):
        big = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        m = round(W * 0.12) * SS
        d.ellipse([m, m, W * SS - m - 1, W * SS - m - 1], fill=(42, 42, 46, 255), outline=(74, 74, 82, 255),
                  width=max(SS, round(SS * W / 20)))
        a = math.radians(-135 + 270 * i / max(1, n - 1))
        c = W * SS / 2
        rr = c - m - SS * 1.5
        d.line([c + math.sin(a) * rr * 0.25, c - math.cos(a) * rr * 0.25, c + math.sin(a) * rr, c - math.cos(a) * rr],
               fill=(255, 255, 255, 255), width=max(SS, round(SS * W / 12)))
        out.alpha_composite(big.resize((W, W), Image.LANCZOS), (0, i * W))
    out.save(path)


BUTTONS = [  # file, label, state, base image?
    ("track_mute_on", "M", "on", True), ("track_mute_off_ol", "M", "off", False),
    ("track_solo_on", "S", "on", True), ("track_solo_off_ol", "S", "off", False),
    ("track_fx_norm_ol", "FX", "on", False), ("track_fx_empty_ol", "FX", "empty", False),
    ("track_fx_dis_ol", "FX", "dis", False),
]
THUMBS = [("mcp_volthumb", False, False), ("gen_volthumb_vert", False, False), ("gen_volthumb_horz", False, True),
          ("tcp_volthumb", True, False), ("tcp_panthumb", False, True), ("mcp_panthumb", False, True),
          ("gen_panthumb_horz", False, True)]
KNOBS = ["tcp_vol_knob_stack", "tcp_pan_knob_stack", "tcp_wid_knob_stack", "tcp_send_knob_stack",
         "mcp_send_knob_stack", "tcp_fxparm_knob_stack", "mcp_fxparm_knob_stack", "envcp_knob_stack"]


def apply(folder):
    done = 0
    for sub in ("", "150", "200"):
        base = os.path.join(folder, sub)
        for name, label, state, is_base in BUTTONS:
            p = os.path.join(base, name + ".png")
            if os.path.exists(p):
                redraw_button(p, label, state, is_base)
                done += 1
        for name, rnd, horiz in THUMBS:
            p = os.path.join(base, name + ".png")
            if os.path.exists(p):
                redraw_thumb(p, rnd, horiz)
                done += 1
        for name in KNOBS:
            p = os.path.join(base, name + ".png")
            if os.path.exists(p):
                redraw_knob_stack(p)
                done += 1
    return done


# ---- 1.3.0: transport and record-arm in Studio's .tbtn look -------------------------------------------------

REC = (224, 27, 36)


def _icon(d, kind, box, ink):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    s = min(w, h)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    u = s * 0.18
    if kind == "play":
        d.polygon([(cx - u * 0.9, cy - u * 1.1), (cx - u * 0.9, cy + u * 1.1), (cx + u * 1.2, cy)], fill=ink)
    elif kind == "stop":
        d.rectangle([cx - u, cy - u, cx + u, cy + u], fill=ink)
    elif kind == "record":
        d.ellipse([cx - u * 1.05, cy - u * 1.05, cx + u * 1.05, cy + u * 1.05], fill=ink)
    elif kind == "pause":
        d.rectangle([cx - u, cy - u * 1.05, cx - u * 0.3, cy + u * 1.05], fill=ink)
        d.rectangle([cx + u * 0.3, cy - u * 1.05, cx + u, cy + u * 1.05], fill=ink)
    elif kind == "repeat":
        r = u * 1.15
        wdt = max(2, s * 0.07)
        d.arc([cx - r, cy - r, cx + r, cy + r], 200, 520, fill=ink, width=round(wdt))
        a = math.radians(160)
        tx, ty = cx + r * math.cos(a), cy + r * math.sin(a)
        d.polygon([(tx - u * 0.55, ty - u * 0.1), (tx + u * 0.45, ty - u * 0.1), (tx, ty + u * 0.6)], fill=ink)
    elif kind in ("home", "previous"):
        d.rectangle([cx - u * 1.2, cy - u, cx - u * 0.85, cy + u], fill=ink) if kind == "home" else None
        d.polygon([(cx + u, cy - u), (cx + u, cy + u), (cx - u * 0.6, cy)], fill=ink)
        if kind == "previous":
            d.polygon([(cx, cy - u), (cx, cy + u), (cx - u * 1.6, cy)], fill=ink)
    elif kind in ("end", "next"):
        d.rectangle([cx + u * 0.85, cy - u, cx + u * 1.2, cy + u], fill=ink) if kind == "end" else None
        d.polygon([(cx - u, cy - u), (cx - u, cy + u), (cx + u * 0.6, cy)], fill=ink)
        if kind == "next":
            d.polygon([(cx, cy - u), (cx, cy + u), (cx + u * 1.6, cy)], fill=ink)
    elif kind == "R":
        font = ImageFont.truetype(FONT, round(s * 0.5))
        bb = d.textbbox((0, 0), "R", font=font)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), "R", font=font, fill=ink)


def _content(im, marks):
    """Columns/rows at the edges that hold markers are layout data: keep them out of the drawing."""
    W, H = im.size
    mx = {x for x, _, _ in marks}
    my = {y for _, y, _ in marks}
    x0 = 1 if 0 in mx else 0
    x1 = W - 1 if (W - 1) in mx else W
    y0 = 0
    y1 = H
    while y1 - 1 in my and y1 - y0 > 4:
        y1 -= 1
    while y0 in my and y1 - y0 > 4 and any(x not in (0, W - 1) for x, y, _ in marks if y == y0):
        y0 += 1
    return x0, y0, x1, y1


def redraw_tbtn(path, kind, on, clear_overlay=None):
    im = Image.open(path).convert("RGBA")
    marks = _markers(im)
    x0, y0, x1, y1 = _content(im, marks)
    fw = (x1 - x0) // 3
    fh = y1 - y0
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for i in range(3):
        big = Image.new("RGBA", (fw * SS, fh * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        if on:
            fill = REC if kind in ("record", "R") else ACCENT_FILL
            ink = (255, 255, 255)
            edge = fill
        else:
            fill, edge = BG, BORDER
            ink = REC if kind == "record" else (DIM if kind == "R" else TEXT)
        if i == 1:
            edge = HOVER if not on else tuple(min(255, c + 30) for c in fill)
        if i == 2:
            fill = tuple(min(255, c + 18) for c in fill)
        pad = SS
        if kind == "R":
            pad = max(SS, round((min(fw, fh) * 0.12)) * SS)
        d.rounded_rectangle([pad, pad, fw * SS - pad - 1, fh * SS - pad - 1], radius=round(min(fw, fh) * (0.3 if kind == "R" else 0.22)) * SS,
                            fill=fill + (255,), outline=edge + (255,), width=max(1, round(SS * min(fw, fh) / 24)))
        _icon(d, kind, (0, 0, fw * SS, fh * SS), ink + (255,))
        out.alpha_composite(big.resize((fw, fh), Image.LANCZOS), (x0 + i * fw, y0))
    _put_markers(out, marks)
    out.save(path)
    if clear_overlay and os.path.exists(clear_overlay):
        ov = Image.open(clear_overlay).convert("RGBA")
        blank = Image.new("RGBA", ov.size, (0, 0, 0, 0))
        _put_markers(blank, _markers(ov))
        blank.save(clear_overlay)


TRANSPORT = [("transport_play", "play", False), ("transport_play_on", "play", True),
             ("transport_play_sync", "play", False), ("transport_play_sync_on", "play", True),
             ("transport_stop", "stop", False), ("transport_pause", "pause", False), ("transport_pause_on", "pause", True),
             ("transport_record", "record", False), ("transport_record_on", "record", True),
             ("transport_repeat_off", "repeat", False), ("transport_repeat_on", "repeat", True),
             ("transport_home", "home", False), ("transport_end", "end", False),
             ("transport_previous", "previous", False), ("transport_next", "next", False)]
RECARM = [("track_recarm_off", "R", False), ("track_recarm_on", "R", True)]


def _real(path):
    return os.path.exists(path) and min(Image.open(path).size) > 12


def apply_transport(folder):
    done = 0
    for sub in ("", "150", "200"):
        base = os.path.join(folder, sub)
        for name, kind, on in TRANSPORT + RECARM:
            b, o = os.path.join(base, name + ".png"), os.path.join(base, name + "_ol.png")
            if _real(b):
                redraw_tbtn(b, kind, on, clear_overlay=o)
                done += 1
            elif _real(o):
                redraw_tbtn(o, kind, on)
                done += 1
    return done


# ---- 1.4.0: automation (A), routing (IO), FX power, mute indicators -------------------------------------------

def _text_icon(d, label, box, ink):
    x0, y0, x1, y1 = box
    s = min(x1 - x0, y1 - y0)
    font = ImageFont.truetype(FONT, round(s * (0.5 if len(label) == 1 else 0.42)))
    bb = d.textbbox((0, 0), label, font=font)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), label, font=font, fill=ink)


def _power(d, box, ink):
    x0, y0, x1, y1 = box
    s = min(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = s * 0.22
    w = max(2, round(s * 0.08))
    d.arc([cx - r, cy - r, cx + r, cy + r], 300, 600, fill=ink, width=w)
    d.line([cx, cy - r * 1.25, cx, cy - r * 0.1], fill=ink, width=w)


def redraw_badge(path, label, style, clear_overlay=None):
    """style: off | outline | fill:<r,g,b> | dim. label: text, or 'power'."""
    im = Image.open(path).convert("RGBA")
    marks = _markers(im)
    x0, y0, x1, y1 = _content(im, marks)
    fw, fh = (x1 - x0) // 3, y1 - y0
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for i in range(3):
        big = Image.new("RGBA", (fw * SS, fh * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        if style.startswith("fill:"):
            fill = tuple(int(v) for v in style[5:].split(","))
            ink = (17, 17, 17) if sum(fill) > 450 else (255, 255, 255)
            edge = fill
        elif style == "outline":
            fill, edge, ink = BG, ACCENT, ACCENT
        elif style == "dim":
            fill, edge, ink = (42, 42, 46), BORDER, FAINT
        else:
            fill, edge, ink = BG, BORDER, DIM
        if i == 1:
            edge = HOVER
        if i == 2:
            fill = tuple(min(255, c + 18) for c in fill)
        side = min(fw, fh)
        bx0 = (fw - side) / 2 if label in ("A", "power") else 0
        bw = side if label in ("A", "power") else fw
        d.rounded_rectangle([bx0 * SS + SS, SS, (bx0 + bw) * SS - SS - 1, fh * SS - SS - 1],
                            radius=round(side * 0.28) * SS, fill=fill + (255,), outline=edge + (255,),
                            width=max(1, round(SS * side / 22)))
        ibox = (bx0 * SS, 0, (bx0 + bw) * SS, fh * SS)
        if label == "power":
            _power(d, ibox, ink + (255,))
        else:
            _text_icon(d, label, ibox, ink + (255,))
        out.alpha_composite(big.resize((fw, fh), Image.LANCZOS), (x0 + i * fw, y0))
    _put_markers(out, marks)
    out.save(path)
    if clear_overlay and os.path.exists(clear_overlay):
        ov = Image.open(clear_overlay).convert("RGBA")
        blank = Image.new("RGBA", ov.size, (0, 0, 0, 0))
        _put_markers(blank, _markers(ov))
        blank.save(clear_overlay)


def hue_to(path, rgb, lo=280, hi=345):
    """Pink indicator pixels (hue lo..hi) take the colour rgb, keeping their brightness and alpha."""
    im = Image.open(path).convert("RGBA")
    px = im.load()
    import colorsys
    th, _, _ = colorsys.rgb_to_hsv(*[c / 255 for c in rgb])
    ch = False
    for x in range(im.size[0]):
        for y in range(im.size[1]):
            r, g, b, a = px[x, y]
            if a == 0 or (r, g, b) in MARK:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s > 0.3 and (lo / 360 <= h <= hi / 360 or h < 15 / 360):
                nr, ng, nb = colorsys.hsv_to_rgb(th, max(s, 0.8), v)
                px[x, y] = (round(nr * 255), round(ng * 255), round(nb * 255), a)
                ch = True
    if ch:
        im.save(path)
    return ch


ORANGE, AMBER = "198,70,0", "229,165,10"
BADGES = []
for p in ("mcp", "track"):
    BADGES += [(f"{p}_env", "A", "off"), (f"{p}_env_read", "A", "outline"), (f"{p}_env_preview", "A", "outline"),
               (f"{p}_env_touch", "A", "fill:" + AMBER), (f"{p}_env_latch", "A", "fill:" + AMBER),
               (f"{p}_env_write", "A", "fill:224,27,36")]
    for io in ("io", "io_r", "io_s", "io_s_r"):
        BADGES += [(f"{p}_{io}", "IO", "off" if io == "io" else "outline"), (f"{p}_{io}_dis", "IO", "dim")]
for o in ("h", "v"):
    BADGES += [(f"track_fxon_{o}", "power", "outline"), (f"track_fxoff_{o}", "power", "dim"),
               (f"track_fxempty_{o}", "power", "off")]
INDICATORS = ["meter_mute", "meter_foldermute", "meter_automute", "tcp_infoblock_mute", "tcp_infoblock_foldermute",
              "tcp_infoblock_automute"]


def apply_badges(folder):
    done = 0
    for sub in ("", "150", "200"):
        base = os.path.join(folder, sub)
        for name, label, style in BADGES:
            b, o = os.path.join(base, name + ".png"), os.path.join(base, name + "_ol.png")
            if _real(b):
                redraw_badge(b, label, style, clear_overlay=o)
                done += 1
            elif _real(o):
                redraw_badge(o, label, style)
                done += 1
        for name in INDICATORS:
            p = os.path.join(base, name + ".png")
            if os.path.exists(p) and hue_to(p, (198, 70, 0)):
                done += 1
    return done


# ---- 1.5.0: Studio's slider track for the horizontal TCP volume -------------------------------------------------

def redraw_track_line(path):
    """Clear the fader background (markers kept) and draw Studio's thin rounded slider track across it."""
    im = Image.open(path).convert("RGBA")
    marks = _markers(im)
    mx = {x for x, _, _ in marks if x == 0}
    my = {y for _, y, _ in marks if y == 0}
    W, H = im.size
    x0 = 1 if mx else 0
    y0 = 1 if my else 0
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    big = Image.new("RGBA", ((W - x0) * SS, (H - y0) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    t = max(2, round((H - y0) * 0.14)) * SS
    cy = (H - y0) * SS / 2
    d.rounded_rectangle([0, cy - t / 2, (W - x0) * SS - 1, cy + t / 2], radius=t / 2, fill=(74, 74, 82, 255))
    out.alpha_composite(big.resize((W - x0, H - y0), Image.LANCZOS), (x0, y0))
    _put_markers(out, marks)
    out.save(path)


def apply_layout_art(folder):
    done = 0
    for sub in ("", "150", "200"):
        p = os.path.join(folder, sub, "tcp_volbg.png")
        if os.path.exists(p):
            redraw_track_line(p)
            done += 1
    return done


# ---- 2.1.1: meters in orOS Studio's colours (green #33d17a → yellow #f6d32d, clip in Studio red) --------------

METER_MAP = {
    (0, 114, 254): (51, 209, 122), (0, 115, 255): (51, 209, 122),   # lit low (peak)
    (42, 99, 168): (36, 140, 82),                                   # lit low (RMS)
    (254, 64, 0): (246, 211, 45), (255, 245, 0): (246, 211, 45),    # lit mid
    (254, 0, 76): (224, 27, 36), (255, 248, 66): (224, 27, 36),     # lit top / clip
    (64, 40, 32): (58, 52, 30), (82, 42, 35): (58, 52, 30),         # unlit mid
    (110, 50, 68): (70, 36, 38), (110, 108, 50): (70, 36, 38),      # unlit top
}


def recolour_meter_strip(path):
    """meter_strip_* are colour maps (4-pixel groups), so swap exact colours only."""
    im = Image.open(path).convert("RGBA")
    px = im.load()
    n = 0
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b, a = px[x, y]
            new = METER_MAP.get((r, g, b))
            if new:
                px[x, y] = new + (a,)
                n += 1
    im.save(path)
    return n > 0


def apply_meters(folder):
    done = 0
    for sub in ("", "150", "200"):
        for name in ("meter_strip_v", "meter_strip_h", "meter_strip_v_rms", "meter_strip_h_rms"):
            p = os.path.join(folder, sub, name + ".png")
            if os.path.exists(p) and recolour_meter_strip(p):
                done += 1
    return done
