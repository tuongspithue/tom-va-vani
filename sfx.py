"""Âm thanh tự tạo (không bản quyền): hiệu ứng vui nhộn + nhạc nền riêng từng chuyên mục. Mono 24 kHz."""
import math, os, random, subprocess, wave
import numpy as np

SR = 24000
HERE = os.path.dirname(os.path.abspath(__file__))
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(semi_from_c4):
    return 261.63 * 2 ** (semi_from_c4 / 12)


def _env(n, a=0.004, decay=6.0):
    t = np.arange(n) / SR
    e = np.exp(-decay * t)
    k = int(a * SR)
    if k:
        e[:k] *= np.linspace(0, 1, k)
    return e


def pluck(f, dur=0.5, vol=0.5, bright=0.35):
    """Âm marimba/ukulele: sin + hoạ âm ngắn, tắt dần."""
    n = int(dur * SR); t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-9 * t) \
        + bright * np.sin(2 * np.pi * 4.01 * f * t) * np.exp(-22 * t)
    return vol * w * _env(n, 0.003, 5.5) / 1.6


def sweep(f0, f1, dur, vol=0.4, decay=4.0, wob=0.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur) + wob * np.sin(2 * np.pi * 9 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return vol * np.sin(ph) * _env(n, 0.005, decay)


def noise(dur, vol=0.3, lp=0.15, decay=5.0, seed=1):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(int(dur * SR))
    y = np.zeros_like(x); a = lp; s = 0.0
    for i in range(len(x)):  # lọc thấp đơn giản
        s += a * (x[i] - s); y[i] = s
    y /= max(1e-6, np.abs(y).max())
    return vol * y * _env(len(y), 0.01, decay)


def put(buf, x, t):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i]


# ---------------------------------------------------------------- hiệu ứng
def make_sfx():
    S = {}
    S["pop"] = sweep(900, 260, 0.09, 0.55, 30)
    dg = np.zeros(int(0.7 * SR)); put(dg, pluck(hz(28), 0.5, 0.45), 0); put(dg, pluck(hz(35), 0.6, 0.35), 0.0); S["ding"] = dg
    S["whoosh"] = noise(0.32, 0.22, 0.06, 7.0) * np.hanning(int(0.32 * SR)) * 2
    arp = np.zeros(int(1.0 * SR))
    for k, s in enumerate((0, 4, 7, 12, 16)):
        put(arp, pluck(hz(s + 12), 0.45, 0.4), 0.07 * k)
    put(arp, pluck(hz(19), 0.8, 0.35), 0.4); put(arp, pluck(hz(24), 0.8, 0.3), 0.4)
    S["tada"] = arp
    S["uhoh"] = np.concatenate([sweep(420, 380, 0.16, 0.4, 5, 6), sweep(330, 270, 0.30, 0.4, 3.5, 7)])
    sp = np.zeros(int(0.7 * SR))
    for k, s in enumerate((19, 24, 28, 31, 36)):
        put(sp, pluck(hz(s), 0.25, 0.22, 0.6), 0.055 * k)
    S["sparkle"] = sp
    S["ooh"] = sweep(380, 760, 0.28, 0.35, 3.5, 12)
    S["wah"] = sweep(480, 250, 0.42, 0.38, 3.0, 8)
    S["boing"] = sweep(240, 520, 0.22, 0.4, 7, 30)
    S["tick"] = pluck(hz(20), 0.07, 0.25, 0.9) * 0.7
    S["tock"] = pluck(hz(14), 0.07, 0.25, 0.9) * 0.7
    cl = np.zeros(int(1.3 * SR))
    for k in range(34):  # tiếng vỗ tay: nhiều nhịp ồn ngắn
        put(cl, noise(0.05, 0.5, 0.35, 40, seed=k), random.Random(k).uniform(0, 1.0))
    S["clap"] = cl * np.hanning(len(cl)) ** 0.5 * 0.55
    S["bye"] = np.concatenate([pluck(hz(24), 0.18, 0.4), pluck(hz(19), 0.18, 0.4), pluck(hz(12), 0.5, 0.4)])
    S["swish"] = noise(0.18, 0.18, 0.12, 12.0, seed=5)
    return S


# ---------------------------------------------------------------- nhạc nền
# (tông, nhịp/phút, thang âm, tiến trình hợp âm) cho từng chuyên mục
THEMES = {
    "dem": dict(root=0, bpm=116, scale=(0, 2, 4, 7, 9), prog=((0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14))),
    "chu": dict(root=7, bpm=104, scale=(0, 2, 4, 7, 9), prog=((0, 4, 7), (5, 9, 12), (7, 11, 14), (0, 4, 7))),
    "kham": dict(root=2, bpm=92, scale=(0, 2, 4, 7, 9), prog=((0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12))),
    "ky": dict(root=5, bpm=108, scale=(0, 2, 4, 7, 9), prog=((0, 4, 7), (5, 9, 12), (9, 12, 16), (7, 11, 14))),
}


