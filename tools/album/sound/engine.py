"""マップ部屋の合図音(2026-12-22)。録音・市販音源は使わず、物理の一般知識と推測だけで作る(定数はすべて推測)。
鈴: 殻の非調和な部分音を、短い当たりで鳴らす(Ruin の神楽鈴と同じ考えを、一打に縮めたもの)。
灯台: 低い基音+わずかなうなり+息の成分、ゆっくり立ち上がる。 土: 乾いた粒の集まり。 石: 数回の短い当たり。
python engine.py [出力フォルダ]"""
import sys, numpy as np
from pathlib import Path
sys.path.insert(0, r"C:\Users\Toshiyuki\.claude\skills\sound-mock-loop\scripts")
import soundlab
SR = 48000

def _fft_conv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]

def bell(seed=1, f0=3200, ring=1.2, dur=2.0, hard=1.0, tick=.35):
    """小さな鈴の一打。部分音は非調和、高い部分音ほど早く消える。当たりの硬さ hard で明るさが変わる。"""
    rng = np.random.default_rng(seed); N = int(dur * SR); t = np.arange(N) / SR
    ratios = np.array([1, 1.27, 1.53, 1.84, 2.11, 2.45, 2.72, 3.07]) * rng.uniform(.985, 1.015, 8)
    amp = np.array([1, .5, .75, .4, .5, .3, .35, .2]) * rng.uniform(.6, 1, 8)
    t60 = ring * np.array([1.9, 1.3, 1.5, .95, 1.1, .75, .7, .55]) * rng.uniform(.85, 1.15, 8)
    ir = np.zeros(N)
    for r, a, d in zip(ratios, amp, t60):
        f = f0 * r
        if f > .45 * SR: continue
        for df, w in ((0, 1.0), (rng.uniform(2, 9), .5)):          # 口が開いているので、同じ部分音がわずかに割れてうなる
            ir += a * w * np.sin(2 * np.pi * (f + df) * t + rng.uniform(0, 6.28)) * np.exp(-6.9 * t / d)
    m = int((0.00035 / hard) * SR) + 2                               # 当たりの接触時間: 短いほど高い音まで鳴る
    hit = np.zeros(N); hit[:m] = np.hanning(m)
    y = _fft_conv(hit, ir)
    k = int(.006 * SR); nz = rng.standard_normal(k) * np.hanning(k) * np.exp(-np.arange(k) / (.0016 * SR))   # 当たった瞬間の、固い小さな音
    X = np.fft.rfft(nz, 2 * k); fr = np.fft.rfftfreq(2 * k, 1 / SR); X *= (fr > 4500); nz = np.fft.irfft(X, 2 * k)[:k]
    y[:k] += tick * nz / (np.abs(nz).max() + 1e-9) * np.abs(y).max()
    y[:int(.003 * SR)] *= np.linspace(0, 1, int(.003 * SR))
    fade = int(.4 * SR); y[-fade:] *= np.linspace(1, 0, fade) ** 2
    return y * (0.7 / np.abs(y).max())

def lighthouse(seed=1, f0=96, dur=2.6, breath=.25, beat=.7, swell=.9):
    """遠い低い持続音。基音+整数倍音(弱い)+わずかに離れたもう1本(うなり)+息(帯域雑音)。ゆっくり立ち上がり、ゆっくり消える。"""
    rng = np.random.default_rng(seed); N = int(dur * SR); t = np.arange(N) / SR
    drift = 1 + .0025 * np.cumsum(rng.standard_normal(N)) / np.sqrt(SR) * 4   # 周波数のゆっくりした揺れ
    ph = 2 * np.pi * np.cumsum(f0 * drift) / SR
    y = np.zeros(N)
    for k, a in ((1, 1.0), (2, .45), (3, .22), (4, .1)):
        y += a * np.sin(k * ph + rng.uniform(0, 6.28))
        y += .6 * a * np.sin(k * (ph + 2 * np.pi * beat * np.cumsum(np.ones(N)) / SR * (1 if k == 1 else 0)) + rng.uniform(0, 6.28))
    n = rng.standard_normal(N)                                                # 息: 基音の少し上の帯域
    X = np.fft.rfft(n); fr = np.fft.rfftfreq(N, 1 / SR)
    X *= np.exp(-((np.log(np.maximum(fr, 1)) - np.log(f0 * 2.2)) / .7) ** 2); y += breath * np.fft.irfft(X, N) / np.std(np.fft.irfft(X, N)) * .5
    env = np.minimum(1, t / swell) ** 2 * np.minimum(1, (dur - t) / .9) ** 2
    y *= env
    return y * (0.6 / np.abs(y).max())

