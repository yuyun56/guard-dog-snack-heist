#!/usr/bin/env python3
"""World's worst guard dog: a wordless 1024x1024 PNG drawn with stdlib only.

A proud, beaming guard dog holds a tray and steadies a ladder while a
raccoon and a squirrel cheerfully loot the kitchen counter snacks.
No text, letters, or signage anywhere in the image.
"""
import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024
buf = bytearray(W * H * 3)

# palette
CREAM = (255, 240, 205); WALL = (255, 226, 170); FLOOR = (196, 132, 74)
FLOOR_D = (170, 108, 56); TEAL = (38, 150, 150); TEAL_D = (24, 112, 116)
WOOD = (150, 90, 48); WOOD_L = (214, 154, 88); DARK = (58, 38, 28)
DOG = (238, 176, 96); DOG_L = (255, 220, 170); DOG_D = (176, 108, 52)
WHITE = (255, 255, 255); BLACK = (35, 28, 30); PINK = (255, 120, 150)
RED = (225, 55, 65); GOLD = (255, 196, 40); GREY = (140, 148, 160)
GREY_D = (84, 90, 104); GREY_L = (205, 212, 222); ORANGE = (238, 128, 44)
GREEN = (90, 185, 95); BLUE = (70, 140, 220); NIGHT = (38, 52, 105)
PURPLE = (150, 95, 200); BROWN_SACK = (165, 118, 70)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    for y in range(max(0, int(y0)), min(H, int(y1))):
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def ellipse(cx, cy, rx, ry, c, outline=None, ow=7):
    if outline:
        ellipse(cx, cy, rx + ow, ry + ow, outline)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, y, cx + dx, y + 1, c)


def circle(cx, cy, r, c, outline=None, ow=7):
    ellipse(cx, cy, r, r, c, outline, ow)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]; x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y + 1, c)


def line(x1, y1, x2, y2, c, w=10):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def arc(cx, cy, r, a0, a1, c, w=9):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + r * math.cos(a), cy + r * math.sin(a) * 0.72)
        if prev:
            line(prev[0], prev[1], p[0], p[1], c, w)
        prev = p


def star(cx, cy, r, c):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, c)


def heart(cx, cy, s, c):
    circle(cx - s * 0.45, cy - s * 0.25, s * 0.52, c)
    circle(cx + s * 0.45, cy - s * 0.25, s * 0.52, c)
    poly([(cx - s * 0.92, cy), (cx + s * 0.92, cy), (cx, cy + s * 1.15)], c)


def sparkle(cx, cy, s, c=GOLD):
    poly([(cx, cy - s), (cx + s * 0.28, cy - s * 0.28), (cx + s, cy),
          (cx + s * 0.28, cy + s * 0.28), (cx, cy + s),
          (cx - s * 0.28, cy + s * 0.28), (cx - s, cy),
          (cx - s * 0.28, cy - s * 0.28)], c)


def cookie(cx, cy, r):
    circle(cx, cy, r, (222, 166, 92), DARK, 4)
    for dx, dy in [(-0.4, -0.3), (0.35, -0.45), (0.1, 0.25), (-0.45, 0.4), (0.5, 0.35)]:
        circle(cx + dx * r, cy + dy * r, r * 0.16, (90, 52, 30))


def cupcake(cx, cy, s, frosting):
    poly([(cx - s, cy), (cx + s, cy), (cx + s * 0.68, cy + s * 1.25),
          (cx - s * 0.68, cy + s * 1.25)], (240, 170, 70))
    ellipse(cx, cy - s * 0.15, s * 1.05, s * 0.62, frosting, DARK, 4)
    circle(cx, cy - s * 0.85, s * 0.3, RED, DARK, 3)


