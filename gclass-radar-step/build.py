#!/usr/bin/env python3
"""メルセデス・ベンツ Gクラス — レーダー探知機 + 電動サイドステップ取付 (RAV4 形式 + リール改善4点)

python3 build.py            → gclass_radar_step.mp4 / .xml / cover.jpg / caption.txt / media/
python3 build.py --preview  → _preview/ に各カットの静止画
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
sys.path.insert(0, os.path.join(HERE, "..", "stream-user-shaken"))
import reel as R
from PIL import Image, ImageDraw

P = lambda n: os.path.join(HERE, "src", n)
CTA = ["ドラレコ・レーダー・電装品の取付", "やってます、気軽にDMください"]


# ---------------------------------------------------------------- 冒頭の引き
def hook_overlay():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    lay.alpha_composite(Image.new("RGBA", (R.W, 620), (0, 0, 0, 150)), (0, 1060))
    R.pill(lay, R.W // 2, 1110, "Gクラス", R.font("xbold", 44), ph=78)
    y = 1235
    for t, col in (("ドアを開けると", R.WHITE), ("足元にステップが…？", R.YELLOW)):
        f = R.font("black", 104)
        w, h, _, _ = R.tsize(t, f)
        if w > 1000:
            f = R.font("black", int(104 * 1000 / w)); w, h, _, _ = R.tsize(t, f)
        R.draw_text(lay, ((R.W - w) // 2, y), t, f, fill=col, stroke=3, stroke_fill=(40, 40, 40))
        y += h + 40
    return lay


# ---------------------------------------------------------------- 締め
def end_overlay_cta():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle((0, 440, R.W, 446), fill=R.RED)
    d.rectangle((0, 1460, R.W, 1466), fill=R.RED)
    def center(t, f, y, fill=R.WHITE):
        w, h, _, _ = R.tsize(t, f)
        if w > 1000:
            f = R.font("black", int(f.size * 1000 / w)); w, h, _, _ = R.tsize(t, f)
        R.draw_text(lay, ((R.W - w) // 2, y), t, f, fill=fill, shadow=False)
        return h
    center(R.SHOP, R.font("bold", 76), 540)
    y = 720
    for t in CTA:
        y += center(t, R.font("black", 58), y) + 34
    R.pill(lay, R.W // 2, y + 60, "プロフィールのリンクから", R.font("black", 54), ph=104, padx=70)
    center("大阪で出張取付もします", R.font("bold", 40), y + 230)
    center("対応エリア：大阪府全域", R.font("bold", 36), y + 300, fill=(200, 205, 220))
    return lay


def endcard_cta():
    """黒地エンドカードの下の余白に、締めの一言を添える"""
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    y = 1440
    for t in CTA:
        f = R.font("bold", 40)
        w, h, _, _ = R.tsize(t, f)
        R.draw_text(lay, ((R.W - w) // 2, y), t, f, fill=(230, 230, 230), shadow=False)
        y += h + 22
    return lay


scenes = [
    # 0. 引き (1.5秒) — 完成してステップが光る場面
    dict(label="hook", dur=1.5, zoom=(1.08, 1.0), anim="static",
         plate=R.photo_plate(P("step_open.jpg"), fx=0.5, fy=0.45), overlay=hook_overlay()),
    # 1. 表紙 (Sクラス形式)
    dict(label="title", dur=2.5, zoom=(1.0, 1.06), anim="static",
         plate=R.photo_plate(P("headlight.jpg"), fx=0.5, fy=0.5),
         overlay=R.title_overlay("Mercedes-Benz G-CLASS",
                                 ["ゲレンデに", "レーダー探知機＆", "電動ステップ取付"],
                                 "2つまとめて施工しました")),
    # 2. レーダー
    dict(label="radar_box", dur=2.0, zoom=(1.06, 1.0),
         plate=R.photo_plate(P("box.jpg"), fx=0.5, fy=0.45),
         overlay=R.caption_overlay("まずはレーダー探知機", "Yupiteru SUPER CAT ZK3200", y=300)),
    dict(label="radar_on", dur=2.5, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("radar_on.jpg"), mode="fit", fy=0.42),
         overlay=R.caption_overlay(["取付・起動確認OK"], "ミラー周りにすっきり設置", y=1260)),
    # 3. ステップ
    dict(label="side", dur=2.0, zoom=(1.0, 1.06),
         plate=R.photo_plate(P("side.jpg"), mode="fit", fy=0.42),
         overlay=R.caption_overlay("続いて電動サイドステップ", "車体の下で作業します", y=1260)),
    dict(label="bracket", dur=2.0, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("bracket1.jpg"), mode="fit", fy=0.42),
         overlay=R.caption_overlay("車体下にブラケットを固定", "モーターと配線もしっかり", y=1260)),
    dict(label="bracket2", dur=2.0, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("bracket2.jpg"), mode="fit", fy=0.42),
         overlay=R.caption_overlay("ステップ本体を取付", "ボルトでしっかり固定", y=1260)),
    dict(label="iid", dur=2.0, zoom=(1.0, 1.08),
         plate=R.photo_plate(P("iid.jpg"), mode="fit", fy=0.42),
         overlay=R.caption_overlay("iiD 電動サイドステップ", "足元を照らすLEDライト付き", y=1260)),
    # 4. 完成
    dict(label="after", dur=3.0, zoom=(1.0, 1.06),
         plate=R.photo_plate(P("step_open.jpg"), fx=0.5, fy=0.5),
         overlay=R.caption_overlay(["完成！"], "ドアを開けるとステップが出て乗り降りラクに",
                                   y=1260, tag="AFTER")),
    # 5. 締め
    dict(label="end", dur=3.5, zoom=(1.0, 1.0), anim="static",
         plate=Image.open(os.path.join(HERE, "..", "macky_reel", "assets",
                                       "mcs_endcard_reel_1080x1920.png")).convert("RGB"),
         overlay=endcard_cta()),
]

CAPTION = """ゲレンデ（メルセデス・ベンツ Gクラス）に
レーダー探知機と電動サイドステップをまとめて取り付けました🚙

📡 Yupiteru SUPER CAT ZK3200
🦶 iiD 電動サイドステップ（足元LEDライト付き）
ドアを開けるとステップが出てくるので、車高の高いGクラスでも乗り降りがラクになります。

ドラレコ・レーダー・電装品の取付やってます、気軽にDMください。
大阪で出張取付もします。ご予約・ご相談はプロフィールのリンクから。

#ゲレンデ #Gクラス #メルセデスベンツ #Gclass #レーダー探知機 #スーパーキャット #ZK3200 #ユピテル #電動サイドステップ #電動ステップ #iiD #カスタム #電装品取付 #大阪 #出張整備 #出張取付 #mackyscarshop
"""

if __name__ == "__main__":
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
        t_after = sum(s["dur"] for s in scenes[:8])
        out = R.render(scenes, HERE, name="gclass_radar_step",
                       bgm_cfg=dict(drop=scenes[0]["dur"], hits=[t_after],
                                    outro=t_after + scenes[8]["dur"], seed=61))
        print("wrote", out)
