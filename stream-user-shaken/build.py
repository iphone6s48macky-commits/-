#!/usr/bin/env python3
"""ホンダ ストリーム ユーザー車検 — 施工紹介リール (RAV4 形式 + リール改善4点)

改善4点: 冒頭1.5秒の問いかけ / 締めの一言 / ハッシュタグ (caption.txt) / Sクラス形式の表紙 (cover.jpg)
ナンバーはすべて MCS プレートで隠す。書類の個人情報はモザイク。

python3 build.py  →  stream_user_shaken.mp4 / .xml / cover.jpg / caption.txt / media/
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R
from PIL import Image, ImageDraw, ImageFont, ImageOps

SRC = os.path.join(HERE, "src")
P = lambda n: os.path.join(SRC, n)
GRAY = (95, 95, 100)
GREEN = (30, 150, 80)
CTA = ["車検・メンテナンスも", "お気軽にお問い合わせください👨‍🔧"]

# ---------------------------------------------------------------- ナンバーを MCS プレートで隠した素材を作る
PLATES = {
    "front.jpg":  [[(880, 890), (1300, 882), (1294, 1090), (888, 1098)]],
    "bldg_b.jpg": [[(1601, 1148), (1680, 1148), (1680, 1194), (1601, 1194)]],
    "lane.jpg":   [[(950, 1086), (991, 1086), (991, 1109), (950, 1109)]],
    "course.jpg": [[(339, 790), (373, 790), (373, 814), (339, 814)],
                   [(726, 767), (751, 767), (751, 785), (726, 785)],
                   [(288, 710), (350, 710), (350, 731), (288, 731)]],
}
for name, quads in PLATES.items():
    out = P(name.replace(".jpg", "_mcs.jpg"))
    im = ImageOps.exif_transpose(Image.open(P(name))).convert("RGB")
    for q in quads:
        im = R.cover_plate(im, q, shade=0.93)
    im.save(out, quality=95)

# 書類: 氏名・登録番号・QR・手書き部分をモザイク
DOC_BLUR = [(440, 860, 670, 965), (525, 730, 800, 795), (1470, 390, 1840, 475),
            (1090, 1290, 1340, 1385), (290, 230, 380, 310), (650, 800, 1050, 880)]


# ---------------------------------------------------------------- 絵文字つきテキスト
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def draw_line_with_emoji(lay, cx, y, text, f, fill=R.WHITE):
    """末尾の絵文字だけカラー絵文字フォントで描く"""
    import unicodedata
    i = len(text)
    while i > 0 and (ord(text[i - 1]) > 0x2000 and not ("　" <= text[i - 1] <= "鿿")
                     and not ("＀" <= text[i - 1] <= "￯")):
        i -= 1
    body, emo = text[:i], text[i:]
    w, h, _, _ = R.tsize(body, f)
    eh = int(f.size * 1.05)
    eimg = None
    if emo:
        ef = ImageFont.truetype(EMOJI_FONT, 109)
        tmp = Image.new("RGBA", (400, 160), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((0, 0), emo, font=ef, embedded_color=True)
        tmp = tmp.crop(tmp.getbbox())
        eimg = tmp.resize((int(tmp.width * eh / tmp.height), eh), Image.LANCZOS)
    total = w + (12 + eimg.width if eimg else 0)
    x0 = cx - total // 2
    R.draw_text(lay, (x0, y), body, f, fill=fill, shadow=False)
    if eimg:
        lay.alpha_composite(eimg, (x0 + w + 12, y + (h - eh) // 2))
    return h


# ---------------------------------------------------------------- 冒頭の引き (問いかけ)
def hook_overlay():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    band = Image.new("RGBA", (R.W, 620), (0, 0, 0, 150))
    lay.alpha_composite(band, (0, 1060))
    R.pill(lay, R.W // 2, 1110, "ユーザー車検", R.font("xbold", 44), ph=78)
    f = R.font("black", 104)
    y = 1235
    for t, col in (("車検って自分で", R.WHITE), ("通せるって知ってた？", R.YELLOW)):
        w, h, _, _ = R.tsize(t, f)
        if w > 1000:
            f2 = R.font("black", int(104 * 1000 / w)); w, h, _, _ = R.tsize(t, f2)
        else:
            f2 = f
        R.draw_text(lay, ((R.W - w) // 2, y), t, f2, fill=col, stroke=3, stroke_fill=(40, 40, 40))
        y += h + 40
    return lay


# ---------------------------------------------------------------- 締め (改善2: 最後の一言)
def end_overlay_cta():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle((0, 440, R.W, 446), fill=R.RED)
    d.rectangle((0, 1460, R.W, 1466), fill=R.RED)
    def center(t, f, y, fill=R.WHITE):
        w, h, _, _ = R.tsize(t, f)
        R.draw_text(lay, ((R.W - w) // 2, y), t, f, fill=fill, shadow=False)
        return h
    center(R.SHOP, R.font("bold", 76), 540)
    y = 720
    f = R.font("black", 62)
    for t in CTA:
        y += draw_line_with_emoji(lay, R.W // 2, y, t, f) + 34
    R.pill(lay, R.W // 2, y + 60, "プロフィールのリンクから", R.font("black", 54), ph=104, padx=70)
    center("大阪で出張整備も対応しています", R.font("bold", 40), y + 230)
    center("対応エリア：大阪府全域", R.font("bold", 36), y + 300, fill=(200, 205, 220))
    return lay


# ---------------------------------------------------------------- シーン
scenes = [
    # 0. 引き (1.5秒)
    dict(label="hook", dur=1.5, zoom=(1.08, 1.0), anim="static",
         plate=R.photo_plate(P("lane_mcs.jpg"), fx=0.5, fy=0.35), overlay=hook_overlay()),
    # 1. 表紙 (Sクラス形式: 車名＋作業名を大きく)
    dict(label="title", dur=2.5, zoom=(1.0, 1.06), anim="static",
         plate=R.photo_plate(P("front_mcs.jpg"), fx=0.5, fy=0.5),
         overlay=R.title_overlay("HONDA STREAM", ["ホンダ ストリーム", "ユーザー車検"],
                                 "整備から検査場まで全部見せます")),
    # 2. 灯火類
    dict(label="lights", dur=2.0, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("bulb.jpg"), fx=0.35, fy=0.45),
         overlay=R.caption_overlay("灯火類をチェック", "球切れは車検NGのポイント", y=1260)),
    # 3-4. ブレーキフルード BEFORE / AFTER
    dict(label="brake_before", dur=2.0, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("brake_before.jpg"), fx=0.4, fy=0.45),
         overlay=R.caption_overlay("ブレーキフルード", "色が濃く劣化していました", y=1260,
                                   tag="BEFORE", tag_color=GRAY)),
    dict(label="brake_after", dur=2.0, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("brake_after.jpg"), fx=0.4, fy=0.45),
         overlay=R.caption_overlay("新しいフルードに交換", "ブレーキのタッチも安心", y=1260, tag="AFTER")),
    # 5. ワイパー
    dict(label="wiper", dur=2.0, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("wiper.jpg"), fx=0.45, fy=0.4),
         overlay=R.caption_overlay("ワイパーゴムも交換", "雨の日の視界をクリアに", y=1260)),
    # 6-7. オイル
    dict(label="oil", dur=2.0, zoom=(1.0, 1.1),
         plate=R.photo_plate(P("oil_engine.jpg"), fx=0.5, fy=0.35),
         overlay=R.caption_overlay("エンジンオイル交換", "上抜きでスピーディーに", y=1260)),
    dict(label="filter", dur=2.0, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("under1.jpg"), mode="fit", fy=0.42),
         overlay=R.caption_overlay("オイルフィルターも新品に", "DRIVE JOY V9111-0108", y=1260)),
    # 8-9. 陸運支局
    dict(label="office", dur=2.0, zoom=(1.0, 1.06),
         plate=R.photo_plate(P("bldg_a.jpg"), mode="fit", fy=0.42),
         overlay=R.caption_overlay("和泉の陸運支局へ", "書類をそろえて受付", y=1260)),
    dict(label="stamps", dur=2.0, zoom=(1.0, 1.06),
         plate=R.photo_plate(P("bldg_b_mcs.jpg"), mode="fit", fy=0.42),
         overlay=R.caption_overlay("印紙を購入", "検査登録印紙・重量税印紙", y=1260)),
    # 10-11. 検査
    dict(label="course", dur=2.0, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("course_mcs.jpg"), mode="fit", fy=0.42),
         overlay=R.caption_overlay("いざ検査コースへ", "順番待ちの列に並びます", y=1260)),
    dict(label="inspection", dur=2.0, zoom=(1.0, 1.15),
         plate=R.photo_plate(P("lane_mcs.jpg"), fx=0.5, fy=0.2),
         overlay=R.caption_overlay("ライト・ブレーキ・スピード", "モニターの指示どおりに検査", y=1260)),
    # 12. 合格
    dict(label="pass", dur=2.5, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("docs.jpg"), fx=0.18, fy=0.35, blur_boxes=DOC_BLUR),
         overlay=R.caption_overlay(["車検、無事合格！"], "新しい検査標章を受け取りました", y=1260,
                                   tag="合格", tag_color=GREEN)),
    # 13. 締め
    dict(label="end", dur=3.5, zoom=(1.0, 1.0), anim="static",
         plate=R.navy_plate(), overlay=end_overlay_cta()),
]

CAPTION = """ホンダ ストリームのユーザー車検🚗
整備（灯火類・ブレーキフルード・ワイパー・オイル＆フィルター）から
和泉の陸運支局での検査まで、まるごとお手伝いしました。無事合格です👍

