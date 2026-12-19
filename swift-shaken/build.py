#!/usr/bin/env python3
"""スズキ スイフト 車検＋足回りリフレッシュ — 施工紹介リール (RAV4 形式 + リール改善4点)

作業内容は請求書 INV-18 に合わせる。お客様名は出さない。ナンバーは MCS プレート。
BGM は毎回変える: 今回は funk。

python3 build.py [--preview]  →  swift_shaken.mp4 / .xml / cover.jpg / caption.txt
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R
from PIL import Image, ImageDraw, ImageFont, ImageOps

P = lambda n: os.path.join(HERE, "src", n)
ASSETS = os.path.join(HERE, "..", "macky_reel", "assets")
GRAY, GREEN = (95, 95, 100), (30, 150, 80)
CTA = ["車検・メンテナンスも", "お気軽にお問い合わせください👨‍🔧"]

# ---------------------------------------------------------------- ナンバーを MCS プレートで隠す
im = ImageOps.exif_transpose(Image.open(P("p01.jpg"))).convert("RGB")
R.cover_plate(im, [(1166, 1518), (1570, 1410), (1570, 1594), (1150, 1704)], shade=0.95).save(P("front_mcs.jpg"), quality=95)


# ---------------------------------------------------------------- 絵文字つきの行
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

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
    total = w + (10 + eimg.width if eimg else 0)
    x0 = cx - total // 2
    R.draw_text(lay, (x0, y), body, f, fill=fill, shadow=False)
    if eimg:
        lay.alpha_composite(eimg, (x0 + w + 10, y + (h - eimg.height) // 2))
    return h


# ---------------------------------------------------------------- オーバーレイ
def hook_overlay():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    lay.alpha_composite(Image.new("RGBA", (R.W, 620), (0, 0, 0, 150)), (0, 1060))
    R.pill(lay, R.W // 2, 1110, "車検の下回り点検", R.font("xbold", 44), ph=78)
    y = 1235
    for t, col in (("このゴム、", R.WHITE), ("破れてるの分かる？", R.YELLOW)):
        f = R.font("black", 110)
        w, h, _, _ = R.tsize(t, f)
        if w > 1000:
            f = R.font("black", int(110 * 1000 / w)); w, h, _, _ = R.tsize(t, f)
        R.draw_text(lay, ((R.W - w) // 2, y), t, f, fill=col, stroke=3, stroke_fill=(40, 40, 40))
        y += h + 40
    return lay


def endcard_cta():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    y = 1440
    for t in CTA:
        y += line_with_emoji(lay, R.W // 2, y, t, R.font("bold", 42)) + 22
    return lay


def cap(main, sub="", tag=None, color=R.RED, y=1260):
    return R.caption_overlay(main if isinstance(main, list) else main, sub or None, y=y, tag=tag, tag_color=color)


def photo(n, fit=False, fx=0.5, fy=0.5):
    return R.photo_plate(P(n), mode="fit" if fit else "fill", fx=fx, fy=fy if not fit else 0.42)


scenes = [
    dict(label="hook", dur=1.5, zoom=(1.12, 1.0), anim="static", plate=photo("p02.jpg", fy=0.55), overlay=hook_overlay()),
    dict(label="title", dur=2.5, zoom=(1.0, 1.06), anim="static", plate=photo("front_mcs.jpg"),
         overlay=R.title_overlay("SUZUKI SWIFT", ["スイフト", "車検＆", "足回りリフレッシュ"], "交換した部品まるごと見せます")),
    dict(label="lift", dur=2.0, zoom=(1.0, 1.06), plate=photo("p04.jpg", fit=True),
         overlay=cap("24ヶ月点検でチェック", "リフトで下回りを隅々まで")),
    # スタビライザーリンク
    dict(label="stab_before", dur=2.0, zoom=(1.0, 1.1), plate=photo("p02.jpg", fy=0.55),
         overlay=cap("スタビリンクのブーツが破れ", "異音やガタの原因に", tag="BEFORE", color=GRAY)),
    dict(label="stab_new", dur=2.0, zoom=(1.0, 1.06), plate=photo("p21.jpg", fy=0.5),
         overlay=cap("スタビライザーリンクを左右交換", "左が新品・右が外した部品")),
    dict(label="stab_after", dur=2.0, zoom=(1.0, 1.08), plate=photo("p03.jpg", fy=0.5),
         overlay=cap("新品リンクでガタなし", "", tag="AFTER")),
    # リアブレーキ
    dict(label="drum_before", dur=2.0, zoom=(1.0, 1.08), plate=photo("p10.jpg", fy=0.45),
         overlay=cap("リアのドラムブレーキを分解", "シューの残りが少なめ", tag="BEFORE", color=GRAY)),
    dict(label="shoe_new", dur=2.0, zoom=(1.0, 1.06), plate=photo("p22.jpg", fit=True),
         overlay=cap("ブレーキシューを交換", "上が新品")),
    dict(label="drum_after", dur=2.0, zoom=(1.0, 1.08), plate=photo("p23.jpg", fy=0.45),
         overlay=cap("新品シューで効きも安心", "", tag="AFTER")),
    # フロントブレーキ
    dict(label="front_brake", dur=2.0, zoom=(1.0, 1.08), plate=photo("p17.jpg", fy=0.45),
         overlay=cap("フロントブレーキも点検", "分解して清掃・グリスアップ")),
    dict(label="pad_grease", dur=2.0, zoom=(1.0, 1.08), plate=photo("p18.jpg", fit=True),
         overlay=cap("鳴き止めグリスを塗布", "ブレーキ鳴きを防ぎます")),
    # ストラット
    dict(label="bush", dur=2.0, zoom=(1.0, 1.06), plate=photo("p30.jpg", fit=True),
         overlay=cap("ストラットのブッシュを交換", "ヘタったゴムを新品に")),
    dict(label="strut", dur=2.0, zoom=(1.0, 1.06), plate=photo("p29.jpg", fy=0.6),
         overlay=cap("スプリングを縮めて分解", "専用工具で安全に作業")),
    dict(label="ring", dur=2.0, zoom=(1.0, 1.08), plate=R.photo_plate(P("p31.jpg"), mode="fit", fy=0.4),
         overlay=cap("マジカルサスペンションリング", "乗り心地と走りを両立")),
    dict(label="strut_top", dur=2.0, zoom=(1.0, 1.08), plate=photo("p32.jpg", fit=True),
         overlay=cap("組み付けてマーキング", "締め付けもしっかり確認")),
    # 消耗品
    dict(label="radcap", dur=1.6, zoom=(1.0, 1.08), plate=photo("p24.jpg", fy=0.4),
         overlay=cap("ラジエーターキャップ", "新品に交換")),
    dict(label="acfilter", dur=1.6, zoom=(1.0, 1.08), plate=photo("p26.jpg", fy=0.5),
         overlay=cap("エアコンフィルター", "新品で空気もきれいに")),
    dict(label="wiper", dur=1.6, zoom=(1.0, 1.06), plate=photo("p25.jpg", fy=0.4),
         overlay=cap("ワイパーゴム", "フロント2本・リア1本")),
    dict(label="card", dur=3.0, zoom=(1.0, 1.0),
         plate=R.card_plate(P("p14.jpg"), (0, 200, 1512, 1800)),
         overlay=R.card_overlay("ほかにも交換", "車検に合わせてまとめてリフレッシュ",
                                points=["エンジンオイル・オイルフィルター", "ブレーキオイル・電球・発煙筒"])),
    dict(label="done", dur=2.5, zoom=(1.0, 1.06), plate=photo("front_mcs.jpg"),
         overlay=cap(["車検整備、完了！"], "足回りもブレーキもリフレッシュ", tag="完了", color=GREEN)),
    dict(label="end", dur=3.5, zoom=(1.0, 1.0), anim="static", watermark=False,
         plate=Image.open(os.path.join(ASSETS, "mcs_endcard_reel_1080x1920.png")).convert("RGB"),
         overlay=endcard_cta()),
]

# 字幕を読みやすく: エンドカード以外のカットを 2 秒ずつ長くする
for s_ in scenes[:-1]:
    s_["dur"] += 2.0

CAPTION = """スズキ スイフトの車検整備🚗
24ヶ月点検に合わせて、足回りとブレーキをまとめてリフレッシュしました。

