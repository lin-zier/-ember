"""Draw the ember spirit sprites as tiny pixel art, then upscale crisp x6."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 48
OUT = Path("assets")

PAL = {
    "outline": (74, 30, 18, 255),
    "red_dark": (156, 45, 24, 255),
    "red": (205, 63, 27, 255),
    "orange": (238, 112, 32, 255),
    "gold": (250, 169, 54, 255),
    "light": (255, 218, 120, 255),
    "cream": (255, 243, 216, 255),
    "cream_mid": (247, 221, 178, 255),
    "cream_dark": (226, 190, 142, 255),
    "white": (255, 253, 240, 255),
    "eye": (58, 27, 16, 255),
    "mouth": (143, 54, 30, 255),
    "blush": (244, 167, 128, 255),
}

FLAME = [
    (24, 2), (27, 8), (29, 12), (32, 17), (35, 22), (33, 28), (29, 31),
    (27, 33), (22, 33), (19, 31), (15, 28), (14, 23), (17, 18), (19, 12),
    (21, 7),
]
BODY = (13, 21, 35, 42)


def dilate(mask, px=1):
    return mask.filter(ImageFilter.MaxFilter(px * 2 + 1))


def draw_spirit(expression="idle", spark=True):
    base = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # ---- masks -------------------------------------------------------------
    flame_mask = Image.new("L", (S, S), 0)
    fd = ImageDraw.Draw(flame_mask)
    fd.polygon(FLAME, fill=255)
    # two extra flame licks at the sides
    fd.polygon([(18, 21), (12, 13), (12, 21), (8, 24), (13, 30), (20, 27)], fill=255)
    fd.polygon([(30, 21), (36, 13), (36, 21), (40, 24), (35, 30), (28, 27)], fill=255)
    fd.ellipse([10, 26, 16, 33], fill=255)
    fd.ellipse([32, 26, 38, 33], fill=255)

    body_mask = Image.new("L", (S, S), 0)
    bd = ImageDraw.Draw(body_mask)
    bd.ellipse(BODY, fill=255)
    # little arms
    bd.ellipse([8, 31, 15, 39], fill=255)
    bd.ellipse([33, 31, 40, 39], fill=255)
    # feet
    bd.ellipse([15, 40, 23, 46], fill=255)
    bd.ellipse([25, 40, 33, 46], fill=255)

    combined = Image.new("L", (S, S), 0)
    combined.paste(flame_mask, (0, 0), flame_mask)
    combined.paste(body_mask, (0, 0), body_mask)
    outline = dilate(combined, 1)
    # keep the outline inside the canvas

    px = base.load()

    # ---- flame colouring, layered by distance from the silhouette edge -----
    er = flame_mask.filter(ImageFilter.MinFilter(3))
    er2 = flame_mask.filter(ImageFilter.MinFilter(5))
    er3 = flame_mask.filter(ImageFilter.MinFilter(7))
    core = flame_mask.filter(ImageFilter.MinFilter(9))
    for y in range(S):
        for x in range(S):
            if flame_mask.getpixel((x, y)):
                if not er.getpixel((x, y)):
                    c = PAL["red_dark"]
                elif not er2.getpixel((x, y)):
                    c = PAL["red"]
                elif not er3.getpixel((x, y)):
                    c = PAL["orange"]
                elif not core.getpixel((x, y)):
                    c = PAL["gold"]
                else:
                    c = PAL["light"]
                # vertical warmth: lower flame a touch darker
                if y > 28:
                    c = PAL["orange"] if c != PAL["red_dark"] else c
                px[x, y] = c

    # ---- body colouring ----------------------------------------------------
    for y in range(S):
        for x in range(S):
            if body_mask.getpixel((x, y)):
                c = PAL["cream"]
                if x > 28 or y > 38:
                    c = PAL["cream_mid"]
                if x > 33 and y > 33:
                    c = PAL["cream_dark"]
                if x < 18 and y < 29:
                    c = PAL["white"]
                px[x, y] = c

    # ---- outline -----------------------------------------------------------
    for y in range(S):
        for x in range(S):
            if outline.getpixel((x, y)) and not combined.getpixel((x, y)):
                px[x, y] = PAL["outline"]

    # ---- flame texture: little light flecks ---------------------------------
    flecks = [(22, 6), (24, 12), (20, 16), (29, 15), (26, 21), (33, 24), (18, 23), (15, 17), (36, 27)]
    for x, y in flecks:
        if flame_mask.getpixel((x, y)):
            px[x, y] = PAL["light"]

    # ---- face --------------------------------------------------------------
    # cheeks
    for x in (16, 17, 30, 31):
        px[x, 37] = PAL["blush"]
    if expression == "happy":
        # closed happy eyes ^ ^
        for cx in (19, 28):
            px[cx - 2, 34] = PAL["eye"]
            px[cx - 1, 33] = PAL["eye"]
            px[cx, 33] = PAL["eye"]
            px[cx + 1, 34] = PAL["eye"]
        # open smile with a tongue
        for x in range(21, 28):
            px[x, 37] = PAL["mouth"]
        for x in range(22, 27):
            px[x, 38] = PAL["eye"]
            px[x, 39] = PAL["mouth"]
        for x in range(23, 26):
            px[x, 39] = PAL["blush"]
        px[21, 40] = PAL["mouth"]
        px[27, 40] = PAL["mouth"]
        # teeth highlight
        px[23, 37] = PAL["white"]
        px[24, 37] = PAL["white"]
    elif expression == "sad":
        for cx in (19, 28):
            px[cx - 1, 33] = PAL["eye"]
            px[cx, 33] = PAL["eye"]
            px[cx - 1, 34] = PAL["eye"]
            px[cx, 34] = PAL["eye"]
            px[cx, 35] = PAL["eye"]
        # droopy brows
        for cx in (19, 28):
            px[cx - 2, 31] = PAL["outline"]
            px[cx - 1, 31] = PAL["outline"]
            px[cx, 32] = PAL["outline"]
        # frown
        for x in range(22, 27):
            px[x, 38] = PAL["mouth"]
        px[21, 39] = PAL["mouth"]
        px[27, 39] = PAL["mouth"]
    else:
        # big glossy eyes
        for cx in (19, 28):
            px[cx - 1, 31] = PAL["eye"]
            px[cx, 31] = PAL["eye"]
            px[cx - 2, 32] = PAL["eye"]
            px[cx - 1, 32] = PAL["eye"]
            px[cx, 32] = PAL["eye"]
            px[cx + 1, 32] = PAL["eye"]
            px[cx - 2, 33] = PAL["eye"]
            px[cx - 1, 33] = PAL["eye"]
            px[cx, 33] = PAL["eye"]
            px[cx + 1, 33] = PAL["eye"]
            px[cx - 1, 34] = PAL["eye"]
            px[cx, 34] = PAL["eye"]
        # sparkle in the eye
        px[18, 32] = PAL["white"]
        px[27, 32] = PAL["white"]
        # little smile
        for x in range(21, 28):
            px[x, 37] = PAL["mouth"]
        px[20, 36] = PAL["mouth"]
        px[28, 36] = PAL["mouth"]
        px[23, 38] = PAL["blush"]
        px[24, 38] = PAL["blush"]

    # body highlight
    for x, y in [(17, 25), (18, 24), (19, 25), (20, 26)]:
        if body_mask.getpixel((x, y)):
            px[x, y] = PAL["white"]

    if spark:
        # a little detached flame spark on the right
        spark_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sp = ImageDraw.Draw(spark_layer)
        for i, (x, y, col) in enumerate([
            (40, 6, PAL["red"]), (39, 7, PAL["orange"]), (41, 7, PAL["orange"]),
            (40, 8, PAL["gold"]), (39, 9, PAL["light"]), (41, 9, PAL["gold"]),
            (40, 10, PAL["orange"]), (40, 11, PAL["red_dark"]),
        ]):
            sp.point((x, y), fill=col)
        base = Image.alpha_composite(base, spark_layer)
    return base


for expr in ("idle", "happy", "sad"):
    im = draw_spirit(expr)
    im = im.resize((S * 8, S * 8), Image.Resampling.NEAREST)
    path = OUT / f"spirit-{expr}.png"
    im.save(path)
    print("wrote", path)
    bg = Image.new("RGBA", im.size, (240, 223, 182, 255))
    bg.alpha_composite(im)
    bg.save(f"/tmp/spirit-{expr}-preview.png")
