#!/usr/bin/env python3
"""Audi Q3 S line — レーダー探知機取付 シネマティック リール (約25秒)

python3 build.py            → audi_q3_radar.mp4 / .xml / media/
python3 build.py --preview  → 主要フレームだけ書き出して確認 (_preview/)
"""
import os, sys, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "macky_reel"))
import cine as C
from cine import Text, Line, Chapter, Pill
from bgm_cine import make_cine

P = lambda n: os.path.join(HERE, "src", n)
NAME = "audi_q3_radar"

# ---------------------------------------------------------------- ショット (BPM100: 1拍0.6秒にカットを合わせる)
shots = [
    C.PhotoShot(P("rings.jpg"), 2.4, c0=(0.52, 0.55), c1=(0.52, 0.55), z0=1.22, z1=1.0, label="rings",
                grade_kw=dict(contrast=1.18, sat=0.85)),
    C.PhotoShot(P("front.jpg"), 2.4, c0=(0.45, 0.30), c1=(0.42, 0.62), z0=1.18, z1=1.05, label="front",
                sweep=(0.35, 1.3, -28, 230, 0.5)),
    C.PhotoShot(P("box_sline.jpg"), 1.8, c0=(0.5, 0.40), c1=(0.5, 0.40), z0=1.10, z1=1.0, label="device"),
    C.PhotoShot(P("box_wheel.jpg"), 1.2, c0=(0.5, 0.45), c1=(0.5, 0.5), z0=1.0, z1=1.12, label="device2"),
    C.PhotoShot(P("before.jpg"), 1.8, c0=(0.30, 0.38), c1=(0.55, 0.55), z0=1.12, z1=1.0, label="before"),
    C.PhotoShot(P("work_mirror.jpg"), 1.8, c0=(0.45, 0.55), c1=(0.55, 0.45), z0=1.02, z1=1.16, label="wiring"),
    C.PhotoShot(P("work_pillar.jpg"), 1.8, c0=(0.45, 0.38), c1=(0.45, 0.62), z0=1.12, z1=1.12, label="pillar"),
    C.VideoShot(P("poweron.mov"), 4.7, 4.8, crop=(644, 0, 1604, 1080), workdir=HERE, label="poweron",
                z0=1.0, z1=1.07, win_y=300),
    C.PhotoShot(P("screen.jpg"), 1.8, c0=(0.49, 0.47), c1=(0.49, 0.47), z0=1.0, z1=1.05, label="ready"),
    C.PhotoShot(P("after.jpg"), 2.4, c0=(0.60, 0.42), c1=(0.63, 0.46), z0=1.0, z1=1.08, label="finish"),
    C.CardShot(3.0, P("after.jpg"), label="end", dim=0.16),
]

# 白いボディのカットは上部グラデーションなし (濃色テロップを載せる)
shots[2].grad = C.gradients(top=0.0, bottom=0.55)
shots[5].grad = shots[6].grad = C.gradients(bottom=1.0, bot_h=1150)

# 各カットの開始時刻
T = []
t = 0.0
for s in shots:
    T.append(round(t, 3)); t += s.dur
TOTAL = t
LOGO_ON = T[7] + (7.7 - 4.7)      # 動画内でロゴがオレンジに点灯する瞬間 (=16.2s)

Y1, Y2 = 1330, 1435   # テロップの基準行 (リールUIに隠れない高さ)

