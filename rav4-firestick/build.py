#!/usr/bin/env python3
"""RAV4 に Amazon Fire TV Stick を付けてみた — 投稿版 (約30秒) と ショート版 (約15秒)

RAV4 形式 + リール改善4点 + 黒地 MCS エンドカード + ナンバーは MCS プレート。
右上に新ロゴ (MOBILITY CARE SERVICE) を透かしで入れる。

python3 build.py [post|short|all] [--preview]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import reel as R
from PIL import Image, ImageOps

P = lambda n: os.path.join(HERE, "src", n)
ASSETS = os.path.join(HERE, "..", "macky_reel", "assets")
CTA = ["ナビ・電装品の取付やってます", "気軽にDMください"]
LOGO = R.round_logo(P("mcs_logo.png"), 140)

# ---------------------------------------------------------------- 個人情報を隠した素材
def prep_photo(src, out, blur=(), plate=None):
    im = ImageOps.exif_transpose(Image.open(P(src))).convert("RGB")
    for b in blur:
        reg = im.crop(b); sm = reg.resize((max(1, reg.width // 16), max(1, reg.height // 16)))
        im.paste(sm.resize(reg.size, Image.NEAREST), b)
    if plate:
        im = R.cover_plate(im, plate, shade=0.95)
    im.save(P(out), quality=95)

prep_photo("front.jpg", "front_mcs.jpg", plate=[(892, 880), (1356, 884), (1352, 1124), (896, 1121)])
prep_photo("dash_night.jpg", "dash_night_safe.jpg", blur=[(920, 512, 1012, 552)])        # 名前
prep_photo("nav_map.jpg", "nav_map_safe.jpg", blur=[(810, 668, 1110, 722)])               # 住所


# ---------------------------------------------------------------- オーバーレイ
def hook_overlay(lines=("車のナビで", "ネット動画が観れる！？")):
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    lay.alpha_composite(Image.new("RGBA", (R.W, 620), (0, 0, 0, 150)), (0, 1060))
    R.pill(lay, R.W // 2, 1110, "RAV4 × Fire TV", R.font("xbold", 44), ph=78)
    y = 1235
    for t, col in zip(lines, (R.WHITE, R.YELLOW)):
        f = R.font("black", 108)
        w, h, _, _ = R.tsize(t, f)
        if w > 1000:
            f = R.font("black", int(108 * 1000 / w)); w, h, _, _ = R.tsize(t, f)
        R.draw_text(lay, ((R.W - w) // 2, y), t, f, fill=col, stroke=3, stroke_fill=(40, 40, 40))
        y += h + 40
    return lay


def with_note(lay, note="※動画は停車中に楽しみましょう"):
    f = R.font("bold", 34)
    w, h, _, _ = R.tsize(note, f)
    R.draw_text(lay, ((R.W - w) // 2, 1600), note, f, fill=(235, 235, 235))
    return lay


def endcard_cta():
    lay = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    y = 1440
    for t in CTA:
        f = R.font("bold", 42)
        w, h, _, _ = R.tsize(t, f)
        R.draw_text(lay, ((R.W - w) // 2, y), t, f, fill=(230, 230, 230), shadow=False)
        y += h + 22
    return lay


def end_scene(dur):
    return dict(label="end", dur=dur, zoom=(1.0, 1.0), anim="static", watermark=False,
                plate=Image.open(os.path.join(ASSETS, "mcs_endcard_reel_1080x1920.png")).convert("RGB"),
                overlay=endcard_cta())


def title_scene(dur):
    return dict(label="title", dur=dur, zoom=(1.0, 1.06), anim="static",
                plate=R.photo_plate(P("front_mcs.jpg"), fx=0.5, fy=0.5),
                overlay=R.title_overlay("TOYOTA RAV4", ["RAV4に", "Fire TV Stick", "付けてみた"],
                                        "ナビで動画が観られる！"))


# ---------------------------------------------------------------- 動画クリップ (使う区間 / 隠す場所)
def clip_playing(t0, dur):     # ナビで再生中
    return R.VideoClip(P("v_IMG_8199.mov"), t0, dur, mode="fit", fx=0.34, fy=0.42)

def clip_remove(dur):          # ナビ取り外し (画面の下はモザイク)
    return R.VideoClip(P("v_IMG_8192.mp4"), 4.5, dur, mode="fill", blur_boxes=[(0, 1050, 300, 1280)])

def clip_source(dur):          # ソース切替で HDMI を選ぶ
    return R.VideoClip(P("v_IMG_8193.mov"), 0.3, dur, mode="fit", fx=0.39, fy=0.42)

def clip_setup(dur):           # リモコンで初期設定 (QR はモザイク)
    return R.VideoClip(P("v_IMG_8197.mp4"), 8.0, dur, mode="fit", fx=0.5, fy=0.42,
                       blur_boxes=[(770, 0, 990, 175)])

def clip_refit(dur):           # ナビを元に戻す (画面はモザイク)
    return R.VideoClip(P("v_IMG_8194.mov"), 0.0, dur, mode="fill", blur_boxes=[(0, 980, 540, 1920)])


def scenes_post():
    return [
        dict(label="hook", dur=2.0, anim="static", zoom=(1.55, 1.6), video=clip_playing(1.0, 2.0), overlay=hook_overlay()),
        title_scene(2.5),
        dict(label="box", dur=2.5, zoom=(1.06, 1.0),
             plate=R.photo_plate(P("box_car.jpg"), fx=0.5, fy=0.45),
             overlay=R.caption_overlay("使うのはこれ", "Amazon Fire TV Stick 4K Select", y=1260)),
        dict(label="before", dur=2.0, zoom=(1.0, 1.06),
             plate=R.photo_plate(P("nav_map_safe.jpg"), mode="fit", fy=0.42),
             overlay=R.caption_overlay("ナビは KENWOOD", "HDMI入力付きなのでつなげます", y=1260,
                                       tag="BEFORE", tag_color=(95, 95, 100))),
        dict(label="remove", dur=2.5, zoom=(1.0, 1.05), video=clip_remove(2.5),
             overlay=R.caption_overlay("ナビを一度取り外して", "裏側の配線にアクセス", y=1260)),
        dict(label="hdmi", dur=2.5, zoom=(1.0, 1.1),
             plate=R.photo_plate(P("hdmi_back.jpg"), mode="fit", fy=0.42),
             overlay=R.caption_overlay("HDMI IN に接続", "ナビ裏のHDMI入力へ", y=1260)),
        dict(label="wiring", dur=2.0, zoom=(1.0, 1.06),
             plate=R.photo_plate(P("nav_out.jpg"), mode="fit", fy=0.42),
             overlay=R.caption_overlay("配線をまとめて", "見えない場所にすっきり", y=1260)),
        dict(label="refit", dur=2.0, zoom=(1.0, 1.05), video=clip_refit(2.0),
             overlay=R.caption_overlay("ナビを元どおりに固定", "ガタつかないようしっかり", y=1260)),
        dict(label="source", dur=2.5, zoom=(1.45, 1.5), video=clip_source(2.5),
             overlay=R.caption_overlay("ソースを HDMI に切替", "", y=1260)),
        dict(label="boot", dur=2.0, zoom=(1.0, 1.08),
             plate=R.photo_plate(P("firetv_boot.jpg"), fx=0.5, fy=0.35),
             overlay=R.caption_overlay(["Fire TV 起動！"], "", y=1260)),
        dict(label="setup", dur=2.5, zoom=(1.45, 1.5), video=clip_setup(2.5),
             overlay=R.caption_overlay("リモコンで初期設定", "あとはいつものFire TVと同じ", y=1260)),
        dict(label="after", dur=3.0, zoom=(1.5, 1.6), video=clip_playing(2.5, 3.0),
             overlay=with_note(R.caption_overlay(["完成！"], "ナビでネット動画が楽しめます", y=1260, tag="AFTER"))),
        end_scene(3.5),
    ]


def scenes_short():
    return [
        dict(label="hook", dur=1.5, anim="static", zoom=(1.55, 1.6), video=clip_playing(1.0, 1.5), overlay=hook_overlay()),
        title_scene(2.0),
        dict(label="box", dur=1.5, zoom=(1.06, 1.0),
             plate=R.photo_plate(P("box_car.jpg"), fx=0.5, fy=0.45),
             overlay=R.caption_overlay("Fire TV Stick を", "ナビにつなぎます", y=1260)),
        dict(label="hdmi", dur=1.5, zoom=(1.0, 1.1),
             plate=R.photo_plate(P("hdmi_back.jpg"), mode="fit", fy=0.42),
             overlay=R.caption_overlay("裏のHDMI INに接続", "", y=1260)),
        dict(label="source", dur=1.5, zoom=(1.45, 1.5), video=clip_source(1.5),
             overlay=R.caption_overlay("HDMIに切り替えて", "", y=1260)),
        dict(label="boot", dur=1.5, zoom=(1.0, 1.08),
             plate=R.photo_plate(P("firetv_boot.jpg"), fx=0.5, fy=0.35),
             overlay=R.caption_overlay(["起動！"], "", y=1260)),
        dict(label="after", dur=2.5, zoom=(1.5, 1.6), video=clip_playing(2.5, 2.5),
             overlay=with_note(R.caption_overlay(["完成！"], "ナビで動画が観られる", y=1260, tag="AFTER"))),
        end_scene(3.0),
    ]


CAPTION = """RAV4のナビに Amazon Fire TV Stick を付けてみました📺

