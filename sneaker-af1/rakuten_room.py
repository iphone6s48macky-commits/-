#!/usr/bin/env python3
"""楽天ROOM オリジナル写真: スニーカーシャンプー紹介用 (1080x1080 正方形)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageDraw

P = lambda n: os.path.join(HERE, "src", n)
OUT = os.path.join(HERE, "rakuten_room")
S = 1080
NAVY, SKY, WHITE = (28, 44, 92), (88, 170, 230), (255, 255, 255)


def load(n):
    return ImageOps.exif_transpose(Image.open(P(n))).convert("RGB")


def square(im, fx=0.5, fy=0.5, z=1.0):
    r = max(S / im.width, S / im.height) * z
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - S) * fx); y = int((im.height - S) * fy)
    return im.crop((x, y, x + S, y + S))


def beautify(im, bright=1.08, warm=0.0):
    """明るく・すっきり・少しシャープに"""
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(1.08)
    if warm:
        r, g, b = im.split()
        r = r.point(lambda v: min(255, int(v * (1 + warm))))
        b = b.point(lambda v: int(v * (1 - warm)))
        im = Image.merge("RGB", (r, g, b))
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=3))


def label(lay, x, y, text, size, bg=NAVY, fg=WHITE, pad=26, r=None):
    f = R.font("black", size)
    w, h, ox, oy = R.tsize(text, f)
    ph = h + pad * 1.4
    ImageDraw.Draw(lay).rounded_rectangle((x, y, x + w + pad * 2, y + ph), r if r is not None else ph / 2, fill=bg + (240,))
    ImageDraw.Draw(lay).text((x + pad - ox, y + (ph - h) / 2 - oy), text, font=f, fill=fg)
    return ph


def save(im, lay, name):
    im = im.convert("RGBA"); im.alpha_composite(lay)
    im.convert("RGB").save(os.path.join(OUT, name), quality=95)


# 1) 商品メイン (泡クリーナーと靴)
im = beautify(square(load("s04.jpg"), fx=0.42, fy=0.5, z=1.05), bright=1.12)
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
label(lay, 40, 40, "水のいらない", 50, bg=SKY)
label(lay, 40, 130, "スニーカーシャンプー", 64)
label(lay, 40, S - 120, "皮革・合皮・布地OK", 44, bg=WHITE, fg=NAVY)
save(im, lay, "01_main.jpg")

# 2) 泡をのせたところ
im = beautify(square(load("s05.jpg"), fx=0.4, fy=0.55), bright=1.1)
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
label(lay, 40, 40, "モコモコ泡を出して", 56)
label(lay, 40, 140, "ブラシでこするだけ", 56, bg=SKY)
save(im, lay, "02_foam.jpg")

# 3) ソールまで
im = beautify(square(load("s06.jpg"), fx=0.35, fy=0.95, z=1.3), bright=1.06)
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
label(lay, 40, S - 230, "水を使わないから", 52)
label(lay, 40, S - 130, "部屋でもお手入れできる", 52, bg=SKY)
save(im, lay, "03_sole.jpg")

# 4) ビフォーアフター (左右に並べる)
before = beautify(load("s03.jpg"), bright=1.04)
after = beautify(load("s09.jpg"), bright=1.08)
c = Image.new("RGB", (S, S), WHITE)
half = (S - 12) // 2
def col(im, fx):
    r = S / im.height
    im = im.resize((int(im.width * r) + 1, S), Image.LANCZOS)
    x = int((im.width - half) * fx)
    return im.crop((x, 0, x + half, S))
c.paste(col(before, 0.28), (0, 0))
c.paste(col(after, 0.18), (half + 12, 0))
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
label(lay, 30, 30, "BEFORE", 48, bg=(95, 95, 100))
label(lay, half + 42, 30, "AFTER", 48, bg=(220, 22, 40))
ImageDraw.Draw(lay).rectangle((0, S - 120, S, S), fill=NAVY + (235,))
f = R.font("black", 46); w, h, ox, oy = R.tsize("黒ずみスッキリ！くすみが取れて明るく", f)
ImageDraw.Draw(lay).text(((S - w) / 2 - ox, S - 60 - h / 2 - oy), "黒ずみスッキリ！くすみが取れて明るく", font=f, fill=WHITE)
save(c, lay, "04_before_after.jpg")

# 5) 文字なし (シンプル版)
beautify(square(load("s04.jpg"), fx=0.42, fy=0.5, z=1.05), bright=1.12).save(os.path.join(OUT, "05_main_notext.jpg"), quality=95)
print("done")
