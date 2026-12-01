"""macky's car shop — シネマ風リール エンジン

- 縦型 1080x1920 / 30fps
- 写真: Ken Burns (ズーム + パン、イージング)、シネマグレーディング
- 動画: 任意区間を切り出し、ぼかし背景 + 中央ウィンドウ
- テロップ: 字間アニメーション (広→狭) + フェード + 浮き上がり、ライン描画
- 光のスイープ、白フラッシュ、グロー、ビネット、フィルムグレイン
"""
import os, math, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops

W, H, FPS = 1080, 1920, 30
LIB = os.path.dirname(os.path.abspath(__file__))
WHITE = (255, 255, 255)
ACCENT = (226, 20, 38)     # S line レッドに近い差し色 (ごく控えめに使う)
SHOP = "macky's car shop"
BRAND_SIZE = 22   # 右上の店名の文字サイズ

_fcache = {}
def font(name, size):
    """name: 'mont-xl' 'mont-l' 'mont-m' 'mont-sb' 'jp-l' 'jp-r' 'jp-m' 'jp-b'"""
    key = (name, size)
    if key not in _fcache:
        file = {"mont-xl": "Montserrat_200ExtraLight", "mont-l": "Montserrat_300Light",
                "mont-m": "Montserrat_500Medium", "mont-sb": "Montserrat_600SemiBold",
                "jp-l": "NotoSansJP_300Light", "jp-r": "NotoSansJP_400Regular",
                "jp-m": "NotoSansJP_500Medium", "jp-b": "NotoSansJP_700Bold",
                "cinzel": "Cinzel_400Regular"}[name]
        _fcache[key] = ImageFont.truetype(os.path.join(LIB, "fonts", file + ".ttf"), size)
    return _fcache[key]


def ease_out(p):
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3

