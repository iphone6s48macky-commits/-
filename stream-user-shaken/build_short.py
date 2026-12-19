#!/usr/bin/env python3
"""ホンダ ストリーム ユーザー車検 — ショート版 (約43秒) と、目を引くサムネ

字幕カットは約4秒。BGM は毎回変える: 今回は rock。
ナンバーは MCS プレートで隠した素材 (src/*_mcs.jpg, build.py で作成済み) を使う。

python3 build_short.py [--preview]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

P1 = lambda n: os.path.join(HERE, "src", n)     # 前回の素材 (MCS プレート済み)
P2 = lambda n: os.path.join(HERE, "src2", n)    # 今回追加の素材
ASSETS = os.path.join(HERE, "..", "macky_reel", "assets")
LOGO = R.round_logo(os.path.join(HERE, "..", "rav4-firestick", "src", "mcs_logo.png"), 140)
GRAY, GREEN = (95, 95, 100), (30, 150, 80)
CTA = ["車検・メンテナンスも", "お気軽にお問い合わせください👨‍🔧"]
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def load(p):
    return ImageOps.exif_transpose(Image.open(p)).convert("RGB")


def fit(im, w, h, fx=0.5, fy=0.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


# ブレーキフルード BEFORE / AFTER を上下に並べた素材
def make_brake_compare():
    out = P2("brake_compare.jpg")
    c = Image.new("RGB", (1080, 1920), (10, 10, 10))
    c.paste(fit(load(P1("brake_before.jpg")), 1080, 950, fy=0.4), (0, 0))
    c.paste(fit(load(P1("brake_after.jpg")), 1080, 950, fy=0.4), (0, 970))
    c.save(out, quality=95)
    return out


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
    R.pill(lay, R.W // 2, 1110, "ユーザー車検", R.font("xbold", 44), ph=78)
    y = 1235
    for t, col in (("車検って自分で", R.WHITE), ("通せるって知ってた？", R.YELLOW)):
        f = R.font("black", 104)
        w, h, _, _ = R.tsize(t, f)
        if w > 1000:
            f = R.font("black", int(104 * 1000 / w)); w, h, _, _ = R.tsize(t, f)
        R.draw_text(lay, ((R.W - w) // 2, y), t, f, fill=col, stroke=3, stroke_fill=(40, 40, 40))
        y += h + 40
    return lay


def brake_overlay():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    R.badge(lay)
    R.pill(lay, 150, 820, "BEFORE", R.font("black", 50), bg=GRAY, ph=84)
    R.pill(lay, 150, 1790, "AFTER", R.font("black", 50), ph=84)
    R.caption(lay, 880, "ブレーキフルード交換", "色の違い、分かりますか？")
    return lay


def endcard_cta():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    y = 1440
    for t in CTA:
        y += line_with_emoji(lay, R.W // 2, y, t, R.font("bold", 42)) + 22
    return lay


def vclip(name, t0, dur, mode="fill", fx=0.5, fy=0.5, speed=1.0):
    return R.VideoClip(P2(name), t0, dur, mode=mode, fx=fx, fy=fy, speed=speed)


def cap(main, sub="", tag=None, color=R.RED):
    return R.caption_overlay(main, sub or None, y=1260, tag=tag, tag_color=color)


def scenes():
    return [
        dict(label="hook", dur=3.5, zoom=(1.1, 1.0), anim="static",
             plate=R.photo_plate(P1("course_mcs.jpg"), mode="fit", fy=0.42), overlay=hook_overlay()),
        dict(label="title", dur=3.5, zoom=(1.0, 1.06), anim="static",
             plate=R.photo_plate(P1("front_mcs.jpg"), fx=0.5, fy=0.5),
             overlay=R.title_overlay("HONDA STREAM", ["ホンダ ストリーム", "ユーザー車検"], "整備から検査場まで全部見せます")),
        dict(label="filter_off", dur=4.0, zoom=(1.0, 1.15), video=vclip("v_IMG_8742.mp4", 2.5, 4.0, mode="fit", fy=0.42),
             overlay=cap("古いオイルフィルターを外して", "下から手でゆるめます")),
        dict(label="filter_new", dur=4.0, zoom=(1.0, 1.0), video=vclip("v_IMG_8744.mov", 4.5, 4.0, fy=0.5),
             overlay=cap("新品フィルターに交換", "DRIVE JOY V9111-0108")),
        dict(label="marking", dur=4.0, zoom=(1.0, 1.15), video=vclip("v_IMG_8747.mov", 3.0, 4.0, mode="fit", fy=0.42),
             overlay=cap("締めたらマーキング", "締め忘れチェックの目印")),
        dict(label="oil_in", dur=4.0, zoom=(1.0, 1.0), video=vclip("v_IMG_8749.mp4", 20.0, 4.0, fy=0.6),
             overlay=cap("新しいオイルを注入", "量をはかってエンジンへ")),
        dict(label="brake", dur=4.0, zoom=(1.0, 1.03), plate=R.photo_plate(make_brake_compare()), overlay=brake_overlay(),
             anim="static"),
        dict(label="bulb", dur=4.0, zoom=(1.0, 1.08), plate=R.photo_plate(P2("bulb_on.jpg"), fx=0.4, fy=0.45),
             overlay=cap("切れていたポジション球", "新品に交換して点灯OK")),
        dict(label="wiper", dur=4.0, zoom=(1.0, 1.08), plate=R.photo_plate(P1("wiper.jpg"), fx=0.45, fy=0.4),
             overlay=cap("ワイパーゴムも交換", "雨の日の視界をクリアに")),
        dict(label="course", dur=4.0, zoom=(1.0, 1.08), plate=R.photo_plate(P1("course_mcs.jpg"), mode="fit", fy=0.42),
             overlay=cap("いざ陸運局の検査コースへ", "順番待ちに並びます")),
        dict(label="pass", dur=4.0, zoom=(1.0, 1.06), plate=R.photo_plate(P1("front_mcs.jpg"), fx=0.5, fy=0.5),
             overlay=cap(["車検、無事合格！"], "整備も検査もおまかせ", tag="合格", color=GREEN)),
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


def stamp(size=300, text="合格"):
    """赤い丸ハンコ風"""
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (220, 30, 40, 235)
    d.ellipse((12, 12, s - 12, s - 12), outline=col, width=36)
    d.ellipse((70, 70, s - 70, s - 70), outline=col, width=12)
    f = R.font("black", int(s * 0.36))
    w, h, ox, oy = R.tsize(text, f)
    d.text(((s - w) / 2 - ox, (s - h) / 2 - oy), text, font=f, fill=col)
    return im.rotate(-14, resample=Image.BICUBIC).resize((size, size), Image.LANCZOS)


def thumbnails():
    out = os.path.join(HERE, "thumb"); os.makedirs(out, exist_ok=True)
    before, after = load(P1("brake_before.jpg")), load(P1("brake_after.jpg"))
    # ---- リール表紙 1080x1920
    W, H = 1080, 1920
    c = Image.new("RGB", (W, H), (12, 12, 14))
    c.paste(ImageEnhance.Contrast(fit(load(P1("front_mcs.jpg")), W, 1000, fy=0.55)).enhance(1.05), (0, 0))
    c = c.convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for y in range(0, 1000):
        a = int(230 * max(0, 1 - y / 640) ** 1.2) if y < 640 else int(200 * ((y - 700) / 300)) if y > 700 else 0
        d.line((0, y, W, y), fill=(12, 12, 14, max(0, min(255, a))))
    c.alpha_composite(lay)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    R.pill(lay, W // 2, 120, "HONDA STREAM", R.font("xbold", 42), ph=78)
    y = 230
    y += text_c(lay, W // 2, y, "ユーザー車検", 140) + 26
    y += text_c(lay, W // 2, y, "やってみた結果…", 110, fill=R.YELLOW, maxw=1000) + 20
    # 比較ブロック
    bw, bh, gap, top = 500, 560, 20, 1010
    for i, (im, lab, col) in enumerate(((before, "交換前", GRAY), (after, "交換後", R.RED))):
        x = (W - (bw * 2 + gap)) // 2 + i * (bw + gap)
        ImageDraw.Draw(lay).rounded_rectangle((x - 8, top - 8, x + bw + 8, top + bh + 8), 18, fill=(255, 255, 255, 255))
        lay.paste(fit(im, bw, bh, fy=0.45), (x, top))
        R.pill(lay, x + bw // 2, top + bh - 76, lab, R.font("black", 40), bg=col, ph=66)
    text_c(lay, W // 2, top + bh + 40, "この色の差、ヤバくない？", 70, maxw=1000)
    text_c(lay, W // 2, top + bh + 150, "ブレーキフルード 交換前 → 交換後", 38, weight="bold", maxw=960, stroke=3)
    st = stamp(330); lay.alpha_composite(st, (W - st.width - 30, 560))
    lay.alpha_composite(LOGO.resize((120, 120)), (30, 1800))
    text_c(lay, 310, 1835, "@car_macky", 40, weight="bold", stroke=3)
    c.alpha_composite(lay)
    c.convert("RGB").save(os.path.join(out, "stream_thumb_reel_1080x1920.jpg"), quality=95)

    # ---- YouTube 1280x720
    W, H = 1280, 720
    c = Image.new("RGB", (W, H), (12, 12, 14))
    c.paste(ImageEnhance.Brightness(fit(load(P1("front_mcs.jpg")), 700, 720, fy=0.45)).enhance(0.5), (0, 0))
    c.paste(fit(before, 290, 720, fy=0.45), (700, 0))
    c.paste(fit(after, 290, 720, fy=0.45), (990, 0))
    c = c.convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x in range(0, 760):
        d.line((x, 0, x, H), fill=(0, 0, 0, int(205 * max(0, 1 - x / 760) ** 0.8)))
    d.rectangle((696, 0, 704, H), fill=R.RED + (255,))
    d.rectangle((986, 0, 994, H), fill=(255, 255, 255, 255))
    c.alpha_composite(lay)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    R.pill(lay, 350, 50, "HONDA STREAM", R.font("xbold", 34), ph=62)
    y = 140
    y += text_c(lay, 350, y, "ユーザー車検", 110, maxw=660) + 20
    y += text_c(lay, 350, y, "やってみた結果…", 86, fill=R.YELLOW, maxw=660) + 30
    text_c(lay, 350, y, "この色の差、ヤバくない？", 50, maxw=640)
    R.pill(lay, 845, H - 90, "交換前", R.font("black", 34), bg=GRAY, ph=60)
    R.pill(lay, 1135, H - 90, "交換後", R.font("black", 34), ph=60)
    st = stamp(230); lay.alpha_composite(st, (470, 470))
    lay.alpha_composite(LOGO.resize((110, 110)), (W - 125, 15))
    c.alpha_composite(lay)
    c.convert("RGB").save(os.path.join(out, "stream_thumb_youtube_1280x720.jpg"), quality=95)


CAPTION = """車検って自分で通せるって知ってた？🚗

