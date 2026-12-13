#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A prim orange tabby sits with serene, closed eyes -- while a large
scarlet-and-gold goldfish tail sticks out of the corner of its mouth,
beside an overturned, empty fishbowl and a spreading puddle.
Pure standard library: analytic shapes rasterised at 2x supersampling,
own PNG encoder (zlib + struct). Deterministic, no network.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2
S = W * SS

CREAM = (255, 243, 214)
FLOOR = (250, 226, 182)
INK = (58, 38, 28)
ORANGE = (243, 146, 44)
ORANGE_D = (201, 102, 24)
ORANGE_L = (255, 186, 92)
CREAM_FUR = (255, 238, 205)
PINK = (244, 139, 152)
SCARLET = (226, 44, 44)
SCARLET_D = (178, 26, 34)
GOLD = (255, 190, 52)
GLASS = (206, 236, 246)
GLASS_D = (143, 199, 224)
WATER = (74, 164, 224)
WATER_L = (150, 208, 244)
WHITE = (255, 255, 255)

buf = bytearray(S * S * 3)


def put(x, y, c):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def span(y, x0, x1, c):
    if y < 0 or y >= S:
        return
    x0 = max(0, x0)
    x1 = min(S - 1, x1)
    if x1 < x0:
        return
    i = (y * S + x0) * 3
    row = bytes(c) * (x1 - x0 + 1)
    buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, int(cx - dx), int(cx + dx), c)


def outlined_ellipse(cx, cy, rx, ry, fill, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, fill)


def polygon(pts, c):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(p)
        for i in range(n):
            x1, y1 = p[i]
            x2, y2 = p[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, int(xs[i]), int(xs[i + 1]), c)


def thick_line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c)


def polyline(pts, w, c):
    for a, b in zip(pts, pts[1:]):
        thick_line(a[0], a[1], b[0], b[1], w, c)


