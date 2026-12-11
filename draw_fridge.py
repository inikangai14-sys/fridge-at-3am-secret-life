#!/usr/bin/env python3
"""Draw fridge.png fresh for "One Image: The Fridge at 3 A.M." (revision 2).

Deterministic Pillow/numpy generator, drawn at 2x and downscaled to
1024x1024. Run on the builder's machine only; the shipped entrypoint
main.py stays standard-library only and copies the finished PNG.

Revision 2 answers the jury: the missing slice is now a real wedge --
the pink top is a pac-man shape, two layered cut faces meet at a
recessed centre edge, and the plate in front of them is EMPTY (fork +
big crumbs) so the gap reads at 300px. The cake combs its frosting
over the cut like a failing comb-over. The fridge gets a real frame,
the clock is whole and bigger, the top shelf has a small action, and
the milk carton leans in with pupils locked sideways on the cake.
"""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersampling factor
W = 1024 * S


def P(x, y):
    return (x * S, y * S)


def pts(seq):
    return [P(x, y) for x, y in seq]


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], **kw)


def rrect(d, x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle([P(x0, y0), P(x1, y1)], radius=r * S, **kw)


def line(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=int(width * S), joint="curve")


def arc_pts(cx, cy, rx, ry, a0, a1, step=3):
    n = max(2, int(abs(a1 - a0) / abs(step)) + 1)
    out = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        out.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
    return out


def bez(p0, p1, p2, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        out.append((x, y))
    return out


def background():
    """Warm bulb glow over a dark blue fridge interior, no banding."""
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    bx, by = 512 * S, 105 * S
    dist = np.sqrt((xx - bx) ** 2 + (yy - by) ** 2) / (760 * S)
    glow = np.clip(1.0 - dist, 0, 1) ** 1.7
    vert = (yy / W)[:, :, None]
    dark = np.array([16, 24, 40], np.float32)
    mid = np.array([44, 58, 82], np.float32)
    warm = np.array([255, 214, 150], np.float32)
    img = dark[None, None, :] * (1 - vert) + mid[None, None, :] * vert
    img = img * (1 - 0.78 * glow[:, :, None]) + warm[None, None, :] * (
        0.78 * glow[:, :, None])
    # vignette
    cx, cy = 512 * S, 500 * S
    vd = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (780 * S)
    img *= (1 - 0.42 * np.clip(vd - 0.45, 0, 1) ** 2)[:, :, None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def shadow(base, cx, cy, rx, ry, alpha=110):
    lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ellipse(d, cx, cy, rx, ry, fill=(4, 8, 18, alpha))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7 * S)))


def shade(base, polygon, left, right):
    """Horizontal gradient clipped to a polygon (cake side shading)."""
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon(pts(polygon), fill=255)
    grad = np.zeros((W, W, 4), np.uint8)
    xs = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
    lo = np.array(left[:3], np.float32)[None, None, :]
    hi = np.array(right[:3], np.float32)[None, None, :]
    grad[:, :, :3] = np.broadcast_to(
        (lo * (1 - xs) + hi * xs).astype(np.uint8), (W, W, 3))
    grad[:, :, 3] = 255
    base.paste(Image.fromarray(grad, "RGBA"), (0, 0), mask)


INK = (24, 28, 40, 255)


def eyes(d, cx, cy, gap, r, look=0.45, up=-0.1):
    for sgn in (-1, 1):
        ex = cx + sgn * gap
        ellipse(d, ex, cy, r, r * 1.12, fill=(255, 255, 255, 255),
                outline=INK, width=3 * S)
        px, py = ex + look * r, cy + up * r
        ellipse(d, px, py, r * 0.42, r * 0.42, fill=INK)
        ellipse(d, px - r * 0.14, py - r * 0.16, r * 0.13, r * 0.13,
                fill=(255, 255, 255, 255))


