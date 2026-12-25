#!/usr/bin/env python3
"""NIKE AIR FORCE 1 — スニーカーメンテナンス＆カスタム リール (RAV4 形式)

メンテ: 清掃・ホワイトニング・艶出し / カスタム: シューレース変更・シューアグレット取付
字幕カットは約4秒。BGM は毎回変える: 今回は chill。

python3 build.py [--preview]  →  sneaker_af1.mp4 / cover.jpg / caption.txt / thumb/
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

P = lambda n: os.path.join(HERE, "src", n)
ASSETS = os.path.join(HERE, "..", "macky_reel", "assets")
LOGO = R.round_logo(os.path.join(HERE, "..", "rav4-firestick", "src", "mcs_logo.png"), 140)
GRAY = (95, 95, 100)
CTA = ["クルマもスニーカーも", "メンテナンスはお気軽にDMください👨‍🔧"]
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def load(n):
    return ImageOps.exif_transpose(Image.open(P(n))).convert("RGB")


def fit(im, w, h, fx=0.5, fy=0.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def line_with_emoji(lay, cx, y, text, f, fill=(230, 230, 230)):
    i = len(text)
    while i > 0 and ord(text[i - 1]) > 0x2000 and not ("\u3000" <= text[i - 1] <= "\u9fff") \
            and not ("\uff00" <= text[i - 1] <= "\uffef"):
        i -= 1
    body, emo = text[:i], text[i:]
    w, h, _, _ = R.tsize(body, f)
    eimg = None
    if emo:
        tmp = Image.new("RGBA", (400, 160), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((0, 0), emo, font=ImageFont.truetype(EMOJI_FONT, 109), embedded_color=True)
        tmp = tmp.crop(tmp.getbbox()); eh = int(f.size * 1.05)
        eimg = tmp.resize((int(tmp.width * eh / tmp.height), eh), Image.LANCZOS)
    x0 = cx - (w + (10 + eimg.width if eimg else 0)) // 2
    R.draw_text(lay, (x0, y), body, f, fill=fill, shadow=False)
    if eimg:
        lay.alpha_composite(eimg, (x0 + w + 10, y + (h - eimg.height) // 2))
    return h


def hook_overlay():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    lay.alpha_composite(Image.new("RGBA", (R.W, 620), (0, 0, 0, 150)), (0, 1060))
    R.pill(lay, R.W // 2, 1110, "AIR FORCE 1", R.font("xbold", 44), ph=78)
    y = 1235
    for t, col in (("くたびれたエアフォース1", R.WHITE), ("ここまで変わる！？", R.YELLOW)):
        f = R.font("black", 100)
        w, h, _, _ = R.tsize(t, f)
        if w > 1000:
            f = R.font("black", int(100 * 1000 / w)); w, h, _, _ = R.tsize(t, f)
        R.draw_text(lay, ((R.W - w) // 2, y), t, f, fill=col, stroke=3, stroke_fill=(40, 40, 40))
        y += h + 40
    return lay


def compare_plate():
    """左右の靴を並べた写真 (左=カスタム後 / 右=作業前) をそのまま比較に"""
    return R.photo_plate(P("s11.jpg"), mode="fit", fy=0.42)


def compare_overlay():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    R.badge(lay)
    R.pill(lay, 270, 420, "AFTER", R.font("black", 50), ph=84)
    R.pill(lay, 810, 420, "BEFORE", R.font("black", 50), bg=GRAY, ph=84)
    R.caption(lay, 1300, ["左右で比べると一目瞭然"], "左が仕上げ後・右が作業前")
    return lay


def endcard_cta():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    y = 1440
    for t in CTA:
        y += line_with_emoji(lay, R.W // 2, y, t, R.font("bold", 40)) + 22
    return lay


def cap(main, sub="", tag=None, color=R.RED, y=1260):
    return R.caption_overlay(main, sub or None, y=y, tag=tag, tag_color=color)


def photo(n, fit_=False, fx=0.5, fy=0.5):
    return R.photo_plate(P(n), mode="fit" if fit_ else "fill", fx=fx, fy=0.42 if fit_ else fy)


def scenes():
    return [
        dict(label="hook", dur=3.5, zoom=(1.08, 1.0), anim="static", plate=photo("s12.jpg", fy=0.45), overlay=hook_overlay()),
        dict(label="title", dur=3.5, zoom=(1.0, 1.06), anim="static", plate=photo("s11.jpg", fit_=True),
             overlay=R.title_overlay("NIKE AIR FORCE 1", ["エアフォース1", "メンテナンス＆", "カスタム"],
                                     "清掃・ホワイトニング・艶出し＋α")),
        dict(label="before", dur=4.0, zoom=(1.0, 1.06), plate=photo("s03.jpg", fit_=True),
             overlay=cap("全体に黒ずみと汚れ", "履きこんだ状態から", tag="BEFORE", color=GRAY)),
        dict(label="foam", dur=4.0, zoom=(1.0, 1.08), plate=photo("s04.jpg", fit_=True),
             overlay=cap("水のいらない泡クリーナー", "皮革・合皮・布地OK")),
        dict(label="brush", dur=4.0, zoom=(1.0, 1.08), plate=photo("s05.jpg", fit_=True),
             overlay=cap("泡をのせてブラッシング", "縫い目の汚れもかき出す")),
        dict(label="sole", dur=4.0, zoom=(1.0, 1.08), plate=photo("s06.jpg", fit_=True),
             overlay=cap("ソールまで泡で洗浄", "ガムソールの汚れもスッキリ")),
        dict(label="white", dur=4.0, zoom=(1.0, 1.06), plate=photo("s09.jpg", fit_=True),
             overlay=cap("ホワイトニング＆艶出し", "左が仕上げ後")),
        dict(label="parts", dur=4.0, zoom=(1.06, 1.0), plate=photo("s01.jpg", fy=0.5),
             overlay=cap("ここからカスタム", "ネイビー×イエローのシューレース")),
        dict(label="aglet", dur=4.0, zoom=(1.0, 1.08), plate=photo("s02.jpg", fy=0.6),
             overlay=cap("ゴールドのシューアグレット", "ネジ式で付け替えカンタン")),
        dict(label="lace", dur=4.0, zoom=(1.0, 1.06), plate=photo("s10.jpg", fit_=True),
             overlay=cap("シューレースを通して", "AF1タグもイエローで差し色")),
        dict(label="after", dur=4.0, zoom=(1.0, 1.08), plate=photo("s12.jpg", fy=0.45),
             overlay=cap(["完成！"], "ゴールドの先端がアクセント", tag="AFTER")),
        dict(label="compare", dur=4.0, zoom=(1.0, 1.04), anim="static", plate=compare_plate(), overlay=compare_overlay()),
        dict(label="end", dur=3.5, zoom=(1.0, 1.0), anim="static", watermark=False,
             plate=Image.open(os.path.join(ASSETS, "mcs_endcard_reel_1080x1920.png")).convert("RGB"),
             overlay=endcard_cta()),
    ]


# ---------------------------------------------------------------- サムネ
def text_c(lay, cx, y, t, size, fill=R.WHITE, weight="black", maxw=None, stroke=5):
    f = R.font(weight, size)
    w, h, _, _ = R.tsize(t, f)
    if maxw and w > maxw:
        f = R.font(weight, int(size * maxw / w)); w, h, _, _ = R.tsize(t, f)
    R.draw_text(lay, (cx - w // 2, y), t, f, fill=fill, stroke=stroke, stroke_fill=(15, 15, 15))
    return h


def thumbnails():
    out = os.path.join(HERE, "thumb"); os.makedirs(out, exist_ok=True)
    before, after = load("s03.jpg"), load("s12.jpg")
    # 縦
    W, H = 1080, 1920
    c = Image.new("RGB", (W, H), (14, 16, 30)).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    R.pill(lay, W // 2, 110, "NIKE AIR FORCE 1", R.font("xbold", 42), ph=78)
    y = 215
    y += text_c(lay, W // 2, y, "くたびれたAF1が", 104, maxw=1000) + 24
    y += text_c(lay, W // 2, y, "ここまで変わる！", 116, fill=R.YELLOW, maxw=1000) + 40
    bw, bh, gap, top = 500, 760, 20, y + 20
    for i, (im, lab, col) in enumerate(((before, "BEFORE", GRAY), (after, "AFTER", R.RED))):
        x = (W - (bw * 2 + gap)) // 2 + i * (bw + gap)
        ImageDraw.Draw(lay).rounded_rectangle((x - 8, top - 8, x + bw + 8, top + bh + 8), 18, fill=(255, 255, 255, 255))
        lay.paste(fit(im, bw, bh, fx=0.25 if i == 0 else 0.5, fy=0.5), (x, top))
        R.pill(lay, x + bw // 2, top + bh - 80, lab, R.font("black", 42), bg=col, ph=70)
    text_c(lay, W // 2, top + bh + 50, "メンテ＆カスタム", 80, maxw=1000)
    text_c(lay, W // 2, top + bh + 170, "清掃・ホワイトニング・艶出し＋シューレース交換", 36, weight="bold", maxw=1000, stroke=3)
    lay.alpha_composite(LOGO.resize((110, 110)), (30, H - 130))
    text_c(lay, 300, H - 96, "@car_macky", 40, weight="bold", stroke=3)
    c.alpha_composite(lay)
    c.convert("RGB").save(os.path.join(out, "sneaker_thumb_reel_1080x1920.jpg"), quality=95)
    # 横
    W, H = 1280, 720
    c = Image.new("RGB", (W, H), (14, 16, 30))
    c.paste(fit(before, 290, 720, fx=0.25), (700, 0))
    c.paste(fit(after, 290, 720, fy=0.45), (990, 0))
    c = c.convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle((692, 0, 700, H), fill=R.RED + (255,))
    d.rectangle((986, 0, 994, H), fill=(255, 255, 255, 255))
    R.pill(lay, 350, 60, "NIKE AIR FORCE 1", R.font("xbold", 32), ph=60)
    y = 160
    y += text_c(lay, 350, y, "くたびれたAF1が", 76, maxw=640) + 20
    y += text_c(lay, 350, y, "ここまで変わる！", 88, fill=R.YELLOW, maxw=640) + 36
    text_c(lay, 350, y, "メンテ＆カスタム", 60, maxw=620)
    R.pill(lay, 845, H - 90, "BEFORE", R.font("black", 32), bg=GRAY, ph=58)
    R.pill(lay, 1135, H - 90, "AFTER", R.font("black", 32), ph=58)
    lay.alpha_composite(LOGO.resize((96, 96)), (20, H - 112))
    c.alpha_composite(lay)
    c.convert("RGB").save(os.path.join(out, "sneaker_thumb_youtube_1280x720.jpg"), quality=95)


CAPTION = """くたびれたエアフォース1、ここまで変わる！？👟✨

