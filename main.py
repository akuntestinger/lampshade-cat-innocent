#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

Draws a flat-vector style scene procedurally: a smug orange cat sitting
upright with its eyes closed in bliss, wearing a tilted teal lampshade,
next to the floor lamp it came from -- whose bare bulb is still lit.

Stdlib only (zlib + struct for the PNG, a tiny supersampling rasterizer
for the shapes) so it runs in any bare sandbox with no network.
Writes /output/entry.png (1024x1024), or $MAKEFUN_OUTPUT_DIR/entry.png.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor for anti-aliasing

# Palette
WALL = (247, 232, 208)
FLOOR = (217, 160, 102)
FLOOR_LINE = (176, 118, 66)
RUG = (201, 111, 74)
RUG_RING = (222, 143, 99)
CAT = (242, 155, 56)
CAT_DARK = (201, 106, 30)
CREAM = (255, 241, 220)
PINK = (244, 143, 160)
CHEEK = (250, 183, 160)
SHADE = (31, 138, 140)
SHADE_LIGHT = (84, 178, 176)
SHADE_DARK = (22, 104, 108)
FRINGE = (255, 201, 60)
BULB = (255, 217, 60)
GLOW1 = (255, 240, 178)
GLOW2 = (255, 246, 205)
RAY = (245, 176, 44)
INK = (74, 44, 26)