def smile(d, cx, cy, r, width=4):
    d.arc([P(cx - r, cy - r * 0.7), P(cx + r, cy + r * 0.7)],
          start=15, end=165, fill=INK, width=int(width * S))


def shelf(d, y):
    rrect(d, 78, y, 946, y + 9, 4, fill=(150, 175, 200, 255))
    line(d, [(84, y + 2), (940, y + 2)], (225, 240, 255, 200), 2)
    for bx in (120, 880):                       # shelf brackets
        d.polygon(pts([(bx, y + 9), (bx + 26, y + 9), (bx, y + 34)]),
                  fill=(90, 112, 140, 255))


def cut_face(d, top_a, top_b, bot_b, bot_a, sponge, cream):
    """One layered cut face of the cake (sponge bands + cream lines)."""
    d.polygon(pts([top_a, top_b, bot_b, bot_a]), fill=sponge,
              outline=(120, 74, 40, 255), width=3 * S)

    def lerp(p, q, t):
        return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

    for t0, t1 in ((0.30, 0.40), (0.62, 0.72)):
        d.polygon(pts([lerp(top_a, bot_a, t0), lerp(top_b, bot_b, t0),
                       lerp(top_b, bot_b, t1), lerp(top_a, bot_a, t1)]),
                  fill=cream)
    # thin pink frosting skin along the top edge of the cut
    d.polygon(pts([top_a, top_b, lerp(top_b, bot_b, 0.07),
                   lerp(top_a, bot_a, 0.07)]), fill=(244, 114, 164, 255))


