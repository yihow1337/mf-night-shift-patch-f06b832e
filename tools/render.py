#!/usr/bin/env python3
"""Deterministic renderer for the Night Shift Operator mission patch.

Run locally with Pillow installed:  python3 tools/render.py
Writes entry.png (1024x1024) beside the repo root and a gitignored
preview_300.png for thumbnail checks.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
SS = 2                      # supersample factor
W = 1024 * SS
CX = CY = W // 2

FONT_DIR = "/usr/share/fonts/truetype/sand-box/google"
BEBAS = os.path.join(FONT_DIR, "Bebas Neue", "BebasNeue-Regular.ttf")
STAAT = os.path.join(FONT_DIR, "Staatliches", "Staatliches-Regular.ttf")
ANTON = os.path.join(FONT_DIR, "Anton", "Anton-Regular.ttf")

# Palette (mid-century screen-print, warm, high contrast)
GROUND   = (13, 16, 32)      # near-black indigo (corners)
RIM      = (26, 37, 82)      # navy rim band
RIM_DK   = (18, 26, 60)
FIELD    = (30, 47, 100)     # inner field
FIELD_DK = (16, 26, 62)
AMBER    = (240, 176, 55)    # warm gold
AMBER_DK = (196, 132, 32)
CREAM    = (244, 236, 214)
TEAL     = (74, 214, 206)    # tech accent (eyes)
TEAL_DK  = (26, 120, 120)
INK      = (12, 15, 28)      # dark outline / owl body dark
OWL      = (233, 216, 176)   # owl face/belly cream-tan
OWL_DK   = (18, 23, 46)      # owl body (near-black navy silhouette)


def font(path, size):
    return ImageFont.truetype(path, size)


# ----------------------------------------------------------------------------
# Curved text
# ----------------------------------------------------------------------------
def draw_arc_text(base, text, radius, center_angle, fnt, fill,
                  letter_spacing=0.0, flip=False):
    """Draw text along a circular arc.

    center_angle in degrees (0 = +x / 3 o'clock, 90 = down / 6 o'clock in
    image coords). flip=True puts glyph tops toward the centre (used for the
    bottom arc so the text is not upside down).
    """
    draw = ImageDraw.Draw(base)
    # measure each glyph
    widths = []
    for ch in text:
        if ch == " ":
            w = fnt.getbbox("n")[2] * 0.6
        else:
            bb = fnt.getbbox(ch)
            w = bb[2] - bb[0]
        widths.append(w + letter_spacing)
    total = sum(widths)
    # angular span of whole string
    total_ang = total / radius  # radians
    # start so the string is centred on center_angle
    ca = math.radians(center_angle)
    if not flip:
        # top arc: letters go clockwise as we move right -> increasing angle
        ang = ca - total_ang / 2
        direction = 1
    else:
        ang = ca + total_ang / 2
        direction = -1

    for ch, w in zip(text, widths):
        step = w / radius
        glyph_ang = ang + direction * step / 2
        # position on the circle
        px = CX + radius * math.cos(glyph_ang)
        py = CY + radius * math.sin(glyph_ang)
        if ch != " ":
            # render glyph to its own transparent tile
            bb = fnt.getbbox(ch)
            gw = bb[2] - bb[0]
            gh = bb[3] - bb[1]
            pad = 8 * SS
            tile = Image.new("RGBA", (gw + 2 * pad, gh + 2 * pad), (0, 0, 0, 0))
            td = ImageDraw.Draw(tile)
            td.text((pad - bb[0], pad - bb[1]), ch, font=fnt, fill=fill)
            # rotation: glyph "up" should point outward (top) or inward (bottom)
            if not flip:
                rot = -math.degrees(glyph_ang) - 90
            else:
                rot = -math.degrees(glyph_ang) + 90
            tile = tile.rotate(rot, resample=Image.BICUBIC, expand=True)
            base.alpha_composite(tile, (int(px - tile.width / 2),
                                        int(py - tile.height / 2)))
        ang += direction * step


# ----------------------------------------------------------------------------
# Shapes
# ----------------------------------------------------------------------------
def ring(draw, cx, cy, r_out, r_in, fill):
    draw.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=fill)


def crescent(size, r, fill, offset):
    """Return RGBA crescent image of given disc radius r; offset shifts the
    subtracted disc to the right to carve the crescent."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size // 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=fill)
    cut = Image.new("L", (size, size), 0)
    dc = ImageDraw.Draw(cut)
    dc.ellipse([c - r + offset, c - r - int(r * 0.08),
                c + r + offset, c + r - int(r * 0.08)], fill=255)
    # erase where cut
    base = img.split()[3]
    base = Image.eval(base, lambda a: a)
    arr = img.load()
    cutl = cut.load()
    for y in range(size):
        for x in range(size):
            if cutl[x, y]:
                arr[x, y] = (0, 0, 0, 0)
    return img