def arc(cx, cy, r, a0, a1, w, c, ry=None):
    ry = r if ry is None else ry
    pts = []
    for i in range(41):
        a = math.radians(a0 + (a1 - a0) * i / 40)
        pts.append((cx + r * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, w, c)


def outlined_polygon(pts, fill, ow=7):
    polygon(pts, fill)
    polyline(pts + [pts[0]], ow, INK)


def draw():
    # background + floor
    for y in range(S):
        span(y, 0, S - 1, CREAM)
    ellipse(512, 1010, 720, 230, FLOOR)
    ellipse(430, 905, 330, 52, (238, 205, 155))          # soft shadow
    ellipse(800, 905, 250, 46, (238, 205, 155))

    # ---- puddle (under bowl) ----
    ellipse(790, 862, 215, 58, INK)
    ellipse(790, 858, 208, 52, WATER)
    ellipse(640, 880, 90, 30, WATER)
    ellipse(925, 878, 65, 28, WATER)
    ellipse(730, 845, 90, 18, WATER_L)
    ellipse(875, 868, 55, 12, WATER_L)
    for x, y, r in ((665, 838, 10), (905, 832, 8), (815, 880, 7)):
        ellipse(x, y, r, r * 0.6, WHITE)

    # ---- cat tail curling round the base ----
    tail = [(585, 790), (640, 845), (585, 895), (455, 905), (340, 895)]
    polyline(tail, 74, INK)
    polyline(tail, 56, ORANGE)
    for x, y in ((620, 828), (545, 882), (440, 898)):
        thick_line(x - 8, y - 24, x + 8, y + 24, 15, ORANGE_D)

    # ---- body: prim sitting pear ----
    outlined_ellipse(255, 760, 105, 150, ORANGE, 8)      # haunch L
    outlined_ellipse(545, 760, 105, 150, ORANGE, 8)      # haunch R
    outlined_ellipse(400, 655, 225, 275, ORANGE, 8)      # torso
    ellipse(400, 705, 128, 185, CREAM_FUR)                # chest bib
    # front legs, neatly together
    for cx in (352, 448):
        outlined_ellipse(cx, 822, 44, 92, ORANGE, 7)
        outlined_ellipse(cx, 905, 56, 34, ORANGE_L, 7)   # paw
        thick_line(cx - 18, 888, cx - 18, 912, 6, INK)
        thick_line(cx + 18, 888, cx + 18, 912, 6, INK)
    # body stripes
    for x, y in ((215, 620), (205, 690), (585, 620), (595, 690)):
        thick_line(x - 26, y, x + 26, y + 10, 16, ORANGE_D)

    # ---- ears ----
    outlined_polygon([(258, 255), (282, 88), (398, 185)], ORANGE, 8)
    outlined_polygon([(542, 255), (518, 88), (402, 185)], ORANGE, 8)
    polygon([(288, 225), (302, 132), (368, 190)], PINK)
    polygon([(512, 225), (498, 132), (432, 190)], PINK)

    # ---- head ----
    outlined_ellipse(400, 345, 195, 185, ORANGE, 8)
    ellipse(400, 425, 105, 78, CREAM_FUR)                 # muzzle
    # forehead stripes
    for x in (345, 400, 455):
        thick_line(x, 178, x, 232, 17, ORANGE_D)
    for x, y, dx in ((228, 360, 44), (232, 405, 40), (572, 360, -44), (568, 405, -40)):
        thick_line(x, y, x + dx, y + 8, 14, ORANGE_D)
    # serene closed eyes (smug arcs) + brows
    arc(318, 352, 46, 195, 345, 13, INK, ry=34)
    arc(482, 352, 46, 195, 345, 13, INK, ry=34)
    # nose + small innocent smile (left of mouth)
    polygon([(378, 402), (422, 402), (400, 428)], PINK)
    polyline([(400, 428), (400, 442), (372, 456), (348, 448)], 8, INK)
    polyline([(400, 442), (428, 454)], 8, INK)
    # whiskers
    for y, dy in ((405, -16), (432, 2), (458, 20)):
        thick_line(300, y, 168, y + dy, 6, INK)
        # right whiskers stop short: the fish tail covers that cheek
        thick_line(500, y, 545, y + dy, 6, INK)
    # blush
    ellipse(262, 448, 34, 18, (250, 176, 150))
    ellipse(538, 448, 34, 18, (250, 176, 150))

    # ---- overturned empty fishbowl, on its side, opening left ----
    outlined_ellipse(825, 670, 158, 158, GLASS, 8)
    ellipse(825, 670, 132, 132, (226, 246, 252))
    # rim ellipse on the left (the mouth of the bowl, tipped over)
    outlined_ellipse(700, 670, 44, 122, GLASS_D, 7)
    ellipse(700, 670, 28, 104, (140, 200, 228))
    ellipse(700, 670, 16, 84, (110, 175, 212))
    # glass highlight + a couple of bubbles trapped inside
    arc(825, 670, 110, 200, 285, 16, WHITE)
    for x, y, r in ((880, 590, 20), (915, 640, 13), (850, 545, 11)):
        ellipse(x, y, r, r, WHITE)
        ellipse(x, y, r - 5, r - 5, GLASS)
        ellipse(x - r * 0.35, y - r * 0.35, 4, 4, WHITE)


    # ---- THE evidence: goldfish tail fanning from mouth corner ----
    # narrow base at mouth (462,438), wide forked fan to the right
    def quad(p0, pc, p1, n=14):
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append(((1-t)**2*p0[0] + 2*(1-t)*t*pc[0] + t*t*p1[0],
                        (1-t)**2*p0[1] + 2*(1-t)*t*pc[1] + t*t*p1[1]))
        return pts
    # rounded two-lobe fan: base -> top lobe tip -> fork notch ->
    # bottom lobe tip -> base. Curved everywhere, never a flag/arrow.
    fan = (quad((458, 412), (560, 272), (692, 262)) +
           quad((692, 262), (728, 342), (626, 408)) +
           quad((626, 408), (728, 474), (692, 552)) +
           quad((692, 552), (560, 540), (458, 462)))
    cx = sum(p[0] for p in fan) / len(fan)
    cy = sum(p[1] for p in fan) / len(fan)
    halo = [(cx + (x - cx) * 1.06, cy + (y - cy) * 1.07) for x, y in fan]
    polygon(halo, GOLD)
    polyline(halo + [halo[0]], 7, INK)
    polygon(fan, SCARLET)
    inner = [(cx + (x - cx) * 0.8, cy + (y - cy) * 0.8) for x, y in fan]
    polygon(inner, (240, 84, 62))
    # curved fin rays fanning from the narrow base
    for tx, ty, mx, my in ((668, 282, 565, 335), (678, 355, 590, 382),
                           (620, 408, 545, 408), (678, 462, 590, 438),
                           (668, 532, 565, 485)):
        polyline(quad((470, 438), (mx, my), (tx, ty), 10), 11, GOLD)
    polyline(fan + [fan[0]], 7, INK)
    # gold caudal band where tail meets mouth: reads as fish, not leaf
    polyline(quad((486, 402), (508, 438), (486, 474), 10), 13, GOLD)
    # mouth corner pinch over the tail base: it is clearly IN the mouth
    ellipse(462, 438, 20, 15, ORANGE_L)
    arc(462, 438, 20, -60, 80, 7, INK, ry=15)

    # stray bubbles drifting up from the puddle
    for x, y, r in ((700, 770, 16), (640, 720, 11), (960, 760, 13)):
        ellipse(x, y, r, r, WHITE)
        ellipse(x, y, r - 5, r - 5, WATER_L)
        ellipse(x - 4, y - 4, 4, 4, WHITE)
    # water droplets
    for x, y in ((585, 845), (1000, 845), (745, 915)):
        ellipse(x, y, 12, 8, WATER)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = ((y * SS) * S + x * SS) * 3
            j = i + S * 3
            o = (y * W + x) * 3
            for k in range(3):
                out[o + k] = (buf[i + k] + buf[i + 3 + k] +
                              buf[j + k] + buf[j + 3 + k]) // 4
    return bytes(out)


def png_bytes(rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes(downsample())
    out = os.environ.get("ENTRY_OUT") or "/output/entry.png"
    folder = os.path.dirname(out)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
