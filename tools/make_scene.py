"""Generate the pixel-art dusk scene for the Ember chapter-one page.

Canvas is intentionally tiny (400x225) and upscaled 4x with nearest-neighbour
so every mark stays on the pixel grid. No external art is used.
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W, H = 400, 225
SS = 4
random.seed(20261208)

img = Image.new("RGB", (W, H), (20, 25, 38))
d = ImageDraw.Draw(img)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def mix(c1, c2, t):
    return lerp(c1, c2, t)


# ----------------------------------------------------------------------------
# Sky: banded gradient with a warm horizon
# ----------------------------------------------------------------------------
sky_stops = [
    (0.00, (18, 23, 36)),
    (0.30, (27, 32, 47)),
    (0.52, (43, 42, 55)),
    (0.70, (67, 52, 54)),
    (0.85, (96, 67, 55)),
    (1.00, (122, 84, 61)),
]
for y in range(0, 126):
    t = y / 125
    for i in range(len(sky_stops) - 1):
        t0, c0 = sky_stops[i]
        t1, c1 = sky_stops[i + 1]
        if t0 <= t <= t1:
            c = mix(c0, c1, (t - t0) / (t1 - t0))
            break
    else:
        c = sky_stops[-1][1]
    # faint 4px banding, like hand-quantised pixel art
    if (y // 4) % 2 == 1:
        c = tuple(max(0, v - 1) for v in c)
    d.line([(0, y), (W, y)], fill=c)

# Stars
for _ in range(46):
    x = random.randint(0, W - 1)
    y = random.randint(2, 92)
    bright = random.random()
    if bright > 0.82:
        c = (255, 240, 196)
        d.point((x, y), fill=c)
        if random.random() > 0.6:
            d.point((x - 1, y), fill=(201, 186, 150))
            d.point((x + 1, y), fill=(201, 186, 150))
            d.point((x, y - 1), fill=(201, 186, 150))
            d.point((x, y + 1), fill=(201, 186, 150))
    elif bright > 0.55:
        d.point((x, y), fill=(214, 198, 164))
    else:
        d.point((x, y), fill=(126, 126, 140))

# ----------------------------------------------------------------------------
# Distant mountain ridges
# ----------------------------------------------------------------------------
def ridge(points, fill, edge=None, jitter=0):
    pts = [(0, 126)] + points + [(W, 126)]
    d.polygon(pts, fill=fill)
    if edge:
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            for x in range(x0, x1):
                t = (x - x0) / max(1, (x1 - x0))
                y = int(y0 + (y1 - y0) * t)
                if jitter and random.random() < 0.35:
                    y += random.randint(0, jitter)
                d.point((x, y), fill=edge)


ridge(
    [(0, 104), (24, 88), (42, 96), (66, 72), (92, 92), (120, 82), (150, 96),
     (182, 83), (210, 95), (244, 86), (274, 98), (306, 88), (336, 100),
     (366, 92), (400, 104)],
    (34, 37, 52), (47, 49, 64), jitter=1,
)
ridge(
    [(0, 116), (30, 104), (58, 112), (84, 98), (114, 110), (144, 101),
     (176, 112), (206, 104), (238, 113), (270, 104), (302, 114), (334, 106),
     (370, 115), (400, 108)],
    (42, 41, 51), (55, 52, 59), jitter=1,
)

# Haze band at the horizon
for y in range(108, 128):
    a = 0.28 * (1 - abs(y - 118) / 10)
    row = img.crop((0, y, W, y + 1))
    overlay = Image.new("RGB", (W, 1), (152, 110, 80))
    img.paste(Image.blend(row, overlay, a), (0, y))

# ----------------------------------------------------------------------------
# Ground
# ----------------------------------------------------------------------------
ground_stops = [(0.00, (73, 74, 45)), (0.25, (51, 61, 35)), (0.70, (38, 48, 29)), (1.00, (27, 35, 23))]
for y in range(122, H):
    t = min(1.0, (y - 122) / (H - 122))
    for i in range(len(ground_stops) - 1):
        t0, c0 = ground_stops[i]
        t1, c1 = ground_stops[i + 1]
        if t0 <= t <= t1:
            c = mix(c0, c1, (t - t0) / (t1 - t0))
            break
    d.line([(0, y), (W, y)], fill=c)
    # a warm rim along the horizon
    if y < 132:
        d.line([(0, y), (W, y)], fill=mix(c, (150, 116, 66), 0.22))

# rolling light bands across the meadow
for cy, rx, ry, c in [
    (150, 180, 24, (61, 71, 40)),
    (176, 240, 32, (54, 65, 37)),
    (205, 260, 36, (45, 56, 32)),
]:
    d.ellipse([120 - rx, cy - ry, 120 + rx, cy + ry], fill=c)
    for _ in range(120):
        x = random.randint(max(0, 120 - rx), min(W - 1, 120 + rx))
        y = random.randint(max(0, cy - ry), min(H - 1, cy + ry))
        if random.random() < 0.5:
            d.point((x, y), fill=random.choice([(43, 54, 31), (66, 77, 43)]))

# textured grass patches / shade bands
for _ in range(2800):
    x = random.randint(0, W - 1)
    y = random.randint(126, H - 1)
    c = random.choice([
        (31, 41, 25), (41, 52, 30), (48, 60, 34), (37, 47, 29),
        (57, 67, 39), (28, 37, 23), (63, 74, 42),
    ])
    if random.random() < 0.65:
        d.point((x, y), fill=c)
    else:
        d.line([(x, y), (x + random.randint(1, 2), y)], fill=c)

# wildflower sparks
for _ in range(26):
    x = random.randint(0, W - 1)
    y = random.randint(168, 215)
    d.point((x, y), fill=random.choice([(201, 190, 120), (220, 205, 158), (176, 118, 76)]))

# ----------------------------------------------------------------------------
# Wheat field on the right and a dark treeline on the left
# ----------------------------------------------------------------------------
# field bed
d.polygon([(222, 142), (240, 120), (400, 112), (400, 142)], fill=(88, 64, 38))
d.rectangle([236, 122, W, 140], fill=(104, 75, 41))
d.rectangle([250, 130, W, 140], fill=(118, 85, 45))

# dark furrows give the field some depth
for row in range(7):
    y0 = 116 + row * 4
    d.line([(238 + row * 4, y0), (W, y0 - row)], fill=(83, 60, 35))

# dense wheat, back rows are darker and shorter
for layer, (ybase, hmin, hmax, cols) in enumerate([
    (121, 5, 9, [(150, 109, 49), (167, 122, 55), (139, 100, 45)]),
    (129, 8, 13, [(184, 139, 61), (204, 158, 72), (164, 121, 53)]),
    (137, 11, 17, [(216, 169, 78), (238, 191, 92), (194, 146, 64)]),
]):
    for x in range(228, W, 2):
        if random.random() < 0.55:
            continue
        h = random.randint(hmin, hmax)
        y0 = ybase + random.randint(-2, 2) - layer
        col = random.choice(cols)
        d.line([(x, y0), (x + random.choice([0, 0, 1]), y0 - h)], fill=col)
        # wheat head
        d.point((x, y0 - h - 1), fill=(248, 209, 120))
        d.point((x, y0 - h + 1), fill=(233, 187, 94))
        if random.random() < 0.4:
            d.point((x + 1, y0 - h + 3), fill=(210, 162, 77))
# a few tall stray stalks break the silhouette
for _ in range(40):
    x = random.randint(236, W - 1)
    y0 = random.randint(128, 140)
    h = random.randint(14, 21)
    d.line([(x, y0), (x, y0 - h)], fill=random.choice([(197, 150, 66), (222, 176, 82)]))
    d.rectangle([x - 1, y0 - h - 2, x, y0 - h], fill=(247, 211, 126))

# scattered grass between field and lawn
for _ in range(90):
    x = random.randint(210, W - 1)
    y = random.randint(136, 156)
    d.line([(x, y), (x, y - random.randint(2, 5))], fill=random.choice([(70, 75, 38), (91, 88, 44)]))

# Left tree line behind the oven
d.polygon([(0, 118), (18, 98), (36, 112), (58, 92), (80, 108), (104, 99), (126, 116), (126, 136), (0, 136)], fill=(31, 40, 27))
for tx, ty, r in [(12, 108, 15), (40, 102, 18), (72, 101, 14), (101, 109, 16)]:
    # irregular canopy from a handful of overlapping clumps
    for dx, dy, rr, c in [(-r // 2, 2, r - 4, (33, 42, 28)), (r // 3, -2, r - 3, (38, 49, 32)), (0, -r // 3, r - 2, (43, 55, 35))]:
        d.ellipse([tx + dx - rr, ty + dy - rr, tx + dx + rr, ty + dy + rr], fill=c)
    for _ in range(36):
        x = random.randint(tx - r, tx + r)
        y = random.randint(ty - r, ty + r // 2)
        if (x - tx) ** 2 + (y - ty) ** 2 < r * r:
            d.point((x, y), fill=random.choice([(30, 39, 26), (47, 60, 37), (55, 69, 41)]))
    d.rectangle([tx - 1, ty, tx + 1, 136], fill=(35, 30, 22))

# ----------------------------------------------------------------------------
# Stone path (S curve from bottom-left towards the hut)
# ----------------------------------------------------------------------------
def path_point(t):
    # cubic bezier, from the bottom edge to the hut door
    p0, p1, p2, p3 = (74, 230), (180, 224), (268, 212), (340, 195)
    mt = 1 - t
    x = mt ** 3 * p0[0] + 3 * mt ** 2 * t * p1[0] + 3 * mt * t ** 2 * p2[0] + t ** 3 * p3[0]
    y = mt ** 3 * p0[1] + 3 * mt ** 2 * t * p1[1] + 3 * mt * t ** 2 * p2[1] + t ** 3 * p3[1]
    return int(x), int(y)


# packed-earth ribbon under the flagstones
for i in range(101):
    t = i / 100
    x, y = path_point(t)
    band = 15 + int(8 * math.sin(math.pi * t))
    d.ellipse([x - band - 4, y - 7, x + band + 4, y + 11], fill=(53, 42, 31))
for i in range(101):
    t = i / 100
    x, y = path_point(t)
    band = 15 + int(8 * math.sin(math.pi * t))
    d.ellipse([x - band, y - 7, x + band, y + 9], fill=(83, 65, 46))
    d.ellipse([x - band + 4, y - 5, x + band - 4, y + 8], fill=(95, 75, 53))

# flagstones, two staggered columns
stones = []
n = 17
for i in range(n + 1):
    t = i / n
    x, y = path_point(t)
    band = 14 + int(7 * math.sin(math.pi * t))
    for side in (-1, 1):
        sx = x + side * random.randint(band // 3, band - 4)
        sy = y + random.randint(-2, 3)
        sw = random.randint(9, 14)
        sh = random.randint(5, 7)
        stones.append((sx, sy, sw, sh))
stones.sort(key=lambda s: s[1])
for sx, sy, sw, sh in stones:
    base = random.choice([(111, 94, 71), (126, 106, 80), (98, 82, 63), (139, 117, 88)])
    x0, x1 = sx - sw // 2, sx + sw // 2
    y0, y1 = sy - sh // 2, sy + sh // 2
    # slightly chamfered stone silhouette
    d.polygon([(x0 + 1, y0), (x1 - 1, y0), (x1, y0 + 1), (x1, y1 - 1),
               (x1 - 1, y1), (x0 + 1, y1), (x0, y1 - 1), (x0, y0 + 1)], fill=base)
    d.line([(x0 + 1, y0), (x1 - 1, y0)], fill=(168, 143, 108))
    d.point((x0 + 1, y0 + 1), fill=(183, 158, 119))
    d.line([(x0 + 1, y1), (x1 - 1, y1)], fill=(63, 52, 41))
    d.point((sx + sw // 4, sy - 1), fill=(155, 130, 98))
    if random.random() < 0.4:
        d.point((sx - sw // 4, sy + 1), fill=(87, 73, 56))

# grass and moss creeping between the stones
for _ in range(60):
    x = random.randint(90, 360)
    y = random.randint(198, 232)
    # keep close to the path
    bx, by = path_point((x - 90) / 270)
    if abs(y - (by + 6)) < 18:
        d.line([(x, y), (x, y - random.randint(1, 3))], fill=random.choice([(57, 68, 38), (70, 79, 42)]))

# loose pebbles at the edges
for _ in range(28):
    t = random.random()
    x, y = path_point(t)
    x += random.randint(-30, 30)
    y += random.randint(-2, 14)
    d.rectangle([x, y, x + 1, y + 1], fill=random.choice([(129, 107, 82), (86, 72, 55)]))

# ----------------------------------------------------------------------------
# Clay oven, left
# ----------------------------------------------------------------------------
# base platform
d.ellipse([8, 182, 122, 213], fill=(48, 41, 32))
d.rectangle([12, 184, 118, 208], fill=(62, 51, 38))
for i in range(14):
    bx = 14 + i * 7
    by = 186 + random.randint(-1, 1)
    d.rectangle([bx, by, bx + 6, by + 4], fill=random.choice([(78, 63, 46), (69, 56, 42), (88, 71, 51)]))
    d.line([(bx, by), (bx + 6, by)], fill=(99, 80, 57))

# dome silhouette in stepped clay bands
dome_layers = [
    (126, 182, (58, 33, 22)),
    (126, 174, (74, 42, 27)),
    (130, 166, (88, 50, 30)),
    (136, 158, (99, 57, 34)),
    (144, 150, (110, 64, 38)),
    (154, 144, (120, 71, 41)),
    (164, 140, (108, 62, 36)),
    (172, 142, (88, 49, 29)),
]
for top, bottom, c in dome_layers:
    pass

# dome body: polygon with stepped edges
poly = [
    (18, 188), (19, 174), (22, 166), (26, 158), (32, 150), (39, 143),
    (47, 138), (56, 134), (66, 132), (76, 132), (85, 135), (93, 140),
    (99, 146), (104, 154), (107, 164), (109, 176), (110, 188),
]
d.polygon(poly, fill=(99, 57, 34))
# vertical bands / shading
for i, y in enumerate(range(132, 189)):
    x0 = 18 + max(0, (y - 188) * -0.1)
    # left highlight
    d.line([(30, y), (45, y)], fill=(120, 71, 41) if y > 145 else (108, 63, 36))
d.line([(56, 133), (65, 132)], fill=(146, 91, 52))
d.line([(76, 132), (85, 135)], fill=(137, 84, 48))
d.line([(93, 140), (99, 146)], fill=(120, 71, 41))
# brick seams
for y in [148, 158, 168, 178]:
    d.line([(24, y), (100, y)], fill=(82, 46, 29))
for x, ys in [(38, (144, 158)), (52, (138, 158)), (68, (134, 158)), (84, (137, 164)), (97, (146, 170))]:
    d.line([(x, ys[0]), (x, ys[1])], fill=(82, 46, 29))
# highlight top-left edge
d.line([(27, 155), (33, 148), (40, 142), (48, 137)], fill=(141, 86, 50))

# mouth
d.rectangle([41, 158, 90, 189], fill=(37, 21, 13))
d.ellipse([41, 152, 90, 174], fill=(37, 21, 13))
# arch rim stones
for x in range(39, 92, 6):
    d.rectangle([x, 154 + abs(x - 65) // 3, x + 5, 160 + abs(x - 65) // 3], fill=(78, 58, 40))
# inner glow and logs
d.ellipse([48, 168, 84, 190], fill=(120, 38, 18))
d.ellipse([52, 171, 80, 190], fill=(186, 62, 20))
d.polygon([(56, 188), (60, 174), (64, 181), (68, 169), (72, 180), (77, 172), (79, 188)], fill=(240, 105, 28))
d.polygon([(60, 188), (64, 178), (67, 185), (71, 177), (74, 188)], fill=(255, 166, 48))
d.polygon([(64, 188), (67, 182), (70, 187)], fill=(255, 226, 132))
d.line([(54, 186), (79, 191)], fill=(72, 38, 20), width=2)
d.line([(55, 190), (78, 185)], fill=(60, 31, 17), width=2)
# spark pixels
for _ in range(16):
    x = random.randint(52, 82)
    y = random.randint(164, 186)
    d.point((x, y), fill=random.choice([(255, 221, 122), (255, 153, 55), (255, 246, 190)]))
# mouth shadow / floor
d.rectangle([41, 188, 91, 191], fill=(52, 33, 22))

# chimney stub and smoke
d.polygon([(59, 132), (58, 120), (69, 119), (69, 132)], fill=(78, 46, 30))
d.polygon([(58, 120), (57, 116), (70, 115), (69, 119)], fill=(58, 35, 24))
smoke = [(52, 116), (56, 108), (52, 99), (58, 91), (54, 83), (61, 75), (58, 66)]
for i, (sx, sy) in enumerate(smoke):
    r = 3 + i // 2
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(62, 65, 70) if i < 4 else (75, 76, 80))
# crevices
d.line([(31, 165), (37, 172), (35, 180)], fill=(69, 39, 25))
d.point((45, 150), fill=(58, 33, 22))
d.point((86, 151), fill=(72, 42, 27))

# stacked firewood left of oven
for i in range(3):
    x0 = 5 + i * 3
    y0 = 196 - i * 4
    d.ellipse([x0, y0, x0 + 16, y0 + 5], fill=(66, 42, 26))
    d.ellipse([x0 + 2, y0 + 1, x0 + 14, y0 + 4], fill=(88, 57, 33))

# ----------------------------------------------------------------------------
# Wooden hut, right
# ----------------------------------------------------------------------------
# shadow
d.ellipse([300, 196, 398, 216], fill=(27, 33, 22))

# walls
d.rectangle([316, 158, 388, 204], fill=(64, 39, 23))
for row in range(6):
    y = 159 + row * 8
    d.line([(316, y), (388, y)], fill=(44, 26, 16))
    d.line([(316, y + 1), (388, y + 1)], fill=(82, 51, 30))
    for x in range(318 + (row % 3), 386, 12):
        d.point((x, y + 4), fill=(47, 29, 18))
# corner beams
d.rectangle([313, 154, 319, 207], fill=(79, 48, 28))
d.rectangle([385, 154, 391, 207], fill=(74, 45, 26))
d.line([(314, 154), (314, 207)], fill=(101, 63, 37))

# roof: a solid pitched shingle roof, overhanging the walls
roof = [(298, 166), (352, 116), (406, 166)]
d.polygon(roof, fill=(72, 50, 34))
# shingle rows clipped to the roof triangle
for row in range(7):
    y = 124 + row * 6
    span = int((y - 116) * (54 / 50))
    xl = 352 - span + 2
    xr = 352 + span - 2
    d.line([(xl, y), (xr, y)], fill=(44, 29, 19))
    for k, x in enumerate(range(xl + (row % 2) * 4, xr, 8)):
        d.rectangle([x, y + 1, x + 6, y + 4], fill=(91, 65, 43) if (k + row) % 2 else (81, 57, 38))
        d.line([(x, y + 1), (x + 6, y + 1)], fill=(110, 80, 53))
        d.point((x + 1, y + 2), fill=(126, 93, 61))
# ridge cap and eaves
d.line([(352, 114), (352, 122)], fill=(120, 87, 56))
d.line([(298, 166), (406, 166)], fill=(41, 27, 18))
d.line([(300, 163), (352, 118), (404, 163)], fill=(126, 92, 59))
d.line([(296, 167), (406, 167)], fill=(28, 19, 13))

# door
d.rectangle([337, 173, 355, 205], fill=(39, 23, 14))
d.arc([337, 165, 355, 181], 180, 360, fill=(39, 23, 14))
d.rectangle([339, 176, 353, 205], fill=(51, 31, 19))
d.line([(346, 176), (346, 205)], fill=(35, 21, 14))
d.point((343, 190), fill=(201, 157, 76))
d.point((349, 190), fill=(201, 157, 76))
# window with warm light
d.rectangle([363, 168, 381, 186], fill=(47, 29, 18))
d.rectangle([365, 170, 379, 184], fill=(247, 176, 71))
d.rectangle([366, 171, 378, 183], fill=(255, 208, 106))
d.line([(372, 170), (372, 184)], fill=(65, 39, 22))
d.line([(365, 177), (379, 177)], fill=(65, 39, 22))
d.rectangle([366, 172, 369, 176], fill=(255, 239, 178))

# barrel + crate
d.rectangle([300, 186, 316, 206], fill=(72, 46, 28))
d.rectangle([302, 188, 314, 204], fill=(96, 62, 35))
d.line([(302, 192), (314, 192)], fill=(55, 35, 21))
d.line([(302, 199), (314, 199)], fill=(55, 35, 21))
d.rectangle([377, 190, 397, 206], fill=(79, 52, 31))
d.rectangle([379, 192, 395, 204], fill=(97, 65, 38))
d.line([(379, 198), (395, 198)], fill=(60, 39, 23))
d.line([(387, 192), (387, 204)], fill=(60, 39, 23))

# ----------------------------------------------------------------------------
# Campfire right foreground
# ----------------------------------------------------------------------------
d.ellipse([323, 198, 391, 220], fill=(26, 31, 20))
for angle, col in [((330, 213, 372, 206), (64, 40, 24)), ((332, 206, 374, 214), (52, 33, 20))]:
    d.line([(angle[0], angle[1]), (angle[2], angle[3])], fill=col, width=3)
# fire
d.ellipse([338, 196, 372, 214], fill=(142, 43, 16))
d.polygon([(344, 211), (348, 194), (354, 202), (358, 187), (363, 200), (368, 193), (368, 211)], fill=(242, 104, 26))
d.polygon([(349, 211), (353, 198), (357, 205), (361, 194), (365, 211)], fill=(255, 168, 45))
d.polygon([(354, 211), (357, 200), (361, 210)], fill=(255, 230, 133))
for _ in range(18):
    d.point((random.randint(338, 373), random.randint(188, 208)), fill=random.choice([(255, 225, 130), (255, 150, 50)]))
# glow stones ring
for a in range(0, 360, 30):
    x = 356 + int(26 * math.cos(math.radians(a)))
    y = 209 + int(9 * math.sin(math.radians(a)))
    d.rectangle([x, y, x + 3, y + 2], fill=(73, 69, 55))

# ----------------------------------------------------------------------------
# Foreground: bushes, rocks, grass tufts, coins
# ----------------------------------------------------------------------------
for cx, cy, rx, ry, c in [
    (14, 220, 26, 15, (27, 38, 24)),
    (58, 227, 20, 9, (32, 44, 27)),
    (392, 222, 26, 14, (31, 42, 25)),
]:
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)
    for _ in range(70):
        x = random.randint(max(0, cx - rx), min(W - 1, cx + rx))
        y = random.randint(max(0, cy - ry), min(H - 1, cy + ry))
        if random.random() < 0.5:
            d.point((x, y), fill=(40, 53, 31))

# grass tufts
for _ in range(90):
    x = random.randint(0, W - 1)
    y = random.randint(140, H - 1)
    if y < 190 or random.random() < 0.4:
        h = random.randint(2, 4)
        d.line([(x, y), (x + random.choice([-1, 0, 1]), y - h)], fill=random.choice([(54, 68, 37), (63, 78, 42), (45, 58, 33)]))

# rocks by the path
for x, y, w in [(146, 209, 10), (234, 216, 8), (286, 190, 7), (170, 220, 9)]:
    d.rectangle([x, y, x + w, y + 5], fill=(77, 70, 56))
    d.line([(x, y), (x + w, y)], fill=(111, 102, 82))
    d.point((x + 2, y + 2), fill=(139, 128, 102))

# gold coins near the path
for x, y in [(126, 213), (156, 201), (190, 194)]:
    d.ellipse([x, y, x + 6, y + 4], fill=(150, 104, 35))
    d.ellipse([x + 1, y, x + 5, y + 3], fill=(248, 199, 82))
    d.point((x + 2, y + 1), fill=(255, 238, 154))
    d.point((x + 4, y + 2), fill=(198, 144, 47))

# small stones under the oven and hut
for _ in range(24):
    x = random.choice([random.randint(0, 130), random.randint(290, 399)])
    y = random.randint(198, 222)
    d.rectangle([x, y, x + random.randint(1, 3), y + 1], fill=random.choice([(73, 66, 53), (90, 79, 61), (58, 54, 45)]))

# ----------------------------------------------------------------------------
# Warm light blooms (additive) + vignette
# ----------------------------------------------------------------------------
arr = np.asarray(img).astype(np.float32)


def glow(cx, cy, rx, ry, color, strength):
    ys, xs = np.mgrid[0:H, 0:W]
    dist = ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2
    fall = np.clip(1 - dist, 0, 1) ** 2
    for ch in range(3):
        arr[:, :, ch] += color[ch] * fall * strength
    return arr


glow(66, 176, 90, 70, (255, 146, 58), 0.35)
glow(354, 202, 62, 46, (255, 128, 40), 0.30)
glow(371, 173, 40, 34, (255, 180, 80), 0.18)
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

# atmospheric warm tint at the bottom
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)
od.rectangle([0, 150, W, H], fill=(56, 30, 16, 26))
img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

# film grain, very subtle
px = np.asarray(img).astype(np.int16)
noise = np.random.default_rng(7).integers(-3, 4, size=(H, W, 1))
px = np.clip(px + noise, 0, 255).astype(np.uint8)
img = Image.fromarray(px)

# nearest-neighbour upscale
out = img.resize((W * SS, H * SS), Image.Resampling.NEAREST)
path = Path("assets/ember-dusk-scene.png")
out.save(path, optimize=True)
print("wrote", path, out.size)
# save a preview too
img.resize((W * 2, H * 2), Image.Resampling.NEAREST).save("/tmp/scene-preview.png")
