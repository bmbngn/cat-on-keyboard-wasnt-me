"""Alibi: the fish did it -- paw still on ENTER.

One-frame gag for "Deny Everything: The Cat on the Keyboard":
a huge blue-grey tabby sits ON the keyboard, one paw still planted
on the glowing red ENTER key under a monitor full of gibberish email
already SENT to EVERYONE, the other paw pointing accusingly at the
goldfish -- the only witness, who has no paws at all. Aeroplane
ears, side-eye pupils and a tiny o mouth sell the denial; the
written alibi on the sticky note ("THE FISH >") is obviously false.
That is the joke, and it must read at thumbnail size.

Pure standard library on purpose: the grading sandbox is a bare
python3.13 with no network and no third-party packages, so this
file carries its own tiny rasteriser (scanline shapes at 2x,
box-downscaled for anti-aliasing) and its own PNG encoder. It
writes /output/entry.png at exactly 1024x1024, well under 1 MiB.
ENTRY_OUT redirects the same image for local testing.
"""

import math
import os
import struct
import zlib

S = 2                      # supersample factor; coords are 1024-space
W = H = 1024
CW, CH = W * S, H * S

INK = (36, 42, 72)         # deep navy outline, never pure black
WALL = (94, 199, 188)      # saturated teal wall
WALL_D = (66, 172, 164)
CREAM = (255, 242, 210)    # halo spotlight behind the cat
DESK = (198, 124, 72)
DESK_D = (158, 92, 50)
SCREEN = (236, 249, 255)
KEY = (246, 248, 252)
KEY_D = (198, 208, 228)
RED = (232, 58, 66)
FUR = (138, 162, 190)      # blue-grey tabby, so the orange fish pops
FUR_D = (98, 122, 150)
BELLY = (241, 245, 249)
PINK = (244, 128, 148)
FISH = (255, 138, 38)
FISH_D = (255, 170, 70)
WATER = (104, 198, 244)
BOWL = (212, 240, 250)
YELLOW = (255, 212, 60)
WHITE = (255, 255, 255)
GREEN = (88, 202, 126)
GREY_TXT = (66, 80, 118)

canvas = bytearray(bytes(WALL) * (CW * CH))


def _span(y, x0, x1, rgb):
    """Fill one horizontal run on the supersampled canvas."""
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        _span(y, int(x0 * S), int(x1 * S), rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((yy / S - cy) / ry) ** 2
        if t > 1:
            continue
        dx = rx * math.sqrt(1 - t)
        _span(yy, int((cx - dx) * S), int((cx + dx) * S), rgb)


def ellipse_box(box, rgb, outline=None, ow=6):
    x0, y0, x1, y1 = box
    if outline:
        ellipse((x0 + x1) / 2, (y0 + y1) / 2,
                (x1 - x0) / 2 + ow / 2, (y1 - y0) / 2 + ow / 2, outline)
    ellipse((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, rgb)


def ring(cx, cy, rx, ry, rgb, w=6):
    """Ellipse outline: stamp small discs along the rim."""
    steps = max(48, int(2 * math.pi * max(rx, ry)))
    for i in range(steps + 1):
        a = 2 * math.pi * i / steps
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                w / 2, w / 2, rgb)


def poly(pts, rgb):
    """Scanline polygon fill (even-odd), coords in 1024-space."""
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, int(xs[i] * S), int(xs[i + 1] * S), rgb)


def poly_outlined(pts, rgb, outline=INK, ow=6):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    big = []
    for x, y in pts:                       # push each vertex out by ow/2
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy) or 1
        big.append((x + dx / d * ow / 2, y + dy / d * ow / 2))
    poly(big, outline)
    poly(pts, rgb)


def rrect(x0, y0, x1, y1, r, rgb, outline=None, ow=6):
    if outline:
        rrect(x0 - ow / 2, y0 - ow / 2, x1 + ow / 2, y1 + ow / 2,
              r + ow / 2, outline)
    rect(x0 + r, y0, x1 - r, y1, rgb)
    rect(x0, y0 + r, x1, y1 - r, rgb)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, rgb)