ナビ（KENWOOD）裏の HDMI 入力につないで、ソースを HDMI に切り替えるだけ。
いつものテレビと同じように、ナビの画面でネット動画が楽しめます。
※走行中の視聴は危険なので、動画は停車中に楽しみましょう。

ナビ・電装品の取付やってます、気軽にDMください。
大阪で出張取付もします。ご予約・ご相談はプロフィールのリンクから。

#RAV4 #rav4カスタム #FireTVStick #ファイヤースティック #カーナビ #ケンウッド #HDMI #車内エンタメ #電装品取付 #カスタム #大阪 #出張整備 #出張取付 #mackyscarshop #MobilityCareService
"""


def build(kind, preview=False):
    scenes = scenes_post() if kind == "post" else scenes_short()
    name = f"rav4_firestick_{kind}"
    if preview:
        pdir = os.path.join(HERE, "_preview", kind); os.makedirs(pdir, exist_ok=True)
        for i, s in enumerate(scenes):
            im = (s["video"].frame(int(s["dur"] * R.FPS * 0.6), int(s["dur"] * R.FPS)) if "video" in s
                  else s["plate"].resize((R.W, R.H))).convert("RGBA")
            if s.get("watermark", True):
                im.alpha_composite(LOGO, (R.W - LOGO.width - 40, 150))
            im.alpha_composite(s["overlay"])
            im.convert("RGB").resize((360, 640)).save(os.path.join(pdir, f"{i:02d}.jpg"))
        return pdir
    t_after = sum(s["dur"] for s in scenes[:-2])
    return R.render(scenes, os.path.join(HERE, kind), name=name, watermark=LOGO,
                    bgm_cfg=dict(drop=scenes[0]["dur"], hits=[t_after],
                                 outro=t_after + scenes[-2]["dur"], seed=71 if kind == "post" else 73))


if __name__ == "__main__":
    kinds = [a for a in sys.argv[1:] if a in ("post", "short")] or ["post", "short"]
    # 表紙 (Sクラス形式) とキャプション
    t = title_scene(2.5)
    cov = t["plate"].resize((R.W, R.H), Image.LANCZOS).convert("RGBA")
    cov.alpha_composite(LOGO, (R.W - LOGO.width - 40, 150)); cov.alpha_composite(t["overlay"])
    cov.convert("RGB").save(os.path.join(HERE, "cover.jpg"), quality=95)
    with open(os.path.join(HERE, "caption.txt"), "w", encoding="utf-8") as f:
        f.write(CAPTION)
    for k in kinds:
        print("wrote", build(k, "--preview" in sys.argv))
