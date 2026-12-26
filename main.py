#!/usr/bin/env python3
"""Eight Jobs, One Salute: Hero Octopus.

One instantly readable story beat: a hero octopus chef centre-frame,
each of its eight arms doing a visibly different job at once --
thumbs-up, noodle strainer lifted high, stirring the pot, chopping
scallions, towelling sweat, ringing the bell, ladling broth, and
handing a steaming bowl to a delighted cat customer -- under warm
lantern light, big silhouettes, limited palette, minimal clutter.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersample, downscaled at the end for clean edges
W = 1024


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


# palette (limited, warm)
BG_TOP = (38, 30, 58)
BG_BOT = (84, 44, 40)
CREAM = (255, 240, 214)
AMBER = (255, 176, 66)
LANTERN = (255, 120, 64)
OCTO = (240, 96, 84)
OCTO_DK = (196, 62, 62)
OCTO_LT = (255, 150, 128)
TEAL = (38, 128, 128)
WOOD = (122, 72, 44)
WOOD_DK = (84, 48, 30)
INK = (46, 30, 36)
BROTH = (255, 190, 80)
GREEN = (96, 184, 96)


def font(size):
    for name in ("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
                 "DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, size * S)
        except Exception:
            continue
    return ImageFont.load_default()


def bezier(p0, p1, p2, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def arm(d, p0, p1, p2, w0=46, w1=30, colour=OCTO):
    """A tapered tentacle along a quadratic curve, with sucker dots."""
    pts = bezier(p0, p1, p2, 48)
    for i, (x, y) in enumerate(pts):
        t = i / (len(pts) - 1)
        r = (w0 + (w1 - w0) * t) / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=colour)
    for i in range(6, len(pts) - 4, 7):
        x, y = pts[i]
        t = i / (len(pts) - 1)
        r = (w0 + (w1 - w0) * t) / 2 * 0.34
        d.ellipse(box(x - r, y - r + 6, x + r, y + r + 6), fill=OCTO_LT)
    return pts[-1]


def steam(d, x, y, h=110, w=16, alpha=200):
    # soft overlapping discs along an S-curve: a smooth wisp, not a rope
    for i in range(46):
        t = i / 45
        cx = x + math.sin(t * math.pi * 2.2) * w * t
        cy = y - h * t
        r = 3 + 6.5 * t
        a = int(alpha * 0.82 * (1 - t * 0.75))
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r),
                  fill=(255, 246, 230, a))


def bowl(d, cx, cy, r=74, body=TEAL, broth=True):
    d.pieslice(box(cx - r, cy - r * 0.62, cx + r, cy + r * 0.95),
               0, 180, fill=body)
    d.ellipse(box(cx - r, cy - r * 0.30, cx + r, cy + r * 0.30), fill=CREAM)
    if broth:
        d.ellipse(box(cx - r * 0.86, cy - r * 0.24, cx + r * 0.86,
                      cy + r * 0.24), fill=BROTH)
        for dx, dy, rr, c in ((-30, -4, 13, (255, 224, 130)),
                              (8, 3, 15, (255, 224, 130)),
                              (38, -6, 11, GREEN), (-6, -12, 10, (244, 130, 110))):
            d.ellipse(box(cx + dx - rr, cy + dy - rr * 0.6,
                          cx + dx + rr, cy + dy + rr * 0.6), fill=c)
    d.rectangle(box(cx - r * 0.42, cy + r * 0.72, cx + r * 0.42,
                    cy + r * 0.88), fill=INK)


def main():
    img = Image.new("RGB", (W * S, W * S), BG_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # warm vertical gradient background
    for y in range(W):
        t = y / W
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        d.line([P(0, y), P(W, y)], fill=c, width=S)

    # lantern glows
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for cx, cy, r in ((150, 150, 210), (512, 110, 260), (880, 150, 210),
                      (512, 470, 380)):
        gd.ellipse(box(cx - r, cy - r, cx + r, cy + r),
                   fill=(255, 160, 70, 66))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(60 * S))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # noren curtain across the top
    for i, x in enumerate(range(-20, W, 176)):
        d.rounded_rectangle(box(x, -10, x + 158, 118), radius=14 * S,
                            fill=(146, 44, 48) if i % 2 == 0 else (128, 38, 44))
        # little ramen-bowl emblem on each noren panel
        d.pieslice(box(x + 44, 34, x + 114, 92), 0, 180, fill=CREAM)
        d.ellipse(box(x + 44, 48, x + 114, 74), fill=(146, 44, 48))
        for k in (-16, 0, 16):
            pts = [P(x + 79 + k + math.sin(t * 6) * 4, 44 - t * 20)
                   for t in (i / 8 for i in range(9))]
            d.line(pts, fill=CREAM, width=4 * S, joint="curve")

    # hanging lanterns
    for cx in (150, 512, 880):
        d.line([P(cx, 100), P(cx, 138)], fill=INK, width=5 * S)
        d.ellipse(box(cx - 52, 136, cx + 52, 232), fill=LANTERN)
        d.ellipse(box(cx - 52, 136, cx + 52, 232), outline=(170, 66, 40), width=4 * S)
        for k in (-30, -15, 0, 15, 30):
            d.arc(box(cx - 52 + abs(k) * 0.4, 136, cx + 52 - abs(k) * 0.4, 232),
                  90, 270, fill=(255, 190, 110), width=3 * S)
            d.arc(box(cx - 52 + abs(k) * 0.4, 136, cx + 52 - abs(k) * 0.4, 232),
                  270, 90, fill=(255, 190, 110), width=3 * S)
        d.rectangle(box(cx - 20, 128, cx + 20, 142), fill=INK)
        d.rectangle(box(cx - 20, 226, cx + 20, 240), fill=INK)
        d.line([P(cx, 240), P(cx, 268)], fill=AMBER, width=5 * S)

    # back shelf with jars (kept sparse)
    d.rectangle(box(40, 330, 300, 346), fill=WOOD_DK)
    d.rectangle(box(724, 330, 984, 346), fill=WOOD_DK)
    for x, c in ((80, TEAL), (140, AMBER), (205, (200, 90, 90))):
        d.rounded_rectangle(box(x, 282, x + 44, 332), radius=8 * S, fill=c)
        d.rectangle(box(x + 6, 272, x + 38, 284), fill=INK)
    for x, c in ((770, AMBER), (835, TEAL), (900, (200, 90, 90))):
        d.rounded_rectangle(box(x, 282, x + 44, 332), radius=8 * S, fill=c)
        d.rectangle(box(x + 6, 272, x + 38, 284), fill=INK)

    # ---- arms behind the head/body first ----
    # 1. thumbs-up (top left, the humour beat)
    tip = arm(d, (420, 430), (300, 330), (244, 262))
    # clear thumbs-up: curled fist with finger grooves + upright thumb
    d.rounded_rectangle(box(tip[0] - 38, tip[1] - 26, tip[0] + 34, tip[1] + 36),
                        radius=16 * S, fill=OCTO)
    for k in range(3):  # curled-finger grooves
        d.line([P(tip[0] - 30, tip[1] - 12 + k * 17),
                P(tip[0] + 26, tip[1] - 12 + k * 17)],
               fill=OCTO_DK, width=5 * S)
    d.rounded_rectangle(box(tip[0] + 8, tip[1] - 82, tip[0] + 44, tip[1] - 14),
                        radius=17 * S, fill=OCTO)  # raised thumb
    d.ellipse(box(tip[0] + 8, tip[1] - 88, tip[0] + 44, tip[1] - 56), fill=OCTO_LT)

    # 2. noodle strainer lifted high (left)
    tip = arm(d, (405, 500), (250, 470), (196, 372))
    sx, sy = 168, 330
    d.line([P(tip[0], tip[1]), P(sx + 66, sy + 26)], fill=INK, width=11 * S)
    d.pieslice(box(sx - 78, sy - 46, sx + 78, sy + 78), 0, 180, fill=(150, 150, 158))
    d.ellipse(box(sx - 78, sy - 26, sx + 78, sy + 26), fill=(196, 196, 204))
    for k in range(-3, 4):  # mesh lines
        d.line([P(sx + k * 20, sy - 20), P(sx + k * 14, sy + 52)],
               fill=(120, 120, 130), width=3 * S)
    for k in range(9):  # noodles draped over the strainer, dripping
        x = sx - 58 + k * 15
        pts = [P(x + math.sin(t * 5 + k) * 6, sy - 18 + t * (86 + (k % 3) * 26))
               for t in (i / 16 for i in range(17))]
        d.line(pts, fill=(255, 214, 120), width=7 * S, joint="curve")
    steam(d, sx - 30, sy - 40, 120)
    steam(d, sx + 34, sy - 36, 96)

    # 5. towel wiping sweat (top right)
    tip = arm(d, (612, 420), (728, 330), (694, 268))
    # towel draped over the arm tip, hanging with a wavy hem
    d.polygon([P(640, 214), P(748, 196), P(762, 292), P(730, 272),
               P(702, 300), P(674, 274), P(646, 296)], fill=CREAM)
    d.polygon([P(640, 214), P(748, 196), P(762, 292), P(730, 272),
               P(702, 300), P(674, 274), P(646, 296)],
              outline=(214, 196, 168), width=4 * S)
    for k in range(3):
        d.line([P(652, 232 + k * 20), P(752, 216 + k * 20)],
               fill=(120, 180, 200), width=7 * S)
    d.ellipse(box(672, 246, 718, 292), fill=OCTO)  # arm tip gripping towel
    d.ellipse(box(684, 256, 706, 278), fill=OCTO_LT)
    for dx, dy in ((636, 300), (612, 330), (764, 306)):  # sweat drops
        d.polygon([P(dx, dy - 16), P(dx - 10, dy + 8), P(dx + 10, dy + 8)],
                  fill=(150, 210, 240))
        d.ellipse(box(dx - 10, dy, dx + 10, dy + 18), fill=(150, 210, 240))

    # ---- hero octopus head ----
    hx, hy, hr = 512, 452, 168
    d.ellipse(box(hx - hr, hy - hr, hx + hr, hy + hr * 1.06), fill=OCTO)
    d.ellipse(box(hx - hr, hy - hr, hx + hr, hy + hr * 1.06),
               outline=OCTO_DK, width=6 * S)
    for dx, dy, r in ((-96, -84, 20), (104, -64, 15), (-122, 6, 13),
                      (126, 26, 17), (58, -122, 12)):
        d.ellipse(box(hx + dx - r, hy + dy - r, hx + dx + r, hy + dy + r),
                   fill=OCTO_LT)
    # chef headband (hachimaki): a band only, octopus dome stays visible
    d.rectangle(box(hx - 154, hy - 100, hx + 154, hy - 54), fill=CREAM)
    d.rectangle(box(hx - 154, hy - 100, hx + 154, hy - 54),
                outline=(214, 196, 168), width=4 * S)
    d.ellipse(box(hx - 28, hy - 94, hx + 28, hy - 58), fill=(206, 48, 52))
    d.polygon([P(hx + hr - 6, hy - 96), P(hx + hr + 66, hy - 138),
               P(hx + hr + 40, hy - 70)], fill=CREAM)
    d.polygon([P(hx + hr - 2, hy - 72), P(hx + hr + 62, hy - 58),
               P(hx + hr + 18, hy - 22)], fill=(240, 226, 198))
    # focused face: brows angled in, eyes glancing at the pot, set mouth
    for sgn in (-1, 1):
        ex = hx + sgn * 66
        d.line([P(ex - sgn * 34, hy - 34), P(ex + sgn * 30, hy - 16)],
               fill=INK, width=13 * S)
        d.ellipse(box(ex - 30, hy - 8, ex + 30, hy + 52), fill=(255, 255, 255))
        d.ellipse(box(ex - 24, hy + 10, ex + 10, hy + 48), fill=INK)  # glance at pot
        d.ellipse(box(ex - 19, hy + 14, ex - 5, hy + 28), fill=(255, 255, 255))
        d.ellipse(box(hx + sgn * 112 - 26, hy + 52, hx + sgn * 112 + 26, hy + 84),
                  fill=(255, 138, 120, 170))  # cheek
    # determined open grin: craft under pressure, still cheerful
    d.pieslice(box(hx - 36, hy + 58, hx + 36, hy + 122), 0, 180, fill=(120, 36, 44))
    d.rectangle(box(hx - 36, hy + 86, hx + 36, hy + 96), fill=(255, 255, 255))
    d.arc(box(hx - 36, hy + 58, hx + 36, hy + 122), 0, 180, fill=INK, width=7 * S)
    # apron / body below head
    d.rounded_rectangle(box(hx - 128, hy + 128, hx + 128, 806),
                        radius=40 * S, fill=TEAL)
    # apron: V neckline, waist tie and pocket (not an envelope chevron)
    d.polygon([P(hx - 74, hy + 130), P(hx, hy + 206), P(hx + 74, hy + 130),
               P(hx + 44, hy + 130), P(hx, hy + 172), P(hx - 44, hy + 130)],
              fill=CREAM)
    d.rectangle(box(hx - 128, hy + 252, hx + 128, hy + 276), fill=CREAM)
    d.rounded_rectangle(box(hx - 52, hy + 292, hx + 52, hy + 352),
                        radius=10 * S, outline=CREAM, width=6 * S)

    # ---- counter ----
    d.rectangle(box(0, 792, W, 1024), fill=WOOD)
    d.rectangle(box(0, 792, W, 824), fill=(160, 100, 60))
    for x in range(60, W, 128):
        d.line([P(x, 840), P(x, 1024)], fill=WOOD_DK, width=5 * S)
    d.rectangle(box(0, 824, W, 836), fill=WOOD_DK)

    # big glowing pot (left, on counter)
    px, py = 196, 716
    d.rounded_rectangle(box(px - 118, py - 66, px + 118, py + 96),
                        radius=26 * S, fill=(70, 72, 84))
    d.ellipse(box(px - 118, py - 92, px + 118, py - 38), fill=(96, 98, 112))
    d.ellipse(box(px - 102, py - 86, px + 102, py - 44), fill=BROTH)
    for dx, dy, r in ((-52, -66, 16), (6, -58, 20), (58, -68, 13)):
        d.ellipse(box(px + dx - r, py + dy - r * 0.55, px + dx + r,
                      py + dy + r * 0.55), fill=(255, 226, 140))
    d.rectangle(box(px - 118, py + 60, px + 118, py + 78), fill=(50, 52, 64))
    d.ellipse(box(px - 96, py + 88, px + 96, py + 112), fill=INK)  # burner
    for dx in (-56, 0, 56):  # small flame licks at the pot base
        d.polygon([P(px + dx - 15, py + 100), P(px + dx, py + 70),
                   P(px + dx + 15, py + 100)], fill=LANTERN)
        d.polygon([P(px + dx - 7, py + 100), P(px + dx, py + 84),
                   P(px + dx + 7, py + 100)], fill=AMBER)
    steam(d, px - 46, py - 96, 130)
    steam(d, px + 8, py - 100, 150)
    steam(d, px + 56, py - 94, 116)

    # 3. stirring the pot
    tip = arm(d, (420, 600), (330, 620), (268, 588))
    d.line([P(tip[0], tip[1]), P(px + 30, py - 66)], fill=WOOD_DK, width=13 * S)
    d.ellipse(box(px + 2, py - 88, px + 58, py - 48), fill=WOOD)

    # 4. chopping scallions (board centre-left on counter)
    bx, by = 398, 852
    d.rounded_rectangle(box(bx - 96, by - 16, bx + 96, by + 22),
                        radius=10 * S, fill=(196, 150, 96))
    for k in range(7):
        x = bx - 66 + k * 20
        d.ellipse(box(x - 11, by - 26, x + 11, by - 6), fill=GREEN)
        d.ellipse(box(x - 5, by - 21, x + 5, by - 11), fill=(190, 235, 170))
    tip = arm(d, (428, 680), (392, 770), (452, 800))
    d.polygon([P(452, 800), P(392, 842), P(404, 862), P(470, 822)],
              fill=(205, 210, 218))  # knife blade
    d.line([P(452, 800), P(486, 782)], fill=INK, width=14 * S)

    # ticket spike prop (centre counter)
    tx = 560
    d.line([P(tx, 884), P(tx, 796)], fill=(160, 160, 168), width=6 * S)
    d.ellipse(box(tx - 30, 878, tx + 30, 894), fill=INK)
    for k, ang in enumerate((-14, 4, 18)):
        d.polygon([P(tx - 46, 802 + k * 22), P(tx + 46, 792 + k * 22),
                   P(tx + 42, 834 + k * 22), P(tx - 42, 844 + k * 22)],
                  fill=CREAM if k % 2 == 0 else (255, 226, 170))
        d.line([P(tx - 32, 816 + k * 22), P(tx + 30, 808 + k * 22)],
               fill=(190, 160, 130), width=4 * S)

    # 6. ringing the service bell (right of centre, shaded arm)
    tip = arm(d, (600, 660), (636, 720), (664, 756), colour=(222, 78, 72))
    # (bell itself is drawn later, on top of the bowl-handing arm)

    # 7. ladling broth into a waiting bowl (right, high arc, shaded arm)
    bowl(d, 792, 826, r=58)
    tip = arm(d, (618, 540), (742, 540), (768, 636), colour=(222, 78, 72))
    d.line([P(tip[0], tip[1]), P(806, 712)], fill=INK, width=10 * S)
    d.pieslice(box(766, 694, 850, 760), 0, 180, fill=(150, 150, 158))
    d.ellipse(box(766, 702, 850, 736), fill=BROTH)
    d.line([P(808, 754), P(800, 806)], fill=BROTH, width=9 * S)  # pour stream
    steam(d, 764, 796, 58, 10)

    # 8. handing a bowl to the cat customer (far right, low arc)
    tip = arm(d, (612, 720), (736, 838), (856, 820))
    bowl(d, 896, 788, r=60, body=(206, 48, 52))
    steam(d, 880, 754, 66, 10)
    steam(d, 914, 754, 52, 8)

    # service bell on top of the crossing arm, arm tip pressing its button
    d.ellipse(box(622, 786, 706, 838), fill=AMBER)
    d.pieslice(box(622, 758, 706, 838), 180, 360, fill=(255, 196, 92))
    d.rectangle(box(614, 832, 714, 846), fill=INK)
    d.ellipse(box(640, 736, 688, 776), fill=(222, 78, 72))
    d.ellipse(box(654, 750, 674, 768), fill=INK)
    for r in (36, 56):  # ring arcs
        d.arc(box(664 - r, 792 - r, 664 + r, 792 + r), -70, 10,
              fill=CREAM, width=6 * S)
    # delighted cat at the counter, paws up
    cx, cy = 924, 928
    d.ellipse(box(cx - 78, cy - 66, cx + 78, cy + 96), fill=(250, 170, 80))
    for sgn in (-1, 1):
        d.polygon([P(cx + sgn * 62, cy - 44), P(cx + sgn * 78, cy - 104),
                   P(cx + sgn * 22, cy - 66)], fill=(250, 170, 80))
        d.polygon([P(cx + sgn * 56, cy - 52), P(cx + sgn * 66, cy - 88),
                   P(cx + sgn * 34, cy - 62)], fill=(255, 196, 170))
        d.arc(box(cx + sgn * 44 - 20, cy - 26, cx + sgn * 44 + 20, cy + 8),
              200, 340, fill=INK, width=8 * S)  # happy closed eye
        d.ellipse(box(cx + sgn * 86 - 22, cy + 34, cx + sgn * 86 + 22, cy + 78),
                  fill=(250, 170, 80))  # raised paw
        for k in range(3):
            d.line([P(cx + sgn * (66 + k * 4), cy + 6 + k * 12),
                    P(cx + sgn * 104, cy + k * 12)], fill=INK, width=4 * S)
    d.polygon([P(cx - 9, cy + 16), P(cx + 9, cy + 16), P(cx, cy + 28)],
              fill=(220, 90, 100))
    d.arc(box(cx - 26, cy + 20, cx + 26, cy + 56), 10, 170, fill=INK, width=7 * S)
    for k in (-1, 0, 1):
        d.line([P(cx + k * 26, cy - 64), P(cx + k * 26, cy - 40)],
               fill=(214, 128, 52), width=9 * S)

    # small rabbit customer, left foreground, slurping
    rx, ry = 104, 926
    for sgn in (-1, 1):
        d.ellipse(box(rx + sgn * 30 - 17, ry - 168, rx + sgn * 30 + 17, ry - 66),
                  fill=(238, 232, 240))
        d.ellipse(box(rx + sgn * 30 - 8, ry - 150, rx + sgn * 30 + 8, ry - 82),
                  fill=(255, 190, 200))
    d.ellipse(box(rx - 64, ry - 78, rx + 64, ry + 72), fill=(238, 232, 240))
    for sgn in (-1, 1):
        d.arc(box(rx + sgn * 30 - 16, ry - 34, rx + sgn * 30 + 16, ry - 6),
              200, 340, fill=INK, width=7 * S)
    d.ellipse(box(rx - 8, ry - 8, rx + 8, ry + 6), fill=(240, 140, 160))
    bowl(d, rx + 6, ry + 58, r=56, body=(206, 48, 52))
    for k in range(4):  # noodle strand to mouth
        pts = [P(rx - 8 + k * 6 + math.sin(t * 6 + k) * 4, ry + 40 - t * 40)
               for t in (i / 10 for i in range(11))]
        d.line(pts, fill=(255, 214, 120), width=5 * S, joint="curve")
    steam(d, rx - 24, ry + 26, 60, 9)
    steam(d, rx + 34, ry + 26, 50, 8)

    # sparkles of controlled chaos
    for x, y, r in ((330, 300, 13), (700, 420, 11), (286, 640, 10),
                    (760, 300, 12), (470, 250, 10)):
        d.polygon([P(x, y - r), P(x + r * 0.32, y - r * 0.32), P(x + r, y),
                   P(x + r * 0.32, y + r * 0.32), P(x, y + r),
                   P(x - r * 0.32, y + r * 0.32), P(x - r, y),
                   P(x - r * 0.32, y - r * 0.32)], fill=(255, 226, 150))

    # warm vignette
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -200, W + 260, W + 240), fill=(0, 0, 0, 0))
    vd.rectangle(box(0, 0, W, W), fill=(30, 10, 20, 70))
    vd.ellipse(box(-200, -160, W + 200, W + 200), fill=(0, 0, 0, 0))
    img = Image.alpha_composite(img.convert("RGBA"),
                                vig.filter(ImageFilter.GaussianBlur(90 * S))).convert("RGB")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img.resize((W, W), Image.LANCZOS).save(
        os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
