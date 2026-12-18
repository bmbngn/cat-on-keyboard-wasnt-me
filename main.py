"""Deny Everything: the cat blames the goldfish.

One-frame gag, drawn procedurally at 2x and downscaled to 1024x1024:
a huge grey tabby sits ON the keyboard, one paw still planted on the
glowing ENTER key under a screen of sent gibberish, while the other
paw points accusingly at the goldfish -- the only witness, who has no
paws at all. The alibi is specific, visual, and obviously false:
that is the joke, and it must read at thumbnail size with no caption.
"""

import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor; all coordinates below are in 1024-space
W = H = 1024

INK = (38, 44, 74)          # deep navy outline, never pure black
WALL = (116, 205, 196)      # saturated teal wall
WALL_D = (84, 178, 170)
CREAM = (255, 243, 214)
DESK = (196, 124, 74)
DESK_D = (160, 94, 52)
SCREEN = (238, 250, 255)
KEY = (245, 247, 252)
KEY_D = (203, 211, 230)
RED = (235, 64, 72)
FUR = (141, 163, 188)       # blue-grey tabby, so the orange fish pops
FUR_D = (104, 126, 152)
BELLY = (240, 244, 248)
PINK = (244, 130, 150)
FISH = (255, 140, 40)
WATER = (110, 200, 245)
YELLOW = (255, 214, 64)


def font(size, bold=True):
    """DejaVu when present (grader images ship it), else Pillow default."""
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for root in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        try:
            return ImageFont.truetype(root + name, size * S)
        except OSError:
            continue
    return ImageFont.load_default(size=size * S)


def scaled(box):
    return [v * S for v in box]


