#!/usr/bin/env python3
"""Paw on the keys, eyes on you: the keyboard typed itself.

One original square 1024x1024 picture, drawn procedurally with the
Python standard library only and written to /output/entry.png (an
optional first argument overrides the path for local testing). Gate:
whole PNG, 1024x1024, at most 1 MiB.

The frozen moment, readable at thumbnail size in one glance:
  * A huge blue-grey cat sits squarely ON the keyboard, filling the
    lower two thirds of the frame, caught mid-crime.
  * Its face sells the denial: enormous round eyes rolled up at the
    viewer, raised brows, tiny o-shaped mouth, blush cheeks -- and a
    crooked golden halo tilted over one ear, the extra gag.
  * One front paw is still planted on the keys, pressing a glowing
    red keycap hard enough to pop its neighbour into the air; the
    other paw is raised beside its cheek, pads out, in the universal
    "wasn't me" gesture.
  * Behind it the monitor glows with the evidence: rows of keyboard
    gibberish (asdfghjkl, zxcvbnm, a long run of p's where the paw
    rested) and a big green SEND button the cursor is about to hit.

Presentation: one large saturated subject (blue-grey cat, coral desk,
teal wall, warm halo glow behind the monitor) with ink outlines on
every main shape so the eyes, the planted paw and the gibberish
survive thumbnail size. No pale wash, no near-black field; the only
dark area is the monitor screen, which makes the gibberish glow.

Rendering: RGB buffer at 2x supersampling, scanline span fills,
circle-stamped thick lines, 2x2 box downsample, hand-written PNG
encoder (zlib + struct). Deterministic bytes on every run.
"""

import math
import struct
import sys
import zlib

W = H = 1024
SS = 2
BW, BH = W * SS, H * SS

INK = (38, 34, 64)
WALL_T = (0, 158, 168)
WALL_B = (0, 116, 140)
GLOW = (255, 214, 120)
DESK = (244, 120, 84)
DESK_D = (214, 92, 64)
BEZEL = (52, 48, 92)
SCREEN = (26, 34, 72)
SCREEN_L = (38, 48, 96)
CYAN = (110, 240, 255)
GREEN_T = (140, 255, 170)
PINK_T = (255, 150, 200)
SEND_G = (46, 204, 110)
SEND_D = (30, 160, 84)
CAT = (118, 140, 178)
CAT_D = (86, 106, 144)
CAT_L = (152, 172, 204)
CREAM = (255, 242, 220)
PINK = (255, 140, 160)
PINK_D = (240, 104, 132)
EYE_G = (64, 190, 110)
KEY = (255, 244, 222)
KEY_D = (232, 214, 186)
KBASE = (84, 62, 140)
RED = (255, 84, 84)
GOLD = (255, 196, 48)
WHITE = (255, 255, 255)
BLUSH = (255, 170, 170)

buf = bytearray(BW * BH * 3)


def _span(y, x0, x1, col):
    if y < 0 or y >= BH:
        return
    x0 = max(0, int(x0))
    x1 = min(BW - 1, int(x1))
    if x1 < x0:
        return
    row = (y * BW + x0) * 3
    buf[row:row + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS)):
        _span(y, x0 * SS, x1 * SS, col)


def ellipse(cx, cy, rx, ry, col, outline=0):
    if outline:
        ellipse(cx, cy, rx + outline, ry + outline, INK)
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, (cx - dx) * SS, (cx + dx) * SS, col)


def circle(cx, cy, r, col, outline=0):
    ellipse(cx, cy, r, r, col, outline)


def rrect(x0, y0, x1, y1, r, col, outline=0):
    if outline:
        rrect(x0 - outline, y0 - outline, x1 + outline, y1 + outline,
              r + outline, INK)
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, col)


def poly(points, col, outline=0):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        xs = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, xs[i] * SS, xs[i + 1] * SS, col)
    if outline:
        for i in range(len(points)):
            line(points[i], points[(i + 1) % len(points)], outline, INK)


def line(p, q, width, col):
    dist = math.hypot(q[0] - p[0], q[1] - p[1])
    steps = max(1, int(dist * SS / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
               width / 2, col)


def arc(cx, cy, r, a0, a1, width, col, ry=None):
    ry = r if ry is None else ry
    steps = max(8, int(abs(a1 - a0) * r / 3))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + ry * math.sin(a), width / 2, col)


