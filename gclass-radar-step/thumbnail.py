#!/usr/bin/env python3
"""ゲレンデのサムネ: リール表紙 1080x1920 (グリッド 3:4 にも収まる) と YouTube 1280x720"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageDraw

P = lambda n: os.path.join(HERE, "src", n)
OUT = os.path.join(HERE, "thumb")
YEL = R.YELLOW


def load(n):
    return ImageOps.exif_transpose(Image.open(P(n))).convert("RGB")


def fit(im, w, h, fx=0.5, fy=0.5):
    r = max(w / im.width, h / im.height)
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


def logo(w):
    end = Image.open(os.path.join(HERE, "..", "macky_reel", "assets", "mcs_endcard_reel_1080x1920.png")).convert("RGB")
    lg = end.crop((90, 370, 990, 790))
    m = lg.convert("L").point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.GaussianBlur(0.6))
    lg = Image.new("RGBA", lg.size, (255, 255, 255, 0)); lg.putalpha(m)
    r = w / lg.width
    return lg.resize((w, int(lg.height * r)), Image.LANCZOS)


# ---------------- リール表紙 1080x1920
W, H = 1080, 1920
bg = fit(load("step_open.jpg"), W, H, fy=0.55)
bg = ImageEnhance.Contrast(bg).enhance(1.1)
c = bg.convert("RGBA")
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
shade(lay, 0, 900, 215, 0)
shade(lay, 1350, H, 0, 200)
c.alpha_composite(lay)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
R.pill(lay, W // 2, 300, "Mercedes-Benz G-CLASS", R.font("xbold", 42), ph=78)
y = 410
y += text_c(lay, W // 2, y, "ゲレンデに", 120) + 36
y += text_c(lay, W // 2, y, "電動ステップ＆", 112, maxw=980) + 36
y += text_c(lay, W // 2, y, "レーダー取付", 112, fill=YEL, maxw=980) + 40
text_c(lay, W // 2, y, "ドアを開けると足元にステップが出る！", 44, weight="bold", maxw=960)
lg = logo(300); lay.alpha_composite(lg, ((W - lg.width) // 2, 1480))
text_c(lay, W // 2, 1480 + lg.height + 10, "@car_macky", 40, weight="bold")
c.alpha_composite(lay)
c.convert("RGB").save(os.path.join(OUT, "gclass_thumb_reel_1080x1920.jpg"), quality=95)
# グリッド表示 (3:4) の見え方確認用
c.convert("RGB").crop((0, 240, 1080, 1680)).save(os.path.join(OUT, "_grid_check.jpg"), quality=85)

# ---------------- YouTube 1280x720
W, H = 1280, 720
c = Image.new("RGB", (W, H))
left = ImageEnhance.Contrast(fit(load("step_open.jpg"), 560, 720, fy=0.6)).enhance(1.1)
c.paste(left, (W - 560, 0))
bgl = fit(load("headlight.jpg"), 760, 720, fy=0.45)
bgl = ImageEnhance.Brightness(bgl).enhance(0.55)
c.paste(bgl, (0, 0))
c = c.convert("RGBA")
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
for x in range(0, 900):   # 左から右へ暗→透明
    a = int(220 * max(0, 1 - x / 900) ** 0.8)
    d.line((x, 0, x, H), fill=(0, 0, 0, a))
d.rectangle((716, 0, 724, H), fill=R.RED + (255,))
c.alpha_composite(lay)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
R.pill(lay, 360, 70, "G-CLASS", R.font("xbold", 36), ph=64)
y = 160
for t, s, col in (("ゲレンデに", 96, R.WHITE), ("電動ステップ＆", 88, R.WHITE), ("レーダー取付", 96, YEL)):
    y += text_c(lay, 360, y, t, s, fill=col, maxw=660) + 26
text_c(lay, 360, y + 20, "iiD ＋ SUPER CAT ZK3200", 38, weight="bold", maxw=640)
lg = logo(170); lay.alpha_composite(lg, (W - lg.width - 24, H - lg.height - 20))
c.alpha_composite(lay)
c.convert("RGB").save(os.path.join(OUT, "gclass_thumb_youtube_1280x720.jpg"), quality=95)
print("done")