def cake(img, d):
    cx, ty, rx, ry, h = 492, 398, 198, 64, 208
    by = ty + h
    C = (cx, ty)
    p1 = (cx + rx * math.cos(math.radians(-18)),
          ty + ry * math.sin(math.radians(-18)))     # back rim of wedge
    p2 = (cx + rx * math.cos(math.radians(80)),
          ty + ry * math.sin(math.radians(80)))      # front rim of wedge
    c_bot, p1_bot, p2_bot = (cx, by), (p1[0], p1[1] + h), (p2[0], p2[1] + h)

    # plate + contact shadow; plate reaches far right, under the gap
    shadow(img, 512, 648, 292, 34, 130)
    ellipse(d, 512, 636, 292, 44, fill=(214, 226, 238, 255),
            outline=(120, 140, 165, 255), width=3 * S)
    ellipse(d, 512, 632, 258, 36, fill=(238, 244, 250, 255))

    # the two layered cut faces meeting at the recessed centre edge.
    # Below their V-shaped bottom edge is EMPTY plate: the slice is gone.
    cut_face(d, C, p1, p1_bot, c_bot, (250, 205, 130, 255),
             (255, 248, 232, 255))
    cut_face(d, p2, C, c_bot, p2_bot, (238, 184, 108, 255),
             (252, 240, 218, 255))
    line(d, [C, c_bot], (120, 74, 40, 255), 4)       # centre corner edge

    # pink side wall: front arc only, ending at the wedge's front rim
    side = (arc_pts(cx, ty, rx, ry, 80, 182) +
            arc_pts(cx, by, rx, ry, 182, 80, step=-3))
    shade(img, side, (226, 84, 138, 255), (248, 138, 182, 255))
    d.line(pts(arc_pts(cx, by, rx, ry, 80, 182)), fill=(150, 44, 92, 255),
           width=3 * S)
    line(d, [p2, p2_bot], (150, 44, 92, 255), 4)

    # pac-man top: full ellipse minus the missing wedge sector
    top = arc_pts(cx, ty, rx, ry, 80, 342) + [C]
    d.polygon(pts(top), fill=(252, 158, 198, 255),
              outline=(190, 70, 122, 255), width=3 * S)
    # frosting drips, pale against the pink wall, along the front rim
    for a in range(88, 178, 11):
        t = math.radians(a)
        x, y = cx + (rx - 4) * math.cos(t), ty + (ry - 2) * math.sin(t)
        drop = 16 + 13 * abs(math.sin(a * 2.7))
        rrect(d, x - 9, y - 6, x + 9, y + drop, 9,
              fill=(255, 214, 232, 255))

    # THE TWIST: frosting combed over the cut like a failing comb-over.
    # Strands sweep from the remaining top across the bare cut face and
    # droop -- they cover almost nothing, which is the joke.
    for i, (sy, ey, sag) in enumerate([(350, 392, 4), (364, 412, 12),
                                       (378, 432, 20)]):
        strand = bez((462 - i * 6, sy), (566, sy - 24 + sag), (648, ey))
        line(d, strand, (190, 70, 122, 255), 16)
        line(d, strand, (244, 114, 164, 255), 11)
        ex, ey2 = strand[-1]
        ellipse(d, ex, ey2 + 8, 8, 13, fill=(244, 114, 164, 255),
                outline=(190, 70, 122, 255), width=2 * S)

    # cherry, clearly sitting on the remaining top
    line(d, bez((392, 352), (404, 330), (420, 326)), (46, 120, 62, 255), 5)
    ellipse(d, 392, 362, 21, 21, fill=(214, 32, 56, 255),
            outline=(140, 16, 38, 255), width=3 * S)
    ellipse(d, 384, 354, 7, 5, fill=(255, 190, 200, 255))

    # disguise: brows, glossy sunglasses, big moustache
    for bx in (398, 478):
        d.arc([P(bx - 34, 428), P(bx + 34, 466)], start=195, end=345,
              fill=INK, width=7 * S)
    line(d, [(306, 486), (372, 478)], INK, 6)
    line(d, [(512, 478), (540, 484)], INK, 6)
    for gx in (372, 446):
        rrect(d, gx, 458, gx + 66, 512, 16, fill=(16, 16, 22, 255))
        line(d, [(gx + 12, 502), (gx + 34, 466)], (210, 235, 255, 230), 7)
        line(d, [(gx + 30, 504), (gx + 46, 472)], (150, 190, 230, 200), 4)
    line(d, [(438, 480), (446, 480)], INK, 7)
    for sgn in (-1, 1):                              # droopy moustache
        wing = (bez((442, 534), (442 + sgn * 48, 520),
                    (442 + sgn * 92, 548)) +
                bez((442 + sgn * 92, 548), (442 + sgn * 52, 574),
                    (442, 556)))
        d.polygon(pts(wing), fill=(22, 18, 20, 255))
    # one big sweat drop, readable at thumbnail size
    drop = bez((322, 424), (300, 462), (322, 486)) + \
        bez((322, 486), (344, 462), (322, 424))
    d.polygon(pts(drop), fill=(140, 205, 250, 255),
              outline=(70, 140, 200, 255), width=3 * S)
    ellipse(d, 314, 464, 5, 9, fill=(235, 250, 255, 255))

    # evidence on the empty plate: a fork and a trail of big crumbs
    # leading away from the cut, across plate where the slice sat
    line(d, [(742, 656), (664, 626)], (105, 122, 145, 255), 13)
    line(d, [(742, 656), (664, 626)], (215, 228, 240, 255), 6)
    for i in range(4):
        ox, oy = (i - 1.5) * 9, (i - 1.5) * -4
        line(d, [(664 + ox, 626 + oy), (638 + ox, 610 + oy)],
              (105, 122, 145, 255), 6)
    for (x, y, r) in [(586, 634, 12), (622, 648, 10), (660, 640, 11),
                      (702, 648, 9), (560, 650, 9), (632, 620, 8),
                      (718, 630, 8), (596, 614, 8)]:
        ellipse(d, x, y, r, r * 0.75, fill=(232, 170, 92, 255),
                outline=(160, 104, 48, 255), width=2 * S)