def line(x1, y1, x2, y2, rgb, w=6):
    """Thick line with round caps: offset quad plus end discs."""
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d * w / 2, dx / d * w / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], rgb)
    ellipse(x1, y1, w / 2, w / 2, rgb)
    ellipse(x2, y2, w / 2, w / 2, rgb)


def polyline(pts, rgb, w=6):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rgb, w)


# 5x7 bitmap font, only the glyphs this picture needs. Each row is a
# 5-bit mask, MSB = leftmost pixel. Text is drawn as scaled blocks,
# optionally dilated one block right/down for a bold poster weight.
FONT = {
    "A": (14, 17, 17, 31, 17, 17, 17), "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14), "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31), "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15), "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14), "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17), "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17), "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14), "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13), "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30), "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14), "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17), "X": (17, 10, 4, 4, 4, 10, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4), "Z": (31, 1, 2, 4, 8, 16, 31),
    " ": (0, 0, 0, 0, 0, 0, 0), "!": (4, 4, 4, 4, 4, 0, 4),
    ":": (0, 4, 0, 0, 0, 4, 0), ";": (0, 4, 0, 0, 4, 4, 8),
    ",": (0, 0, 0, 0, 4, 4, 8), ".": (0, 0, 0, 0, 0, 0, 4),
    ">": (8, 4, 2, 1, 2, 4, 8), "'": (4, 4, 8, 0, 0, 0, 0),
    "-": (0, 0, 0, 14, 0, 0, 0),
}


def text_width(s, size):
    return len(s) * 6 * size / 7 - size / 7


def text(cx, cy, s, size, rgb, bold=True, align="c"):
    """Draw s centred (or left-aligned) at (cx, cy); size = cap height."""
    u = size / 7                       # one font pixel, 1024-space
    x = cx - text_width(s, size) / 2 if align == "c" else cx
    y = cy - size / 2
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                if glyph[row] >> (4 - col) & 1:
                    rect(x + col * u, y + row * u,
                         x + (col + 1) * u, y + (row + 1) * u, rgb)
                    if bold:           # dilate for poster weight
                        rect(x + col * u + u * 0.55, y + row * u,
                             x + (col + 1) * u + u * 0.55,
                             y + (row + 1) * u, rgb)
        x += 6 * u


def draw_room():
    rect(0, 0, W, H, WALL)
    for cx, cy, r in ((110, 96, 44), (962, 540, 30), (52, 470, 28)):
        ellipse(cx, cy, r, r, WALL_D)            # wallpaper dots
    ellipse(345, 405, 338, 338, CREAM)           # halo = spotlight
    rect(0, 802, W, H, DESK)
    rect(0, 802, W, 826, DESK_D)
    for x in (150, 430, 710, 930):               # desk plank seams
        line(x, 840, x - 24, 1024, DESK_D, 5)


def draw_monitor():
    """Top-right monitor: gibberish email already SENT to EVERYONE."""
    rrect(516, 38, 1000, 478, 26, INK)
    rrect(548, 70, 968, 418, 14, SCREEN)
    rect(704, 478, 796, 526, INK)                # stand neck + foot
    rrect(640, 520, 860, 548, 10, INK)
    rrect(548, 70, 968, 126, 14, (210, 230, 248))  # header bar
    for cx, rgb in ((578, RED), (614, YELLOW), (650, GREEN)):
        ellipse(cx, 98, 13, 13, rgb)
    text(818, 99, "TO: EVERYONE", 27, INK)
    lines = ("ASDFGHJKL;;;", "QQQQWWWW", "ZXCVBNM,,,", "PPPPOOOO")
    for i, s in enumerate(lines):                # the crime, in type
        text(598, 182 + i * 60, s, 33, GREY_TXT, align="l")
    # red SENT! stamp slapped over the gibberish, bottom-right
    rrect(716, 318, 956, 404, 16, RED)
    rrect(728, 330, 944, 392, 10, SCREEN)
    text(836, 362, "SENT!", 44, RED)
    # sticky note on the frame: the written alibi, arrow at the fish
    rrect(604, 428, 888, 512, 10, YELLOW, outline=INK, ow=5)
    text(748, 471, "THE FISH >", 31, INK)