def draw():
    # ---- kitchen backdrop ----
    rect(0, 0, W, 720, WALL)
    rect(0, 720, W, H, FLOOR)
    for x in range(0, W, 128):  # floor planks
        rect(x, 720, x + 6, H, FLOOR_D)
    rect(0, 712, W, 724, WOOD)
    # window with moon (top-left), no signage
    rect(56, 56, 330, 330, WOOD)
    rect(76, 76, 310, 310, NIGHT)
    circle(248, 140, 38, (255, 238, 170))
    circle(232, 128, 34, NIGHT)
    for sx, sy in [(120, 120), (170, 200), (110, 260), (275, 250), (205, 95)]:
        sparkle(sx, sy, 13, WHITE)
    rect(186, 76, 200, 310, WOOD); rect(76, 186, 310, 200, WOOD)
    # wall cabinets (top-right)
    rect(600, 60, 980, 250, TEAL_D)
    rect(620, 82, 780, 228, TEAL); rect(800, 82, 960, 228, TEAL)
    circle(758, 155, 11, GOLD); circle(822, 155, 11, GOLD)
    # hanging lamp
    line(460, 0, 460, 90, DARK, 8)
    poly([(395, 170), (525, 170), (485, 88), (435, 88)], RED)
    circle(460, 182, 24, (255, 230, 140))
    # ---- counter (right) ----
    rect(575, 545, 1000, 900, TEAL_D)
    rect(600, 585, 760, 860, TEAL); rect(785, 585, 965, 860, TEAL)
    circle(735, 720, 12, GOLD); circle(812, 720, 12, GOLD)
    rect(555, 505, 1010, 550, WOOD_L)          # countertop
    rect(555, 505, 1010, 518, WOOD)
    # snacks on counter: cookie jar, cheese, cupcakes
    rect(862, 372, 972, 508, (190, 228, 240))
    rect(862, 372, 972, 508, (190, 228, 240))
    cookie(900, 455, 34); cookie(942, 430, 30); cookie(915, 400, 26)
    rect(852, 348, 982, 376, RED)              # jar lid
    poly([(640, 505), (760, 505), (760, 445)], GOLD)   # cheese wedge
    circle(712, 482, 13, (225, 165, 30)); circle(738, 495, 9, (225, 165, 30))
    cupcake(612, 462, 30, PINK)
    # scattered crumbs / fallen cookie on floor
    cookie(520, 945, 26); cookie(120, 965, 20)

    # ---- ladder leaning on counter ----
    line(470, 920, 640, 520, WOOD, 20)
    line(585, 920, 735, 520, WOOD, 20)
    for t in (0.18, 0.38, 0.58, 0.78):
        line(470 + 170 * t, 920 - 400 * t, 585 + 150 * t, 920 - 400 * t, WOOD_L, 16)

    # ---- raccoon on ladder, hauling an overflowing sack ----
    # striped tail
    for i, c in enumerate([GREY, GREY_D, GREY, GREY_D, GREY]):
        circle(560 - i * 26, 640 + i * 16, 30 - i * 2, c, DARK, 4)
    ellipse(665, 585, 78, 92, GREY, DARK, 6)          # body
    ellipse(665, 615, 48, 58, GREY_L)                 # belly
    line(610, 640, 565, 730, GREY_D, 34)              # leg to rung
    line(720, 640, 700, 735, GREY_D, 34)
    ellipse(565, 738, 30, 16, BLACK); ellipse(700, 742, 30, 16, BLACK)
    # sack over shoulder, spilling snacks
    ellipse(790, 545, 82, 95, BROWN_SACK, DARK, 6)
    poly([(745, 470), (835, 470), (805, 425), (775, 425)], BROWN_SACK)
    cookie(762, 452, 24); cookie(822, 448, 22)
    cupcake(795, 430, 24, BLUE)
    line(725, 545, 782, 478, GREY_D, 32)              # arm gripping sack
    circle(784, 476, 20, BLACK)
    line(608, 555, 548, 500, GREY_D, 32)              # waving arm
    circle(542, 494, 20, BLACK)
    # head with bandit mask + grin
    poly([(612, 430), (640, 368), (672, 422)], GREY_D)   # ears
    poly([(718, 430), (692, 368), (660, 422)], GREY_D)
    circle(665, 465, 72, GREY, DARK, 6)
    ellipse(665, 462, 70, 34, BLACK)                  # mask band
    circle(638, 460, 17, WHITE); circle(692, 460, 17, WHITE)
    circle(640, 462, 8, BLACK); circle(694, 462, 8, BLACK)
    ellipse(665, 505, 40, 28, GREY_L)                 # muzzle
    ellipse(665, 492, 14, 10, BLACK)                  # nose
    arc(665, 500, 30, 25, 155, DARK, 8)               # big grin
    rect(652, 522, 678, 542, WHITE)                   # buck teeth

    # ---- squirrel on floor with a chip bag, cheering ----
    ellipse(905, 880, 52, 62, ORANGE, DARK, 5)
    ellipse(905, 900, 30, 38, CREAM)
    for i in range(5):                                # bushy tail
        circle(968, 905 - i * 42, 34 - i * 3, ORANGE, DARK, 4)
    circle(905, 800, 46, ORANGE, DARK, 5)
    poly([(872, 772), (880, 722), (900, 764)], ORANGE)
    poly([(938, 772), (930, 722), (910, 764)], ORANGE)
    circle(888, 796, 13, WHITE); circle(922, 796, 13, WHITE)
    circle(890, 798, 6, BLACK); circle(924, 798, 6, BLACK)
    ellipse(905, 824, 12, 9, BLACK)
    arc(905, 822, 20, 25, 155, DARK, 7)
    rect(838, 845, 892, 925, PURPLE)                  # chip bag (blank)
    rect(838, 845, 892, 862, GOLD); rect(838, 908, 892, 925, GOLD)
    line(862, 875, 845, 890, ORANGE, 24)
    line(945, 855, 982, 800, ORANGE, 24)              # cheering arm
    ellipse(872, 948, 26, 13, DARK); ellipse(940, 948, 26, 13, DARK)

    # ---- the guard dog: huge, proud, helping ----
    # wagging tail with motion arcs
    line(150, 760, 70, 640, DOG_D, 44)
    circle(66, 632, 30, DOG_L, DARK, 5)
    arc(105, 660, 78, 120, 235, GREY_D, 8)
    arc(105, 660, 108, 120, 235, GREY_D, 8)
    ellipse(320, 740, 185, 175, DOG, DARK, 7)         # body
    ellipse(350, 780, 115, 120, DOG_L)                # belly
    ellipse(215, 925, 78, 34, DOG, DARK, 6)           # feet
    ellipse(445, 925, 78, 34, DOG, DARK, 6)
    for fx in (215, 445):
        line(fx - 28, 908, fx - 28, 932, DOG_D, 7)
        line(fx + 4, 906, fx + 4, 934, DOG_D, 7)
    # left paw steadying the ladder
    line(465, 700, 575, 735, DOG, 58)
    circle(588, 738, 38, DOG_L, DARK, 6)
    # right arm raised holding a tray of cupcakes toward raccoon
    line(430, 640, 512, 500, DOG, 58)
    ellipse(528, 458, 78, 18, GREY_L, DARK, 5)        # tray of treats offered up
    cupcake(492, 420, 27, PINK)
    cupcake(555, 414, 27, GREEN)
    cookie(524, 434, 19)
    circle(514, 478, 33, DOG_L, DARK, 6)              # paw under tray
    # head
    ellipse(185, 430, 58, 130, DOG_D, DARK, 6)        # floppy ears
    ellipse(475, 430, 58, 130, DOG_D, DARK, 6)
    circle(330, 430, 168, DOG, DARK, 7)
    ellipse(330, 330, 90, 55, DOG_L)                  # forehead patch
    # guard cap
    ellipse(330, 282, 150, 62, BLUE, DARK, 6)
    ellipse(330, 318, 178, 30, TEAL_D, DARK, 5)       # brim
    star(330, 272, 30, GOLD)
    # blissful closed eyes + raised brows
    arc(262, 430, 34, 180, 360, DARK, 11)
    arc(398, 430, 34, 180, 360, DARK, 11)
    arc(262, 392, 38, 195, 345, DOG_D, 9)
    arc(398, 392, 38, 195, 345, DOG_D, 9)
    circle(222, 505, 30, PINK); circle(438, 505, 30, PINK)   # blush
    ellipse(330, 512, 92, 66, DOG_L, DARK, 5)         # snout
    ellipse(330, 478, 34, 24, BLACK)                  # nose
    circle(318, 470, 9, WHITE)
    arc(330, 500, 58, 20, 160, DARK, 10)              # huge smile
    ellipse(330, 575, 34, 46, PINK, DARK, 5)          # tongue out
    line(330, 545, 330, 605, RED, 6)
    # collar with gold badge
    arc(330, 585, 128, 25, 155, RED, 30)
    circle(330, 700, 36, GOLD, DARK, 5)
    star(330, 700, 22, (200, 140, 20))
    # hearts + sparkles: he adores his little burglars
    heart(120, 470, 30, PINK); heart(545, 330, 24, RED)
    heart(95, 560, 20, RED)
    sparkle(520, 395, 20); sparkle(830, 300, 18); sparkle(150, 350, 16)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)
    return len(png)


def main():
    draw()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    size = write_png(out_path)
    # Gate guard: exact 1024x1024 canvas, file at most 1 MiB.
    assert (W, H) == (1024, 1024) and 0 < size <= 1024 * 1024, size
    print(f"Wrote wordless {W}x{H} guard-dog snack-heist PNG "
          f"({size} bytes) to {out_path}")


if __name__ == "__main__":
    main()
