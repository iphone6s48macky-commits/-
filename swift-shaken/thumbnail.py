#!/usr/bin/env python3
"""スイフト 車検＆足回りリフレッシュのサムネ: リール表紙 1080x1920 と YouTube 1280x720"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R
from PIL import Image, ImageOps, ImageEnhance, ImageDraw

P = lambda n: os.path.join(HERE, "src", n)
OUT = os.path.join(HERE, "thumb")
LOGO_SRC = os.path.join(HERE, "..", "rav4-firestick", "src", "mcs_logo.png")


def load(n):
    return ImageOps.exif_transpose(Image.open(P(n))).convert("RGB")


def fit(im, w, h, fx=0.5, fy=0.5, z=1.0):
    r = max(w / im.width, h / im.height) * z
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def shade(lay, y0, y1, a0, a1):
    d = ImageDraw.Draw(lay)
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        d.line((0, y, lay.width, y), fill=(0, 0, 0, int(a0 + (a1 - a0) * t)))


def text_c(lay, cx, y, t, size, fill=R.WHITE, weight="black", maxw=None):
    f = R.font(weight, size)
    w, h, _, _ = R.tsize(t, f)
    if maxw and w > maxw:
        f = R.font(weight, int(size * maxw / w)); w, h, _, _ = R.tsize(t, f)
    R.draw_text(lay, (cx - w // 2, y), t, f, fill=fill, stroke=4, stroke_fill=(20, 20, 20))
    return h


def badge_before_after(lay, x, y, w, h, old, new, label_old="BEFORE", label_new="AFTER"):
    """新旧2枚を並べたミニ比較 (白枠)"""
    for i, (im, lab, col) in enumerate(((old, label_old, (95, 95, 100)), (new, label_new, R.RED))):
        px = x + i * (w + 16)
        ImageDraw.Draw(lay).rounded_rectangle((px - 6, y - 6, px + w + 6, y + h + 6), 14, fill=(255, 255, 255, 255))
        lay.paste(fit(im, w, h), (px, y))
        R.pill(lay, px + w // 2, y + h - 40, lab, R.font("xbold", 30), bg=col, ph=56)


# ---------------- リール表紙 1080x1920
W, H = 1080, 1920
c = ImageEnhance.Contrast(fit(load("front_mcs.jpg"), W, H, fy=0.62)).enhance(1.06).convert("RGBA")
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
shade(lay, 0, 900, 225, 0)
c.alpha_composite(lay)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
R.pill(lay, W // 2, 170, "SUZUKI SWIFT", R.font("xbold", 42), ph=78)
y = 280
y += text_c(lay, W // 2, y, "スイフト", 120) + 28
y += text_c(lay, W // 2, y, "車検＆", 112) + 28
y += text_c(lay, W // 2, y, "足回りリフレッシュ", 112, fill=R.YELLOW, maxw=1000) + 34
text_c(lay, W // 2, y, "交換した部品まるごと見せます", 48, weight="bold", maxw=960)
lay_rgb = lay
c.alpha_composite(lay_rgb)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
shade(lay, 1300, H, 0, 230)
c.alpha_composite(lay)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
badge_before_after(lay, 90, 1360, 442, 330, load("p02.jpg"), load("p03.jpg"))
text_c(lay, W // 2, 1730, "スタビリンク・ブレーキ・ストラットまで", 40, weight="bold", maxw=960)
lg = R.round_logo(LOGO_SRC, 120); lay.alpha_composite(lg, (W - lg.width - 30, 30))
c.alpha_composite(lay)
c.convert("RGB").save(os.path.join(OUT, "swift_thumb_reel_1080x1920.jpg"), quality=95)

# ---------------- YouTube 1280x720
W, H = 1280, 720
c = Image.new("RGB", (W, H))
c.paste(ImageEnhance.Contrast(fit(load("p21.jpg"), 580, 720, fy=0.45)).enhance(1.08), (W - 580, 0))
c.paste(ImageEnhance.Brightness(fit(load("front_mcs.jpg"), 700, 720, fy=0.5)).enhance(0.5), (0, 0))
c = c.convert("RGBA")
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
for x in range(0, 840):
    d.line((x, 0, x, H), fill=(0, 0, 0, int(215 * max(0, 1 - x / 840) ** 0.8)))
d.rectangle((696, 0, 704, H), fill=R.RED + (255,))
c.alpha_composite(lay)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
R.pill(lay, 350, 60, "SUZUKI SWIFT", R.font("xbold", 34), ph=62)
y = 150
for t, s, col in (("スイフト", 100, R.WHITE), ("車検＆", 92, R.WHITE), ("足回りリフレッシュ", 80, R.YELLOW)):
    y += text_c(lay, 350, y, t, s, fill=col, maxw=640) + 22
text_c(lay, 350, y + 24, "交換した部品まるごと見せます", 38, weight="bold", maxw=640)
R.pill(lay, W - 290, H - 80, "左が新品", R.font("xbold", 32), ph=58)
lg = R.round_logo(LOGO_SRC, 140); lay.alpha_composite(lg, (W - lg.width - 16, 16))
c.alpha_composite(lay)
c.convert("RGB").save(os.path.join(OUT, "swift_thumb_youtube_1280x720.jpg"), quality=95)
print("done")
