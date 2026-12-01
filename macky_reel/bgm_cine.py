"""シネマ風オリジナルBGM (著作権フリー / numpy のみ)

make_cine(out, duration, cuts, impacts, drop, break_at, rebuild, outro, bpm=100)
  cuts     : カット点 (秒) — 小さなウーシュ
  impacts  : 大きなヒット (ブーム + シンバル + リバーブ)
  drop     : 低音パルスが始まる時刻
  break_at : ドラムを抜いて緊張を作る区間の開始
  rebuild  : ドラム復帰 (ここに最大のヒットを置く想定)
  outro    : ピアノ + パッドの余韻に切り替える時刻
"""
import wave
import numpy as np

SR = 48000


def make_cine(out, duration, cuts, impacts, drop, break_at, rebuild, outro, bpm=100, seed=5):
    rng = np.random.default_rng(seed)
    N = int(SR * duration)
    BEAT = 60 / bpm
    BAR = BEAT * 4
    L = np.zeros(N); R = np.zeros(N)
    VL = np.zeros(N); VR = np.zeros(N)   # リバーブ送り

    def hz(n): return 440.0 * 2 ** ((n - 69) / 12)

    def env(n, a=0.005, d=0.3, s=0.0, r=0.05):
        t = np.arange(n) / SR
        e = np.exp(-np.maximum(t - a, 0) / max(d, 1e-4)) * (1 - s) + s
        ai = int(a * SR)
        if ai: e[:ai] = np.linspace(0, 1, ai)
        ri = int(r * SR)
        if 0 < ri < n: e[-ri:] *= np.linspace(1, 0, ri)
        return e

    def lp(x, k):
        if k <= 1: return x
        c = np.cumsum(np.concatenate([[0], x]))
        return np.concatenate([np.zeros(k - 1), (c[k:] - c[:-k]) / k])

    def add(sig, t0, g=1.0, pan=0.0, verb=0.0):
        i = int(t0 * SR)
        if i < 0: sig = sig[-i:]; i = 0
        if i >= N: return
        sig = sig[:N - i]
        gl, gr = g * (1 - max(0, pan)), g * (1 + min(0, pan))
        L[i:i + len(sig)] += sig * gl; R[i:i + len(sig)] += sig * gr
        if verb:
            VL[i:i + len(sig)] += sig * gl * verb; VR[i:i + len(sig)] += sig * gr * verb

    def saw(f, n, det=0.0):
        t = np.arange(n) / SR
        return sum(2 * ((t * f * (1 + d)) % 1) - 1 for d in (-det, 0, det)) / 3

    def sine(f, n, ph=0.0): return np.sin(2 * np.pi * f * np.arange(n) / SR + ph)
    def noise(n): return rng.standard_normal(n)

    # ---------------- 音色
    def sub_boom(ln=2.4):
        n = int(ln * SR); t = np.arange(n) / SR
        f = 32 + 70 * np.exp(-t * 5)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)

    def cymbal(ln=2.5):
        n = int(ln * SR); t = np.arange(n) / SR
        nz = noise(n); nz -= lp(nz, 3)
        return nz * np.exp(-t * 1.8) * 0.3

    def impact():
        n = int(0.5 * SR); t = np.arange(n) / SR
        nz = lp(noise(n), 3) * np.exp(-t * 14)
        return nz * 0.9

    def kick():
        n = int(0.45 * SR); t = np.arange(n) / SR
        f = 42 + 95 * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + 0.15 * noise(n) * np.exp(-t * 250)

    def snare():
        n = int(0.4 * SR); t = np.arange(n) / SR
        nz = noise(n); nz -= lp(nz, 5)
        return nz * np.exp(-t * 16) * 0.5 + sine(190, n) * np.exp(-t * 25) * 0.3

    def tick():
        n = int(0.04 * SR); t = np.arange(n) / SR
        nz = noise(n); nz -= lp(nz, 2)
        return nz * np.exp(-t * 140) * 0.3

    def whoosh(ln=0.5):
        n = int(ln * SR); t = np.arange(n) / SR
        nz = noise(n); out = np.zeros(n); seg = n // 14
        for k in range(14):
            s = lp(nz, max(1, 30 - k * 2))[k * seg:(k + 1) * seg]
            out[k * seg:k * seg + len(s)] = s
        e = (t / ln) ** 2.2; e[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
        return out * e

    def riser(ln):
        n = int(ln * SR); t = np.arange(n) / SR
        f = 120 * (16 ** (t / ln))
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
        nz = noise(n); nz -= lp(nz, 4)
        return (tone + nz * 0.35) * (t / ln) ** 2.5

    def reverse_swell(ln):
        n = int(ln * SR)
        c = cymbal(ln)[::-1]
        return c * np.linspace(0, 1, n) ** 2 * 2

    def piano(m, ln=2.5):
        n = int(ln * SR); t = np.arange(n) / SR
        f = hz(m)
        s = (sine(f, n) + 0.45 * sine(2 * f, n) * np.exp(-t * 2) + 0.18 * sine(3 * f, n) * np.exp(-t * 4)
             + 0.06 * sine(4.01 * f, n) * np.exp(-t * 6))
        return s * env(n, a=0.003, d=1.2, r=0.2) * 0.5

    def pad(notes, ln):
        n = int(ln * SR)
        s = sum(saw(hz(m), n, 0.006) for m in notes)
        s = lp(s, 30) * env(n, a=0.8, d=99, s=1, r=0.8)
        return s

    def drone(ln):
        n = int(ln * SR)
        s = lp(saw(hz(33), n, 0.003), 40) + 0.5 * sine(hz(45), n)
        return s * env(n, a=1.2, d=99, s=1, r=0.6)

    # ---------------- 構成 (Am - F - C - G)
    CH = [(45, [57, 60, 64]), (41, [53, 57, 60]), (48, [55, 60, 64]), (43, [55, 59, 62])]
    def chord(t): return CH[int(max(0, t - drop) // BAR) % 4]

    # イントロ: ドローン + 逆再生シンバル + ティック
    add(drone(drop + 0.3), 0.0, 0.25, verb=0.2)
    add(reverse_swell(drop), 0.0, 0.5, verb=0.3)
    t = 0.0
    while t < drop - 0.01:
        add(tick(), t, 0.18, pan=0.3 if int(t / (BEAT / 2)) % 2 else -0.3)
        t += BEAT / 2
    for k, m in enumerate([69, 72, 76]):
        add(piano(m, 2.0), 0.35 + k * BEAT, 0.25, pan=-0.2 + 0.2 * k, verb=0.6)

    # パッド (drop 〜 outro)
    t = drop
    while t < outro - 0.01:
        root, notes = chord(t)
        ln = min(BAR, outro - t) + 0.6
        add(pad([m + 12 for m in notes], ln), t, 0.05, pan=-0.35, verb=0.5)
        add(pad([m + 12 for m in notes], ln), t + 0.015, 0.05, pan=0.35, verb=0.5)
        t += BAR

    # 低音パルス (8分、サイドチェイン風)
    t = drop
    step = BEAT / 2
    while t < outro - 0.01:
        root, _ = chord(t)
        n = int(step * SR)
        sig = lp(saw(hz(root - 12), n, 0.004) * 0.7 + sine(hz(root - 12), n), 10)
        e = np.minimum(1, np.arange(n) / (0.06 * SR)) * np.exp(-np.arange(n) / SR / 0.35)
        g = 0.42 if (break_at <= t < rebuild) else 0.5
        add(sig * e, t, g)
        t += step

    # アルペジオ (16分、rebuild 以降で前に出る)
    t = drop + BAR
    idx = 0
    while t < outro - 0.01:
        _, notes = chord(t)
        seq = [0, 2, 1, 2, 0, 2, 1, 2]
        m = notes[seq[idx % 8]] + 24
        n = int(BEAT / 4 * 1.8 * SR)
        s = lp(saw(hz(m), n, 0.002), 7) * env(n, 0.002, 0.08, 0, 0.02)
        g = 0.07 if t < rebuild else 0.11
        add(s, t, g, pan=0.4 if idx % 2 else -0.4, verb=0.4)
        t += BEAT / 4; idx += 1

    # ドラム: drop+1小節〜break_at、rebuild〜outro
    def drums(t0, t1, full):
        b = 0
        t = t0
        while t < t1 - 0.01:
            if b % 4 == 0: add(kick(), t, 0.9)
            if full and b % 4 == 2: add(kick(), t + BEAT * 0.75, 0.5)
            if b % 2 == 1: add(snare(), t, 0.45 if full else 0.3, verb=0.35)
            add(tick(), t + BEAT / 2, 0.25, pan=0.25)
            if full: add(tick(), t + BEAT * 0.25, 0.12, pan=-0.25); add(tick(), t + BEAT * 0.75, 0.12, pan=-0.25)
            t += BEAT; b += 1
    drums(drop + BAR, break_at, False)
    drums(rebuild, outro, True)

    # break: ライザー
    add(riser(rebuild - break_at), break_at, 0.5, verb=0.3)

    # カットのウーシュ
    for c in cuts:
        add(whoosh(), c - 0.5, 0.22, verb=0.2)
    # インパクト
    for it in impacts:
        add(sub_boom(), it, 0.95)
        add(impact(), it, 0.6)
        add(cymbal(), it, 0.55, verb=0.6)
    add(sub_boom(), drop, 0.85); add(impact(), drop, 0.5); add(cymbal(), drop, 0.4, verb=0.5)

    # アウトロ: 決めのヒット + ピアノ + 長いパッド
    add(sub_boom(3.0), outro, 0.8)
    add(cymbal(3.0), outro, 0.4, verb=0.7)
    add(pad([57, 64, 69, 71, 76], duration - outro + 0.5), outro, 0.07, verb=0.8)
    for k, m in enumerate([81, 76, 72, 69, 76]):
        add(piano(m, 2.5), outro + 0.15 + k * BEAT * 0.75, 0.3, pan=-0.3 + 0.15 * k, verb=0.8)

    # ---------------- リバーブ (指数減衰ノイズ IR を FFT 畳み込み)
    irn = int(2.2 * SR)
    tt = np.arange(irn) / SR
    def ir():
        x = rng.standard_normal(irn) * np.exp(-tt * 2.6)
        x = x - lp(x, 4) * 0.5
        return x / np.sqrt(np.sum(x ** 2))
    def conv(x, h):
        n = len(x) + len(h)
        nf = 1 << (n - 1).bit_length()
        y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(h, nf), nf)[:len(x)]
        return y
    L += conv(VL, ir()) * 0.9
    R += conv(VR, ir()) * 0.9

    mix = np.stack([L, R], 1)
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    fo = int(1.6 * SR)
    mix[-fo:] *= (np.linspace(1, 0, fo) ** 1.6)[:, None]
    fi = int(0.08 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix = mix / np.max(np.abs(mix)) * 0.89
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out