class Pen:
    """Thin wrapper so every shape is authored in 1024-space."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img)

    def ellipse(self, box, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.ellipse(scaled(box), **kw)

    def rect(self, box, **kw):
        if "width" in kw:
            kw["width"] *= S
        if "radius" in kw:
            kw["radius"] *= S
            self.d.rounded_rectangle(scaled(box), **kw)
        else:
            self.d.rectangle(scaled(box), **kw)

    def poly(self, pts, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.polygon([(x * S, y * S) for x, y in pts], **kw)

    def line(self, pts, **kw):
        kw["width"] = kw.get("width", 4) * S
        kw.setdefault("joint", "curve")  # smooth elbows on tail/arms
        self.d.line([(x * S, y * S) for x, y in pts], **kw)

    def arc(self, box, a0, a1, **kw):
        kw["width"] = kw.get("width", 4) * S
        self.d.arc(scaled(box), a0, a1, **kw)

    def text(self, xy, s, size, fill, anchor="mm"):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size),
                    fill=fill, anchor=anchor)


def draw_room(p):
    """Teal wall, a cream halo behind the cat, warm desk below."""
    p.rect([0, 0, W, H], fill=WALL)
    for cx, cy, r in ((120, 110, 46), (950, 90, 34), (60, 430, 30)):
        p.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WALL_D)
    p.ellipse([40, 90, 660, 710], fill=CREAM)          # halo = spotlight
    p.rect([0, 806, W, H], fill=DESK)
    p.rect([0, 806, W, 830], fill=DESK_D)
    for x in (140, 420, 700, 920):                     # desk plank seams
        p.line([(x, 838), (x - 26, 1024)], fill=DESK_D, width=5)


def draw_monitor(p):
    """Monitor top-right: gibberish email already SENT, sticky alibi."""
    p.rect([496, 52, 994, 512], fill=INK, radius=26)
    p.rect([528, 84, 962, 446], fill=SCREEN, radius=14)
    p.rect([700, 512, 790, 560], fill=INK)             # stand neck
    p.rect([636, 552, 854, 578], fill=INK, radius=10)
    # email header bar + gibberish body, big enough to read as gibberish
    p.rect([528, 84, 962, 138], fill=(214, 232, 248), radius=14)
    p.ellipse([552, 98, 578, 124], fill=RED)
    p.ellipse([590, 98, 616, 124], fill=YELLOW)
    p.ellipse([628, 98, 654, 124], fill=(92, 205, 130))
    p.text((800, 112), "To: EVERYONE", 30, INK)
    lines = ["asdfghjkl;;;", "qqqqwwww", "zxcvbnm,,,", "ppppoooo"]
    for i, s in enumerate(lines):
        p.text((618, 196 + i * 62), s, 44, (70, 84, 120), anchor="lm")
    # red SENT stamp, slapped on crooked over the gibberish
    stamp = Image.new("RGBA", (340 * S, 120 * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([6 * S, 6 * S, 334 * S, 114 * S], radius=18 * S,
                         outline=RED + (255,), width=9 * S)
    sd.text((170 * S, 60 * S), "SENT!", font=font(64), fill=RED + (255,),
            anchor="mm")
    stamp = stamp.rotate(12, expand=True, resample=Image.BICUBIC)
    return stamp  # pasted by caller (needs the base image)


def draw_keyboard(p):
    """Wide keyboard across the desk; ENTER is the crime scene."""
    p.poly([(46, 836), (706, 796), (796, 992), (16, 1006)],
           fill=INK)
    rows = [(856, 26), (898, 30), (942, 34)]            # y, key height
    for ri, (y, kh) in enumerate(rows):
        x = 66 - ri * 8
        while x < 640:
            kw = 52 + ri * 4
            p.rect([x, y, x + kw, y + kh], fill=KEY if ri else KEY_D,
                   outline=INK, width=3, radius=7)
            x += kw + 12
    # the ENTER key: oversized, red, glowing ring where the paw lands
    p.rect([512, 884, 742, 968], fill=RED, outline=INK, width=5, radius=14)
    p.text((700, 940), "ENTER", 24, (255, 255, 255))  # clear of the paw
    p.ellipse([504, 832, 662, 950], outline=YELLOW, width=7)


def draw_fishbowl(p):
    """The accused: a goldfish with no paws, looking deeply offended."""
    # glass bowl on the desk, right of the keyboard
    p.ellipse([726, 560, 992, 852], fill=(214, 242, 252), outline=INK, width=6)
    p.ellipse([744, 612, 974, 836], fill=WATER)
    p.ellipse([726, 560, 992, 640], outline=INK, width=6)   # rim
    for gx in (790, 850, 910):                               # gravel
        p.ellipse([gx, 792, gx + 44, 824], fill=(255, 196, 92), outline=INK, width=3)
    # fish body facing the cat (left), tail to the right
    p.poly([(880, 690), (948, 640), (940, 706), (948, 772), (880, 722)],
           fill=(255, 170, 70), outline=INK, width=5)
    p.ellipse([770, 646, 906, 770], fill=FISH, outline=INK, width=6)
    p.arc([806, 656, 872, 760], 100, 260, fill=INK, width=5)  # gill curve
    # one huge scandalised eye + tiny shocked o mouth
    p.ellipse([786, 672, 836, 722], fill=(255, 255, 255), outline=INK, width=4)
    p.ellipse([800, 688, 822, 710], fill=INK)
    p.ellipse([806, 692, 814, 700], fill=(255, 255, 255))
    p.ellipse([772, 724, 796, 748], outline=INK, width=5)
    p.line([(792, 652), (826, 638)], fill=INK, width=6)       # angry brow
    for bx, by, br in ((812, 612, 12), (848, 584, 9), (884, 604, 7)):
        p.ellipse([bx - br, by - br, bx + br, by + br],
                  outline=(255, 255, 255), width=4)           # bubbles
    p.arc([756, 600, 830, 800], 130, 205, fill=(255, 255, 255), width=8)


def draw_cat(p):
    """Huge tabby sitting on the keyboard, mid-denial.

    Expression carries the gag: ears flattened sideways, brows up,
    pupils slid sideways toward the fish, tiny o mouth, sweat drops.
    Right paw (viewer centre) stays planted on ENTER; left paw points
    straight at the goldfish. Guilt and alibi in one glance.
    """
    # tail curling out left, striped, tip flicking up
    p.line([(170, 820), (70, 790), (52, 690), (92, 620)], fill=FUR_D, width=44)
    p.line([(66, 730), (96, 716)], fill=INK, width=8)
    p.line([(58, 672), (90, 664)], fill=INK, width=8)
    # body seated on the keys, cream belly
    p.ellipse([118, 500, 604, 896], fill=FUR, outline=INK, width=7)
    p.ellipse([216, 612, 508, 884], fill=BELLY)
    for sx in (176, 540):                                     # flank stripes
        p.line([(sx, 620), (sx + (26 if sx < 300 else -26), 700)],
               fill=FUR_D, width=13)
    # flattened ears (guilty aeroplane ears), pink inners
    p.poly([(150, 300), (66, 196), (252, 196)], fill=FUR, outline=INK, width=7)
    p.poly([(560, 300), (648, 196), (462, 196)], fill=FUR, outline=INK, width=7)
    p.poly([(158, 272), (116, 220), (222, 222)], fill=PINK)
    p.poly([(552, 272), (596, 220), (490, 222)], fill=PINK)
    # the huge head -- face is the thumbnail
    p.ellipse([96, 168, 620, 668], fill=FUR, outline=INK, width=8)
    p.ellipse([196, 452, 522, 652], fill=BELLY)               # muzzle patch
    for i, sx in enumerate((292, 358, 424)):                  # forehead stripes
        p.line([(sx, 196), (sx + (i - 1) * 10, 268)], fill=FUR_D, width=15)
    for sx, sy in ((128, 420), (588, 420)):                   # cheek stripes
        p.line([(sx, sy), (sx + (44 if sx < 300 else -44), sy + 26)],
               fill=FUR_D, width=12)
    # wide innocent eyes, pupils slid right toward the fish
    for ex in (238, 478):
        p.ellipse([ex - 76, 320, ex + 76, 478], fill=(255, 255, 255),
                   outline=INK, width=6)
        p.ellipse([ex + 6, 372, ex + 62, 446], fill=INK)     # pupil, side-eye
        p.ellipse([ex + 20, 384, ex + 38, 404], fill=(255, 255, 255))
        p.arc([ex - 84, 272, ex + 84, 372], 205, 335, fill=INK, width=10)
    # nose, tiny o mouth, whiskers
    p.poly([(332, 512), (386, 512), (359, 544)], fill=PINK, outline=INK, width=4)
    p.ellipse([340, 562, 380, 604], fill=(120, 52, 66), outline=INK, width=4)
    for wy, tilt in ((500, -16), (536, 0), (572, 16)):
        p.line([(196, wy), (66, wy + tilt)], fill=INK, width=5)
        p.line([(522, wy), (652, wy + tilt)], fill=INK, width=5)
    # sweat drops flying off the denial
    for dx, dy in ((84, 300),):
        p.poly([(dx, dy - 34), (dx - 20, dy + 14), (dx + 20, dy + 14)],
               fill=WATER, outline=INK, width=4)
        p.ellipse([dx - 20, dy - 2, dx + 20, dy + 34], fill=WATER,
                  outline=INK, width=4)
    # accusing arm: from shoulder straight at the goldfish bowl
    p.line([(548, 640), (700, 626)], fill=FUR, width=64)
    p.line([(548, 640), (700, 626)], fill=INK, width=70)      # (under-stroke trick
    p.line([(548, 640), (700, 626)], fill=FUR, width=56)      #  redrawn thinner)
    p.ellipse([672, 588, 756, 668], fill=BELLY, outline=INK, width=6)
    p.line([(736, 612), (786, 606)], fill=BELLY, width=26)    # pointing toe
    p.line([(736, 612), (786, 606)], fill=INK, width=5)
    for tx in (700, 726):
        p.line([(tx, 596), (tx, 622)], fill=INK, width=4)     # toe separations
    # planted paw: arm down onto the red ENTER key, beans showing,
    # shifted left so the ENTER label stays readable beside it
    p.line([(452, 760), (566, 878)], fill=INK, width=78)
    p.line([(452, 760), (566, 878)], fill=FUR, width=64)
    p.ellipse([514, 842, 652, 940], fill=BELLY, outline=INK, width=6)
    p.ellipse([560, 882, 610, 926], fill=PINK, outline=INK, width=3)
    for tx, ty in ((536, 862), (576, 852), (614, 862)):
        p.ellipse([tx, ty, tx + 30, ty + 34], fill=PINK, outline=INK, width=3)
    # keycaps knocked airborne by the scramble
    for kx, ky, ch in ((646, 748, "Q"), (692, 822, "P")):
        p.rect([kx, ky, kx + 52, ky + 52], fill=KEY, outline=INK, width=4, radius=9)
        p.text((kx + 26, ky + 27), ch, 30, INK)


def main():
    img = Image.new("RGB", (W * S, H * S), WALL)
    p = Pen(img)
    draw_room(p)
    stamp = draw_monitor(p)
    draw_keyboard(p)
    draw_fishbowl(p)
    draw_cat(p)
    img.paste(stamp, (640 * S, 300 * S), stamp)
    # sticky note on the monitor frame: the written alibi
    sticky = Image.new("RGBA", (236 * S, 92 * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sticky)
    sd.rounded_rectangle([4 * S, 4 * S, 232 * S, 88 * S], radius=10 * S,
                         fill=YELLOW + (255,), outline=INK + (255,), width=5 * S)
    sd.text((118 * S, 46 * S), "THE FISH >", font=font(31),
            fill=INK + (255,), anchor="mm")
    sticky = sticky.rotate(-6, expand=True, resample=Image.BICUBIC)
    img.paste(sticky, (632 * S, 452 * S), sticky)  # on frame, clear of face
    out = img.resize((W, H), Image.LANCZOS)
    dest = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    out.save(dest, optimize=True)
    print(f"wrote {dest} {out.size[0]}x{out.size[1]}")


if __name__ == "__main__":
    main()