NIKE AIR FORCE 1 をメンテナンス＆カスタムしました。

🧼 メンテナンス
・水のいらない泡クリーナーで全体を清掃
・ソールまで丸洗い
・ホワイトニング＆艶出し

🎨 カスタム
・ネイビー×イエローのシューレースに交換
・ゴールドのシューアグレットを取付
・AF1タグにもイエローで差し色

クルマもスニーカーも、メンテナンスはお気軽にDMください👨‍🔧

#エアフォース1 #airforce1 #af1 #nike #スニーカー #スニーカーメンテナンス #スニーカーカスタム #スニーカークリーニング #シューレース #シューアグレット #大阪 #mackyscarshop
"""

if __name__ == "__main__":
    sc = scenes()
    thumbnails()
    cov = sc[1]["plate"].resize((R.W, R.H), Image.LANCZOS).convert("RGBA")
    cov.alpha_composite(LOGO, (R.W - LOGO.width - 40, 150)); cov.alpha_composite(sc[1]["overlay"])
    cov.convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=95)
    with open(os.path.join(HERE, "caption.txt"), "w", encoding="utf-8") as f:
        f.write(CAPTION)
    if "--preview" in sys.argv:
        pdir = os.path.join(HERE, "_preview"); os.makedirs(pdir, exist_ok=True)
        for i, s in enumerate(sc):
            im = s["plate"].resize((R.W, R.H)).convert("RGBA")
            if s.get("watermark", True): im.alpha_composite(LOGO, (R.W - LOGO.width - 40, 150))
            im.alpha_composite(s["overlay"])
            im.convert("RGB").resize((300, 533)).save(os.path.join(pdir, f"{i:02d}.jpg"))
        print("preview done")
    else:
        t_after = sum(s["dur"] for s in sc[:10])
        out = R.render(sc, HERE, name="sneaker_af1", watermark=LOGO,
                       bgm_cfg=dict(style="chill", drop=sc[0]["dur"], hits=[t_after],
                                    outro=sum(s["dur"] for s in sc[:-1]), seed=101))
        print("wrote", out)
