#!/usr/bin/env python3
"""BMW 840i — ドラレコ前後 & レーダー探知機取付 シネマティック リール (約29秒)

アウディQ3 と同じシネマ風。英字見出しは Cinzel (横15%ワイド)、文字は大きめ。
python3 build.py            → bmw840i_dashcam_radar.mp4 + premiere_layers/ (Premiere 用)
python3 build.py --preview  → 各カットの確認用静止画 (_preview/)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import cine as C
from cine import Text, Line, Chapter, Pill
from bgm_cine import make_cine

P = lambda n: os.path.join(HERE, "src", n)
NAME = "bmw840i_dashcam_radar"

# ---------------------------------------------------------------- ショット (BPM100: 0.6秒単位)
shots = [
    C.VideoShot(P("exterior.mov"), 0.0, 2.4, crop=(0, 0, 1080, 1920), workdir=HERE, label="emblem",
                z0=1.0, z1=1.04, win_y=0),
    C.VideoShot(P("exterior.mov"), 3.4, 2.4, crop=(0, 0, 1080, 1920), workdir=HERE, label="headlight",
                z0=1.0, z1=1.04, win_y=0),
    C.PhotoShot(P("box.jpg"), 1.8, c0=(0.45, 0.42), c1=(0.47, 0.40), z0=1.12, z1=1.0, label="device"),
    C.PhotoShot(P("box.jpg"), 1.8, c0=(0.55, 0.85), c1=(0.55, 0.85), z0=1.15, z1=1.28, label="rearcam_box"),
    C.VideoShot(P("before.mov"), 0.0, 1.8, crop=(340, 0, 1300, 1080), workdir=HERE, label="before",
                z0=1.0, z1=1.05, win_y=300),
    C.PhotoShot(P("dash_open.jpg"), 1.8, c0=(0.62, 0.45), c1=(0.70, 0.55), z0=1.05, z1=1.15, label="wiring"),
    C.PhotoShot(P("fuse_card.png"), 1.8, c0=(0.5, 0.35), c1=(0.5, 0.35), z0=1.0, z1=1.05, label="power"),
    C.PhotoShot(P("frontcam.jpg"), 1.8, c0=(0.45, 0.30), c1=(0.42, 0.32), z0=1.0, z1=1.12, label="frontcam"),
    C.PhotoShot(P("rearcam.jpg"), 1.8, c0=(0.55, 0.45), c1=(0.71, 0.51), z0=1.0, z1=1.6, label="rearcam",
                blur=[(1780, 540, 1990, 720)]),
    C.VideoShot(P("liveview.mov"), 5.6, 3.6, crop=(655, 0, 1615, 1080), workdir=HERE, label="liveview",
                z0=1.0, z1=1.07, win_y=300),
    C.PhotoShot(P("screen.jpg"), 1.8, c0=(0.48, 0.47), c1=(0.48, 0.47), z0=1.0, z1=1.06, label="ready"),
    C.PhotoShot(P("finish.jpg"), 2.4, c0=(0.55, 0.42), c1=(0.58, 0.45), z0=1.0, z1=1.08, label="finish"),
    C.CardShot(3.0, P("finish.jpg"), label="end", dim=0.16),
]

T, t = [], 0.0
for s in shots:
    T.append(round(t, 3)); t += s.dur
TOTAL = t
Y1, Y2 = 1330, 1435

elements = [
    # 1. オープニング
    Text("MACKY'S CAR SHOP  PRESENTS", "mont-m", 24, 1285, 0.35, T[1] - 0.05, track0=0.9, track1=0.55, alpha=0.85, rise=12),
    Text("BMW 840i", "mont-xl", 150, 1325, 0.6, T[1] - 0.05, track0=0.6, track1=0.22, dur_in=1.1),
    Line(1535, 130, 1.1, T[1] - 0.05),
    # 2. タイトル
    Text("DASHCAM & RADAR", "mont-l", 70, Y1, T[1] + 0.2, T[2] - 0.05, track0=0.5, track1=0.2, dur_in=0.9),
    Text("ドラレコ前後・レーダー探知機 取付", "jp-l", 42, Y2 + 10, T[1] + 0.5, T[2] - 0.05, track0=0.4, track1=0.2),
    # 3-4. デバイス
    Chapter("01", "DEVICE", T[2] + 0.1, T[4] - 0.05),
    Text("Yupiteru", "mont-m", 30, 1530, T[2] + 0.15, T[3] - 0.05, track0=0.5, track1=0.3, alpha=0.85),
    Text("SUPER CAT Z850DR", "mont-l", 66, 1580, T[2] + 0.3, T[3] - 0.05, track0=0.4, track1=0.12),
    Text("+ REAR CAMERA", "mont-l", 52, Y1 + 90, T[3] + 0.08, T[4] - 0.05, track0=0.5, track1=0.24, dur_in=0.5),
    Text("レーダー＋ドラレコ一体型、後方もカメラで記録", "jp-l", 34, Y2 + 100, T[3] + 0.2, T[4] - 0.05, track0=0.3, track1=0.12, dur_in=0.5),
    # 5. BEFORE
    Chapter("02", "BEFORE", T[4] + 0.1, T[5] - 0.05),
    Text("純正の美しさは、そのままに。", "jp-l", 52, Y1 + 30, T[4] + 0.25, T[5] - 0.05, track0=0.35, track1=0.12),
    # 6-9. INSTALL
    Chapter("03", "INSTALL", T[5] + 0.1, T[9] - 0.05),
    Text("HIDDEN WIRING", "mont-l", 40, Y1, T[5] + 0.15, T[6] - 0.05, track0=0.6, track1=0.35, alpha=0.85),
    Text("内装を外して、配線は見えない場所へ。", "jp-l", 44, Y2 - 30, T[5] + 0.35, T[6] - 0.05, track0=0.3, track1=0.1),
    Text("POWER SOURCE", "mont-l", 40, Y1, T[6] + 0.15, T[7] - 0.05, track0=0.6, track1=0.35, alpha=0.85),
    Text("ヒューズ配置を確認して電源を確保。", "jp-l", 44, Y2 - 30, T[6] + 0.35, T[7] - 0.05, track0=0.3, track1=0.1),
    Text("FRONT CAMERA", "mont-l", 40, Y1, T[7] + 0.15, T[8] - 0.05, track0=0.6, track1=0.35, alpha=0.85),
    Text("前方カメラはミラーの裏にすっきり。", "jp-l", 44, Y2 - 30, T[7] + 0.35, T[8] - 0.05, track0=0.3, track1=0.1),
    Text("REAR CAMERA", "mont-l", 40, Y1, T[8] + 0.15, T[9] - 0.05, track0=0.6, track1=0.35, alpha=0.85),
    Text("リアガラスに後方カメラ。", "jp-l", 48, Y2 - 30, T[8] + 0.35, T[9] - 0.05, track0=0.3, track1=0.1),
    # 10. LIVE VIEW
    Chapter("04", "POWER ON", T[9] + 0.1, T[10] - 0.05),
    Text("LIVE VIEW", "mont-xl", 124, Y1 - 40, T[9] + 0.15, T[10] - 0.05, track0=0.75, track1=0.24, dur_in=0.9, glow=True),
    Text("前方カメラの映像をその場で確認", "jp-l", 42, Y2 + 30, T[9] + 0.5, T[10] - 0.05, track0=0.5, track1=0.3),
    # 11. READY
    Text("READY TO DRIVE", "mont-l", 66, Y1, T[10] + 0.15, T[11] - 0.05, track0=0.45, track1=0.18),
    Text("走り出す準備、完了。", "jp-l", 44, Y2 + 10, T[10] + 0.4, T[11] - 0.05, track0=0.35, track1=0.15),
    # 12. FINISH
    Chapter("05", "FINISH", T[11] + 0.1, T[12] - 0.05),
    Text("INSTALLED", "mont-xl", 124, Y1 - 50, T[11] + 0.2, T[12] - 0.05, track0=0.7, track1=0.24, dur_in=1.0),
    Line(Y2 + 5, 120, T[11] + 0.6, T[12] - 0.05),
    Text("ミラー周りに、スマートに。", "jp-l", 46, Y2 + 40, T[11] + 0.5, T[12] - 0.05, track0=0.35, track1=0.15),
    # 13. エンドカード
    Text(C.SHOP, "mont-l", 78, 740, T[12] + 0.3, TOTAL + 1, track0=0.4, track1=0.08, shadow=False, dur_in=1.1, dur_out=0),
    Line(870, 90, T[12] + 0.7, TOTAL + 1),
    Text("ご予約・ご相談は", "jp-l", 40, 960, T[12] + 0.9, TOTAL + 1, track0=0.4, track1=0.25, shadow=False, dur_out=0),
    Pill("プロフィールのリンクから", 1050, T[12] + 1.1, TOTAL + 1),
    Text("対応エリア：大阪府全域", "jp-l", 34, 1210, T[12] + 1.3, TOTAL + 1, track0=0.4, track1=0.2, alpha=0.8, shadow=False, dur_out=0),
    Text("BMW 840i   /   YUPITERU SUPER CAT Z850DR", "mont-m", 20, 1500, T[12] + 1.5, TOTAL + 1,
         track0=0.6, track1=0.4, alpha=0.5, shadow=False, dur_out=0),
]

flashes = [(T[1], 0.3, 0.85), (T[9], 0.25, 0.45), (T[11], 0.2, 0.3)]
glows = [(T[9], 0.9)]


# ---------------------------------------------------------------- アウディで決めたスタイル: Cinzel + 文字大きめ
def use_cinzel():
    for e in elements:
        if isinstance(e, Text) and e.fname.startswith("mont") and "/" not in e.text:
            e.set_font("cinzel", size=int(e.size * 0.85), sx=1.15)
            e.track0 *= 0.75
            e.track1 *= 0.75


def enlarge():
    C.BRAND_SIZE = 27
    for i, e in enumerate(elements):
        if isinstance(e, Chapter):
            it = e.items
            elements[i] = Chapter(it[0].text, it[2].text, it[0].t_in, it[0].t_out, k=1.25)
        elif isinstance(e, Pill):
            e.size = 50; e.f = C.font(e.fname, 50)
        elif isinstance(e, Text):
            if e.fname.startswith("jp"):
                k = 1.2 if e.size < 48 else 1.12
            elif e.size >= 90:
                k = 1.08
            elif e.size >= 50:
                k = 1.15
            else:
                k = 1.28
            e.set_font(e.fname, size=int(round(e.size * k)))
            while True:
                tw = C.text_width(e.text, e.f, e.track1 * e.size) * e.sx
                if tw <= 940 or e.size < 20: break
                e.set_font(e.fname, size=e.size - 2)
    texts = [e for e in elements if isinstance(e, Text)]
    for lo in texts:
        for hi in texts:
            if hi is lo or not (hi.t_in < lo.t_out and lo.t_in < hi.t_out) or hi.y >= lo.y:
                continue
            hb = hi.y + hi.f.getbbox(hi.text)[3]
            lt = lo.y + lo.f.getbbox(lo.text)[1]
            gap = 22 if hi.size < 40 else 30
            if lt < hb + gap:
                lo.y += (hb + gap) - lt


def preview():
    from PIL import Image
    pdir = os.path.join(HERE, "_preview"); os.makedirs(pdir, exist_ok=True)
    vig, grad = C.vignette(), C.gradients()
    for i, s in enumerate(shots):
        n = int(round(s.dur * C.FPS)); k = int(n * 0.72)
        img = s.frame(k, n).convert("RGBA")
        img.alpha_composite(getattr(s, "grad", None) or grad); img.alpha_composite(vig)
        lay = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
        for e in elements: e.render(lay, T[i] + k / C.FPS)
        img.alpha_composite(lay)
        img.convert("RGB").resize((360, 640)).save(os.path.join(pdir, f"{i:02d}.jpg"))
    print("preview done")


def main():
    media = os.path.join(HERE, "media"); os.makedirs(media, exist_ok=True)
    wav = os.path.join(media, "bgm.wav")
    make_cine(wav, TOTAL, cuts=T[1:], impacts=[T[9]], drop=T[1], break_at=T[5],
              rebuild=T[9], outro=T[12], seed=17)
    out = C.render_layers(shots, elements, HERE, NAME, flashes=flashes, glows=glows,
                          xfade={12: 10}, bgm=wav, brand_from=T[3], brand_to=T[12],
                          seq_name="BMW840i_ドラレコ前後_レーダー取付")
    print("wrote", out)


if __name__ == "__main__":
    use_cinzel(); enlarge()
    preview() if "--preview" in sys.argv else main()
