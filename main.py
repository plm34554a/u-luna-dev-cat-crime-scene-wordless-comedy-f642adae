#!/usr/bin/env python3
"""Wordless comedy: a proud cat, an overturned flowerpot, zero remorse.

Pure-stdlib renderer. Draws at 2x supersampling with scanline primitives,
box-downsamples, and writes a 1024x1024 PNG to /output/entry.png
(or to a path given as argv[1], for local testing). No text anywhere.
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
SS = 2
S = W * SS

# palette
CREAM = (250, 238, 214)
CREAM2 = (244, 224, 188)
WALL_LINE = (232, 205, 162)
FLOOR = (196, 138, 88)
FLOOR2 = (178, 118, 70)
FLOOR_LINE = (150, 96, 56)
RUG = (38, 128, 128)
RUG_D = (27, 98, 102)
RUG_L = (86, 170, 164)
INK = (58, 38, 30)
CAT = (245, 150, 62)
CAT_L = (252, 190, 110)
CAT_D = (214, 106, 40)
CREAM_FUR = (255, 240, 216)
PINK = (244, 140, 150)
TERRA = (196, 92, 58)
TERRA_D = (158, 66, 42)
TERRA_L = (222, 128, 84)
SOIL = (84, 56, 38)
SOIL_D = (62, 40, 26)
SOIL_L = (116, 82, 54)
LEAF = (74, 160, 78)
LEAF_D = (48, 122, 58)
LEAF_L = (120, 196, 104)
GOLD = (250, 196, 64)
WHITE = (255, 252, 244)
GLASS = (178, 220, 232)
SHADOW = (120, 84, 60)


class Canvas:
    def __init__(self):
        self.px = bytearray(S * S * 3)

    def _span(self, y, x0, x1, c):
        if y < 0 or y >= S:
            return
        x0 = max(0, x0)
        x1 = min(S - 1, x1)
        if x1 < x0:
            return
        row = y * S * 3
        n = x1 - x0 + 1
        self.px[row + x0 * 3: row + (x1 + 1) * 3] = bytes(c) * n

    def rect(self, x, y, w, h, c):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self._span(yy, int(x * SS), int((x + w) * SS) - 1, c)

    def ellipse(self, cx, cy, rx, ry, c, rot=0.0):
        if rot == 0.0:
            for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
                t = ((yy / SS - cy) / ry) ** 2
                if t >= 1:
                    continue
                dx = rx * math.sqrt(1 - t)
                self._span(yy, int((cx - dx) * SS), int((cx + dx) * SS), c)
            return
        # rotated: stamp scanline via polygon approximation
        pts = []
        for i in range(72):
            a = 2 * math.pi * i / 72
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * math.cos(rot) - ey * math.sin(rot),
                        cy + ex * math.sin(rot) + ey * math.cos(rot)))
        self.poly(pts, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        y0, y1 = int(min(ys) * SS), int(max(ys) * SS)
        n = len(pts)
        for yy in range(y0, y1 + 1):
            y = yy / SS
            xs = []
            for i in range(n):
                x1, yy1 = pts[i]
                x2, yy2 = pts[(i + 1) % n]
                if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                    xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(yy, int(xs[i] * SS), int(xs[i + 1] * SS), c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def line(self, x1, y1, x2, y2, w, c):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS / 2))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)

    def arc(self, cx, cy, rx, ry, a0, a1, w, c):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) * SS / 3))
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], w, c)
            prev = p

    def ellipse_ring(self, cx, cy, rx, ry, w, c, rot=0.0):
        steps = 90
        prev = None
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            p = (cx + ex * math.cos(rot) - ey * math.sin(rot),
                 cy + ex * math.sin(rot) + ey * math.cos(rot))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], w, c)
            prev = p

    def leaf(self, x, y, length, ang, c, cd):
        # pointed leaf: two arcs approximated by polygon
        pts = []
        for i in range(21):
            t = i / 20
            wdt = math.sin(math.pi * t) * length * 0.30
            pts.append((x + math.cos(ang) * length * t - math.sin(ang) * wdt,
                        y + math.sin(ang) * length * t + math.cos(ang) * wdt))
        for i in range(20, -1, -1):
            t = i / 20
            wdt = math.sin(math.pi * t) * length * 0.30
            pts.append((x + math.cos(ang) * length * t + math.sin(ang) * wdt,
                        y + math.sin(ang) * length * t - math.cos(ang) * wdt))
        self.poly(pts, c)
        self.line(x, y, x + math.cos(ang) * length * 0.92,
                  y + math.sin(ang) * length * 0.92, 4, cd)

    def sparkle(self, x, y, r, c):
        self.poly([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y),
                   (x + r * 0.22, y + r * 0.22), (x, y + r),
                   (x - r * 0.22, y + r * 0.22), (x - r, y),
                   (x - r * 0.22, y - r * 0.22)], c)

    def pawprint(self, x, y, s, ang, c):
        ca, sa = math.cos(ang), math.sin(ang)
        def rot(dx, dy):
            return x + dx * ca - dy * sa, y + dx * sa + dy * ca
        px, py = rot(0, 6 * s)
        self.ellipse(px, py, 13 * s, 10 * s, c, rot=ang)
        for dx, dy in [(-15, -6), (-5, -12), (5, -12), (15, -6)]:
            tx, ty = rot(dx * s, dy * s)
            self.ellipse(tx, ty, 5.2 * s, 7 * s, c, rot=ang)


def draw():
    cv = Canvas()
    # ---- room ----
    cv.rect(0, 0, W, 716, CREAM)
    for i in range(9):  # subtle wallpaper stripes
        cv.rect(40 + i * 118, 0, 34, 716, CREAM2)
    cv.rect(0, 688, W, 28, WHITE)               # baseboard
    cv.rect(0, 688, W, 5, WALL_LINE)
    cv.rect(0, 716, W, 308, FLOOR)
    for i in range(6):                          # floor planks
        cv.rect(0, 716 + i * 52, W, 5, FLOOR_LINE)
    for i, x in enumerate([120, 430, 760, 250, 600, 910]):
        cv.rect(x, 716 + i * 52, 5, 52, FLOOR_LINE)
    cv.ellipse(512, 884, 452, 104, RUG_D)       # rug
    cv.ellipse(512, 878, 436, 96, RUG)
    cv.ellipse_ring(512, 878, 398, 78, 7, RUG_L)
    cv.ellipse_ring(512, 878, 330, 58, 5, RUG_D)

    # window, top left, with a round sun
    cv.rect(66, 64, 252, 300, WHITE)
    cv.rect(84, 82, 216, 264, GLASS)
    cv.circle(238, 150, 40, GOLD)
    cv.ellipse(150, 300, 62, 24, WHITE)
    cv.ellipse(196, 288, 48, 20, WHITE)
    cv.rect(186, 82, 12, 264, WHITE)
    cv.rect(84, 206, 216, 12, WHITE)
    cv.rect(52, 358, 280, 18, WHITE)

    # crooked picture frame, top right (also knocked, obviously)
    fx, fy, ang = 812, 196, 0.16
    def fp(dx, dy):
        return (fx + dx * math.cos(ang) - dy * math.sin(ang),
                fy + dx * math.sin(ang) + dy * math.cos(ang))
    cv.poly([fp(-118, -92), fp(118, -92), fp(118, 92), fp(-118, 92)], TERRA_D)
    cv.poly([fp(-98, -72), fp(98, -72), fp(98, 72), fp(-98, 72)], GLASS)
    hx, hy = fp(-30, 8)
    cv.ellipse(hx, hy, 34, 44, LEAF)            # painted tree in the frame
    tx, ty = fp(-30, 58)
    cv.rect(tx - 6, ty - 14, 12, 30, SOIL)
    sx, sy = fp(52, -36)
    cv.circle(sx, sy, 22, GOLD)
    cv.line(fx, fy - 128, fx - 60, fy - 92, 4, INK)   # hanging wire, askew
    cv.line(fx, fy - 128, fx + 74, fy - 88, 4, INK)
    cv.circle(fx, fy - 130, 7, INK)

    # soft shadows
    cv.ellipse(398, 892, 238, 44, SHADOW)
    cv.ellipse(748, 884, 212, 40, SHADOW)

    # ---- spilled soil (under pot and cat paw) ----
    cv.ellipse(690, 862, 196, 46, SOIL)
    cv.ellipse(612, 838, 130, 40, SOIL)
    cv.ellipse(742, 830, 128, 38, SOIL_L)
    cv.ellipse(560, 868, 86, 30, SOIL)
    for (x, y, r, c) in [(540, 850, 13, SOIL_D), (620, 872, 16, SOIL_D),
                         (700, 848, 12, SOIL_L), (790, 866, 15, SOIL_D),
                         (660, 826, 10, SOIL_D), (590, 830, 9, SOIL_L),
                         (840, 848, 11, SOIL), (500, 876, 10, SOIL_D),
                         (730, 884, 13, SOIL_D), (640, 892, 11, SOIL_L)]:
        cv.circle(x, y, r, c)
    # paw prints in the soil, marching straight to the suspect
    cv.pawprint(700, 902, 1.15, -0.6, SOIL_L)
    cv.pawprint(600, 884, 1.1, -1.0, SOIL_L)
    cv.pawprint(812, 896, 1.05, -0.3, SOIL_L)

    # ---- overturned flowerpot, mouth facing the cat ----
    # body: tapered, lying on its side
    cv.poly([(676, 700), (884, 736), (884, 842), (676, 876)], TERRA)
    cv.poly([(676, 700), (884, 736), (884, 770), (676, 738)], TERRA_L)
    cv.poly([(676, 838), (884, 812), (884, 842), (676, 876)], TERRA_D)
    cv.ellipse(886, 789, 20, 54, TERRA_D)       # pot base end
    cv.ellipse(886, 789, 12, 40, TERRA)
    # rim band at the mouth
    cv.ellipse(676, 788, 46, 96, TERRA_D)
    cv.ellipse(672, 788, 38, 86, TERRA_L)
    cv.ellipse(668, 788, 30, 74, SOIL_D)        # dark soil inside mouth
    cv.ellipse(660, 788, 22, 58, SOIL)
    # crack lines on the pot
    cv.line(770, 726, 796, 768, 5, TERRA_D)
    cv.line(796, 768, 778, 806, 5, TERRA_D)
    cv.line(796, 768, 828, 782, 5, TERRA_D)
    # broken shards
    cv.poly([(884, 884), (946, 856), (958, 896)], TERRA)
    cv.poly([(884, 884), (946, 856), (918, 890)], TERRA_L)
    cv.poly([(612, 906), (664, 888), (676, 918)], TERRA_D)
    # flopped plant spilling from the mouth
    cv.line(656, 760, 586, 716, 9, LEAF_D)
    cv.line(652, 792, 576, 792, 9, LEAF_D)
    cv.line(656, 822, 596, 862, 9, LEAF_D)
    cv.leaf(586, 716, 96, -2.75, LEAF, LEAF_D)
    cv.leaf(600, 726, 78, -2.15, LEAF_L, LEAF_D)
    cv.leaf(576, 792, 92, 3.05, LEAF_L, LEAF_D)
    cv.leaf(596, 862, 84, 2.55, LEAF, LEAF_D)
    cv.leaf(640, 740, 66, -1.85, LEAF_L, LEAF_D)
    cv.leaf(668, 716, 84, -1.25, LEAF, LEAF_D)   # leaves flop over the rim
    cv.leaf(700, 706, 72, -0.75, LEAF_L, LEAF_D)
    # one brave sprout still upright in the spill, in front of the pot
    cv.line(776, 884, 776, 838, 6, LEAF_D)
    cv.leaf(776, 840, 46, -2.45, LEAF_L, LEAF_D)
    cv.leaf(776, 840, 46, -0.7, LEAF, LEAF_D)

    # ---- the cat: sitting tall, chin up, utterly innocent ----
    # tail curling around the front, striped, tip flicking up
    cv.arc(398, 806, 196, 76, 0.25, 2.95, 46, CAT)
    cv.arc(398, 806, 196, 76, 0.25, 2.95, 46, CAT)  # (kept for weight)
    for a in (0.55, 0.95, 1.35, 2.35, 2.7):
        x = 398 + 196 * math.cos(a)
        y = 806 + 76 * math.sin(a)
        cv.line(x - 4, y - 20, x + 4, y + 20, 13, CAT_D)
    cv.circle(592, 822, 27, CAT_L)              # tail tip
    # haunches and body
    cv.ellipse(398, 756, 168, 142, CAT)
    cv.ellipse(282, 800, 78, 92, CAT)
    cv.ellipse(514, 800, 78, 92, CAT)
    cv.ellipse(398, 726, 128, 150, CAT)
    cv.ellipse(398, 748, 84, 118, CREAM_FUR)    # chest bib
    # back stripes peeking at the sides
    for (x, y, a) in [(292, 664, 0.7), (504, 664, -0.7), (282, 716, 0.9),
                      (514, 716, -0.9)]:
        cv.line(x, y, x + 34 * math.sin(a), y + 30, 13, CAT_D)
    # front legs, planted primly, outlined so they read against the body
    cv.ellipse(348, 798, 34, 92, CAT)
    cv.ellipse(448, 798, 34, 92, CAT)
    cv.arc(348, 798, 34, 92, 0.35 * math.pi, 1.55 * math.pi, 6, CAT_D)
    cv.arc(448, 798, 34, 92, -0.55 * math.pi, 0.65 * math.pi, 6, CAT_D)
    cv.ellipse(348, 884, 44, 24, CAT_L)
    cv.ellipse(448, 884, 44, 24, CAT_L)
    for x in (332, 348, 364, 432, 448, 464):    # toe lines
        cv.line(x, 872, x, 892, 5, CAT_D)
    # hind paws splayed at the sides
    cv.ellipse(252, 882, 52, 26, CAT_L)
    cv.ellipse(544, 882, 52, 26, CAT_L)
    # THE paw: still resting on top of the pot rim. Case closed.
    cv.line(486, 706, 636, 706, 52, CAT)
    cv.arc(560, 706, 80, 26, 1.05 * math.pi, 1.95 * math.pi, 6, CAT_D)
    cv.ellipse(652, 708, 42, 28, CAT_L, rot=0.15)
    for dx in (-20, 0, 20):
        cv.line(652 + dx, 692, 654 + dx, 712, 5, CAT_D)
    cv.circle(630, 724, 7, SOIL)                # a little dirt on the paw

    # head, held high
    cv.poly([(296, 392), (316, 262), (392, 340)], CAT)      # left ear
    cv.poly([(500, 392), (480, 262), (404, 340)], CAT)      # right ear
    cv.poly([(318, 372), (330, 300), (374, 348)], PINK)
    cv.poly([(478, 372), (466, 300), (422, 348)], PINK)
    cv.ellipse(398, 452, 140, 124, CAT)
    cv.ellipse(398, 500, 96, 76, CAT_L)         # muzzle cheeks
    cv.ellipse(398, 522, 62, 46, CREAM_FUR)
    # forehead stripes
    for x in (358, 398, 438):
        cv.line(x, 342, x, 386, 13, CAT_D)
    cv.line(292, 452, 330, 462, 12, CAT_D)
    cv.line(504, 452, 466, 462, 12, CAT_D)
    # closed, smug eyes: serene arcs, looking at nobody
    cv.arc(340, 452, 30, 20, 0.15 * math.pi, 0.85 * math.pi, 9, INK)
    cv.arc(456, 452, 30, 20, 0.15 * math.pi, 0.85 * math.pi, 9, INK)
    # raised innocent brows
    cv.arc(340, 424, 26, 14, 1.15 * math.pi, 1.85 * math.pi, 7, CAT_D)
    cv.arc(456, 424, 26, 14, 1.15 * math.pi, 1.85 * math.pi, 7, CAT_D)
    # nose and a tiny self-satisfied smirk
    cv.poly([(384, 498), (412, 498), (398, 514)], PINK)
    cv.arc(382, 512, 18, 14, 0.1 * math.pi, 0.95 * math.pi, 7, INK)
    cv.arc(416, 512, 18, 14, 0.05 * math.pi, 0.9 * math.pi, 7, INK)
    # whiskers
    for (x1, y1, x2, y2) in [(316, 500, 222, 482), (316, 520, 226, 524),
                             (320, 540, 240, 564), (480, 500, 574, 482),
                             (480, 520, 570, 524), (476, 540, 556, 564)]:
        cv.line(x1, y1, x2, y2, 5, WHITE)
    # blush of pure innocence
    cv.ellipse(308, 512, 26, 14, PINK)
    cv.ellipse(488, 512, 26, 14, PINK)
    # dirt smudge on one cheek (evidence)
    cv.circle(496, 478, 10, SOIL)
    cv.circle(510, 492, 7, SOIL_D)
    # a leaf landed on the head; the cat has not noticed
    cv.leaf(430, 338, 92, -0.55, LEAF, LEAF_D)
    # crooked halo: innocence, slightly askew
    cv.ellipse_ring(398, 238, 86, 24, 13, GOLD, rot=-0.13)
    cv.ellipse_ring(398, 238, 86, 24, 5, (255, 226, 140), rot=-0.13)
    # proud sparkles
    cv.sparkle(212, 330, 26, GOLD)
    cv.sparkle(596, 306, 20, GOLD)
    cv.sparkle(640, 430, 15, GOLD)
    cv.sparkle(168, 470, 16, GOLD)
    return cv


def downsample(cv):
    out = bytearray(W * H * 3)
    src = cv.px
    row = S * 3
    for y in range(H):
        r0 = (2 * y) * row
        r1 = r0 + row
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            out[j + 1] = (src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) >> 2
            out[j + 2] = (src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    n = write_png(out, downsample(draw()))
    print(f"wrote {out}: {W}x{H} PNG, {n} bytes")


if __name__ == "__main__":
    main()
