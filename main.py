#!/usr/bin/env python3
"""Hamster vs. Croissant: The Wordless Rescue.

Renders one wordless comedy image: a tiny, determined hamster straining to
drag an enormous bakery croissant across a cozy kitchen counter.
No speech, captions, letters, or numbers appear anywhere in the image.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
S = 2  # supersampling factor, downscaled at the end for smooth edges


def p(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def ellipse(d, xy, **kw):
    d.ellipse(box(*xy), **kw)


def line(d, pts, fill, width=4):
    d.line([p(x, y) for x, y in pts], fill=fill, width=int(width * S), joint="curve")


def polygon(d, pts, **kw):
    d.polygon([p(x, y) for x, y in pts], **kw)


def arc(d, xy, start, end, fill, width=4):
    d.arc(box(*xy), start, end, fill=fill, width=int(width * S))


def rounded(d, xy, radius, **kw):
    d.rounded_rectangle(box(*xy), radius=radius * S, **kw)


# ---------------------------------------------------------------- palette
CREAM = (250, 231, 199)
WALL_TOP = (253, 238, 210)
WALL_BOT = (246, 214, 170)
TILE = (238, 199, 155)
COUNTER_TOP = (196, 132, 84)
COUNTER = (172, 108, 66)
COUNTER_DARK = (140, 84, 50)
SHADOW = (120, 70, 40)
GOLD_LIGHT = (246, 190, 96)
GOLD = (232, 154, 62)
GOLD_DARK = (196, 112, 38)
GOLD_DEEP = (160, 84, 30)
CRUST_LINE = (170, 94, 34)
FUR = (244, 183, 110)
FUR_DARK = (214, 138, 72)
FUR_CREAM = (255, 236, 205)
PINK = (247, 160, 160)
PINK_DEEP = (231, 116, 128)
INK = (74, 44, 30)
ROPE = (150, 104, 62)
RED = (214, 69, 65)
TEAL = (84, 150, 148)
TEAL_DARK = (58, 116, 116)


def draw_background(img, d):
    # warm wall gradient
    for y in range(H):
        t = y / H
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
        d.line([(0, y * S), (W * S, y * S)], fill=c, width=S)
    # faint backsplash tiles
    for x in range(0, W + 1, 128):
        line(d, [(x, 96), (x, 724)], TILE, 3)
    for y in range(96, 725, 104):
        line(d, [(0, y), (W, y)], TILE, 3)
    # window with morning light, upper left
    rounded(d, (56, 56, 330, 330), 18, fill=(255, 250, 232), outline=(196, 150, 104), width=int(10 * S))
    rounded(d, (78, 78, 308, 308), 12, fill=(255, 226, 158))
    ellipse(d, (104, 96, 196, 188), fill=(255, 196, 84))          # sun
    ellipse(d, (196, 120, 300, 176), fill=(255, 243, 205))        # cloud
    ellipse(d, (150, 140, 262, 192), fill=(255, 243, 205))
    line(d, [(193, 78), (193, 308)], (196, 150, 104), 8)
    line(d, [(78, 193), (308, 193)], (196, 150, 104), 8)
    # soft light rays slanting onto the counter
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.polygon([p(90, 320), p(300, 320), p(720, 760), p(330, 760)], fill=(255, 214, 130, 52))
    od.polygon([p(120, 320), p(210, 320), p(560, 760), p(400, 760)], fill=(255, 226, 160, 44))
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img)
    # hanging utensils, upper right (silhouettes, no text)
    line(d, [(700, 70), (700, 150)], (150, 104, 62), 5)
    ellipse(d, (664, 148, 736, 250), fill=(178, 178, 182), outline=(130, 130, 136), width=int(5 * S))
    ellipse(d, (686, 172, 714, 226), fill=(160, 160, 166))
    line(d, [(820, 70), (820, 160)], (150, 104, 62), 5)
    for dx in (-26, -9, 9, 26):
        line(d, [(820 + dx, 160), (820 + dx, 238)], (150, 150, 156), 7)
    line(d, [(788, 160), (852, 160)], (150, 150, 156), 7)
    # shelf with jars, upper right
    rounded(d, (560, 300, 980, 326), 8, fill=(170, 112, 68))
    for (jx, jy, jw, jh, col) in [(600, 196, 84, 104, (222, 120, 92)),
                                  (716, 216, 70, 84, (240, 190, 90)),
                                  (820, 186, 92, 114, (150, 190, 150))]:
        rounded(d, (jx, jy, jx + jw, jy + jh), 14, fill=col, outline=(150, 100, 60), width=int(4 * S))
        rounded(d, (jx - 4, jy - 20, jx + jw + 4, jy + 2), 8, fill=(150, 100, 60))
        ellipse(d, (jx + 14, jy + 20, jx + 30, jy + 58), fill=(255, 242, 224))
    return d


def draw_counter(d):
    # countertop surface + front face
    polygon(d, [(0, 716), (W, 716), (W, 800), (0, 800)], fill=COUNTER_TOP)
    polygon(d, [(0, 800), (W, 800), (W, H), (0, H)], fill=COUNTER)
    line(d, [(0, 800), (W, 800)], COUNTER_DARK, 6)
    # wood grain
    for y in (742, 772):
        pts = [(x, y + 6 * math.sin(x / 90.0 + y)) for x in range(0, W + 1, 32)]
        line(d, pts, (178, 116, 72), 4)
    for x in range(64, W, 170):
        line(d, [(x, 800), (x, H)], COUNTER_DARK, 4)
    # cabinet doors with knobs on the counter front
    for x0 in (40, 340, 640):
        rounded(d, (x0, 832, x0 + 260, 992), 14, outline=COUNTER_DARK, width=int(5 * S))
        ellipse(d, (x0 + 218, 896, x0 + 242, 920), fill=(240, 190, 90),
                outline=(160, 110, 50), width=int(3 * S))
    # checkered tea towel draped at the far right edge
    for i in range(4):
        for j in range(6):
            col = (248, 240, 224) if (i + j) % 2 == 0 else (222, 110, 100)
            d.rectangle(box(896 + i * 32, 800 + j * 38, 896 + (i + 1) * 32, 800 + (j + 1) * 38), fill=col)


def soft_shadow(img, xy, alpha=90):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(*xy), fill=SHADOW + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(10 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return ImageDraw.Draw(img)


def draw_mug_and_jar(d):
    # towering mug, back right — sells the hamster's tiny scale
    rounded(d, (856, 512, 986, 724), 26, fill=TEAL, outline=TEAL_DARK, width=int(6 * S))
    arc(d, (950, 548, 1046, 676), -80, 80, TEAL_DARK, 20)
    ellipse(d, (856, 492, 986, 548), fill=(255, 244, 220), outline=TEAL_DARK, width=int(6 * S))
    ellipse(d, (878, 504, 964, 536), fill=(120, 72, 44))
    # steam curls
    for sx in (896, 946):
        pts = [(sx + 16 * math.sin(t / 26.0), 478 - t) for t in range(0, 92, 8)]
        line(d, pts, (255, 255, 255), 7)
    # jam jar, back left behind the hamster
    rounded(d, (36, 566, 150, 724), 20, fill=(206, 64, 78), outline=(150, 40, 56), width=int(5 * S))
    rounded(d, (28, 536, 158, 578), 10, fill=(240, 190, 90), outline=(180, 130, 50), width=int(4 * S))
    ellipse(d, (56, 596, 84, 680), fill=(236, 120, 130))


def draw_croissant(img, d):
    """Giant croissant: overlapping golden segments along a crescent arc."""
    # segment centres along a shallow crescent, fat in the middle
    segments = [
        # (cx, cy, rx, ry, tilt_deg)
        (458, 668, 56, 40, 36),
        (528, 634, 82, 66, 26),
        (612, 604, 104, 90, 13),
        (700, 592, 114, 100, 0),
        (788, 604, 100, 88, -13),
        (864, 634, 76, 62, -26),
        (920, 670, 50, 38, -40),
    ]
    # shadow first
    d = soft_shadow(img, (400, 690, 980, 790), 100)
    for (cx, cy, rx, ry, tilt) in segments:
        seg = Image.new("RGBA", (int(rx * 2 * S), int(ry * 2 * S)), (0, 0, 0, 0))
        sd = ImageDraw.Draw(seg)
        sd.ellipse([0, 0, rx * 2 * S - 1, ry * 2 * S - 1], fill=GOLD + (255,))
        # baked highlight on the upper half
        sd.ellipse([rx * 0.32 * S, ry * 0.14 * S, rx * 1.62 * S, ry * 1.05 * S],
                   fill=GOLD_LIGHT + (150,))
        sd.ellipse([rx * 0.55 * S, ry * 0.22 * S, rx * 1.35 * S, ry * 0.78 * S],
                   fill=(252, 212, 138, 130))
        # flaky layer lines
        for k in (-0.45, 0.0, 0.45):
            x0 = rx * (1 + k) * S
            sd.arc([x0 - rx * 0.55 * S, ry * 0.18 * S, x0 + rx * 0.55 * S, ry * 1.82 * S],
                   300, 60, fill=CRUST_LINE + (200,), width=int(4 * S))
        # toasted spots
        for (fx, fy, fr) in [(0.75, 0.6, 0.10), (1.2, 0.82, 0.09)]:
            sd.ellipse([(fx - fr) * rx * S, (fy - fr) * ry * S,
                        (fx + fr) * rx * S, (fy + fr) * ry * S], fill=GOLD_DARK + (110,))
        seg = seg.rotate(tilt, expand=True, resample=Image.BICUBIC)
        img.paste(seg, (int((cx - seg.width / S / 2) * S), int((cy - seg.height / S / 2) * S)), seg)
    d = ImageDraw.Draw(img)
    # seam shadows between segments
    for (cx, cy, rx, ry, tilt) in segments[1:-1]:
        arc(d, (cx - rx * 0.72, cy - ry * 0.92, cx + rx * 0.72, cy + ry * 0.92),
            250, 110, GOLD_DEEP, 5)
    # crumbs scattered under the prize
    for (cx, cy, r) in [(470, 724, 10), (560, 748, 8), (660, 730, 12), (760, 752, 8),
                        (850, 728, 10), (930, 712, 7), (610, 768, 6), (720, 776, 7)]:
        ellipse(d, (cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=GOLD,
                outline=GOLD_DEEP, width=int(2 * S))
    return d


def draw_flag(d):
    # tiny summit flag planted on top of the croissant
    line(d, [(700, 512), (700, 392)], (120, 80, 48), 7)
    polygon(d, [(700, 392), (784, 418), (700, 448)], fill=RED, outline=(160, 40, 40))
    ellipse(d, (688, 378, 712, 402), fill=(240, 190, 90), outline=(180, 130, 50), width=int(3 * S))


def draw_flour_trail(d):
    # flour dust + tiny paw prints trailing behind (to the right of) the drag path
    for (cx, cy, rx) in [(470, 752, 110), (650, 762, 140), (830, 754, 120)]:
        ellipse(d, (cx - rx, cy - 13, cx + rx, cy + 13), fill=(252, 240, 222))
    for i, (cx, cy) in enumerate([(520, 758), (596, 780), (672, 760), (748, 782),
                                  (824, 762), (896, 782), (452, 782)]):
        tilt = 1 if i % 2 == 0 else -1
        ellipse(d, (cx - 13, cy - 9, cx + 13, cy + 9), fill=(255, 255, 255),
                outline=(226, 204, 178), width=int(2 * S))
        for dx in (-14, -5, 5, 14):
            ellipse(d, (cx + dx - 5, cy - 20 + abs(dx) // 3, cx + dx + 5, cy - 8 + abs(dx) // 3),
                    fill=(255, 255, 255), outline=(226, 204, 178), width=int(2 * S))
        _ = tilt


def draw_rope(d):
    # taut rope from the hamster's paws to the croissant's left tip,
    # looped around the tip like a rescue harness
    arc(d, (410, 624, 506, 714), 90, 290, ROPE, 10)
    arc(d, (422, 634, 494, 704), 90, 290, (122, 82, 46), 5)
    line(d, [(434, 650), (332, 620)], ROPE, 11)
    # rope twist ticks
    for t in range(1, 7):
        x = 434 - t * 15
        y = 650 - t * 4.3
        line(d, [(x - 5, y - 8), (x + 5, y + 8)], (122, 82, 46), 4)
    # strain vibration marks on the rope
    for (x, y) in [(392, 606), (356, 592)]:
        line(d, [(x - 14, y), (x + 14, y)], INK, 4)


def draw_hamster(img, d):
    d = soft_shadow(img, (96, 736, 392, 800), 100)
    # braced back foot, dug in behind; front foot planted forward
    ellipse(d, (298, 742, 390, 786), fill=FUR_DARK, outline=INK, width=int(4 * S))
    for dx in (330, 352, 374):
        line(d, [(dx, 748), (dx - 4, 764)], INK, 3)
    ellipse(d, (126, 750, 218, 792), fill=FUR_DARK, outline=INK, width=int(4 * S))
    for dx in (150, 172, 194):
        line(d, [(dx, 756), (dx - 4, 772)], INK, 3)
    # round body leaning hard to the left (into the pull)
    body = Image.new("RGBA", (int(280 * S), int(260 * S)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    bd.ellipse([0, 0, 280 * S - 1, 260 * S - 1], fill=FUR + (255,),
               outline=INK + (255,), width=int(5 * S))
    bd.ellipse([86 * S, 130 * S, 238 * S, 254 * S], fill=FUR_CREAM + (255,))   # belly
    bd.ellipse([150 * S, 18 * S, 262 * S, 120 * S], fill=FUR_DARK + (120,))  # back shading
    body = body.rotate(-16, expand=True, resample=Image.BICUBIC)
    img.paste(body, (int(104 * S), int(508 * S)), body)
    d = ImageDraw.Draw(img)
    # head, distinct from the body, tilted into the pull
    ellipse(d, (108, 540, 292, 712), fill=FUR, outline=INK, width=int(5 * S))
    # ears on top of the head
    ellipse(d, (168, 500, 228, 566), fill=FUR, outline=INK, width=int(5 * S))
    ellipse(d, (184, 516, 212, 550), fill=PINK)
    ellipse(d, (252, 496, 314, 556), fill=FUR_DARK, outline=INK, width=int(5 * S))
    ellipse(d, (270, 512, 298, 542), fill=PINK)
    # one bulging cheek pouch (stuffed, presumably with crumbs for the road)
    ellipse(d, (118, 616, 232, 712), fill=FUR_CREAM, outline=INK, width=int(4 * S))
    # muzzle + nose, pointing left into the strain
    ellipse(d, (88, 602, 172, 674), fill=(255, 244, 226), outline=INK, width=int(4 * S))
    ellipse(d, (82, 624, 116, 654), fill=PINK_DEEP, outline=INK, width=int(3 * S))
    # gritted mouth
    arc(d, (108, 644, 166, 686), 20, 150, INK, 5)
    line(d, [(122, 664), (122, 676)], INK, 3)
    line(d, [(138, 668), (138, 680)], INK, 3)
    # determined squeezed-shut eye + angled brow, drawn over the cheek
    line(d, [(172, 574), (238, 594)], INK, 9)
    arc(d, (178, 584, 234, 626), 195, 345, INK, 9)
    # blush from exertion
    ellipse(d, (146, 652, 202, 684), fill=(250, 170, 150))
    # short thick arms stretched right, paws gripping the rope
    polygon(d, [(252, 636), (316, 606), (330, 634), (268, 668)], fill=FUR_DARK, outline=INK, width=int(4 * S))
    polygon(d, [(244, 674), (308, 640), (322, 668), (262, 706)], fill=FUR_DARK, outline=INK, width=int(4 * S))
    ellipse(d, (300, 596, 352, 644), fill=FUR_CREAM, outline=INK, width=int(4 * S))
    ellipse(d, (294, 626, 346, 672), fill=FUR_CREAM, outline=INK, width=int(4 * S))
    for (x, y) in [(318, 604), (332, 612), (312, 634), (326, 642)]:
        arc(d, (x, y, x + 22, y + 22), 300, 80, INK, 3)
    # sweat drops flying off
    for (cx, cy, r) in [(128, 500, 15), (210, 456, 18), (300, 444, 14), (80, 556, 12)]:
        polygon(d, [(cx, cy - r * 1.7), (cx - r * 0.75, cy + r * 0.5), (cx + r * 0.75, cy + r * 0.5)],
                fill=(140, 200, 240), outline=(90, 150, 200))
        ellipse(d, (cx - r * 0.75, cy - r * 0.2, cx + r * 0.75, cy + r * 1.1),
                fill=(140, 200, 240), outline=(90, 150, 200), width=int(3 * S))
    return d


def draw_drag_marks(d):
    # scrape streaks on the counter where the croissant is being hauled
    for y in (788,):
        pts = [(x, y + 4 * math.sin(x / 70.0 + y)) for x in range(400, 961, 40)]
        line(d, pts, (150, 94, 56), 4)
    # little "heave" starbursts near the croissant tip
    for (cx, cy) in [(424, 576), (478, 540)]:
        for ang in range(0, 360, 60):
            x1 = cx + 26 * math.cos(math.radians(ang))
            y1 = cy + 26 * math.sin(math.radians(ang))
            line(d, [(cx + 12 * math.cos(math.radians(ang)), cy + 12 * math.sin(math.radians(ang))),
                     (x1, y1)], (240, 170, 60), 5)


def render():
    img = Image.new("RGB", (W * S, H * S), CREAM)
    d = ImageDraw.Draw(img)
    d = draw_background(img, d)
    draw_counter(d)
    draw_mug_and_jar(d)
    d = draw_croissant(img, d)
    draw_flag(d)
    draw_flour_trail(d)
    draw_drag_marks(d)
    draw_rope(d)
    d = draw_hamster(img, d)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img = render()
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