def draw_fishbowl():
    """The accused: a goldfish with no paws, deeply offended."""
    ellipse_box((722, 548, 994, 856), BOWL, outline=INK, ow=6)
    ellipse(858, 716, 116, 112, WATER)
    line(752, 588, 964, 588, INK, 6)             # bowl rim
    for gx in (786, 846, 906):                   # gravel
        ellipse_box((gx, 786, gx + 46, 820), (255, 196, 92),
                    outline=INK, ow=3)
    poly_outlined([(884, 686), (952, 634), (944, 702), (952, 770),
                   (884, 720)], FISH_D, ow=5)    # tail
    ellipse_box((766, 642, 908, 772), FISH, outline=INK, ow=6)
    ring(842, 707, 34, 52, INK, 5)               # gill curve (full ring
    ellipse(848, 707, 30, 48, FISH)              #  masked back to an arc)
    ellipse_box((784, 668, 838, 722), WHITE, outline=INK, ow=4)
    ellipse(812, 695, 11, 11, INK)               # scandalised eye
    ellipse(816, 690, 4, 4, WHITE)
    ring(782, 734, 12, 12, INK, 5)               # tiny shocked o mouth
    line(790, 652, 826, 636, INK, 7)             # angry brow
    for bx, by, br in ((814, 612, 12), (852, 584, 9), (888, 604, 7)):
        ring(bx, by, br, br, WHITE, 4)           # bubbles
    polyline([(748, 640), (736, 700), (748, 762)], WHITE, 8)  # glass shine


def draw_keyboard():
    """Wide keyboard across the desk; ENTER is the crime scene."""
    poly([(42, 840), (712, 800), (800, 996), (12, 1012)], INK)
    for ri, (y, kh) in enumerate(((852, 26), (894, 30), (938, 34))):
        x = 62 - ri * 8
        while x < 470:                           # keys left of ENTER
            kw = 52 + ri * 4
            rrect(x, y, x + kw, y + kh, 7, KEY if ri else KEY_D,
                  outline=INK, ow=3)
            x += kw + 12
    rrect(500, 882, 752, 972, 14, RED, outline=INK, ow=5)
    text(708, 928, "ENTER", 24, WHITE)           # clear of the paw
    ring(586, 896, 92, 66, YELLOW, 8)            # glow ring at the paw