def ease_io(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


# ------------------------------------------------------------------ テキスト
def text_width(text, f, tracking):
    w = 0.0
    for i, ch in enumerate(text):
        w += f.getlength(ch) + (tracking if i < len(text) - 1 else 0)
    return w

def draw_tracked(layer, x, y, text, f, tracking, fill):
    d = ImageDraw.Draw(layer)
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking


class Text:
    """アニメーション付きテキスト1行
    anchor: 'center' | 'left' | 'right'   y: ベースライン上端
    track0→track1: 字間 (フォントサイズ比) をアニメーション
    sx: 横方向の伸縮 (ワイドな書体を再現するため。1.0 = そのまま)"""
    def __init__(self, text, fname, size, y, t_in, t_out, x=W // 2, anchor="center",
                 track0=0.45, track1=0.18, color=WHITE, alpha=1.0, dur_in=0.7, dur_out=0.35,
                 rise=24, shadow=True, glow=False, sx=1.0):
        self.__dict__.update(locals()); del self.__dict__["self"]
        self.f = font(fname, size)

    def set_font(self, fname, size=None, sx=None):
        self.fname = fname
        if size: self.size = size
        if sx: self.sx = sx
        self.f = font(fname, self.size)

    def render(self, layer, t):
        if t < self.t_in or t > self.t_out:
            return
        pin = ease_out((t - self.t_in) / self.dur_in)
        pout = 1 - ease_io((t - (self.t_out - self.dur_out)) / self.dur_out) if self.dur_out else 1
        a = pin * pout * self.alpha
        if a <= 0.01:
            return
        tr = (self.track0 + (self.track1 - self.track0) * pin) * self.size
        tw = text_width(self.text, self.f, tr)
        # 文字の形 (マスク) を作り、必要なら横に伸ばす
        pad = 40
        mh = int(self.size * 1.6) + pad * 2
        m = Image.new("L", (int(tw) + pad * 2, mh), 0)
        draw_tracked(m, pad, pad, self.text, self.f, tr, 255)
        if self.sx != 1.0:
            m = m.resize((int(m.width * self.sx), mh), Image.LANCZOS)
        tw2 = m.width - pad * 2
        x = {"center": self.x - tw2 / 2, "left": self.x, "right": self.x - tw2}[self.anchor]
        y = self.y + (1 - pin) * self.rise
        ox, oy = int(round(x - pad)), int(round(y - pad))

        def put(mask, color, alpha, blur=0, dy=0):
            mm = mask.filter(ImageFilter.GaussianBlur(blur)) if blur else mask
            lay = Image.new("RGBA", m.size, color + (0,))
            lay.putalpha(mm.point(lambda v: int(v * alpha)))
            big = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            big.paste(lay, (ox, oy + dy))
            layer.alpha_composite(big)

        if self.shadow:
            put(m, (0, 0, 0), 0.67 * a, blur=10, dy=3)
        if self.glow:
            put(m, self.color, 0.8 * a, blur=18)
        put(m, self.color, a)


class Line:
    """中央から伸びる細いライン"""
    def __init__(self, y, width, t_in, t_out, x=W // 2, thick=3, color=ACCENT, dur_in=0.6,
                 anchor="center"):
        self.__dict__.update(locals()); del self.__dict__["self"]

    def render(self, layer, t):
        if t < self.t_in or t > self.t_out:
            return
        p = ease_out((t - self.t_in) / self.dur_in)
        a = 1 - ease_io((t - (self.t_out - 0.3)) / 0.3)
        w = self.width * p
        x0 = self.x - w / 2 if self.anchor == "center" else self.x
        ImageDraw.Draw(layer).rectangle((x0, self.y, x0 + w, self.y + self.thick),
                                        fill=self.color + (int(255 * a),))


class Chapter:
    """左上のチャプター表記  例: 02 ― BEFORE   (k: 大きさの倍率)"""
    def __init__(self, num, label, t_in, t_out, k=1.0):
        self.items = [
            Text(num, "mont-sb", int(30 * k), 150, t_in, t_out, x=64, anchor="left", track0=0.3, track1=0.12,
                 color=ACCENT, rise=10, dur_in=0.5),
            Line(150 + int(20 * k), int(46 * k), t_in + 0.1, t_out, x=64 + int(58 * k), thick=2, color=WHITE,
                 anchor="left", dur_in=0.5),
            Text(label, "mont-m", int(24 * k), 150 + int(5 * k), t_in + 0.1, t_out, x=64 + int(122 * k),
                 anchor="left", track0=0.6, track1=0.35, alpha=0.9, rise=10, dur_in=0.6),
        ]

    def render(self, layer, t):
        for it in self.items:
            it.render(layer, t)


class Pill:
    """細い白枠のピル (エンドカードの CTA 用)"""
    def __init__(self, text, y, t_in, t_out, fname="jp-r", size=44):
        self.__dict__.update(locals()); del self.__dict__["self"]
        self.f = font(fname, size)

    def render(self, layer, t):
        if t < self.t_in or t > self.t_out:
            return
        p = ease_out((t - self.t_in) / 0.8)
        tw = text_width(self.text, self.f, self.size * 0.12)
        bw, bh = tw + 120, self.size + 64
        x0 = (W - bw) / 2
        y = self.y + (1 - p) * 16
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(o)
        d.rounded_rectangle((x0, y, x0 + bw, y + bh), bh / 2, fill=ACCENT + (int(235 * p),))
        draw_tracked(o, x0 + 60, y + (bh - self.size) / 2 - self.size * 0.18, self.text, self.f,
                     self.size * 0.12, (255, 255, 255, int(255 * p)))
        layer.alpha_composite(o)


# ------------------------------------------------------------------ グレーディング
def grade(im, warm=0.0, contrast=1.12, sat=0.92, lift=8, crush=0.0):
    """シネマ風: コントラスト↑ / 彩度わずかに↓ / シャドウを少し青緑に / ハイライトを暖色に"""
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
    a = lum + (a - lum) * sat
    a = (a - 0.5) * contrast + 0.5
    sh = np.clip(1 - lum * 2, 0, 1)
    hi = np.clip(lum * 2 - 1, 0, 1)
    a += sh * np.array([-0.012, 0.004, 0.022]) + hi * np.array([0.02, 0.008, -0.012]) * (1 + warm)
    a = a * (1 - lift / 255) + lift / 255
    a = np.clip(a, 0, 1) ** (1 + crush)
    return Image.fromarray((a * 255).astype(np.uint8))


def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def pixelate(im, boxes):
    for b in boxes:
        reg = im.crop(b)
        s = reg.resize((max(1, reg.width // 26), max(1, reg.height // 26)))
        im.paste(s.resize(reg.size, Image.NEAREST), b)
    return im


# ------------------------------------------------------------------ ショット
class PhotoShot:
    """写真ショット
    c0,c1: 開始/終了の注目点 (0-1, 画像基準)   z0,z1: ズーム (1=画面いっぱいに最小限で収まる)"""
    def __init__(self, path, dur, c0=(0.5, 0.5), c1=(0.5, 0.5), z0=1.0, z1=1.08,
                 blur=(), label="shot", grade_kw=None, sweep=None, fit=False):
        self.__dict__.update(locals()); del self.__dict__["self"]
        im = pixelate(load(path), blur)
        im = grade(im, **(grade_kw or {}))
        self.src = im
        if fit:  # 横長写真を縦画面で見せたい場合: 中央帯 + ぼかし背景
            self.src = _fit_canvas(im)

    def frame(self, k, n):
        p = ease_io(k / max(1, n - 1)) * 0.65 + (k / max(1, n - 1)) * 0.35
        z = self.z0 + (self.z1 - self.z0) * p
        cx = self.c0[0] + (self.c1[0] - self.c0[0]) * p
        cy = self.c0[1] + (self.c1[1] - self.c0[1]) * p
        iw, ih = self.src.size
        base = max(W / iw, H / ih)           # 画面を覆う最小スケール
        s = base * z
        cw, ch = W / s, H / s
        x0 = min(max(cx * iw - cw / 2, 0), iw - cw)
        y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
        img = self.src.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)
        if self.sweep:
            img = light_sweep(img, k / FPS, *self.sweep)
        return img

    def plate(self):
        return self.frame(0, 2)


def _fit_canvas(im):
    """横長→縦: 背景にぼかし拡大、中央に横幅フィット"""
    BW = 1600
    r = BW / im.width
    fg = im.resize((BW, int(im.height * r)), Image.LANCZOS)
    BH = int(BW * H / W)
    bg = im.resize((int(im.width * BH / im.height), BH), Image.LANCZOS)
    bg = bg.crop(((bg.width - BW) // 2, 0, (bg.width - BW) // 2 + BW, BH))
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(50))).enhance(0.45)
    bg.paste(fg, (0, (BH - fg.height) // 2))
    return bg


class VideoShot:
    """動画ショット: src の [t0, t0+dur] を等速で。crop=(x0,y0,x1,y1) を中央ウィンドウに表示"""
    def __init__(self, path, t0, dur, crop, workdir, label="video", z0=1.0, z1=1.06, win_y=None):
        self.__dict__.update(locals()); del self.__dict__["self"]
        self.dir = os.path.join(workdir, "_vid_" + label)
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t0), "-i", path,
                        "-t", str(dur + 0.2), "-vf", f"fps={FPS}", "-q:v", "2",
                        os.path.join(self.dir, "%04d.jpg")], check=True)
        self.files = sorted(os.listdir(self.dir))

    def frame(self, k, n):
        f = self.files[min(k, len(self.files) - 1)]
        im = grade(Image.open(os.path.join(self.dir, f)).convert("RGB"), contrast=1.1, sat=0.95)
        # 背景: 全体をぼかして拡大
        bg = im.resize((int(im.width * H / im.height), H), Image.BILINEAR)
        bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H))
        bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(40))).enhance(0.35)
        # ウィンドウ: crop をゆっくり寄る
        p = k / max(1, n - 1)
        z = self.z0 + (self.z1 - self.z0) * ease_io(p)
        x0, y0, x1, y1 = self.crop
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        cw, ch = (x1 - x0) / z, (y1 - y0) / z
        win_w = W
        win_h = int(W * (y1 - y0) / (x1 - x0))
        win = im.transform((win_w, win_h), Image.EXTENT,
                           (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC)
        win = win.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        wy = self.win_y if self.win_y is not None else (H - win_h) // 2
        bg.paste(win, (0, wy))
        # ウィンドウ上下の境目をなじませる
        fade = Image.new("L", (1, 120))
        for i in range(120):
            fade.putpixel((0, i), int(255 * (1 - i / 120)))
        fade = fade.resize((W, 120))
        dark = Image.new("RGB", (W, 120), (0, 0, 0))
        bg.paste(dark, (0, wy), fade.point(lambda v: int(v * 0.5)))
        bg.paste(dark, (0, wy + win_h - 120), fade.transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: int(v * 0.5)))
        return bg

    def plate(self):
        return self.frame(0, 2)


