"""Render 'The World in One Day - 5 Dec 2026' as a single 1024x1024 PNG.

Pure Pillow drawing, fully deterministic (no randomness, no network, no
clock). v3 layout: three large hero cards, a visual dotted UTC timeline,
a numbers strip whose figures carry red tags linking them to story
numbers, and per-card verification badges that vary by source type
(CONFIRMED / OFFICIAL / REPORTED / CLAIM / TODAY).

Revision (leaders' order): heroes now run 1 Kyiv overnight attack,
2 Fort Hood execution, 3 Reko Diq hostages - the order the current
board leaders use. Gambia and Riyadh are demoted to wide pictured mid
cards, and two briefs (US stocks, Bologna-Roma) are promoted to
pictured cards, giving 12 pictured mid cards (4-15) under the heroes.
All 31 stories and every fact are unchanged; only order, numbering and
presentation moved. Map pins renumbered 1-15 to match.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 14

NAVY = (15, 40, 72)
NAVY2 = (24, 58, 98)
RED = (176, 32, 42)
DARKRED = (140, 24, 34)
CREAM = (247, 242, 227)
CARD = (255, 253, 246)
INK = (25, 27, 31)
GRAY = (94, 96, 102)
BORDER = (203, 193, 170)
GOLD = (233, 179, 62)
WHITE = (255, 255, 255)

BADGE_COLORS = {
    "CONFIRMED": (22, 112, 60),
    "TODAY": (104, 60, 166),
    "OFFICIAL": (146, 94, 10),
    "REPORTED": (196, 100, 16),
    "CLAIM": (176, 32, 42),
}

FONT_DIR = "/usr/share/fonts/truetype/noto/"
SERIF_XB = FONT_DIR + "NotoSerif-ExtraBold.ttf"
SANS = FONT_DIR + "NotoSans-Regular.ttf"
SANS_SB = FONT_DIR + "NotoSans-SemiBold.ttf"
SANS_B = FONT_DIR + "NotoSans-Bold.ttf"

_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def tw(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, s, f, maxw):
    """Greedy word wrap; returns the lines that fit maxw."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if tw(d, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def badge_pill(d, right, cy, label, fsize=11, half=9):
    f = F(SANS_B, fsize)
    w = tw(d, label, f) + 14
    d.rounded_rectangle([right - w, cy - half, right, cy + half], half,
                        fill=BADGE_COLORS[label])
    d.text((right - w + 7, cy - fsize // 2 - 1), label, font=f, fill=WHITE)


def chip(d, right, top, label):
    f = F(SANS_B, 10)
    w = tw(d, label, f) + 12
    d.rectangle([right - w, top, right, top + 17], fill=RED)
    d.text((right - w + 6, top + 3), label, font=f, fill=WHITE)


def num_badge(d, cx, cy, n, r=13):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    f = F(SANS_B, 15 if r >= 13 else 11)
    s = str(n)
    d.text((cx - tw(d, s, f) / 2, cy - (8 if r >= 13 else 6)), s, font=f, fill=WHITE)


def gradient(size, top, bottom):
    w, h = size
    img = Image.new("RGB", size, top)
    dd = ImageDraw.Draw(img)
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        dd.line([(0, i), (w, i)], fill=c)
    return img


def starburst(d, cx, cy, r, core, ray):
    for k in range(8):
        a = k * math.pi / 4.0
        d.line([cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)], fill=ray, width=3)
        a2 = a + math.pi / 8.0
        d.line([cx, cy, cx + r * 0.62 * math.cos(a2), cy + r * 0.62 * math.sin(a2)],
               fill=ray, width=2)
    d.ellipse([cx - r * 0.34, cy - r * 0.34, cx + r * 0.34, cy + r * 0.34], fill=core)


def person(d, x, y, s, shirt, skin=(120, 82, 52)):
    d.ellipse([x - 4 * s, y - 16 * s, x + 4 * s, y - 8 * s], fill=skin)
    d.rounded_rectangle([x - 5 * s, y - 8 * s, x + 5 * s, y], 2 * s, fill=shirt)


def why_flow(d, x, y, text, width, f_why, f_whyl, lh):
    """Bold red WHY IT MATTERS label, text flowing beside then below it."""
    wl = "WHY IT MATTERS: "
    wl_w = tw(d, wl, f_whyl)
    d.text((x, y), wl, font=f_whyl, fill=RED)
    lines, cur = [], ""
    for word in text.split():
        limit = width - wl_w if not lines else width
        trial = word if not cur else cur + " " + word
        if tw(d, trial, f_why) <= limit or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for j, line in enumerate(lines[:2]):
        lx = x + (wl_w if j == 0 else 0)
        d.text((lx, y + j * lh), line, font=f_why, fill=INK)


# ---------------------------------------------------------------- scenes

def scene_gambia(w, h):
    img = gradient((w, h), (168, 206, 238), (208, 231, 246))
    d = ImageDraw.Draw(img)
    d.ellipse([18, 8, 54, 44], fill=(255, 214, 92))
    d.rectangle([0, h - 24, w, h], fill=(110, 164, 86))
    d.rectangle([0, h - 28, w, h - 24], fill=(90, 146, 70))
    shirts = [(198, 52, 44), (52, 110, 198), (240, 180, 40), (70, 160, 90),
              (150, 70, 170), (235, 120, 50), (60, 170, 180), (210, 90, 120)]
    for i in range(9):
        person(d, 22 + i * 34, h - 22, 1.15, shirts[i % len(shirts)])
    drums = [(196, 46, 40), (52, 148, 74), (52, 92, 178)]
    for i, col in enumerate(drums):
        cx = w // 2 + (i - 1) * 56
        d.rounded_rectangle([cx - 20, h - 50, cx + 20, h - 8], 5, fill=col)
        d.ellipse([cx - 20, h - 56, cx + 20, h - 42],
                  fill=tuple(min(255, c + 34) for c in col))
        d.ellipse([cx - 7, h - 53, cx + 7, h - 46], fill=(40, 34, 30))
    vx = w // 2 - 34
    person(d, vx, h - 6, 1.5, (245, 240, 230))
    d.line([vx + 7, h - 38, w // 2 - 4, h - 56], fill=(90, 64, 40), width=3)
    d.ellipse([w // 2 - 8, h - 62, w // 2 - 1, h - 55], fill=(250, 250, 246),
              outline=(120, 120, 120))
    for i, x in enumerate([30, 62, w - 62, w - 30]):
        person(d, x, h - 4, 1.5, shirts[(i + 3) % len(shirts)])
    return img


def scene_kyiv(w, h):
    img = gradient((w, h), (48, 74, 120), (112, 142, 186))
    d = ImageDraw.Draw(img)
    backs = [(0, 58, 52), (48, 42, 44), (96, 66, 58), (150, 36, 40),
             (196, 54, 50), (248, 44, 42), (292, 62, 54)]
    for x, top, bw in backs:
        d.rectangle([x, h - top - 30, x + bw, h - 18], fill=(32, 49, 76))
    fronts = [(6, 40, 66), (78, 54, 54), (140, 36, 60), (206, 48, 58), (272, 38, 48)]
    for x, top, bw in fronts:
        d.rectangle([x, h - top - 14, x + bw, h], fill=(40, 60, 94))
        for r in range(4):
            for c in range(3):
                if (r * 7 + c * 3 + x) % 3 != 0:
                    wx = x + 7 + c * (bw - 12) // 2
                    wy = h - top - 6 + r * 10
                    d.rectangle([wx, wy, wx + 5, wy + 6], fill=(255, 206, 92))
    for (x0, y0, x1, y1) in [(30, 4, 118, 40), (300, 2, 228, 36), (170, 0, 196, 30)]:
        for t in range(21):
            tt = t / 20.0
            px = x0 + (x1 - x0) * tt
            py = y0 + (y1 - y0) * tt + 12 * tt * tt
            d.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6], fill=(235, 240, 248))
    starburst(d, 118, 42, 24, (255, 190, 70), (255, 140, 40))
    starburst(d, 232, 32, 19, (255, 205, 95), (255, 155, 55))
    starburst(d, 64, 20, 12, (255, 215, 120), (255, 170, 70))
    return img


def scene_riyadh(w, h):
    img = gradient((w, h), (56, 86, 134), (124, 154, 194))
    d = ImageDraw.Draw(img)
    # crescent moon via an alpha overlay, top right
    moon = Image.new("RGBA", (56, 56), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse([6, 4, 50, 48], fill=(242, 240, 208, 255))
    md.ellipse([22, 0, 58, 42], fill=(0, 0, 0, 0))
    region = img.crop((w - 62, 4, w - 6, 60)).convert("RGBA")
    img.paste(Image.alpha_composite(region, moon).convert("RGB"), (w - 62, 4))
    d = ImageDraw.Draw(img)
    towers = [(0, 48, 34), (30, 70, 26), (62, 54, 30), (98, 90, 30), (134, 62, 28),
              (168, 78, 26), (200, 52, 30), (236, 66, 26), (268, 46, 30), (300, 58, 26)]
    for x, top, bw in towers:
        d.rectangle([x, h - top, x + bw, h], fill=(38, 60, 96))
        for r in range(5):
            for c in range(2):
                if (r * 5 + c * 2 + x) % 3 != 1:
                    wx = x + 5 + c * (bw - 10)
                    wy = h - top + 8 + r * 12
                    if wy < h - 6:
                        d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 214, 110))
    d.rectangle([w // 2 - 13, h - 110, w // 2 + 13, h], fill=(32, 52, 86))
    d.polygon([(w // 2 - 9, h - 78), (w // 2 + 9, h - 78), (w // 2, h - 58)],
              fill=(124, 154, 194))
    starburst(d, 92, 32, 21, (255, 240, 200), (255, 190, 90))
    for i in range(6):
        d.ellipse([86 + i * 7, 48 + i * 5, 89 + i * 7, 51 + i * 5], fill=(255, 220, 150))
    return img


def scene_forthood(w, h):
    img = gradient((w, h), (150, 104, 98), (228, 166, 104))
    d = ImageDraw.Draw(img)
    d.ellipse([26, h - 80, 64, h - 42], fill=(255, 198, 96))
    d.rectangle([0, h - 20, w, h], fill=(56, 42, 38))
    d.rectangle([14, h - 48, w - 14, h - 20], fill=(70, 56, 50))
    d.rectangle([14, h - 52, w - 14, h - 48], fill=(84, 68, 60))
    d.rectangle([w - 94, h - 84, w - 68, h - 20], fill=(54, 44, 40))
    d.polygon([(w - 98, h - 84), (w - 64, h - 84), (w - 81, h - 96)], fill=(40, 32, 30))
    d.rectangle([w - 84, h - 76, w - 78, h - 64], fill=(240, 200, 120))
    for x in range(30, w - 116, 26):
        d.line([x, h - 20, x, h - 31], fill=(30, 24, 22), width=2)
    d.line([24, h - 28, w - 120, h - 28], fill=(30, 24, 22), width=1)
    d.line([24, h - 23, w - 120, h - 23], fill=(30, 24, 22), width=1)
    return img


def scene_rekodiq(w, h):
    img = gradient((w, h), (230, 208, 162), (246, 230, 190))
    d = ImageDraw.Draw(img)
    d.ellipse([w - 66, 6, w - 36, 36], fill=(255, 200, 80))
    d.polygon([(0, h), (0, h - 30), (70, h - 58), (140, h - 34), (210, h - 60),
               (290, h - 36), (w, h - 52), (w, h)], fill=(206, 176, 124))
    cx = w // 3
    d.line([cx - 28, h - 6, cx, h - 80], fill=(96, 78, 54), width=4)
    d.line([cx + 28, h - 6, cx, h - 80], fill=(96, 78, 54), width=4)
    d.line([cx - 16, h - 52, cx + 16, h - 52], fill=(96, 78, 54), width=3)
    d.ellipse([cx - 8, h - 88, cx + 8, h - 72], outline=(96, 78, 54), width=3)
    d.rectangle([w - 158, h - 32, w - 116, h - 8], fill=(150, 120, 84))
    d.rectangle([w - 104, h - 26, w - 66, h - 8], fill=(160, 130, 92))
    d.polygon([(w - 52, h - 8), (w - 38, h - 24), (w - 24, h - 8)], fill=(170, 140, 100))
    d.rectangle([0, h - 8, w, h], fill=(178, 146, 102))
    return img


def mini_scene(kind, w, h):
    img = Image.new("RGB", (w, h), (210, 220, 228))
    d = ImageDraw.Draw(img)
    if kind == "tunnel":
        img = gradient((w, h), (52, 52, 58), (30, 30, 34))
        d = ImageDraw.Draw(img)
        d.pieslice([-20, 2, 118, 78], 180, 360, fill=(14, 14, 16))
        d.rectangle([116, h - 11, 166, h - 3], fill=(16, 16, 18))
        d.polygon([(148, h - 5), (160, h - 22), (170, h - 5)], fill=(255, 130, 30))
        d.polygon([(156, h - 5), (164, h - 16), (172, h - 5)], fill=(255, 190, 70))
    elif kind == "papua":
        img = gradient((w, h), (168, 208, 235), (140, 190, 120))
        d = ImageDraw.Draw(img)
        d.polygon([(0, h), (50, 6), (100, h)], fill=(96, 150, 74))
        d.polygon([(70, h), (130, 2), (192, h)], fill=(80, 134, 62))
        for cx in (44, 128):
            d.rectangle([cx - 13, h - 13, cx + 13, h - 2], fill=(150, 104, 62))
            d.polygon([(cx - 17, h - 12), (cx, h - 22), (cx + 17, h - 12)], fill=(104, 66, 36))
    elif kind == "court":
        img = Image.new("RGB", (w, h), (219, 204, 170))
        d = ImageDraw.Draw(img)
        d.polygon([(36, 2), (156, 2), (96, 13)], fill=(240, 236, 224))
        d.rectangle([36, 13, 156, 16], fill=(240, 236, 224))
        for i in range(5):
            x = 46 + i * 24
            d.rectangle([x, 17, x + 8, h - 5], fill=(244, 240, 230))
        d.rectangle([30, h - 5, 162, h - 1], fill=(196, 178, 140))
    elif kind == "doha":
        img = gradient((w, h), (160, 200, 232), (205, 228, 242))
        d = ImageDraw.Draw(img)
        for x, top, bw in [(8, 18, 16), (30, 24, 14), (120, 22, 16), (142, 16, 14), (162, 20, 16)]:
            d.rectangle([x, h - top, x + bw, h], fill=(110, 132, 156))
        d.pieslice([66, 4, 126, 40], 180, 360, fill=(226, 220, 204))
        d.rectangle([66, 21, 126, h], fill=(216, 208, 188))
    elif kind == "plane":
        img = gradient((w, h), (168, 206, 238), (214, 233, 246))
        d = ImageDraw.Draw(img)
        d.ellipse([58, 8, 140, 20], fill=(246, 248, 250))
        d.polygon([(128, 6), (146, 1), (140, 10)], fill=(200, 60, 50))
        d.polygon([(92, 16), (108, 24), (96, 24)], fill=(120, 140, 165))
        d.rectangle([0, h - 4, w, h], fill=(150, 96, 40))
    elif kind == "power":
        img = gradient((w, h), (66, 82, 118), (104, 118, 148))
        d = ImageDraw.Draw(img)
        d.ellipse([158, 3, 174, 19], fill=(238, 238, 214))
        for x0 in (30, 96, 156):
            d.line([x0, h, x0 + 11, 6], fill=(16, 18, 24), width=2)
            d.line([x0 + 22, h, x0 + 11, 6], fill=(16, 18, 24), width=2)
            d.line([x0 + 2, 13, x0 + 20, 13], fill=(16, 18, 24), width=2)
        d.line([0, 10, w, 17], fill=(16, 18, 24), width=1)
    elif kind == "gaza":
        img = gradient((w, h), (128, 148, 164), (168, 178, 182))
        d = ImageDraw.Draw(img)
        for cx in (36, 84, 132, 172):
            d.polygon([(cx - 19, h - 7), (cx, h - 22), (cx + 19, h - 7)], fill=(206, 198, 182))
            d.polygon([(cx - 19, h - 7), (cx, h - 22), (cx + 4, h - 7)], fill=(188, 178, 160))
        for i in range(14):
            x = 8 + i * 14
            d.line([x, 1, x - 3, 9], fill=(210, 224, 236), width=1)
        d.rectangle([0, h - 5, w, h], fill=(96, 128, 150))
    elif kind == "mine":
        img = gradient((w, h), (226, 206, 160), (240, 224, 184))
        d = ImageDraw.Draw(img)
        d.ellipse([160, 2, 180, 22], fill=(255, 200, 80))
        d.polygon([(0, h), (52, 4), (104, h)], fill=(178, 148, 104))
        d.polygon([(76, h), (140, 1), (192, h)], fill=(160, 130, 90))
        d.rectangle([18, h - 11, 44, h - 3], fill=(90, 74, 52))
    elif kind == "bitcoin":
        img = Image.new("RGB", (w, h), (30, 32, 40))
        d = ImageDraw.Draw(img)
        for cx, cy, r in [(52, 16, 11), (86, 16, 8), (140, 16, 11)]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(243, 146, 36))
            f = F(SANS_B, 14)
            d.text((cx - tw(d, "B", f) / 2, cy - 8), "B", font=f, fill=WHITE)
    elif kind == "chess":
        img = Image.new("RGB", (w, h), (240, 238, 232))
        d = ImageDraw.Draw(img)
        sq = 12
        for r in range(3):
            for c in range(16):
                if (r + c) % 2 == 0:
                    d.rectangle([c * sq, r * sq, c * sq + sq, r * sq + sq], fill=(52, 52, 58))
        d.ellipse([88, 3, 102, 15], fill=RED)
        d.rectangle([92, 13, 98, 22], fill=RED)
    elif kind == "stocks":
        img = Image.new("RGB", (w, h), (24, 28, 40))
        d = ImageDraw.Draw(img)
        for gx in range(24, w, 24):
            d.line([gx, 2, gx, h - 2], fill=(42, 48, 62), width=1)
        pts = [(6, 6), (38, 13), (70, 11), (102, 21), (134, 19), (166, 29), (186, 26)]
        d.line(pts, fill=(230, 80, 70), width=2)
        for px, py in pts:
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 120, 100))
    elif kind == "football":
        img = Image.new("RGB", (w, h), (64, 142, 74))
        d = ImageDraw.Draw(img)
        d.rectangle([6, 4, w - 6, h - 4], outline=WHITE, width=1)
        d.line([w // 2, 4, w // 2, h - 4], fill=WHITE, width=1)
        d.ellipse([w // 2 - 11, h // 2 - 11, w // 2 + 11, h // 2 + 11], outline=WHITE, width=1)
        d.ellipse([w - 42, 8, w - 32, 18], fill=WHITE)
        d.ellipse([w - 38, 11, w - 35, 14], fill=INK)
    return img


# ------------------------------------------------------------------- page

def render(out_path):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # header
    d.rectangle([0, 0, W, 112], fill=NAVY)
    f_kick = F(SANS_B, 13)
    d.text((MARGIN, 12), "THE WORLD IN ONE DAY", font=f_kick, fill=GOLD)
    right = "31 SOURCED STORIES · 5 CONTINENTS · ALL TIMES UTC"
    d.text((W - MARGIN - tw(d, right, f_kick), 12), right, font=f_kick, fill=(214, 224, 238))
    d.text((MARGIN, 32), "Saturday 5 December 2026", font=F(SERIF_XB, 57), fill=WHITE)

    # red strap - lead order matches the heroes below
    d.rectangle([0, 112, W, 142], fill=RED)
    strap = ("KYIV POUNDED OVERNIGHT · FORT HOOD EXECUTION · REKO DIQ HOSTAGES "
             "· GAMBIA VOTES BY MARBLE · DOHA FORUM OPENS")
    f_strap = F(SANS_B, 13)
    d.text(((W - tw(d, strap, f_strap)) / 2, 120), strap, font=f_strap, fill=WHITE)

    # numbers strip - every figure tagged with its story number
    nums = [
        ("148", 1, "drones and cruise missiles fired at Ukraine overnight"),
        ("13", 2, "killed by Hasan in the 2009 Fort Hood shooting"),
        ("20+", 3, "camp workers the BLF says it holds at Reko Diq"),
        ("26", 4, "killed in the Fujian highway tunnel fire"),
        ("6,750", 6, "delegates at the 24th Doha Forum, from 126 nations"),
        ("1.15M", 14, "registered voters in The Gambia, voting by marble"),
    ]
    f_num = F(SERIF_XB, 30)
    f_cap = F(SANS, 10)
    f_tag = F(SANS_B, 10)
    for i, (fig, tag, cap) in enumerate(nums):
        x = MARGIN + i * 166
        d.rectangle([x, 150, x + 15, 165], fill=RED)
        d.text((x + 7.5 - tw(d, str(tag), f_tag) / 2, 152), str(tag), font=f_tag, fill=WHITE)
        d.text((x + 21, 148), fig, font=f_num, fill=NAVY)
        for j, line in enumerate(wrap(d, cap, f_cap, 158)):
            d.text((x, 180 + j * 11), line, font=f_cap, fill=INK)

    # visual dotted timeline - single-line event labels
    tl_y = 236
    f_tl = F(SANS_B, 12)
    tl_txt = "THE DAY IN UTC"
    d.text((W - MARGIN - tw(d, tl_txt, f_tl), 204), tl_txt, font=f_tl, fill=RED)
    span_x1 = 70 + int(6.0 / 24.0 * 915)
    f_span = F(SANS_B, 9)
    span_txt = "OVERNIGHT · KYIV BARRAGE"
    d.text((span_x1 - 4 - tw(d, span_txt, f_span), 204), span_txt, font=f_span, fill=DARKRED)
    d.rounded_rectangle([70, 216, span_x1, 224], 4, fill=(238, 205, 200))
    x = 70
    while x <= 985:
        d.ellipse([x - 1.5, tl_y - 1.5, x + 1.5, tl_y + 1.5], fill=(150, 140, 118))
        x += 9
    d.line([70, tl_y, 985, tl_y], fill=(196, 186, 164))
    events = [
        (0.48, "00:29", "Riyadh: missile and drone downed", "c"),
        (8.0, "08:00", "Gambia polls open", "c"),
        (17.0, "17:00", "Gambia polls close; count begins", "r"),
        (19.0, "19:00", "Fort Hood execution (1 PM CT)", "l"),
    ]
    f_time = F(SANS_B, 12)
    f_ev = F(SANS, 10)
    for hour, tlabel, line, anchor in events:
        ex = 70 + hour / 24.0 * 915
        d.ellipse([ex - 6, tl_y - 6, ex + 6, tl_y + 6], fill=NAVY, outline=WHITE, width=2)
        d.text((ex - tw(d, tlabel, f_time) / 2, tl_y - 26), tlabel, font=f_time, fill=NAVY)
        lw = tw(d, line, f_ev)
        if anchor == "c":
            lx = ex - lw / 2
        elif anchor == "r":
            lx = ex + 4 - lw
        else:
            lx = ex - 4
        d.text((lx, tl_y + 10), line, font=f_ev, fill=INK)

    # hero cards - leaders' order: Kyiv, Fort Hood, Reko Diq
    heroes = [
        dict(n=1, kicker="UKRAINE · WAR", head=["KYIV AND KANIV", "POUNDED OVERNIGHT"],
             deck="123 drones and 25 cruise missiles fly overnight; ballistics get through to Kyiv and the Kaniv dam.",
             why="All 25 cruise missiles were shot down; four people were killed, in Kyiv and the Kaniv region.",
             src="REUTERS · UKRAINE AIR FORCE", badge="CONFIRMED", chip="148 INBOUND", scene=scene_kyiv),
        dict(n=2, kicker="USA · JUSTICE", head=["FORT HOOD", "EXECUTION"],
             deck="Hasan, who killed 13 in 2009, faces a firing squad at 1 pm CT.",
             why="First US military execution since 1961.",
             src="REUTERS · USA TODAY", badge="TODAY", chip="1 PM CT", scene=scene_forthood),
        dict(n=3, kicker="PAKISTAN · MINING", head=["REKO DIQ", "HOSTAGES HELD"],
             deck="BLF claims 20+ camp workers held; officials say 3-4 seized.",
             why="Forces move to free them.",
             src="REUTERS", badge="CLAIM", chip="HOSTAGES", scene=scene_rekodiq),
    ]
    HY, HH, HW = 260, 282, 326
    f_kick2 = F(SANS_B, 11)
    f_head = F(SERIF_XB, 24)
    f_deck = F(SANS, 12)
    f_why = F(SANS, 11)
    f_whyl = F(SANS_B, 11)
    f_src = F(SANS_B, 10)
    for i, hz in enumerate(heroes):
        x = MARGIN + i * 335
        d.rectangle([x, HY, x + HW, HY + HH], fill=CARD, outline=BORDER, width=1)
        img.paste(hz["scene"](HW, 106), (x, HY))
        chip(d, x + HW - 8, HY + 8, hz["chip"])
        num_badge(d, x + 18, HY + 106, hz["n"], r=13)
        d.rectangle([x, HY + 106, x + HW, HY + 128], fill=NAVY2)
        d.text((x + 36, HY + 112), hz["src"], font=f_src, fill=WHITE)
        badge_pill(d, x + HW - 8, HY + 117, hz["badge"])
        d.text((x + 12, HY + 138), hz["kicker"], font=f_kick2, fill=RED)
        for j, line in enumerate(hz["head"]):
            d.text((x + 12, HY + 156 + j * 27), line, font=f_head, fill=INK)
        for j, line in enumerate(wrap(d, hz["deck"], f_deck, HW - 24)[:3]):
            d.text((x + 12, HY + 210 + j * 14), line, font=f_deck, fill=INK)
        why_flow(d, x + 12, HY + 256, hz["why"], HW - 24, f_why, f_whyl, 12)

    # grid cards 4-13 (two rows of five, v3 card geometry)
    grid = [
        (4, "CHINA · DISASTER", "FUJIAN TUNNEL FIRE KILLS 26",
         "Truck tyres ignite in the Jikeng Tunnel late Friday; vehicles trapped.",
         "22 died at the scene.", "CCTV · XINHUA", "OFFICIAL", "26 DEAD", "tunnel"),
        (5, "INDONESIA · UNREST", "PAPUA UNREST TOLL REACHES 62",
         "Police confirm 62 dead after days of riots; 11,111 people displaced.",
         "Wamena lost 39 of the dead.", "AP · REUTERS", "CONFIRMED", "62 DEAD", "papua"),
        (6, "QATAR · DIPLOMACY", "DOHA FORUM OPENS TO 6,750",
         "The 24th forum opens in Doha; 25+ foreign ministers attend.",
         "Rivals share one room.", "QNA · GULF TIMES", "OFFICIAL", "126 NATIONS", "doha"),
        (7, "INDIA · AVIATION", "SPICEJET GROUNDS ALL FLIGHTS",
         "Scheduled flights halted Dec 5-10 in a cash crunch; charters fly.",
         "Six aircraft left flying.", "REUTERS · PTI", "CONFIRMED", "6 DAYS", "plane"),
        (8, "UKRAINE · ENERGY", "ALL-DAY POWER CUTS IN UKRAINE",
         "Round-the-clock outage schedules ordered across most regions.",
         "Plant on diesels, day 10.", "UKRENERGO · LB.UA", "OFFICIAL", "ALL-DAY CUTS", "power"),
        (9, "GAZA · AID", "STORM FLOODS GAZA CAMPS AGAIN",
         "A third storm wave floods 11,130 more tents overnight.",
         "1.4M shelter in tents.", "AL JAZEERA · MEDIA OFFICE", "REPORTED", "11,130 TENTS", "gaza"),
        (10, "MARKETS · CRYPTO", "BITCOIN CRASHES BELOW $50,000",
         "First below $50k since Aug 2024; $1bn+ liquidated in a day.",
         "Ninth weekly loss in a row.", "THE BLOCK · CMC", "CONFIRMED", "$44,829", "bitcoin"),
        (11, "SWISS · CHESS", "SINDAROV LEADS GUKESH 5.5-3.5",
         "Game 9 drawn in 41 moves after Sindarov misses a late win.",
         "Game 10 follows Sunday.", "CHESS.COM · GUARDIAN", "CONFIRMED", "5.5-3.5", "chess"),
        (12, "USA · MARKETS", "US STOCKS FALL",
         "US stocks fall: S&P -1.47%, Nasdaq -2.37%.",
         "", "BARCHART", "REPORTED", "-2.37%", "stocks"),
        (13, "ITALY · FOOTBALL", "BOLOGNA 1-0 ROMA",
         "Bologna 1-0 Roma, first defeat.",
         "", "REUTERS", "REPORTED", "1-0", "football"),
    ]
    GY, GH, GW = 550, 113, 192
    f_gkick = F(SANS_B, 9)
    f_ghead = F(SANS_B, 13)
    f_gdeck = F(SANS, 10)
    f_gwhy = F(SANS, 9)
    f_gwhyl = F(SANS_B, 9)
    f_gsrc = F(SANS, 8)
    for idx, (n, kick, head, deck, why, src, bdg, chp, kind) in enumerate(grid):
        x = MARGIN + (idx % 5) * 201
        y = GY + (idx // 5) * (GH + 4)
        d.rectangle([x, y, x + GW, y + GH], fill=CARD, outline=BORDER, width=1)
        img.paste(mini_scene(kind, GW, 32), (x, y))
        chip(d, x + GW - 5, y + 5, chp)
        badge_pill(d, x + GW - 5, y + 32, bdg, fsize=8, half=7)
        num_badge(d, x + 12, y + 32, n, r=10)
        d.text((x + 8, y + 38), kick, font=f_gkick, fill=RED)
        d.text((x + GW - 8 - tw(d, src, f_gsrc), y + 39), src, font=f_gsrc, fill=GRAY)
        for j, line in enumerate(wrap(d, head, f_ghead, GW - 16)[:2]):
            d.text((x + 8, y + 51 + j * 15), line, font=f_ghead, fill=INK)
        for j, line in enumerate(wrap(d, deck, f_gdeck, GW - 16)[:2]):
            d.text((x + 8, y + 80 + j * 11), line, font=f_gdeck, fill=(52, 54, 58))
        if why:
            d.text((x + 8, y + 103), "WHY: ", font=f_gwhyl, fill=RED)
            d.text((x + 8 + tw(d, "WHY: ", f_gwhyl), y + 103), why, font=f_gwhy, fill=INK)

    # wide pictured cards 14-15: the demoted heroes, scenes kept
    wide = [
        dict(n=14, kicker="THE GAMBIA · ELECTION", head="GAMBIA VOTES WITH MARBLES",
             deck="1.15 million voters pick a president today, voting by marble into drums for seven candidates.",
             why="Barrow seeks a third term against his former deputy Darboe; results expected Sunday.",
             src="AP · IEC GAMBIA", badge="TODAY", chip="ELECTION DAY", scene=scene_gambia),
        dict(n=15, kicker="SAUDI ARABIA · WAR", head="RIYADH UNDER FIRE FOR A THIRD NIGHT",
             deck="Ballistic missile and drone downed over the capital early today; third night running, no one hurt.",
             why="On night one, debris from an intercepted missile wounded four in a Riyadh tower.",
             src="SPA · AL JAZEERA", badge="OFFICIAL", chip="NIGHT 3", scene=scene_riyadh),
    ]
    WY, WH, WW = 784, 94, 495
    f_wkick = F(SANS_B, 10)
    f_whead = F(SANS_B, 16)
    f_wdeck = F(SANS, 10)
    f_wwhy = F(SANS, 10)
    f_wwhyl = F(SANS_B, 10)
    for i, wz in enumerate(wide):
        x = MARGIN + i * 501
        d.rectangle([x, WY, x + WW, WY + WH], fill=CARD, outline=BORDER, width=1)
        img.paste(wz["scene"](150, WH), (x, WY))
        chip(d, x + 145, WY + 5, wz["chip"])
        num_badge(d, x + 164, WY + 20, wz["n"], r=11)
        d.text((x + 182, WY + 8), wz["kicker"], font=f_wkick, fill=RED)
        # badge pill on the kicker line; source sits just left of it so
        # neither can ever reach the WHY text at the card's bottom right
        pill_w = tw(d, wz["badge"], F(SANS_B, 9)) + 14
        badge_pill(d, x + WW - 8, WY + 13, wz["badge"], fsize=9, half=8)
        src_right = x + WW - 8 - pill_w - 6
        d.text((src_right - tw(d, wz["src"], f_gsrc), WY + 9), wz["src"], font=f_gsrc, fill=GRAY)
        d.text((x + 164, WY + 24), wz["head"], font=f_whead, fill=INK)
        for j, line in enumerate(wrap(d, wz["deck"], f_wdeck, WW - 176)[:2]):
            d.text((x + 164, WY + 47 + j * 12), line, font=f_wdeck, fill=INK)
        why_flow(d, x + 164, WY + 73, wz["why"], WW - 176, f_wwhy, f_wwhyl, 11)

    # bottom: map + also-on briefs
    d.text((MARGIN, 884), "WHERE IT HAPPENED · PINS 1-15", font=F(SANS_B, 10), fill=RED)
    mx, my, mw, mh = 14, 898, 406, 56
    d.rectangle([mx, my, mx + mw, my + mh], fill=(203, 219, 233), outline=BORDER)
    land = (198, 180, 140)
    d.polygon([(26, 920), (58, 914), (96, 915), (110, 923), (98, 932), (76, 935), (52, 930), (32, 925)], fill=land)
    d.polygon([(102, 937), (116, 935), (121, 945), (113, 953), (104, 946), (98, 940)], fill=land)
    d.polygon([(196, 918), (216, 914), (238, 916), (240, 923), (220, 925), (200, 922)], fill=land)
    d.polygon([(192, 928), (220, 925), (240, 929), (234, 945), (218, 953), (202, 944), (193, 935)], fill=land)
    d.polygon([(244, 915), (296, 912), (348, 916), (378, 925), (356, 934), (316, 932), (276, 926), (250, 921)], fill=land)
    d.ellipse([322, 938, 340, 943], fill=land)
    d.ellipse([344, 940, 362, 945], fill=land)
    d.polygon([(340, 945), (372, 943), (380, 950), (357, 953), (342, 949)], fill=land)

    def pin(lon, lat, n, dx=0, dy=0):
        px = mx + (lon + 170) / 360.0 * mw + dx
        py = my + (75 - lat) / 130.0 * mh + dy
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=WHITE, width=1)
        f = F(SANS_B, 8)
        s = str(n)
        d.text((px - tw(d, s, f) / 2, py - 4), s, font=f, fill=WHITE)

    pin(30, 50, 1)
    pin(-97, 31, 2)
    pin(70, 30, 3)
    pin(118, 26, 4)
    pin(138, -4, 5)
    pin(51, 25, 6)
    pin(78, 21, 7)
    pin(31, 50, 8, dx=11, dy=6)
    pin(34, 31, 9, dx=-2, dy=9)
    pin(-122, 37, 10)
    pin(8, 47, 11)
    pin(-74, 41, 12)
    pin(11, 44, 13, dx=9, dy=8)
    pin(-17, 13, 14)
    pin(47, 25, 15, dx=-11, dy=7)

    bx = 436
    d.text((bx, 884), "ALSO ON SATURDAY 5 DECEMBER · 16 MORE", font=F(SANS_B, 11), fill=RED)
    briefs = [
        ("16. F-16 down over Hormuz (4 Dec); pilot saved", "WSJ · AP"),
        ("18. Vance meets Qatar and UAE on Iran", "AXIOS"),
        ("20. Four Texas deputies shot in Conroe", "AP"),
        ("22. Anthropic tops Tesla at ~$1.7tn", "STOCKTWITS"),
        ("24. 40 nations vs the shadow fleet", "ARGUS"),
        ("27. González, Machado at Coromoto", "EFE"),
        ("29. ITTF Mixed Team World Cup semifinals", "ITTF"),
        ("30. Reagan Defense Forum day 2", "REAGAN FDN"),
        ("17. Second IRGC sea drone destroyed", "CENTCOM"),
        ("19. Gaza force could enter in 30-60 days", "AP"),
        ("21. Nvidia misses 10-Q filing deadline", "WSJ"),
        ("23. UAE supplied RSF via Berbera: report", "MEE"),
        ("25. EU sends €1.79bn to Ukraine", "AG. EUROPE"),
        ("26. Russia floats Zaporizhzhia ceasefire", "ISW"),
        ("28. IOA elections: Narang to be president", "PTI"),
        ("31. Gaza meningitis cases hit 570", "WHO"),
    ]
    f_br = F(SANS_SB, 9)
    f_brs = F(SANS, 8)
    for j, (txt, src) in enumerate(briefs):
        col = 0 if j < 8 else 1
        row = j if j < 8 else j - 8
        x = bx + col * 292
        y = 900 + row * 9.5
        d.text((x, y), txt, font=f_br, fill=INK)
        d.text((x + tw(d, txt, f_br) + 5, y + 1), src, font=f_brs, fill=GRAY)

    # date check band (two lines)
    DY = 980
    d.rectangle([MARGIN, DY, W - MARGIN, DY + 22], fill=(250, 231, 227))
    dc_head = "DATE CHECK · NOT 5 DECEMBER, LEFT OUT:  "
    dc_body = ("F-16 crash (Fri 4 Dec; rescue overnight) · Bolton gets six months (4 Dec) · Kyiv "
               "Fri-evening ballistic strike, 2 killed (4 Dec) · RBI rate decision (4 Dec) · "
               "Sarov fire (3 Dec) · Putin's India visit (Dec 2025)")
    f_dc = F(SANS, 8)
    f_dcb = F(SANS_B, 9)
    hx = MARGIN + 6
    d.text((hx, DY + 3), dc_head, font=f_dcb, fill=DARKRED)
    hx += tw(d, dc_head, f_dcb)
    body_lines = wrap(d, dc_body, f_dc, (W - MARGIN - 6) - hx)
    if len(body_lines) > 1:
        rest = " ".join(body_lines[1:])
        body_lines = [body_lines[0]] + wrap(d, rest, f_dc, W - 2 * MARGIN - 12)
    d.text((hx, DY + 3), body_lines[0], font=f_dc, fill=INK)
    if len(body_lines) > 1:
        d.text((MARGIN + 6, DY + 13), body_lines[1], font=f_dc, fill=INK)

    # footer
    f_ft = F(SANS, 8)
    foot1 = ("Every story above happened or was first reported on Saturday 5 December 2026 (any time zone), "
             "or is scheduled for that day and marked TODAY. Scenes are editorial illustrations, not photographs.")
    d.text((MARGIN, 1005), foot1, font=f_ft, fill=GRAY)
    lx = MARGIN
    legend = [("CONFIRMED", " 2+ outlets · "), ("REPORTED", " 1 outlet · "),
              ("OFFICIAL", " court / agency · "), ("CLAIM", " unverified claim · "),
              ("TODAY", " scheduled for 5 Dec")]
    for label, rest in legend:
        f_lb = F(SANS_B, 8)
        d.text((lx, 1015), label, font=f_lb, fill=BADGE_COLORS[label])
        lx += tw(d, label, f_lb)
        d.text((lx, 1015), rest, font=f_ft, fill=GRAY)
        lx += tw(d, rest, f_ft)

    img.save(out_path, "PNG")
    return out_path


if __name__ == "__main__":
    import sys
    render(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