# Tiny 5x7 bitmap font, just the glyphs the screen needs.
FONT = {
    "a": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "s": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "d": [0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C],
    "f": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "g": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0E],
    "h": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "j": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "k": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "l": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "w": [0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11],
    "e": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "r": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "t": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "y": [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    "z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "x": [0x11, 0x0A, 0x04, 0x04, 0x04, 0x0A, 0x11],
    "c": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    "v": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "b": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "n": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "m": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "p": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    ";": [0x00, 0x04, 0x00, 0x00, 0x04, 0x04, 0x08],
    ",": [0x00, 0x00, 0x00, 0x00, 0x04, 0x04, 0x08],
    ".": [0x00, 0x00, 0x00, 0x00, 0x00, 0x04, 0x04],
    "/": [0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "D": [0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C],
    " ": [0, 0, 0, 0, 0, 0, 0],
}


def text(x, y, s, scale, col):
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row, bits in enumerate(glyph):
            for bit in range(5):
                if bits & (0x10 >> bit):
                    rect(x + bit * scale, y + row * scale,
                         x + (bit + 1) * scale - 1,
                         y + (row + 1) * scale - 1, col)
        x += 6 * scale


def background():
    # Teal wall, vertical gradient, warm glow disc behind the monitor
    # so the dark screen and the cat both pop against it.
    for yy in range(BH):
        t = yy / BH
        col = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t)
                    for i in range(3))
        _span(yy, 0, BW - 1, col)
    circle(512, 300, 430, GLOW)
    circle(512, 300, 430, GLOW)
    # Coral desk the keyboard sits on.
    rect(0, 812, W, H, DESK)
    rect(0, 812, W, 830, DESK_D)
    line((0, 812), (W, 812), 7, INK)


def monitor():
    # Stand first (mostly hidden behind the cat), then bezel + screen.
    rect(472, 486, 552, 700, BEZEL)
    ellipse(512, 712, 190, 30, BEZEL, outline=6)
    rrect(140, 44, 884, 510, 34, BEZEL, outline=8)
    rrect(178, 82, 846, 472, 20, SCREEN)
    # Title bar dots.
    for i, col in enumerate((RED, GOLD, SEND_G)):
        circle(216 + i * 44, 112, 13, col)
    line((178, 140), (846, 140), 4, SCREEN_L)
    # The evidence: glowing gibberish, home-row first, then the long
    # run of p's where the paw rested, cursor block blinking after it.
    text(208, 154, "asdfghjkl;asdfghjkl;", 5, CYAN)
    text(208, 210, "qwerty zxcvbnm,./", 5, GREEN_T)
    text(208, 266, "pppppppppppppp", 5, PINK_T)
    rect(208 + 14 * 30 + 8, 266, 208 + 14 * 30 + 30, 266 + 35, CYAN)
    # Big green SEND button clear of the head, cursor arrow hovering
    # over it: the crime is one click from being mailed to somebody.
    rrect(684, 356, 840, 438, 22, SEND_G, outline=7)
    text(712, 378, "SEND", 6, WHITE)
    poly([(800, 418), (800, 478), (818, 462), (830, 486), (846, 478),
          (834, 454), (856, 454)], WHITE, outline=6)


def keyboard():
    # Purple base as a foreground strip across the bottom, cream
    # keycaps in three rows plus a space bar. Drawn over the cat's
    # lower body so the cat reads as sitting ON it, paws on the keys.
    poly([(64, 866), (960, 866), (1012, 1024), (12, 1024)], KBASE,
         outline=8)
    rows = [(880, 96, 928), (918, 82, 942), (956, 68, 956)]
    for row_y, x_start, x_end in rows:
        x = x_start
        while x + 54 <= x_end:
            rrect(x, row_y, x + 54, row_y + 30, 7, KEY, outline=4)
            rect(x + 6, row_y + 21, x + 48, row_y + 26, KEY_D)
            x += 66
    # Space bar along the front edge, over the middle keys.
    rrect(362, 956, 662, 986, 8, KEY, outline=4)