def milk(img, d):
    """Leaning milk carton: cow spots, blue band, pupils locked right."""
    shadow(img, 198, 640, 86, 16, 100)
    lean = 16
    body = [(128, 640), (128 + lean, 478), (262 + lean, 478), (262, 640)]
    d.polygon(pts(body), fill=(250, 250, 246, 255), outline=INK, width=3 * S)
    gable = [(128 + lean, 478), (150 + lean, 408), (240 + lean, 408),
             (262 + lean, 478)]
    d.polygon(pts(gable), fill=(240, 242, 240, 255), outline=INK, width=3 * S)
    line(d, [(195 + lean, 408), (195 + lean, 478)], (170, 178, 186, 255), 3)
    rrect(d, 142 + lean, 392, 248 + lean, 412, 6, fill=(66, 130, 200, 255),
          outline=INK, width=3 * S)
    for (x, y, r) in [(148, 584, 16), (246, 566, 12), (214, 600, 10)]:
        ellipse(d, x, y, r, r * 0.72, fill=(38, 40, 48, 255))   # cow spots
    d.polygon(pts([(128, 640), (262, 640), (262, 612), (128, 612)]),
              fill=(66, 130, 200, 255))
    eyes(d, 200, 528, 36, 21, look=0.62, up=0.05)    # hard sideways stare
    smile(d, 208, 572, 17, 4)


def pickles(img, d):
    shadow(img, 812, 640, 86, 16, 100)
    rrect(d, 736, 432, 888, 640, 16, fill=(168, 196, 200, 120),
          outline=(150, 180, 190, 255), width=4 * S)
    for i, x in enumerate((772, 812, 852)):
        rrect(d, x - 19, 500 + (i % 2) * 14, x + 19, 626, 19,
              fill=(86, 168, 74, 255), outline=(52, 116, 44, 255),
              width=3 * S)
        for dy in (536, 572, 600):
            ellipse(d, x - 6, dy + (i % 2) * 14, 4, 4,
                    fill=(52, 116, 44, 255))
    rrect(d, 728, 414, 896, 444, 8, fill=(130, 150, 168, 255),
          outline=INK, width=3 * S)
    # one pickle leaning right out of the jar, grinning at the cake
    body = (arc_pts(856, 384, 29, 56, 180, 360) +
            [(885, 436), (827, 436)])
    d.polygon(pts(body), fill=(104, 190, 84, 255),
              outline=(52, 116, 44, 255), width=3 * S)
    eyes(d, 852, 366, 13, 10, look=-0.5)
    smile(d, 850, 390, 10, 3)
    ellipse(d, 842, 412, 5, 5, fill=(52, 116, 44, 255))


def top_shelf(img, d):
    # jam jar with its lid ajar, one eye peeking out (top-shelf action)
    shadow(img, 222, 262, 62, 11, 90)
    rrect(d, 172, 176, 272, 262, 18, fill=(196, 62, 92, 255),
          outline=INK, width=3 * S)
    ellipse(d, 222, 196, 30, 14, fill=(232, 110, 140, 255))
    lid = [(168, 178), (262, 158), (270, 176), (176, 196)]
    d.polygon(pts(lid), fill=(120, 44, 66, 255), outline=INK, width=3 * S)
    eyes(d, 222, 224, 0, 13, look=0.55)
    # honey jar with dipper, clear of the clock
    shadow(img, 700, 262, 58, 11, 90)
    rrect(d, 652, 178, 748, 262, 18, fill=(232, 164, 52, 255),
          outline=INK, width=3 * S)
    ellipse(d, 682, 206, 16, 26, fill=(250, 205, 110, 255))
    rrect(d, 644, 162, 756, 184, 7, fill=(150, 100, 52, 255),
          outline=INK, width=3 * S)
    line(d, [(724, 168), (764, 112)], (150, 100, 52, 255), 9)
    for i in range(3):
        ellipse(d, 760 - i * 4, 118 + i * 14, 16 - i * 2, 8,
                fill=(240, 182, 72, 255), outline=(150, 100, 52, 255),
                width=2 * S)
    # clock, whole and big enough to read 3:00
    ellipse(d, 856, 148, 60, 60, fill=(246, 242, 230, 255),
            outline=INK, width=5 * S)
    for a in range(0, 360, 30):
        t = math.radians(a)
        line(d, [(856 + 46 * math.cos(t), 148 + 46 * math.sin(t)),
                 (856 + 54 * math.cos(t), 148 + 54 * math.sin(t))], INK, 4)
    line(d, [(856, 148), (856, 106)], INK, 7)        # minute hand up
    line(d, [(856, 148), (888, 148)], INK, 9)        # hour hand at 3
    ellipse(d, 856, 148, 7, 7, fill=(214, 32, 56, 255))