車検・メンテナンスもお気軽にお問い合わせください👨‍🔧
大阪で出張整備も対応しています。ご予約・ご相談はプロフィールのリンクかDMから。

#ユーザー車検 #車検 #ホンダストリーム #ストリーム #オイル交換 #ブレーキフルード交換 #ワイパー交換 #車検整備 #大阪 #出張整備 #大阪車検 #和泉 #和泉陸運支局 #泉州 #車好き #mackyscarshop
"""

if __name__ == "__main__":
    # 表紙 (Sクラス形式)
    cov = scenes[1]["plate"].resize((R.W, R.H), Image.LANCZOS).convert("RGBA")
    cov.alpha_composite(scenes[1]["overlay"])
    cov.convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=95)
    with open(os.path.join(HERE, "caption.txt"), "w", encoding="utf-8") as f:
        f.write(CAPTION)
    if "--preview" in sys.argv:
        pdir = os.path.join(HERE, "_preview"); os.makedirs(pdir, exist_ok=True)
        for i, s in enumerate(scenes):
            im = s["plate"].resize((R.W, R.H)).convert("RGBA"); im.alpha_composite(s["overlay"])
            im.convert("RGB").resize((360, 640)).save(os.path.join(pdir, f"{i:02d}.jpg"))
        print("preview done")
    else:
        t_pass = sum(s["dur"] for s in scenes[:12])
        out = R.render(scenes, HERE, name="stream_user_shaken",
                       bgm_cfg=dict(drop=scenes[0]["dur"], hits=[t_pass],
                                    outro=t_pass + scenes[12]["dur"], seed=53))
        print("wrote", out)