def star(draw, cx, cy, r, fill, points=4, inner=0.4, rot=0):
    pts = []
    for i in range(points * 2):
        ang = rot + i * math.pi / points
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


# ----------------------------------------------------------------------------
# Build
# ----------------------------------------------------------------------------
def build():
    img = Image.new("RGBA", (W, W), GROUND + (255,))
    draw = ImageDraw.Draw(img)

    R_OUT = int(472 * SS)      # patch outer
    R_STITCH = int(452 * SS)   # amber stitch ring
    R_RIM_IN = int(372 * SS)   # inner edge of navy rim band
    R_FIELD = int(360 * SS)    # inner field

    # patch base disc (amber merrowed edge)
    ring(draw, CX, CY, R_OUT, 0, AMBER_DK)
    ring(draw, CX, CY, R_STITCH + int(10 * SS), 0, AMBER)
    # navy rim band
    ring(draw, CX, CY, R_STITCH, 0, RIM)
    # inner amber hairline
    ring(draw, CX, CY, R_RIM_IN + int(6 * SS), 0, AMBER)
    # inner field
    ring(draw, CX, CY, R_FIELD, 0, FIELD)

    # subtle darker lower field for depth (flat two-tone)
    # (kept flat; screen-print look)

    # --- moon behind owl (bold halo crescent) ---
    moon_size = int(680 * SS)
    MOON = (243, 194, 92)
    mo = crescent(moon_size, int(300 * SS), MOON, int(188 * SS))
    img.alpha_composite(mo, (CX - moon_size // 2 - int(40 * SS),
                             CY - moon_size // 2 - int(28 * SS)))

    # --- stars ---
    draw = ImageDraw.Draw(img)
    for (sx, sy, sr) in [(-250, -160, 15), (-200, 40, 10), (240, 180, 12),
                         (-120, -250, 9), (280, -120, 11)]:
        star(draw, CX + int(sx * SS), CY + int(sy * SS), int(sr * SS),
             CREAM, points=4, inner=0.36, rot=math.radians(20))

    # --- small retro ringed planet (upper right, balances the moon) ---
    draw_saturn(img, CX + int(236 * SS), CY - int(150 * SS), int(40 * SS))

    # --- owl ---
    draw_owl(img)

    # --- banner ---
    draw_banner(img)

    # --- rim text ---
    big = font(BEBAS, int(70 * SS))
    draw_arc_text(img, "NIGHT  SHIFT  OPERATOR", R_STITCH - int(44 * SS),
                  -90, big, CREAM, letter_spacing=int(3 * SS))
    draw_arc_text(img, "AUTONOMOUS · ALWAYS ON", R_STITCH - int(44 * SS),
                  90, big, CREAM, letter_spacing=int(3 * SS), flip=True)

    # side separator stars in the rim band
    d2 = ImageDraw.Draw(img)
    for ang in (0, 180):
        rx = CX + (R_STITCH - int(44 * SS)) * math.cos(math.radians(ang))
        ry = CY + (R_STITCH - int(44 * SS)) * math.sin(math.radians(ang))
        star(d2, rx, ry, int(16 * SS), AMBER, points=4, inner=0.4,
             rot=math.radians(45))

    return img


def draw_saturn(img, cx, cy, r):
    draw = ImageDraw.Draw(img)
    s = SS
    # ring (behind) as a thin tilted ellipse outline
    ring_w = int(r * 2.3)
    ring_h = int(r * 0.7)
    tile = Image.new("RGBA", (ring_w + 20 * s, ring_h + 20 * s), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([10 * s, 10 * s, 10 * s + ring_w, 10 * s + ring_h],
               outline=CREAM, width=int(7 * s))
    tile = tile.rotate(22, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(tile, (cx - tile.width // 2, cy - tile.height // 2))
    # planet body over the back half of the ring
    draw = ImageDraw.Draw(img)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TEAL)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CREAM, width=int(5 * s))
    # re-draw front of ring arc over planet for crossover
    tile2 = Image.new("RGBA", (ring_w + 20 * s, ring_h + 20 * s), (0, 0, 0, 0))
    t2 = ImageDraw.Draw(tile2)
    t2.arc([10 * s, 10 * s, 10 * s + ring_w, 10 * s + ring_h],
           start=0, end=180, fill=CREAM, width=int(7 * s))
    tile2 = tile2.rotate(22, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(tile2, (cx - tile2.width // 2, cy - tile2.height // 2))


def draw_owl(img):
    draw = ImageDraw.Draw(img)
    ox, oy = CX, CY + int(10 * SS)

    def S(v):
        return int(v * SS)

    # ear tufts (triangles) -- drawn first behind head
    tuft_fill = INK
    draw.polygon([(ox - S(118), oy - S(150)), (ox - S(150), oy - S(248)),
                  (ox - S(60), oy - S(188))], fill=tuft_fill)
    draw.polygon([(ox + S(118), oy - S(150)), (ox + S(150), oy - S(248)),
                  (ox + S(60), oy - S(188))], fill=tuft_fill)

    # body: rounded shield shape (dark outline via slightly larger shape)
    def body_shape(expand):
        w = S(200) + expand
        top = oy - S(190) - expand
        bot = oy + S(205) + expand
        left = ox - w
        right = ox + w
        # rounded top ellipse + tapered bottom
        return (left, top, right, bot)

    # outline
    l, t, r, b = body_shape(S(10))
    draw.rounded_rectangle([l, t, r, b], radius=S(200), fill=INK)
    # body fill
    l, t, r, b = body_shape(0)
    draw.rounded_rectangle([l, t, r, b], radius=S(195), fill=OWL_DK)

    # belly / face plate (cream) big rounded shape
    bl = ox - S(150)
    bt = oy - S(150)
    br = ox + S(150)
    bb = oy + S(190)
    draw.rounded_rectangle([bl, bt, br, bb], radius=S(150), fill=OWL)

    # facial disc divider -- two brow arcs meeting at beak
    # draw a subtle feather split down belly
    draw.line([(ox, oy + S(30)), (ox, oy + S(180))], fill=AMBER_DK, width=S(5))

    # chevron belly feathers
    for i, yy in enumerate(range(S(60), S(170), S(34))):
        wch = S(120) - i * S(16)
        draw.line([(ox - wch, oy + yy - S(14)), (ox, oy + yy),
                   (ox + wch, oy + yy - S(14))], fill=AMBER_DK, width=S(5),
                  joint="curve")

    # eyes: big discs with teal power-symbol rings
    eye_dx = S(74)
    eye_y = oy - S(58)
    eye_r = S(66)
    for sx in (-1, 1):
        ex = ox + sx * eye_dx
        # outer dark disc
        draw.ellipse([ex - eye_r, eye_y - eye_r, ex + eye_r, eye_y + eye_r],
                     fill=INK)
        # amber rim
        draw.ellipse([ex - eye_r, eye_y - eye_r, ex + eye_r, eye_y + eye_r],
                     outline=AMBER, width=S(6))
        # teal power ring
        pr = S(40)
        draw.arc([ex - pr, eye_y - pr, ex + pr, eye_y + pr],
                 start=-60, end=240, fill=TEAL, width=S(10))
        # power bar
        draw.line([(ex, eye_y - pr - S(6)), (ex, eye_y - S(6))],
                  fill=TEAL, width=S(10))
        # glow dot centre
        draw.ellipse([ex - S(8), eye_y - S(8), ex + S(8), eye_y + S(8)],
                     fill=CREAM)

    # beak (amber diamond)
    by = oy + S(6)
    draw.polygon([(ox, by + S(46)), (ox - S(26), by), (ox, by - S(14)),
                  (ox + S(26), by)], fill=AMBER)
    draw.polygon([(ox, by + S(46)), (ox - S(26), by), (ox, by - S(14)),
                  (ox + S(26), by)], outline=AMBER_DK, width=S(3))

    # feet gripping perch bar
    bar_y = oy + S(210)
    draw.rounded_rectangle([ox - S(130), bar_y, ox + S(130), bar_y + S(22)],
                           radius=S(10), fill=INK)
    for sx in (-1, 1):
        fx = ox + sx * S(60)
        draw.line([(fx, oy + S(188)), (fx, bar_y)], fill=AMBER_DK, width=S(16))


def draw_banner(img):
    draw = ImageDraw.Draw(img)
    by = CY + int(258 * SS)
    bw = int(210 * SS)
    bh = int(78 * SS)
    # ribbon body
    draw.polygon([(CX - bw, by), (CX + bw, by), (CX + bw, by + bh),
                  (CX - bw, by + bh)], fill=AMBER)
    draw.polygon([(CX - bw, by), (CX + bw, by), (CX + bw, by + bh),
                  (CX - bw, by + bh)], outline=AMBER_DK, width=int(5 * SS))
    # tails
    for sx in (-1, 1):
        x0 = CX + sx * bw
        draw.polygon([(x0, by + int(6 * SS)), (x0 + sx * int(44 * SS), by - int(6 * SS)),
                      (x0 + sx * int(44 * SS), by + bh + int(6 * SS)),
                      (x0, by + bh - int(6 * SS))], fill=AMBER_DK)
    # text
    f = font(STAAT, int(52 * SS))
    txt = "OP-2400"
    bb = f.getbbox(txt)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    draw.text((CX - tw / 2 - bb[0], by + bh / 2 - th / 2 - bb[1]), txt,
              font=f, fill=INK)


def main():
    img = build()
    out = img.resize((1024, 1024), Image.LANCZOS).convert("RGB")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out.save(os.path.join(root, "entry.png"), "PNG", optimize=True)
    out.resize((300, 300), Image.LANCZOS).save(
        os.path.join(root, "preview_300.png"), "PNG")
    print("wrote entry.png and preview_300.png")


if __name__ == "__main__":
    main()