def make_music(series, seconds=34.0, variant=0):
    th = THEMES.get(series, THEMES["dem"]); rng = random.Random(f"{series}{variant}")
    beat = 60.0 / th["bpm"]; buf = np.zeros(int((seconds + 2) * SR))
    bars = int(seconds / (beat * 4)) + 1
    mel_prev = 7
    for b in range(bars):
        ch = th["prog"][b % 4]; t0 = b * beat * 4
        for k in range(4):  # bass: gốc hợp âm ở phách 1 và 3
            if k in (0, 2):
                put(buf, pluck(hz(th["root"] + ch[0] - 12), beat * 1.6, 0.34, 0.1), t0 + k * beat)
        for k in range(8):  # rải hợp âm nửa phách
            put(buf, pluck(hz(th["root"] + ch[k % 3]), beat, 0.17, 0.3), t0 + k * beat / 2 + (beat / 4 if k % 2 else 0) * 0)
        for k in range(4):  # giai điệu ngẫu nhiên theo thang ngũ cung, nhảy nhẹ
            if rng.random() < 0.78:
                step = rng.choice((-2, -1, 0, 1, 2)); mel_prev = max(3, min(12, mel_prev + step))
                sc = th["scale"]; semi = th["root"] + 12 + sc[mel_prev % 5] + 12 * (mel_prev // 5 - 1)
                put(buf, pluck(hz(semi), beat * 0.9, 0.24, 0.5), t0 + k * beat + rng.choice((0, 0, beat / 2)))
    buf = buf[: int(seconds * SR)]
    n = len(buf); fade = int(0.25 * SR)
    buf[:fade] *= np.linspace(0, 1, fade); buf[-fade:] *= np.linspace(1, 0, fade)  # nối vòng không bị "tạch"
    return buf / max(1e-6, np.abs(buf).max()) * 0.8


def load_wav(path):
    tmp = path + ".tmp24.wav"
    subprocess.run(["ffmpeg", "-y", "-i", path, "-ar", str(SR), "-ac", "1", "-sample_fmt", "s16", tmp],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(tmp) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
    os.remove(tmp)
    return a


def read_wav_array(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype("<i2").tobytes())


def duck_gain(voice, floor=0.38, attack=0.04, release=0.35):
    """Nhạc nhỏ đi khi có lời: đường bao giọng nói làm mịn → độ lợi nhạc."""
    hop = int(0.02 * SR)
    m = len(voice) // hop
    env = np.abs(voice[: m * hop]).reshape(m, hop).max(axis=1)
    on = (env > 0.02).astype(np.float32)
    g = np.zeros(m, dtype=np.float32); cur = 1.0
    for i in range(m):
        tgt = floor if on[i] else 1.0
        k = attack / 0.02 if tgt < cur else release / 0.02
        cur += (tgt - cur) / max(1.0, k); g[i] = cur
    return np.repeat(g, hop)[: len(voice)] if len(voice) >= m * hop else g


JINGLE = {"dem": (0, 4, 7, 12, 16), "chu": (7, 11, 14, 19, 23), "kham": (2, 9, 14, 17, 21), "ky": (5, 9, 12, 17, 21)}


def make_jingle(series):
    """Nhạc hiệu 0,8 giây mở đầu: bốn nốt đi lên rồi một hợp âm ngân, mỗi chuyên mục một giai điệu."""
    notes = JINGLE.get(series, JINGLE["dem"]); j = np.zeros(int(1.1 * SR))
    for k, semi in enumerate(notes[:4]):
        put(j, pluck(hz(semi + 12), 0.35, 0.42, 0.5), 0.085 * k)
    for semi in (notes[0], notes[2], notes[4]):
        put(j, pluck(hz(semi + 12), 0.7, 0.3, 0.3), 0.36)
    put(j, pluck(hz(notes[0]), 0.7, 0.3, 0.1), 0.36)
    return j


def mix(voice, events, series, music_path=None, music_vol=0.15, sfx_vol=2.4):
    """voice: mảng giọng đọc; events: [(giây, tên_sfx, độ_to)] ; trả về mảng đã trộn."""
    n = len(voice); S = make_sfx()
    out = voice.copy()
    sfx = np.zeros(n)
    S["jingle"] = make_jingle(series)
    for t, name, g in events:
        if name in S:
            put(sfx, S[name] * g, t)
    out = out + sfx_vol * sfx
    m = load_wav(music_path) if music_path else make_music(series, 34.0)
    if len(m) < 1:
        m = make_music(series, 34.0)
    reps = int(n / len(m)) + 1
    m = np.tile(m, reps)[:n]
    g = duck_gain(voice)
    g = np.pad(g, (0, max(0, n - len(g))), constant_values=1.0)[:n]
    out = out + music_vol * m * g
    fade = int(0.5 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = np.tanh(out * 1.15) / np.tanh(1.15)  # giới hạn mềm: hiệu ứng to mà giọng không bị nhỏ đi
    return out * 0.95


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    for s in THEMES:
        write_wav(os.path.join(HERE, "work", f"music_{s}.wav"), make_music(s))
    print("ok")


# ---------------------------------------------------------------- TIẾNG CƯỜI
def _resonate(x, f, bw):
    r = math.exp(-math.pi * bw / SR); c = 2 * r * math.cos(2 * math.pi * f / SR); d = r * r
    y = [0.0] * len(x); y1 = y2 = 0.0
    for i, v in enumerate(x.tolist()):
        y0 = v + c * y1 - d * y2
        y[i] = y0; y2 = y1; y1 = y0
    y = np.array(y); return y / max(1e-6, np.abs(y).max())


_LAUGH_CACHE = {}


def _laugh_files():
    d = os.path.join(HERE, "laugh")
    if not os.path.isdir(d):
        return []
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith((".mp3", ".wav", ".ogg", ".m4a", ".flac"))]


def _clip(path):
    """Đọc một file tiếng cười thật: cắt lặng đầu cuối, tối đa 4s, chuẩn hoá âm lượng."""
    if path in _LAUGH_CACHE:
        return _LAUGH_CACHE[path]
    tmp = os.path.join(HERE, "work", "laugh_tmp.wav"); os.makedirs(os.path.dirname(tmp), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-i", path, "-t", "8", "-ar", str(SR), "-ac", "1", "-af",
                    "silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=1:stop_threshold=-40dB:stop_duration=0.4",
                    "-sample_fmt", "s16", tmp], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    a = read_wav_array(tmp)
    if len(a) > int(4.0 * SR):
        a = a[: int(4.0 * SR)]
    if len(a) < int(0.3 * SR):
        raise ValueError("clip quá ngắn")
    f = min(len(a) // 4, int(0.12 * SR)); a = a.copy()
    a[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR)); a[-f:] *= np.linspace(1, 0, f)
    a = a / max(1e-6, np.abs(a).max()) * 0.9
    _LAUGH_CACHE[path] = a
    return a


def make_laugh(who="vani", variant=0):
    """Ưu tiên tiếng cười thật trong thư mục laugh/; không có thì dùng bản tổng hợp."""
    files = _laugh_files()
    if files:
        rng = random.Random(f"{who}{variant}")
        for path in rng.sample(files, len(files)):
            try:
                a = _clip(path)
            except Exception:
                continue
            r = (1.10 if who == "vani" else 0.90) * rng.uniform(0.97, 1.03)  # đổi cao độ/tốc độ nhẹ
            idx = np.arange(0, len(a) - 1, r)
            return np.interp(idx, np.arange(len(a)), a).astype(np.float32)
    return _synth_laugh(who, variant)


def _synth_laugh(who="vani", variant=0):
    """Tiếng cười khúc khích: các nhịp 'hi/ha' nối nhau, cao độ trượt xuống, rung nhẹ, có hơi thở."""
    rng = random.Random(f"{who}{variant}")
    kid = who == "vani"
    base = rng.uniform(400, 470) if kid else rng.uniform(250, 290)
    n = rng.randint(4, 7)
    gap = rng.uniform(0.15, 0.19) if kid else rng.uniform(0.17, 0.22)
    out = np.zeros(int((n * gap + 0.5) * SR))
    for k in range(n):
        dur = 0.115 + rng.uniform(-0.01, 0.015)
        m = int(dur * SR); t = np.arange(m) / SR
        f0 = base * (1.0 - 0.035 * k) * (1.08 - 0.22 * t / dur)  # trượt xuống trong mỗi nhịp
        f0 = f0 * (1 + 0.012 * np.sin(2 * np.pi * 6.5 * t + k))
        ph = 2 * np.pi * np.cumsum(f0) / SR
        src = np.zeros(m)
        for h in range(1, int(3600 / base) + 1):
            src += np.sin(h * ph) / h ** 1.15
        src += 0.35 * np.random.default_rng(k + 7).standard_normal(m)  # hơi thở "h"
        if k % 2 == 0 or not kid:
            fm = ((850, 110), (1450, 150), (2700, 220))  # "a"
        else:
            fm = ((420, 90), (2200, 160), (3000, 240))   # "i"
        voiced = sum(_resonate(src, f, bw) * g for (f, bw), g in zip(fm, (1.0, 0.6, 0.25)))
        env = np.minimum(1, t / 0.012) * np.exp(-t / (dur * 0.7)) * (0.55 + 0.45 * np.sin(np.pi * np.clip(t / dur, 0, 1)))
        burst = voiced * env * (0.92 ** k)
        put(out, burst, 0.03 + k * gap)
    out *= np.minimum(1, np.arange(len(out)) / (0.01 * SR))
    tail = int(0.15 * SR); out[-tail:] *= np.linspace(1, 0, tail)
    return out / max(1e-6, np.abs(out).max()) * 0.85
