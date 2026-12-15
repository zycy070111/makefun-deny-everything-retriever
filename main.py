"""Deny everything: a golden retriever, an exploded sofa, total innocence.

Draws one editorial-cartoon picture entirely with Pillow shapes (no
external image file, fully deterministic) and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png) as an
exactly 1024x1024 PNG. Rendered at 2x and downscaled for smooth edges.
"""

import math
import os
import random

from PIL import Image, ImageDraw

S = 2                      # supersample factor; final size is 1024
W = H = 1024 * S
INK = (58, 40, 30)         # warm dark-brown cartoon outline
WALL = (238, 226, 199)
WALL_LOW = (222, 205, 172)
FLOOR = (178, 128, 84)
FLOOR_D = (156, 109, 68)
RUG = (196, 84, 72)
RUG_D = (170, 66, 58)
SOFA = (43, 110, 112)      # deep teal, so the golden dog pops
SOFA_D = (33, 88, 92)
SOFA_L = (62, 132, 133)
GOLD = (233, 172, 79)
GOLD_D = (205, 138, 52)
GOLD_L = (247, 203, 120)
CREAM = (252, 238, 205)
FLUFF = (255, 253, 247)
FLUFF_SH = (226, 220, 205)
PINK = (226, 130, 128)


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def ell(d, b, fill, outline=INK, width=5):
    d.ellipse(box(*b), fill=fill, outline=outline, width=width * S)


def rrect(d, b, r, fill, outline=INK, width=5):
    d.rounded_rectangle(box(*b), radius=r * S, fill=fill,
                        outline=outline, width=width * S)


def poly(d, pts, fill, outline=INK, width=5):
    pts = [P(x, y) for x, y in pts]
    d.polygon(pts, fill=fill)
    if outline:
        d.line(pts + [pts[0]], fill=outline, width=width * S, joint="curve")


def line(d, pts, fill=INK, width=5):
    d.line([P(x, y) for x, y in pts], fill=fill, width=width * S, joint="curve")


def blob(d, cx, cy, r, rng, fill=FLUFF, outline=INK, width=4, squash=0.78):
    """A puff of stuffing: overlapping circles, one soft outline feel."""
    # shadow pass first, offset down
    for ox, oy, rr in [(0, r * 0.16, r)]:
        ell(d, (cx - rr + ox, cy - rr * squash + oy,
                cx + rr + ox, cy + rr * squash + oy),
            FLUFF_SH, outline=None, width=1)
    n = 7
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
        dist = r * rng.uniform(0.35, 0.62)
        rr = r * rng.uniform(0.42, 0.62)
        x, y = cx + dist * math.cos(a), cy + dist * squash * math.sin(a)
        ell(d, (x - rr, y - rr * squash, x + rr, y + rr * squash),
            fill, outline=None, width=1)
    ell(d, (cx - r * 0.72, cy - r * 0.72 * squash,
            cx + r * 0.72, cy + r * 0.72 * squash), fill, outline=None, width=1)
    # one soft underside shade crescent; interior detail of any kind
    # (arcs, wisps) reads as bubbles or faces at this scale
    d.arc(box(cx - r * 0.8, cy - r * 0.55 * squash,
              cx + r * 0.8, cy + r * 0.95 * squash),
          start=25, end=155, fill=(214, 205, 186), width=4 * S)


def jagged(cx, cy, rx, ry, spikes, rng, jitter=0.35):
    pts = []
    for i in range(spikes * 2):
        a = math.pi * i / spikes
        f = 1.0 if i % 2 == 0 else rng.uniform(0.45, 0.45 + jitter)
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    return pts


