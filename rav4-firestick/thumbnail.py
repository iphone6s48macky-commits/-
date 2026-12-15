#!/usr/bin/env python3
"""RAV4 × Fire TV Stick のサムネ: リール表紙 1080x1920 と YouTube 1280x720"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R
from PIL import Image, ImageOps, ImageEnhance, ImageDraw, ImageFilter

P = lambda n: os.path.join(HERE, "src", n)
OUT = os.path.join(HERE, "thumb")
YEL = R.YELLOW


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


# ---------------- リール表紙 1080x1920
W, H = 1080, 1920
src = ImageEnhance.Contrast(load("firetv_boot.jpg")).enhance(1.08)     # 1512x2016
bg = Image.new("RGB", (W, H))
top = src.crop((216, 0, 1296, 400)).resize((W, 400)).filter(ImageFilter.GaussianBlur(30))
bg.paste(ImageEnhance.Brightness(top.resize((W, 560))).enhance(0.6), (0, 0))
photo = src.crop((216, 0, 1296, H - 520))
m = Image.new("L", photo.size, 255)
for y in range(160):
    ImageDraw.Draw(m).line((0, y, W, y), fill=int(255 * y / 160))
bg.paste(photo, (0, 520), m)
c = bg.convert("RGBA")
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
shade(lay, 0, 700, 235, 0)
shade(lay, 440, 620, 0, 0)
shade(lay, 1380, H, 0, 210)
c.alpha_composite(lay)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
R.pill(lay, W // 2, 160, "TOYOTA RAV4", R.font("xbold", 42), ph=78)
y = 265
y += text_c(lay, W // 2, y, "RAV4に", 104) + 26
y += text_c(lay, W // 2, y, "Fire TV Stick", 104, maxw=980) + 26
y += text_c(lay, W // 2, y, "付けてみた", 104, fill=YEL) + 30
text_c(lay, W // 2, y, "ナビでネット動画が観られる！", 50, weight="bold", maxw=960)
lg = R.round_logo(P("mcs_logo.png"), 230)
lay.alpha_composite(lg, ((W - lg.width) // 2, 1520))
text_c(lay, W // 2, 1520 + lg.height + 14, "@car_macky", 42, weight="bold")
c.alpha_composite(lay)
c.convert("RGB").save(os.path.join(OUT, "rav4_firestick_thumb_reel_1080x1920.jpg"), quality=95)

# ---------------- YouTube 1280x720
W, H = 1280, 720
c = Image.new("RGB", (W, H))
right = ImageEnhance.Contrast(fit(load("firetv_boot.jpg"), 600, 720, fx=0.5, fy=0.33, z=1.25)).enhance(1.08)
c.paste(right, (W - 600, 0))
left = ImageEnhance.Brightness(fit(load("box_car.jpg"), 720, 720, fy=0.42)).enhance(0.5)
c.paste(left, (0, 0))
c = c.convert("RGBA")
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
for x in range(0, 860):
    d.line((x, 0, x, H), fill=(0, 0, 0, int(215 * max(0, 1 - x / 860) ** 0.8)))
d.rectangle((676, 0, 684, H), fill=R.RED + (255,))
c.alpha_composite(lay)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
R.pill(lay, 340, 70, "RAV4", R.font("xbold", 36), ph=64)
y = 160
for t, s, col in (("RAV4に", 100, R.WHITE), ("Fire TV Stick", 92, R.WHITE), ("付けてみた", 100, YEL)):
    y += text_c(lay, 340, y, t, s, fill=col, maxw=620) + 24
text_c(lay, 340, y + 20, "ナビでネット動画が観られる！", 40, weight="bold", maxw=620)
lg = R.round_logo(P("mcs_logo.png"), 150)
lay.alpha_composite(lg, (W - lg.width - 20, H - lg.height - 16))
c.alpha_composite(lay)
c.convert("RGB").save(os.path.join(OUT, "rav4_firestick_thumb_youtube_1280x720.jpg"), quality=95)
print("done")