def cat():
    # Tail curling up the left side, cream tip, drawn first.
    tail = [(280, 940), (172, 922), (120, 836), (132, 752)]
    for i in range(len(tail) - 1):
        line(tail[i], tail[i + 1], 74, INK)
    for i in range(len(tail) - 1):
        line(tail[i], tail[i + 1], 60, CAT)
    circle(136, 742, 34, CREAM, outline=6)
    arc(142, 824, 34, 2.6, 5.6, 13, CAT_D)
    arc(168, 900, 34, 2.6, 5.6, 13, CAT_D)

    # Body sitting squarely on the keyboard, cream belly, haunches.
    ellipse(512, 822, 292, 198, CAT, outline=8)
    ellipse(272, 884, 112, 84, CAT, outline=7)
    ellipse(752, 884, 112, 84, CAT, outline=7)
    ellipse(512, 862, 182, 138, CREAM)
    arc(336, 792, 60, 3.4, 5.4, 15, CAT_D)
    arc(688, 792, 60, -0.3, 1.7, 15, CAT_D)
    # Keyboard strip in front of the lower body; paws land on it next.
    keyboard()
    # Left front paw resting flat on the keys.
    ellipse(262, 946, 78, 46, CAT_L, outline=7)
    for dx in (-40, 0, 40):
        line((262 + dx, 914), (262 + dx, 942), 8, INK)

    # Raised left paw beside the cheek: pads out, "wasn't me".
    line((344, 776), (262, 640), 108, INK)
    line((344, 776), (262, 640), 92, CAT)
    ellipse(250, 592, 64, 76, CAT_L, outline=7)
    ellipse(250, 616, 30, 24, PINK)
    for dx, dy in ((-38, -34), (0, -48), (38, -34)):
        ellipse(250 + dx, 592 + dy, 15, 19, PINK)

    # Ears, then the huge head, sized so the gibberish and the SEND
    # button stay visible above and beside it.
    poly([(352, 428), (318, 272), (482, 352)], CAT, outline=8)
    poly([(672, 428), (706, 272), (542, 352)], CAT, outline=8)
    poly([(362, 396), (346, 316), (436, 360)], PINK)
    poly([(662, 396), (678, 316), (588, 360)], PINK)
    circle(512, 562, 208, CAT, outline=8)
    # Forehead stripes and cheek fluff marks.
    for dx in (-58, 0, 58):
        line((512 + dx, 382), (512 + dx, 432), 16, CAT_D)
    arc(342, 652, 44, 2.8, 4.4, 13, CAT_D)
    arc(682, 652, 44, -1.3, 0.3, 13, CAT_D)

    # Cream muzzle, blush, whiskers.
    ellipse(512, 660, 122, 80, CREAM)
    ellipse(352, 644, 42, 25, BLUSH)
    ellipse(672, 644, 42, 25, BLUSH)
    for sgn in (-1, 1):
        for dy, tilt in ((-16, -26), (4, 0), (24, 26)):
            line((512 + sgn * 88, 648 + dy),
                 (512 + sgn * 226, 648 + dy + tilt), 7, WHITE)

    # Enormous innocent eyes rolled up at the viewer, raised brows.
    for ex in (432, 592):
        circle(ex, 536, 60, WHITE, outline=7)
        circle(ex - 9, 520, 33, EYE_G)
        circle(ex - 9, 520, 16, INK)
        circle(ex - 21, 505, 11, WHITE)
        circle(ex + 6, 536, 6, WHITE)
        arc(ex, 464, 50, math.pi * 1.15, math.pi * 1.85, 13, INK)
    # Tiny pink nose and small o-shaped mouth: caught, saying nothing.
    poly([(489, 630), (535, 630), (512, 655)], PINK_D, outline=5)
    ellipse(512, 688, 16, 20, INK)
    ellipse(512, 696, 9, 10, PINK)

    # Crooked golden halo, tilted over one ear -- the extra gag.
    for i in range(90):
        a = 2 * math.pi * i / 90
        x = 512 + 150 * math.cos(a)
        y = 308 + 38 * math.sin(a) + 32 * math.cos(a)
        circle(x, y, 13, INK)
    for i in range(90):
        a = 2 * math.pi * i / 90
        x = 512 + 150 * math.cos(a)
        y = 308 + 38 * math.sin(a) + 32 * math.cos(a)
        circle(x, y, 9, GOLD)

    # Right paw still planted on the keys, pressing a glowing red
    # keycap; its neighbour has popped clean off and is flying away.
    rrect(646, 896, 858, 982, 14, RED, outline=7)
    line((678, 792), (742, 910), 112, INK)
    line((678, 792), (742, 910), 96, CAT)
    ellipse(752, 942, 82, 52, CAT_L, outline=7)
    for dx in (-42, 0, 42):
        line((752 + dx, 908), (752 + dx, 938), 8, INK)
    poly([(856, 768), (912, 788), (896, 844), (840, 824)], KEY,
         outline=6)
    text(862, 792, "p", 4, INK)
    arc(852, 812, 66, 2.9, 4.2, 9, WHITE)
    arc(852, 812, 92, 2.9, 4.2, 9, WHITE)


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * BW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            raw += bytes((r // 4, g // 4, b // 4))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    background()
    monitor()
    cat()
    png = encode_png()
    if len(png) > 1048576:
        raise ValueError(f"gate fail: {len(png)} bytes over 1 MiB")
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    with open(out, "wb") as fh:
        fh.write(png)
    print(f"wrote {W}x{H} PNG, {len(png)} bytes to {out}")


if __name__ == "__main__":
    main()