def draw():
    rng = random.Random(4970)
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img)

    # ---- room -------------------------------------------------------
    d.rectangle(box(0, 0, 1024, 700), fill=WALL)
    d.rectangle(box(0, 640, 1024, 712), fill=WALL_LOW)          # skirting band
    line(d, [(0, 640), (1024, 640)], fill=(196, 176, 140), width=4)
    d.rectangle(box(0, 712, 1024, 1024), fill=FLOOR)
    for i, y in enumerate(range(742, 1024, 52)):                # floor planks
        line(d, [(0, y), (1024, y)], fill=FLOOR_D, width=3)
        x = (i * 317) % 1024
        line(d, [(x, y), (x, y + 52)], fill=FLOOR_D, width=3)
    ell(d, (92, 796, 932, 992), RUG, width=5)                   # rug
    ell(d, (150, 822, 874, 968), RUG_D, outline=None, width=1)
    ell(d, (212, 846, 812, 944), RUG, outline=None, width=1)

    # crooked picture frame (the blast reached it too), top-left
    frame = [(96, 108), (292, 84), (312, 252), (116, 278)]
    poly(d, frame, (140, 96, 58), width=6)
    poly(d, [(122, 126), (274, 106), (290, 236), (138, 258)], (214, 232, 226), width=4)
    poly(d, [(150, 240), (206, 158), (244, 212), (268, 176), (284, 232)],
         (120, 164, 150), outline=None)
    ell(d, (238, 122, 272, 156), (246, 198, 92), width=3)

    # floor lamp, right, shade knocked askew with fluff on top
    line(d, [(908, 700), (908, 356)], width=8)
    ell(d, (856, 688, 960, 722), (90, 70, 54), width=5)
    poly(d, [(852, 356), (944, 330), (970, 452), (838, 468)], (246, 214, 140), width=6)
    line(d, [(838, 468), (970, 452)], width=5)

    # ---- sofa -------------------------------------------------------
    ell(d, (128, 758, 896, 830), (0, 0, 0), outline=None, width=1)  # ground shadow
    # (repaint shadow softly via translucent overlay later is overkill;
    #  the rug ellipse above already grounds it — cover with rug tone)
    d.ellipse(box(128, 758, 896, 830), fill=(150, 60, 54))
    rrect(d, (150, 330, 874, 660), 70, SOFA_D)                  # backrest
    rrect(d, (182, 356, 500, 590), 48, SOFA)                    # left back cushion
    rrect(d, (524, 356, 842, 590), 48, SOFA)                    # right back cushion
    rrect(d, (200, 374, 482, 470), 40, SOFA_L, outline=None, width=1)
    rrect(d, (542, 374, 824, 470), 40, SOFA_L, outline=None, width=1)
    for cx in (341, 683):                                       # cushion buttons
        ell(d, (cx - 11, 486, cx + 11, 508), SOFA_D, width=3)
    rrect(d, (118, 478, 252, 742), 56, SOFA)                    # left arm
    rrect(d, (772, 478, 906, 742), 56, SOFA)                    # right arm
    ell(d, (118, 462, 252, 556), SOFA_L, width=5)
    ell(d, (772, 462, 906, 556), SOFA_L, width=5)
    rrect(d, (168, 612, 856, 748), 42, SOFA_D)                  # seat base
    rrect(d, (196, 584, 492, 684), 36, SOFA)                    # left seat cushion
    rrect(d, (532, 584, 828, 684), 36, SOFA)                    # right seat cushion
    for x in (196, 800):                                        # stubby legs
        rrect(d, (x, 736, x + 34, 792), 8, (96, 64, 40), width=4)

    # ---- the explosion: torn centre cushion, stuffing erupting ------
    # burst seam: jagged dark hole straddling both seat cushions
    poly(d, jagged(512, 636, 238, 74, 13, rng), (24, 58, 62), width=6)
    poly(d, jagged(512, 632, 196, 56, 11, rng), FLUFF, width=4)
    # torn fabric flaps peeled back
    poly(d, [(330, 612), (262, 566), (300, 640), (356, 652)], SOFA_L, width=5)
    poly(d, [(694, 612), (762, 562), (724, 642), (668, 652)], SOFA_L, width=5)
    poly(d, [(452, 588), (512, 540), (566, 590), (512, 616)], SOFA_L, width=5)
    # stuffing fountain behind/around where the dog will sit
    for cx, cy, r in [(330, 600, 58), (694, 596, 62), (404, 560, 48),
                      (622, 556, 50), (512, 548, 44), (272, 648, 46),
                      (752, 650, 48)]:
        blob(d, cx, cy, r, rng)
    # loose seam thread + needle-straight rip lines
    line(d, [(300, 668), (420, 690), (540, 684)], fill=FLUFF, width=4)
    line(d, [(724, 668), (620, 692)], fill=FLUFF, width=4)

    # ---- the culprit, planted proudly in the middle -----------------
    # tail: one smooth plume curling up on the right — a thick ink
    # stroke under a slightly thinner gold stroke gives a clean
    # outlined curve; a pale core stroke suggests the feathering
    plume = [(636, 678), (700, 662), (756, 626), (796, 578), (816, 528)]
    line(d, plume, fill=INK, width=76)
    line(d, plume, fill=GOLD, width=60)
    line(d, [(660, 668), (716, 648), (766, 612), (800, 566)],
         fill=GOLD_L, width=26)
    ell(d, (788, 500, 844, 556), GOLD, width=5)                 # rounded tip
    # haunches spread wide, sitting IN the wreckage
    ell(d, (330, 556, 520, 730), GOLD, width=6)
    ell(d, (504, 556, 694, 730), GOLD, width=6)
    ell(d, (352, 640, 486, 736), GOLD_D, outline=None, width=1)
    ell(d, (538, 640, 672, 736), GOLD_D, outline=None, width=1)
    # hind paws poking forward over the torn seam
    ell(d, (322, 692, 452, 752), GOLD_L, width=6)
    ell(d, (572, 692, 702, 752), GOLD_L, width=6)
    for x in (362, 398, 612, 648):                              # toe lines
        line(d, [(x, 712), (x, 738)], width=4)
    # torso: upright, chest out, utterly unbothered
    poly(d, [(404, 700), (420, 470), (470, 404), (554, 404),
             (604, 470), (620, 700)], GOLD, width=6)
    ell(d, (448, 452, 576, 706), CREAM, width=5)                # cream chest
    for i in range(4):                                          # chest fluff zigzag
        y = 520 + i * 44
        line(d, [(478, y), (512, y + 22), (546, y)], fill=(222, 198, 150), width=4)
    # front legs straight down like columns, paws planted on the seam
    rrect(d, (428, 560, 486, 716), 26, GOLD, width=6)
    rrect(d, (538, 560, 596, 716), 26, GOLD, width=6)
    ell(d, (414, 696, 500, 748), GOLD_L, width=6)
    ell(d, (524, 696, 610, 748), GOLD_L, width=6)
    for x in (442, 470, 552, 580):
        line(d, [(x, 714), (x, 740)], width=4)
    # one paw rests proprietorially on a torn flap
    blob(d, 470, 724, 26, rng)
    # the burst seam itself, front and centre where nobody can miss
    # it: a jagged rip across the seat front, stuffing cascading out
    # between the paws and a torn flap of teal fabric hanging down
    poly(d, jagged(512, 750, 168, 32, 11, rng), (24, 58, 62), width=6)
    poly(d, jagged(512, 748, 132, 24, 9, rng), FLUFF, width=4)
    # one torn flap hanging asymmetrically (a matched pair reads as a bow)
    poly(d, [(420, 742), (492, 730), (470, 812), (428, 800), (410, 772)],
         SOFA_L, width=5)
    line(d, [(438, 756), (452, 792)], fill=SOFA_D, width=4)
    for cx, cy, r in [(512, 756, 42), (462, 786, 34), (562, 786, 34),
                      (512, 816, 38)]:
        blob(d, cx, cy, r, rng, squash=0.7)

    # ---- head: big, calm, sideways innocent eyes --------------------
    # floppy ears first (behind skull)
    poly(d, [(408, 268), (340, 300), (330, 452), (378, 512), (438, 470),
             (446, 340)], GOLD_D, width=6)
    poly(d, [(616, 268), (684, 300), (694, 452), (646, 512), (586, 470),
             (578, 340)], GOLD_D, width=6)
    poly(d, [(402, 330), (364, 360), (362, 452), (396, 478), (424, 430)],
         (186, 118, 44), outline=None)
    poly(d, [(622, 330), (660, 360), (662, 452), (628, 478), (600, 430)],
         (186, 118, 44), outline=None)
    ell(d, (392, 196, 632, 472), GOLD, width=7)                 # skull
    ell(d, (430, 216, 594, 320), GOLD_L, outline=None, width=1)  # forehead sheen
    # muzzle
    ell(d, (442, 344, 582, 468), CREAM, width=6)
    ell(d, (476, 352, 548, 408), (74, 50, 44), width=5)         # nose
    ell(d, (492, 360, 520, 380), (150, 118, 108), outline=None, width=1)
    line(d, [(512, 406), (512, 428)], width=5)
    # slight smug smile: asymmetric, one corner curled up
    d.arc(box(458, 392, 524, 452), start=18, end=96, fill=INK, width=6 * S)
    d.arc(box(500, 392, 572, 456), start=6, end=88, fill=INK, width=6 * S)
    ell(d, (552, 430, 574, 448), PINK, outline=None, width=1)   # tongue tip peek
    # eyes: whites with pupils slid hard sideways — "wasn't me"
    for cx in (462, 562):
        ell(d, (cx - 34, 292, cx + 34, 344), (255, 255, 255), width=5)
        ell(d, (cx + 8, 300, cx + 36, 338), (46, 32, 26), outline=None, width=1)
        ell(d, (cx + 24, 306, cx + 34, 318), (255, 255, 255), outline=None, width=1)
        # heavy calm eyelid line across the top
        line(d, [(cx - 34, 306), (cx + 34, 302)], width=6)
    # raised innocent brows
    d.arc(box(420, 252, 506, 302), start=196, end=322, fill=INK, width=7 * S)
    d.arc(box(518, 252, 604, 302), start=218, end=344, fill=INK, width=7 * S)
    # cheek blush of pure shamelessness
    ell(d, (408, 368, 458, 398), (240, 170, 140), outline=None, width=1)
    ell(d, (566, 368, 616, 398), (240, 170, 140), outline=None, width=1)
    # the incriminating fluff: on head, ear and nose
    blob(d, 512, 196, 40, rng)
    blob(d, 612, 258, 26, rng)
    blob(d, 556, 356, 15, rng)

    # ---- fluff everywhere else --------------------------------------
    # airborne puffs drifting from the blast
    for cx, cy, r in [(196, 300, 34), (828, 262, 40), (716, 168, 28),
                      (300, 168, 26), (128, 470, 30), (900, 540, 34),
                      (640, 96, 22), (392, 84, 20)]:
        blob(d, cx, cy, r, rng)
    blob(d, 908, 322, 34, rng)                                  # on the lampshade
    blob(d, 185, 478, 38, rng)                                  # left armrest
    blob(d, 840, 478, 36, rng)                                  # right armrest
    blob(d, 252, 596, 30, rng)
    blob(d, 772, 592, 30, rng)
    # drifts on the floor and rug
    for cx, cy, r in [(210, 842, 62), (824, 846, 66), (380, 892, 54),
                      (656, 896, 58), (512, 852, 44), (140, 938, 48),
                      (892, 940, 50), (300, 790, 36), (724, 792, 38)]:
        blob(d, cx, cy, r, rng, squash=0.55)
    # tiny scattered bits, deterministic
    for _ in range(90):
        x = rng.uniform(40, 984)
        y = rng.uniform(60, 980)
        r = rng.uniform(4, 13)
        if 380 < x < 644 and 180 < y < 760:
            continue                                            # keep the dog clean-ish
        ell(d, (x - r, y - r * 0.7, x + r, y + r * 0.7),
            FLUFF, outline=(205, 196, 176), width=2)
    # a few motion arcs: tail wag + one last puff escaping
    for i, rr in enumerate((46, 74, 102)):
        d.arc(box(796 - rr, 596 - rr, 796 + rr, 596 + rr),
              start=-38, end=30, fill=(150, 128, 100), width=5 * S)

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    draw().save(path, format="PNG", optimize=True)
    print(path)


if __name__ == "__main__":
    main()