elements = [
    # 1. オープニング
    Text("MACKY'S CAR SHOP  PRESENTS", "mont-m", 24, 1285, 0.35, T[1] - 0.05, track0=0.9, track1=0.55, alpha=0.85, rise=12),
    Text("AUDI Q3", "mont-xl", 150, 1325, 0.6, T[1] - 0.05, track0=0.42, track1=0.22, dur_in=1.1),
    Line(1535, 130, 1.1, T[1] - 0.05),
    # 2. タイトル
    Text("RADAR DETECTOR", "mont-l", 70, Y1, T[1] + 0.2, T[2] - 0.05, track0=0.5, track1=0.2, dur_in=0.9),
    Text("レーダー探知機 取付", "jp-l", 46, Y2 + 10, T[1] + 0.5, T[2] - 0.05, track0=0.5, track1=0.25),
    # 3-4. デバイス
    Text("Yupiteru", "mont-m", 30, 250, T[2] + 0.15, T[3] - 0.05, track0=0.5, track1=0.3,
         color=(40, 42, 48), shadow=False),
    Text("SUPER CAT ZK3200", "mont-l", 66, 300, T[2] + 0.3, T[3] - 0.05, track0=0.4, track1=0.12,
         color=(28, 30, 36), shadow=False),
    Line(410, 90, T[2] + 0.6, T[3] - 0.05),
    Chapter("01", "DEVICE", T[3] + 0.05, T[4] - 0.05),
    Text("LASER × RADAR × GPS", "mont-l", 52, 1150, T[3] + 0.08, T[4] - 0.05, track0=0.5, track1=0.24, dur_in=0.5),
    Text("レーザー・レーダー・GPS 対応", "jp-l", 36, 1245, T[3] + 0.2, T[4] - 0.05, track0=0.4, track1=0.2, dur_in=0.5),
    # 5. BEFORE
    Chapter("02", "BEFORE", T[4] + 0.1, T[5] - 0.05),
    Text("純正の美しさは、そのままに。", "jp-l", 52, Y1 + 30, T[4] + 0.25, T[5] - 0.05, track0=0.35, track1=0.12),
    # 6-7. INSTALL
    Chapter("03", "INSTALL", T[5] + 0.1, T[7] - 0.05),
    Text("HIDDEN WIRING", "mont-l", 40, Y1, T[5] + 0.15, T[6] - 0.05, track0=0.6, track1=0.35, alpha=0.85),
    Text("配線は、すべて見えない場所へ。", "jp-l", 48, Y2 - 30, T[5] + 0.35, T[6] - 0.05, track0=0.3, track1=0.1),
    Text("A-PILLAR ROUTING", "mont-l", 40, Y1, T[6] + 0.15, T[7] - 0.05, track0=0.6, track1=0.35, alpha=0.85),
    Text("Aピラーの内側を通して、美しく。", "jp-l", 48, Y2 - 30, T[6] + 0.35, T[7] - 0.05, track0=0.3, track1=0.1),
    # 8. POWER ON
    Chapter("04", "POWER ON", T[7] + 0.1, T[8] - 0.05),
    Text("STARTING UP", "mont-m", 26, Y1 + 20, T[7] + 0.4, LOGO_ON - 0.1, track0=1.0, track1=0.7, alpha=0.75, dur_out=0.25),
    Text("POWER ON", "mont-xl", 124, Y1 - 40, LOGO_ON + 0.05, T[8] - 0.05, track0=0.45, track1=0.24, dur_in=0.9, glow=True),
    Text("起動確認", "jp-l", 42, Y2 + 30, LOGO_ON + 0.35, T[8] - 0.05, track0=0.6, track1=0.4),
    # 9. READY
    Text("READY TO DRIVE", "mont-l", 66, Y1, T[8] + 0.15, T[9] - 0.05, track0=0.45, track1=0.18),
    Text("走り出す準備、完了。", "jp-l", 44, Y2 + 10, T[8] + 0.4, T[9] - 0.05, track0=0.35, track1=0.15),
    # 10. FINISH
    Chapter("05", "FINISH", T[9] + 0.1, T[10] - 0.05),
    Text("INSTALLED", "mont-xl", 124, Y1 - 50, T[9] + 0.2, T[10] - 0.05, track0=0.42, track1=0.24, dur_in=1.0),
    Line(Y2 + 5, 120, T[9] + 0.6, T[10] - 0.05),
    Text("ミラー横に、スマートに。", "jp-l", 46, Y2 + 40, T[9] + 0.5, T[10] - 0.05, track0=0.35, track1=0.15),
    # 11. エンドカード
    Text(C.SHOP, "mont-l", 78, 740, T[10] + 0.3, TOTAL + 1, track0=0.4, track1=0.08, shadow=False, dur_in=1.1, dur_out=0),
    Line(870, 90, T[10] + 0.7, TOTAL + 1),
    Text("ご予約・ご相談は", "jp-l", 40, 960, T[10] + 0.9, TOTAL + 1, track0=0.4, track1=0.25, shadow=False, dur_out=0),
    Pill("プロフィールのリンクから", 1050, T[10] + 1.1, TOTAL + 1),
    Text("対応エリア：大阪府全域", "jp-l", 34, 1210, T[10] + 1.3, TOTAL + 1, track0=0.4, track1=0.2, alpha=0.8, shadow=False, dur_out=0),
    Text("AUDI Q3   /   YUPITERU SUPER CAT ZK3200", "mont-m", 20, 1500, T[10] + 1.5, TOTAL + 1,
         track0=0.6, track1=0.4, alpha=0.5, shadow=False, dur_out=0),
]