ホンダ ストリームのユーザー車検。
オイル＆フィルター交換、ブレーキフルード交換、ポジション球・ワイパー交換と、
車検に通るための整備をしてから、陸運局の検査コースへ。無事合格です👍

ブレーキフルード、交換前と後で色がこんなに違います👀

車検・メンテナンスもお気軽にお問い合わせください👨‍🔧
大阪で出張整備も対応しています。ご予約・ご相談はプロフィールのリンクかDMから📩

#ユーザー車検 #車検 #ホンダストリーム #ストリーム #オイル交換 #オイルフィルター交換 #ブレーキフルード交換 #車検整備 #大阪 #出張整備 #大阪車検 #和泉 #mackyscarshop
"""

if __name__ == "__main__":
    sc = scenes()
    thumbnails()
    with open(os.path.join(HERE, "caption_short.txt"), "w", encoding="utf-8") as f:
        f.write(CAPTION)
    if "--preview" in sys.argv:
        pdir = os.path.join(HERE, "_preview_short"); os.makedirs(pdir, exist_ok=True)
        for i, s in enumerate(sc):
            n = int(s["dur"] * R.FPS)
            im = (s["video"].frame(n // 2, n, s["zoom"][0]) if "video" in s else s["plate"].resize((R.W, R.H))).convert("RGBA")
            if s.get("watermark", True): im.alpha_composite(LOGO, (R.W - LOGO.width - 40, 150))
            im.alpha_composite(s["overlay"])
            im.convert("RGB").resize((300, 533)).save(os.path.join(pdir, f"{i:02d}.jpg"))
        print("preview done")
    else:
        t_pass = sum(s["dur"] for s in sc[:-2])
        out = R.render(sc, os.path.join(HERE, "short"), name="stream_user_shaken_short", watermark=LOGO,
                       bgm_cfg=dict(style="rock", drop=sc[0]["dur"], hits=[t_pass],
                                    outro=t_pass + sc[-2]["dur"], seed=97))
        print("wrote", out)