def draw_cat():
    """Huge tabby sitting on the keyboard, mid-denial.

    Aeroplane ears, brows up, pupils slid sideways toward the fish,
    tiny o mouth, one sweat drop. The near paw stays planted on
    ENTER; the far paw points straight at the goldfish. Guilt and
    alibi in one glance -- the face is the thumbnail.
    """
    polyline([(168, 822), (72, 792), (54, 692), (94, 618)], FUR_D, 46)
    line(66, 732, 98, 718, INK, 8)               # tail stripes
    line(58, 674, 92, 666, INK, 8)
    ellipse_box((112, 498, 608, 900), FUR, outline=INK, ow=7)  # body
    ellipse(360, 748, 148, 138, BELLY)
    for sx in (172, 548):                        # flank stripes
        line(sx, 624, sx + (26 if sx < 300 else -26), 706, FUR_D, 13)
    poly_outlined([(148, 306), (60, 196), (254, 192)], FUR, ow=7)
    poly_outlined([(556, 306), (648, 196), (452, 192)], FUR, ow=7)
    poly([(156, 276), (112, 220), (224, 220)], PINK)   # inner ears
    poly([(550, 276), (594, 220), (482, 220)], PINK)
    ellipse_box((88, 162, 624, 672), FUR, outline=INK, ow=8)   # head
    ellipse(356, 552, 164, 102, BELLY)           # muzzle patch
    for i, sx in enumerate((288, 356, 424)):     # forehead stripes
        line(sx, 196, sx + (i - 1) * 10, 270, FUR_D, 15)
    for sx in (124, 588):                        # cheek stripes
        line(sx, 424, sx + (46 if sx < 300 else -46), 450, FUR_D, 12)
    for ex in (234, 478):                        # wide innocent eyes,
        ellipse_box((ex - 78, 318, ex + 78, 482), WHITE, outline=INK, ow=6)
        ellipse(ex + 34, 408, 29, 38, INK)       # pupils slid to the fish
        ellipse(ex + 44, 392, 9, 11, WHITE)
        brow = [(ex + 84 * math.cos(math.radians(a)),
                 368 + 62 * math.sin(math.radians(a)))
                for a in range(205, 336, 13)]    # raised guilty brows
        polyline(brow, INK, 10)
    poly_outlined([(328, 510), (384, 510), (356, 544)], PINK, ow=4)
    ellipse_box((336, 562, 376, 606), (118, 50, 64), outline=INK, ow=4)
    for wy, tilt in ((500, -16), (536, 0), (572, 16)):   # whiskers
        line(192, wy, 60, wy + tilt, INK, 5)
        line(520, wy, 656, wy + tilt, INK, 5)
    poly_outlined([(80, 262), (58, 312), (102, 312)], WATER, ow=4)
    ellipse(80, 312, 22, 20, WATER)              # sweat drop
    # accusing arm: shoulder straight at the goldfish bowl
    line(548, 644, 702, 628, INK, 74)
    line(548, 644, 702, 628, FUR, 60)
    ellipse_box((670, 586, 758, 670), BELLY, outline=INK, ow=6)
    line(736, 614, 792, 606, INK, 30)            # pointing toe
    line(736, 614, 792, 606, BELLY, 20)
    for tx in (700, 726):
        line(tx, 596, tx, 624, INK, 4)
    # planted paw: arm down onto the red ENTER key, beans showing,
    # shifted left so the ENTER label stays readable beside it
    line(452, 758, 568, 880, INK, 80)
    line(452, 758, 568, 880, FUR, 66)
    ellipse_box((512, 840, 656, 944), BELLY, outline=INK, ow=6)
    ellipse_box((558, 882, 612, 928), PINK, outline=INK, ow=3)
    for tx, ty in ((532, 860), (574, 850), (612, 860)):
        ellipse_box((tx, ty, tx + 30, ty + 34), PINK, outline=INK, ow=3)
    for kx, ky, ch in ((648, 742, "Q"), (694, 820, "P")):  # flying keys
        rrect(kx, ky, kx + 54, ky + 54, 9, KEY, outline=INK, ow=4)
        text(kx + 27, ky + 28, ch, 32, INK)


def downscale():
    """Box-average the 2x canvas to 1024x1024 RGB rows."""
    out = bytearray(W * H * 3)
    src, stride = canvas, CW * 3
    for y in range(H):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * W * 3
        for x in range(W):
            i = r0 + 6 * x
            j = r1 + 6 * x
            out[o] = (src[i] + src[i + 3] + src[j] + src[j + 3]) >> 2
            out[o + 1] = (src[i + 1] + src[i + 4] + src[j + 1]
                          + src[j + 4]) >> 2
            out[o + 2] = (src[i + 2] + src[i + 5] + src[j + 2]
                          + src[j + 5]) >> 2
            o += 3
    return out


def png_bytes(rgb):
    """Minimal PNG encoder: IHDR + one zlib IDAT + IEND."""
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)                            # filter: none
        raw += rgb[y * row:(y + 1) * row]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw_room()
    draw_monitor()
    draw_fishbowl()
    draw_keyboard()
    draw_cat()
    data = png_bytes(downscale())
    dest = os.environ.get("ENTRY_OUT", "/output/entry.png")
    parent = os.path.dirname(dest)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(data)
    print("wrote %s %dx%d %d bytes" % (dest, W, H, len(data)))


if __name__ == "__main__":
    main()