def _grains(rng, N, rate, band, ms, sig, shape):
    y = np.zeros(N)
    for ti in np.where(rng.random(N) < shape / SR * rate)[0]:
        m = int(rng.uniform(*ms) * SR / 1000) + 2
        g = rng.standard_normal(m) * np.hanning(m) * rng.lognormal(0, sig)
        e = min(N, ti + m); y[ti:e] += g[:e - ti]
    X = np.fft.rfft(y); fr = np.fft.rfftfreq(N, 1 / SR)
    X *= (fr > band[0]) & (fr < band[1])
    return np.fft.irfft(X, N)

def soil(seed=1, dur=1.4, rate=420, wet=.25, speed=1.0, sig=.4):
    """土をそっとこする。動き(速さの山 1 つ)→ 粒の発生率と大きさ。乾いた粒に、少し湿った低い粒を混ぜる。"""
    rng = np.random.default_rng(seed); N = int(dur * SR); t = np.arange(N) / SR
    u = t / dur; sp = np.sin(np.pi * u) ** 1.5 * speed * (1 + .25 * np.sin(2 * np.pi * 2.3 * u + rng.uniform(0, 6)))
    dry = _grains(rng, N, rate, (1800, 7500), (.5, 2.5), sig, np.ones(N)) * sp
    wetg = _grains(rng, N, rate * .25, (300, 1300), (4, 14), .8, np.ones(N)) * sp * wet
    y = dry + wetg
    y *= np.minimum(1, t / .05) * np.minimum(1, (dur - t) / .25) ** 2
    return y * (0.55 / np.abs(y).max())

def stones(seed=1, n=3, dur=1.1, size=1.0):
    """小石が 1〜3 回ぶつかる。当たりごとに、石の部分音(数個、Q 高め)が鳴る。間隔は不ぞろい、後ほど弱く。"""
    rng = np.random.default_rng(seed); N = int(dur * SR); t = np.arange(N) / SR; y = np.zeros(N)
    at = .02; 
    for i in range(n):
        f = rng.uniform(1400, 3200) / size
        ir = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-6.9 * t / d) for r, a, d in ((1, 1, .05), (1.62, .6, .035), (2.31, .4, .025)))
        h = np.zeros(N); i0 = int(at * SR); m = 12; h[i0:i0 + m] = np.hanning(m) * (0.8 ** i) * rng.lognormal(0, .2)
        y += _fft_conv(h, ir[:int(.3 * SR)])
        at += rng.uniform(.09, .28)
    y[-int(.2 * SR):] *= np.linspace(1, 0, int(.2 * SR))
    return y * (0.55 / np.abs(y).max())

SETS = {
    'bell': {f'bell_s{s}_{n}': (bell, dict(seed=s, **kw)) for s in (1, 2) for n, kw in (('soft', dict(f0=2800, hard=.7, tick=.25)), ('bright', dict(f0=3600, hard=1.3, tick=.4)), ('low', dict(f0=2100, hard=.8, ring=1.8, tick=.3)))},
    'lighthouse': {f'lh_{n}': (lighthouse, kw) for n, kw in (('a', dict(f0=96)), ('b', dict(f0=110, breath=.4)), ('c', dict(f0=82, breath=.15, beat=1.1)))},
    'soil': {f'soil_{n}': (soil, dict(seed=s, **kw)) for s, (n, kw) in enumerate((('dry', dict(wet=.1)), ('mid', dict(wet=.3)), ('slow', dict(rate=300, speed=.7))), 1)},
    'stone': {f'stone_{n}': (stones, dict(seed=s, **kw)) for s, (n, kw) in enumerate((('2', dict(n=2)), ('3', dict(n=3)), ('big', dict(n=2, size=1.4))), 1)},
}

if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'out/round0'); out.mkdir(parents=True, exist_ok=True)
    for grp, d in SETS.items():
        for name, (fn, kw) in d.items():
            y = fn(**kw); assert np.all(np.isfinite(y)); soundlab.write_wav(out / f'{name}.wav', y)
    print('書きました', out)