def bottom_shelf(img, d):
    # leftovers peeking from under an ajar lid
    shadow(img, 248, 912, 118, 15, 100)
    rrect(d, 140, 832, 356, 912, 14, fill=(238, 222, 196, 255),
          outline=INK, width=3 * S)
    ellipse(d, 248, 872, 82, 24, fill=(196, 138, 82, 255))
    lid = [(146, 806), (352, 838), (346, 868), (140, 836)]
    d.polygon(pts(lid), fill=(186, 205, 222, 255), outline=INK, width=3 * S)
    eyes(d, 248, 856, 34, 15, look=0.4, up=-0.25)
    # one egg sitting up to watch, between two sleepers
    shadow(img, 772, 912, 118, 15, 100)
    rrect(d, 660, 852, 884, 912, 12, fill=(178, 142, 104, 255),
          outline=INK, width=3 * S)
    for x in (700, 844):
        ellipse(d, x, 834, 34, 42, fill=(248, 244, 232, 255),
                outline=(190, 176, 150, 255), width=3 * S)
    ellipse(d, 772, 818, 36, 48, fill=(255, 252, 244, 255),
            outline=(190, 176, 150, 255), width=3 * S)
    eyes(d, 772, 812, 15, 11, look=-0.5)
    smile(d, 772, 836, 11, 3)


def frame_and_bulb(img, d):
    # fridge carcass: pale frame, side walls, vent slits -- unmistakably
    # the inside of a fridge, cropped tight so no dead space remains
    rrect(d, 26, 26, 998, 998, 34, outline=(176, 198, 218, 255), width=10 * S)
    rrect(d, 52, 52, 972, 972, 24, outline=(96, 120, 148, 160), width=4 * S)
    for x in (58, 950):                              # door-bin silhouettes
        rrect(d, x, 470, x + 16, 610, 8, fill=(120, 150, 180, 110))
    for i in range(5):                               # vent slits
        rrect(d, 452 + i * 26, 946, 466 + i * 26, 960, 6,
              fill=(120, 150, 180, 180))
    # bulb with pull cord, warm rim light source
    rrect(d, 446, 44, 578, 84, 14, fill=(40, 50, 72, 255), outline=INK,
          width=3 * S)
    ellipse(d, 512, 118, 42, 42, fill=(255, 236, 180, 255),
            outline=(220, 170, 90, 255), width=3 * S)
    ellipse(d, 498, 104, 13, 13, fill=(255, 252, 235, 255))
    line(d, [(566, 84), (566, 158)], INK, 4)
    ellipse(d, 566, 170, 10, 13, fill=(40, 50, 72, 255), outline=INK,
            width=2 * S)


def main():
    img = background().convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    frame_and_bulb(img, d)
    for y in (262, 640, 912):
        shelf(d, y)
    top_shelf(img, d)
    milk(img, d)
    pickles(img, d)
    cake(img, d)
    bottom_shelf(img, d)
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    out.save("fridge.png", optimize=True)
    print("wrote fridge.png")


if __name__ == "__main__":
    main()
