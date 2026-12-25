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


def box(im, b, w=S, h=S):
    """元画像の矩形 b=(x0,y0,x1,y1) を切り出して w×h に (縦横比は b に合わせて調整済みの前提)"""
    return im.crop(b).resize((w, h), Image.LANCZOS)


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
im = beautify(box(load("s04.jpg"), (560, 250, 1810, 1500)), bright=1.12)
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
f1, f2 = R.font("black", 50), R.font("black", 50)
w1 = R.tsize("水のいらない", f1)[0] + 52; w2 = R.tsize("スニーカーシャンプー", f2)[0] + 52
label(lay, S - 40 - w1, 40, "水のいらない", 50, bg=SKY)
label(lay, S - 40 - w2, 130, "スニーカーシャンプー", 50)
label(lay, 40, S - 120, "皮革・合皮・布地OK", 44, bg=WHITE, fg=NAVY)
save(im, lay, "01_main.jpg")

# 2) 泡をのせたところ
im = beautify(box(load("s05.jpg"), (640, 180, 1970, 1510)), bright=1.1)
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
label(lay, 40, 40, "モコモコ泡を出して", 56)
label(lay, 40, 140, "ブラシでこするだけ", 56, bg=SKY)
save(im, lay, "02_foam.jpg")

# 3) ソールまで
im = beautify(box(load("s06.jpg"), (560, 520, 1550, 1510)), bright=1.06)
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
label(lay, 40, S - 230, "水を使わないから", 52)
label(lay, 40, S - 130, "部屋でもお手入れできる", 52, bg=SKY)
save(im, lay, "03_sole.jpg")

# 4) ビフォーアフター (左右に並べる)
before = beautify(box(load("s03.jpg"), (640, 420, 1380, 1510), 534, 787), bright=1.04)
after = beautify(box(load("s07.jpg"), (560, 420, 1300, 1510), 534, 787), bright=1.08)
c = Image.new("RGB", (S, S), WHITE)
half = (S - 12) // 2
def col(im, fx):
    r = S / im.height
    im = im.resize((int(im.width * r) + 1, S), Image.LANCZOS)
    x = int((im.width - half) * fx)
    return im.crop((x, 0, x + half, S))
c.paste(col(before, 0.5), (0, 0))
c.paste(col(after, 0.5), (half + 12, 0))
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
label(lay, 30, 30, "BEFORE", 48, bg=(95, 95, 100))
label(lay, half + 42, 30, "AFTER", 48, bg=(220, 22, 40))
ImageDraw.Draw(lay).rectangle((0, S - 120, S, S), fill=NAVY + (235,))
f = R.font("black", 46); w, h, ox, oy = R.tsize("黒ずみスッキリ！くすみが取れて明るく", f)
ImageDraw.Draw(lay).text(((S - w) / 2 - ox, S - 60 - h / 2 - oy), "黒ずみスッキリ！くすみが取れて明るく", font=f, fill=WHITE)
save(c, lay, "04_before_after.jpg")

# 5) 文字なし (シンプル版)
beautify(box(load("s04.jpg"), (560, 250, 1810, 1500)), bright=1.12).save(os.path.join(OUT, "05_main_notext.jpg"), quality=95)
print("done")