🔧 フロントスタビライザーリンク 左右交換（ブーツ破れ）
🔧 リアブレーキシュー交換・フロントブレーキ清掃グリスアップ
🔧 ストラットのブッシュ交換＋マジカルサスペンションリング取付
🔧 エンジンオイル・フィルター／ブレーキオイル／ワイパーゴム／エアコンフィルター／ラジエーターキャップ ほか

車検・メンテナンスもお気軽にお問い合わせください👨‍🔧
大阪で出張整備も対応しています。ご予約・ご相談はプロフィールのリンクかDMから。

#スイフト #スズキスイフト #ZC72S #車検 #車検整備 #24ヶ月点検 #スタビライザーリンク #ブレーキシュー交換 #マジカルサスペンションリング #足回りリフレッシュ #大阪 #出張整備 #大阪車検 #mackyscarshop #MobilityCareService
"""

if __name__ == "__main__":
    LOGO = R.round_logo(P("../../rav4-firestick/src/mcs_logo.png"), 140)
    cov = scenes[1]["plate"].resize((R.W, R.H), Image.LANCZOS).convert("RGBA")
    cov.alpha_composite(LOGO, (R.W - LOGO.width - 40, 150)); cov.alpha_composite(scenes[1]["overlay"])
    cov.convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=95)
    with open(os.path.join(HERE, "caption.txt"), "w", encoding="utf-8") as f:
        f.write(CAPTION)
    if "--preview" in sys.argv:
        pdir = os.path.join(HERE, "_preview"); os.makedirs(pdir, exist_ok=True)
        for i, s in enumerate(scenes):
            im = s["plate"].resize((R.W, R.H)).convert("RGBA")
            if s.get("watermark", True): im.alpha_composite(LOGO, (R.W - LOGO.width - 40, 150))
            im.alpha_composite(s["overlay"])
            im.convert("RGB").resize((300, 533)).save(os.path.join(pdir, f"{i:02d}.jpg"))
        print("preview done")
    else:
        t_done = sum(s["dur"] for s in scenes[:-2])
        out = R.render(scenes, HERE, name="swift_shaken", watermark=LOGO,
                       bgm_cfg=dict(style="funk", drop=scenes[0]["dur"], hits=[t_done],
                                    outro=t_done + scenes[-2]["dur"], seed=83))
        print("wrote", out)