class Canvas:
    """RGB raster at SS resolution; all public coords are in 1024-space."""

    def __init__(self):
        self.w = W * SS
        self.h = H * SS
        self.px = bytearray(self.w * self.h * 3)

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        row = y * self.w * 3
        self.px[row + x0 * 3: row + (x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0 * SS), int(y1 * SS)):
            self._span(y, int(x0 * SS), int(x1 * SS) - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(y, int(cx - dx), int(cx + dx), color)

    def polygon(self, pts, color):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(y, int(xs[i]), int(xs[i + 1]), color)

    def stamp(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def stroke(self, pts, width, color, closed=False):
        """Thick polyline with round caps/joins (stamped circles)."""
        r = width / 2.0
        seq = list(pts) + ([pts[0]] if closed else [])
        for (x1, y1), (x2, y2) in zip(seq, seq[1:]):
            dist = math.hypot(x2 - x1, y2 - y1)
            steps = max(1, int(dist / max(1.0, r * 0.45)))
            for i in range(steps + 1):
                t = i / steps
                self.stamp(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        pts = []
        steps = 48
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.stroke(pts, width, color)

    def downscale(self):
        """Box-average SSxSS blocks down to 1024x1024 RGB bytes."""
        out = bytearray(W * H * 3)
        sw = self.w * 3
        for y in range(H):
            src = (y * SS) * sw
            dst = y * W * 3
            for x in range(W):
                s = src + x * SS * 3
                for c in range(3):
                    total = 0
                    for dy in range(SS):
                        base = s + dy * sw + c
                        for dx in range(SS):
                            total += self.px[base + dx * 3]
                    out[dst + x * 3 + c] = total // (SS * SS)
        return bytes(out)


def bezier(p0, p1, p2, p3, steps=40):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        pts.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        ))
    return pts


def draw():
    c = Canvas()

    # --- Room -------------------------------------------------------------
    c.rect(0, 0, W, 760, WALL)
    c.rect(0, 760, W, H, FLOOR)
    c.stroke([(0, 760), (W, 760)], 8, FLOOR_LINE)
    # Rug under the cat
    c.ellipse(410, 898, 300, 72, RUG)
    c.ellipse(410, 898, 252, 54, RUG_RING)
    c.ellipse(410, 898, 205, 40, RUG)

    # --- Bare-bulb floor lamp (right; bulb level with the shade) ----------
    c.ellipse(795, 368, 150, 150, GLOW2)
    c.ellipse(795, 368, 108, 108, GLOW1)
    # Rays around the bulb only
    for deg in range(0, 360, 45):
        a = math.radians(deg + 12)
        c.stroke([(795 + 82 * math.cos(a), 368 + 82 * math.sin(a)),
                  (795 + 112 * math.cos(a), 368 + 112 * math.sin(a))], 11, RAY)
    c.ellipse(795, 908, 88, 20, INK)                    # base
    c.stroke([(795, 900), (795, 442)], 13, INK)         # pole
    c.polygon([(772, 430), (818, 430), (810, 472), (780, 472)], INK)  # socket
    c.ellipse(795, 368, 64, 64, INK)                    # bulb outline
    c.ellipse(795, 368, 56, 56, BULB)
    c.stroke([(778, 392), (786, 366), (795, 388), (804, 366), (812, 392)],
             6, RAY)                                    # filament
    c.ellipse(772, 340, 15, 22, (255, 244, 190))        # bulb highlight

    # --- Tail curling around the right side -------------------------------
    tail = (bezier((520, 860), (640, 880), (672, 820), (648, 748)) +
            bezier((648, 748), (636, 706), (606, 690), (588, 706)))
    c.stroke(tail, 58, INK)
    c.stroke(tail, 44, CAT)
    for tx, ty in [(655, 800), (646, 748)]:             # tabby bands
        c.stroke([(tx - 16, ty + 12), (tx + 14, ty - 14)], 12, CAT_DARK)

    # --- Body (pear, sitting upright) -------------------------------------
    body = (bezier((300, 545), (222, 640), (208, 800), (262, 888)) +
            bezier((262, 888), (330, 918), (472, 918), (540, 888)) +
            bezier((540, 888), (594, 800), (580, 640), (502, 545)) +
            bezier((502, 545), (440, 518), (362, 518), (300, 545)))
    c.polygon(body, CAT)
    c.stroke(body, 13, INK, closed=True)
    c.ellipse(401, 768, 108, 138, CREAM)                # belly
    # Haunch creases
    c.stroke(bezier((272, 768), (238, 838), (262, 892), (318, 902)), 10, CAT_DARK)
    c.stroke(bezier((530, 768), (564, 838), (540, 892), (484, 902)), 10, CAT_DARK)
    # Tabby stripes on the flanks
    for sx, sy in [(252, 690), (248, 745), (550, 690), (554, 745)]:
        c.stroke([(sx - 20, sy), (sx + 22, sy + 8)], 12, CAT_DARK)

    # Front legs: two neat capsules, paws side by side ("good child" pose)
    for lx in (363, 439):
        c.stroke([(lx, 712), (lx, 872)], 62, INK)
        c.stroke([(lx, 712), (lx, 872)], 48, CAT)
        c.ellipse(lx, 882, 38, 24, INK)
        c.ellipse(lx, 880, 31, 18, CREAM)
        c.stroke([(lx - 11, 868), (lx - 11, 886)], 5, INK)
        c.stroke([(lx + 11, 868), (lx + 11, 886)], 5, INK)

    # --- Head (ears first: head covers their bases, tips peek out) -------
    # Ears squashed sideways, poking out from under the shade
    for outer, inner in [
        ([(318, 332), (212, 348), (282, 452)], [(254, 354), (228, 356), (252, 394)]),
        ([(486, 322), (592, 330), (522, 446)], [(562, 340), (586, 340), (560, 380)]),
    ]:
        c.polygon(outer, CAT)
        c.stroke(outer, 12, INK, closed=True)
        c.polygon(inner, PINK)

    c.ellipse(401, 452, 172, 166, INK)
    c.ellipse(401, 452, 163, 157, CAT)
    # --- Face: far too pleased with itself --------------------------------
    c.ellipse(292, 552, 34, 20, CHEEK)
    c.ellipse(510, 552, 34, 20, CHEEK)
    # Closed, satisfied eyes (happy arcs) + tiny brow ticks
    c.arc(332, 500, 42, 34, math.radians(195), math.radians(345), 13, INK)
    c.arc(470, 500, 42, 34, math.radians(195), math.radians(345), 13, INK)
    # Forehead tabby ticks peeking under the fringe
    for tx in (368, 401, 434):
        c.stroke([(tx, 408), (tx, 434)], 11, CAT_DARK)
    # Nose + smug little mouth
    c.polygon([(382, 534), (420, 534), (401, 556)], PINK)
    c.stroke([(382, 534), (420, 534), (401, 556)], 7, INK, closed=True)
    c.arc(380, 556, 21, 17, math.radians(15), math.radians(150), 8, INK)
    c.arc(422, 556, 21, 17, math.radians(30), math.radians(165), 8, INK)
    # Whiskers, perfectly tidy
    for side in (-1, 1):
        for dy, tilt in [(-16, -14), (2, 0), (20, 14)]:
            x0 = 401 + side * 92
            c.stroke([(x0, 540 + dy), (x0 + side * 96, 540 + dy + tilt)], 6, INK)

    # --- The lampshade, tilted on the cat's head --------------------------
    shade = [(302, 188), (518, 156), (568, 362), (246, 398)]
    c.polygon(shade, SHADE)
    # Highlight panel so it reads as a rigid object, not a cloth hat
    c.polygon([(330, 184), (386, 176), (352, 384), (282, 392)], SHADE_LIGHT)
    c.polygon([(470, 162), (518, 156), (568, 362), (522, 368)], SHADE_DARK)
    # Top rim ellipse hint
    c.stroke(bezier((302, 188), (370, 202), (452, 170), (518, 156)), 10, SHADE_DARK)
    c.stroke(shade, 13, INK, closed=True)
    # Fringe along the bottom edge
    (x0, y0), (x1, y1) = (246, 398), (568, 362)
    for i in range(15):
        t = i / 14
        fx = x0 + (x1 - x0) * t
        fy = y0 + (y1 - y0) * t
        c.stroke([(fx, fy + 4), (fx - 3, fy + 34)], 11, FRINGE)
        c.stamp(fx - 3, fy + 38, 8, FRINGE)
    # Pull cord dangling beside the face, ignored
    cord = bezier((566, 364), (618, 432), (614, 492), (612, 524))
    c.stroke(cord, 6, INK)
    c.ellipse(612, 542, 15, 19, INK)
    c.ellipse(612, 542, 10, 14, FRINGE)

    return c


def write_png(path, rgb):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += rgb[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path, draw().downscale())
    print(f"wrote {path} ({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    main()