flashes = [(T[1], 0.3, 0.85), (LOGO_ON, 0.25, 0.45), (T[9], 0.2, 0.3)]
glows = [(LOGO_ON, 0.9)]


def preview():
    """主要フレームだけ書き出して確認"""
    from PIL import Image
    pdir = os.path.join(HERE, "_preview"); os.makedirs(pdir, exist_ok=True)
    vig, grad = C.vignette(), C.gradients()
    for i, s in enumerate(shots):
        n = int(round(s.dur * C.FPS))
        k = int(n * 0.72)
        tt = T[i] + k / C.FPS
        img = s.frame(k, n).convert("RGBA")
        img.alpha_composite(grad); img.alpha_composite(vig)
        lay = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
        for e in elements: e.render(lay, tt)
        img.alpha_composite(lay)
        img.convert("RGB").resize((360, 640)).save(os.path.join(pdir, f"{i:02d}.jpg"))
    print("preview done")


def main():
    media = os.path.join(HERE, "media"); os.makedirs(media, exist_ok=True)
    # Premiere 用素材: 背景プレート / 動画クリップ / テロップ PNG
    from PIL import Image
    v1, v2 = [], []
    for i, s in enumerate(shots):
        n = int(round(s.dur * C.FPS)); st = int(round(T[i] * C.FPS))
        if isinstance(s, C.VideoShot):
            tmp = os.path.join(HERE, "_clip"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
            for k in range(n):
                s.frame(k, n).save(os.path.join(tmp, f"{k:04d}.jpg"), quality=94)
            fn = f"clip_{i+1:02d}_{s.label}.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(C.FPS), "-i",
                            os.path.join(tmp, "%04d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                            "-crf", "16", os.path.join(media, fn)], check=True)
            shutil.rmtree(tmp)
        else:
            fn = f"plate_{i+1:02d}_{s.label}.png"
            s.plate().save(os.path.join(media, fn))
        v1.append((fn, st, n))
        lay = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
        for e in elements: e.render(lay, T[i] + s.dur - 0.1)
        tn = f"telop_{i+1:02d}_{s.label}.png"
        lay.save(os.path.join(media, tn))
        v2.append((tn, st, n))

    cuts = T[1:]
    wav = os.path.join(media, "bgm.wav")
    make_cine(wav, TOTAL, cuts=cuts, impacts=[LOGO_ON], drop=T[1], break_at=T[7],
              rebuild=LOGO_ON, outro=T[10])
    out, _, total = C.render(shots, elements, HERE, NAME, flashes=flashes, glows=glows,
                             xfade={10: 10}, bgm=wav, brand_from=T[3], brand_to=T[10])
    C.write_xml(os.path.join(HERE, f"{NAME}.xml"), "AudiQ3_レーダー探知機取付", total, v1, v2, "bgm.wav")
    print("wrote", out)




# ---------------------------------------------------------------- 英字テロップ抜き版 (Premiere で Aviano 等を当てる用)
def _srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def main_no_english():
    """英字の見出しテロップ (Montserrat の Text) だけを外して書き出し、
    外したテロップを SRT 2本 + 設定ガイドとして出力する。
    チャプター表記・右上の店名・エンドカード最下部のクレジットは残す。"""
    keep, removed = [], []
    for e in elements:
        if isinstance(e, Text) and e.fname.startswith("mont") and "/" not in e.text:
            removed.append(e)
        else:
            keep.append(e)
    removed.sort(key=lambda e: e.t_in)
    # 同時に出る小さい行 (サイズ32以下) は別トラック
    main_t = [e for e in removed if e.size > 32]
    sub_t = [e for e in removed if e.size <= 32]
    outdir = os.path.join(HERE, "premiere_aviano"); os.makedirs(outdir, exist_ok=True)
    for name, lst in (("english_titles_main.srt", main_t), ("english_titles_small.srt", sub_t)):
        with open(os.path.join(outdir, name), "w", encoding="utf-8") as f:
            for i, e in enumerate(lst, 1):
                t1 = min(e.t_out, TOTAL)
                f.write(f"{i}\n{_srt_time(e.t_in)} --> {_srt_time(t1)}\n{e.text}\n\n")
    rows = []
    for e in removed:
        col = "白" if e.color == C.WHITE else "濃いグレー #1C1E24（白いボディの上）"
        rows.append(f"| {_srt_time(e.t_in)[3:8].replace(',', '.')} | {e.text} | "
                    f"{'メイン' if e.size > 32 else '小'} | {e.size}px | {e.y}px | {int(e.track1*1000)} | {col} |")
    with open(os.path.join(outdir, "rows.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(rows))
    wav = os.path.join(HERE, "media", "bgm.wav")
    out, _, _ = C.render(shots, keep, HERE, NAME + "_noEN", flashes=flashes, glows=glows,
                         xfade={10: 10}, bgm=wav, brand_from=T[3], brand_to=T[10])
    os.replace(out, os.path.join(outdir, os.path.basename(out)))
    print("wrote", outdir)


# ---------------------------------------------------------------- 無料フォント版 (Aviano の代わりに Cinzel を横 15% 伸ばして使用)
def use_cinzel():
    for e in elements:
        if isinstance(e, Text) and e.fname.startswith("mont") and "/" not in e.text:
            e.set_font("cinzel", size=int(e.size * 0.85), sx=1.15)
            e.track0 *= 0.75
            e.track1 *= 0.75


def main_cinzel():
    use_cinzel()
    wav = os.path.join(HERE, "media", "bgm.wav")
    out, _, _ = C.render(shots, elements, HERE, NAME + "_cinzel", flashes=flashes, glows=glows,
                         xfade={10: 10}, bgm=wav, brand_from=T[3], brand_to=T[10])
    print("wrote", out)


# ---------------------------------------------------------------- 文字サイズ調整 (スマホで読みやすく、ただし大きすぎない)
def enlarge():
    """小さい文字ほど大きく、大見出しは控えめに拡大。横幅は 940px に収める。"""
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
                k = 1.08          # AUDI Q3 / POWER ON / INSTALLED は控えめ
            elif e.size >= 50:
                k = 1.15
            else:
                k = 1.28          # PRESENTS / Yupiteru / STARTING UP / クレジット等の小さい文字
            e.set_font(e.fname, size=int(round(e.size * k)))
            # 横幅チェック: 最終字間で 940px を超えたら縮める
            while True:
                tw = C.text_width(e.text, e.f, e.track1 * e.size) * e.sx
                if tw <= 940 or e.size < 20: break
                e.set_font(e.fname, size=e.size - 2)
    # 見出しと日本語が重ならないよう、同時に出る下の行を押し下げる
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


def main_layers():
    """文字を大きくした Cinzel 版を、Premiere 用レイヤー + 完成 MP4 で書き出す"""
    wav = os.path.join(HERE, "media", "bgm.wav")
    out = C.render_layers(shots, elements, HERE, NAME + "_big", flashes=flashes, glows=glows,
                          xfade={10: 10}, bgm=wav, brand_from=T[3], brand_to=T[10],
                          seq_name="AudiQ3_レーダー探知機取付_文字大")
    print("wrote", out)


if __name__ == "__main__":
    if "--big" in sys.argv: use_cinzel(); enlarge()
    if "--big" in sys.argv and "--preview" in sys.argv: preview()
    elif "--big" in sys.argv and "--layers" in sys.argv: main_layers()
    elif "--cinzel" in sys.argv and "--preview" in sys.argv: use_cinzel(); preview()
    elif "--cinzel" in sys.argv: main_cinzel()
    elif "--preview" in sys.argv: preview()
    elif "--no-english" in sys.argv: main_no_english()
    else: main()