class CardShot:
    """エンドカード等の背景 (黒 + うっすら写真)"""
    def __init__(self, dur, path=None, label="card", dim=0.18):
        self.__dict__.update(locals()); del self.__dict__["self"]
        if path:
            im = grade(load(path)).filter(ImageFilter.GaussianBlur(30))
            im = ImageOps.fit(im, (W, H))
            self.bg = ImageEnhance.Brightness(im).enhance(dim)
        else:
            self.bg = Image.new("RGB", (W, H), (6, 6, 8))

    def frame(self, k, n):
        p = k / max(1, n - 1)
        s = 1.04 + 0.04 * p
        cw, ch = W / s, H / s
        return self.bg.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2,
                                                        (W + cw) / 2, (H + ch) / 2), Image.BICUBIC)

    def plate(self):
        return self.bg


# ------------------------------------------------------------------ エフェクト
def light_sweep(img, t, t0, dur, angle=-25, width=260, strength=0.55):
    """斜めの光が横切る (screen 合成)"""
    if not (t0 <= t <= t0 + dur):
        return img
    p = ease_io((t - t0) / dur)
    pos = -600 + p * (W + 1200)
    g = Image.new("L", (W * 2, H * 2), 0)
    d = ImageDraw.Draw(g)
    cx = W + pos - W // 2
    for i in range(-width, width + 1, 6):
        v = int(255 * strength * math.exp(-(i / (width * 0.45)) ** 2))
        d.rectangle((cx + i, 0, cx + i + 6, H * 2), fill=v)
    g = g.rotate(angle, resample=Image.BILINEAR).crop((W // 2, H // 2, W // 2 + W, H // 2 + H))
    light = Image.merge("RGB", (g, g, g))
    return ImageChops.screen(img, light)


def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
    r = np.sqrt(nx ** 2 * 1.0 + ny ** 2 * 0.75)
    a = np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6 * 175
    lay = np.zeros((H, W, 4), np.uint8)
    lay[..., 3] = a.astype(np.uint8)
    return Image.fromarray(lay, "RGBA")


def gradients(top=0.55, bottom=0.9, top_h=520, bot_h=1050):
    lay = np.zeros((H, W, 4), np.uint8)
    ys = np.arange(H, dtype=np.float32)
    a = np.zeros(H, np.float32)
    a[:top_h] = top * (1 - ys[:top_h] / top_h) ** 1.4
    b = np.clip((ys - (H - bot_h)) / bot_h, 0, 1) ** 0.9 * bottom
    lay[..., 3] = (np.maximum(a, b) * 255).astype(np.uint8)[:, None]
    return Image.fromarray(lay, "RGBA")


def grain_frames(n=8, amount=10, seed=3):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        g = rng.normal(0, amount, (H // 2, W // 2)).astype(np.float32)
        img = Image.fromarray(np.clip(g + 128, 0, 255).astype(np.uint8), "L").resize((W, H), Image.BILINEAR)
        out.append(img)
    return out


def apply_grain(img, g):
    """overlay 的にグレインを足す (中間調中心)"""
    a = np.asarray(img).astype(np.int16)
    n = (np.asarray(g).astype(np.int16) - 128)
    return Image.fromarray(np.clip(a + n[..., None], 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ タイムライン レンダー
def render(shots, elements, out_dir, name, flashes=(), glows=(), xfade=None, bgm=None,
           brand_from=None, brand_to=None):
    """shots: [(shot, start_sec)] 順番に連続。elements: Text/Line/Chapter/Pill (絶対時刻)
    flashes: [(t, dur, strength)] 白フラッシュ   glows: [(t, dur)] ハイライトのブルーム
    xfade: {cut_index: frames} カット間クロスフェード"""
    xfade = xfade or {}
    media = os.path.join(out_dir, "media")
    os.makedirs(media, exist_ok=True)
    frames_dir = os.path.join(out_dir, "_frames")
    shutil.rmtree(frames_dir, ignore_errors=True)
    os.makedirs(frames_dir)

    starts = []
    t = 0.0
    for s in shots:
        starts.append(t)
        t += s.dur
    total = int(round(t * FPS))
    vig, grad, grains = vignette(), gradients(), grain_frames()

    def shot_frame(i, fr):
        s = shots[i]
        n = int(round(s.dur * FPS))
        k = fr - int(round(starts[i] * FPS))
        return s.frame(max(0, min(k, n + 20)), n)

    for fr in range(total):
        t = fr / FPS
        i = max(j for j in range(len(shots)) if int(round(starts[j] * FPS)) <= fr)
        img = shot_frame(i, fr)
        # 次のカットへのクロスフェード
        if i + 1 < len(shots):
            nx = int(round(starts[i + 1] * FPS))
            xf = xfade.get(i + 1, 0)
            if xf and fr >= nx - xf:
                a = (fr - (nx - xf)) / xf
                img = Image.blend(img, shot_frame(i + 1, nx), ease_io(a))
        # ブルーム
        for (gt, gd) in glows:
            if gt <= t <= gt + gd:
                p = 1 - (t - gt) / gd
                bl = img.point(lambda v: max(0, v - 150) * 2).filter(ImageFilter.GaussianBlur(28))
                img = ImageChops.add(img, ImageEnhance.Brightness(bl).enhance(1.6 * p))
        img = img.convert("RGBA")
        img.alpha_composite(getattr(shots[i], "grad", None) or grad)
        img.alpha_composite(vig)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for e in elements:
            e.render(lay, t)
        # 上部ブランド表記
        if brand_from is not None and brand_from <= t <= brand_to:
            a = min(1, (t - brand_from) / 0.6) * min(1, (brand_to - t) / 0.4)
            f = font("mont-m", BRAND_SIZE)
            tw = text_width(SHOP.upper(), f, BRAND_SIZE * 0.5)
            draw_tracked(lay, W - 64 - tw, 156, SHOP.upper(), f, BRAND_SIZE * 0.5, (255, 255, 255, int(200 * a)))
        img.alpha_composite(lay)
        img = img.convert("RGB")
        for (ft, fd, st) in flashes:
            if ft <= t <= ft + fd:
                p = (1 - (t - ft) / fd) ** 2 * st
                img = Image.blend(img, Image.new("RGB", (W, H), WHITE), p)
        img = apply_grain(img, grains[fr % len(grains)])
        # 冒頭フェードイン / ラストフェードアウト
        if fr < 8:
            img = Image.blend(Image.new("RGB", (W, H)), img, fr / 8)
        if fr > total - 18:
            img = Image.blend(Image.new("RGB", (W, H)), img, (total - fr) / 18)
        img.save(os.path.join(frames_dir, f"{fr:04d}.jpg"), quality=94)
        if fr % 60 == 0:
            print("frame", fr, "/", total, flush=True)

    silent = os.path.join(out_dir, "_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(frames_dir, "%04d.jpg"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "20", "-maxrate", "11M", "-bufsize", "22M",
                    "-preset", "slow", "-tune", "film", silent], check=True)
    shutil.rmtree(frames_dir)
    for s in shots:
        if isinstance(s, VideoShot):
            shutil.rmtree(s.dir, ignore_errors=True)
    out = os.path.join(out_dir, f"{name}.mp4")
    if bgm:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", bgm,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                       check=True)
        os.remove(silent)
    else:
        os.replace(silent, out)
    return out, starts, total


# ------------------------------------------------------------------ Premiere XML
def write_xml(path, name, total, v1, v2, bgm_file=None):
    """v1/v2: [(file_name, start_frame, n_frames, is_video)]  (media/ 以下のファイル)"""
    rate = f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate>"

    def clip(cid, fname, st, n):
        return f"""
          <clipitem id="{cid}"><name>{fname}</name><enabled>TRUE</enabled><duration>{n}</duration>{rate}
            <start>{st}</start><end>{st+n}</end><in>0</in><out>{n}</out>
            <file id="f-{cid}"><name>{fname}</name><pathurl>media/{fname}</pathurl>{rate}<duration>{n}</duration>
              <media><video><samplecharacteristics><width>{W}</width><height>{H}</height></samplecharacteristics></video></media>
            </file>
          </clipitem>"""
    t1 = "".join(clip(f"v1-{i}", f, s, n) for i, (f, s, n) in enumerate(v1))
    t2 = "".join(clip(f"v2-{i}", f, s, n) for i, (f, s, n) in enumerate(v2))
    audio = ""
    if bgm_file:
        audio = f"""
        <track>
          <clipitem id="bgm"><name>{bgm_file}</name><enabled>TRUE</enabled><duration>{total}</duration>{rate}
            <start>0</start><end>{total}</end><in>0</in><out>{total}</out>
            <file id="f-bgm"><name>{bgm_file}</name><pathurl>media/{bgm_file}</pathurl>{rate}<duration>{total}</duration>
              <media><audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics>
                <channelcount>2</channelcount></audio></media></file>
            <sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>
          </clipitem>
        </track>"""
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="4">
  <sequence id="seq"><name>{name}</name><duration>{total}</duration>{rate}
    <media>
      <video>
        <format><samplecharacteristics>{rate}<width>{W}</width><height>{H}</height>
          <pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></format>
        <track>{t1}
        </track>
        <track>{t2}
        </track>
      </video>
      <audio>
        <numOutputChannels>2</numOutputChannels>
        <format><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format>{audio}
      </audio>
    </media>
  </sequence>
</xmeml>
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(xml)


# ------------------------------------------------------------------ レイヤー分け書き出し (Premiere 用)
def render_layers(shots, elements, out_dir, name, flashes=(), glows=(), xfade=None, bgm=None,
                  brand_from=None, brand_to=None, seq_name=None):
    """背景 (写真/動画+演出) と 文字 (透過・アニメ付き) をカットごとに別クリップで書き出し、
    Premiere 用 XML と、合成済みの完成 MP4 を作る。
      out_dir/premiere_layers/bg_XX_label.mp4      … V1
      out_dir/premiere_layers/text_XX_label.mov    … V2 (ProRes 4444, 透過)
      out_dir/premiere_layers/bgm.wav              … A1
      out_dir/premiere_layers/<name>.xml
      out_dir/<name>.mp4                           … 完成版"""
    xfade = xfade or {}
    ldir = os.path.join(out_dir, "premiere_layers")
    tmp = os.path.join(out_dir, "_layers_tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(ldir, exist_ok=True)
    starts = []
    t = 0.0
    for s in shots:
        starts.append(t); t += s.dur
    total = int(round(t * FPS))
    sf = [int(round(x * FPS)) for x in starts] + [total]
    vig, grad, grains = vignette(), gradients(), grain_frames()
    for i in range(len(shots)):
        os.makedirs(os.path.join(tmp, f"bg{i}")); os.makedirs(os.path.join(tmp, f"tx{i}"))
    os.makedirs(os.path.join(tmp, "final"))

    def shot_frame(i, fr):
        s = shots[i]
        n = int(round(s.dur * FPS))
        return s.frame(max(0, min(fr - sf[i], n + 20)), n)

    for fr in range(total):
        t = fr / FPS
        i = max(j for j in range(len(shots)) if sf[j] <= fr)
        img = shot_frame(i, fr)
        if i + 1 < len(shots):
            xf = xfade.get(i + 1, 0)
            if xf and fr >= sf[i + 1] - xf:
                a = (fr - (sf[i + 1] - xf)) / xf
                img = Image.blend(img, shot_frame(i + 1, sf[i + 1]), ease_io(a))
        for (gt, gd) in glows:
            if gt <= t <= gt + gd:
                p = 1 - (t - gt) / gd
                bl = img.point(lambda v: max(0, v - 150) * 2).filter(ImageFilter.GaussianBlur(28))
                img = ImageChops.add(img, ImageEnhance.Brightness(bl).enhance(1.6 * p))
        img = img.convert("RGBA")
        img.alpha_composite(getattr(shots[i], "grad", None) or grad)
        img.alpha_composite(vig)
        img = img.convert("RGB")
        for (ft, fd, st) in flashes:
            if ft <= t <= ft + fd:
                p = (1 - (t - ft) / fd) ** 2 * st
                img = Image.blend(img, Image.new("RGB", (W, H), WHITE), p)
        img = apply_grain(img, grains[fr % len(grains)])
        if fr < 8:
            img = Image.blend(Image.new("RGB", (W, H)), img, fr / 8)
        if fr > total - 18:
            img = Image.blend(Image.new("RGB", (W, H)), img, (total - fr) / 18)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for e in elements:
            e.render(lay, t)
        if brand_from is not None and brand_from <= t <= brand_to:
            a = min(1, (t - brand_from) / 0.6) * min(1, (brand_to - t) / 0.4)
            f = font("mont-m", BRAND_SIZE)
            tw = text_width(SHOP.upper(), f, BRAND_SIZE * 0.5)
            draw_tracked(lay, W - 64 - tw, 156, SHOP.upper(), f, BRAND_SIZE * 0.5, (255, 255, 255, int(200 * a)))
        if fr > total - 18:   # 最後のフェードアウトは文字にも
            r, g, b, al = lay.split()
            lay = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * (total - fr) / 18))))
        k = fr - sf[i]
        img.save(os.path.join(tmp, f"bg{i}", f"{k:04d}.jpg"), quality=94)
        lay.save(os.path.join(tmp, f"tx{i}", f"{k:04d}.png"), compress_level=1)
        fin = img.convert("RGBA"); fin.alpha_composite(lay)
        fin.convert("RGB").save(os.path.join(tmp, "final", f"{fr:04d}.jpg"), quality=94)
        if fr % 60 == 0:
            print("frame", fr, "/", total, flush=True)

    v1, v2 = [], []
    for i, s in enumerate(shots):
        lab = getattr(s, "label", f"shot{i+1}")
        bgf, txf = f"bg_{i+1:02d}_{lab}.mp4", f"text_{i+1:02d}_{lab}.mov"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                        os.path.join(tmp, f"bg{i}", "%04d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "17", "-preset", "medium", os.path.join(ldir, bgf)], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                        os.path.join(tmp, f"tx{i}", "%04d.png"), "-c:v", "prores_ks", "-profile:v", "4444",
                        "-pix_fmt", "yuva444p10le", "-vendor", "apl0", os.path.join(ldir, txf)], check=True)
        n = sf[i + 1] - sf[i]
        v1.append((bgf, sf[i], n)); v2.append((txf, sf[i], n))
    silent = os.path.join(tmp, "silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                    os.path.join(tmp, "final", "%04d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "20", "-maxrate", "11M", "-bufsize", "22M", "-preset", "slow", "-tune", "film",
                    silent], check=True)
    out = os.path.join(out_dir, f"{name}.mp4")
    if bgm:
        shutil.copy(bgm, os.path.join(ldir, "bgm.wav"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", bgm, "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    else:
        shutil.copy(silent, out)
    write_xml(os.path.join(ldir, f"{name}.xml"), seq_name or name, total, v1, v2, "bgm.wav" if bgm else None)
    shutil.rmtree(tmp)
    for s in shots:
        if isinstance(s, VideoShot):
            shutil.rmtree(s.dir, ignore_errors=True)
    return out
