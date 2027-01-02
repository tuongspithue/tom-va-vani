"""Dựng video 9:16 từ kịch bản JSON: giọng đọc (edge-tts / gTTS / giả lập), nhân vật động, phụ đề, đếm ngược."""
import asyncio, hashlib, math, os, random, re, subprocess, time, wave, struct
from PIL import Image, ImageDraw, ImageFont
from characters import draw_char
import scenes, series as SR

W, H, FPS = 720, 1280, 15
GAP = 0.28
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work")

VOICES = {  # edge-tts, giọng trẻ hoá bằng pitch
    "tom": dict(voice="vi-VN-NamMinhNeural", rate="+8%", pitch="+22Hz", tempo=1.18),
    "vani": dict(voice="vi-VN-HoaiMyNeural", rate="+0%", pitch="+45Hz", tempo=1.32),
}
REACT = {"happy": ["😊", "✨", "💖", "🌟", "🎵"], "excited": ["🎉", "🤩", "⭐", "💥", "🙌"], "surprised": ["😮", "❗", "✨", "🤯"],
         "thinking": ["🤔", "💭", "❓", "🔍"], "sad": ["🥺", "💧", "🫶"]}
NAME = {"tom": "Tôm", "vani": "Vani"}
TAG = {"tom": (255, 140, 40), "vani": (240, 90, 150)}
BG = {
    "sky": ((150, 215, 255), (225, 245, 255)), "peach": ((255, 200, 160), (255, 235, 215)),
    "mint": ((170, 235, 200), (230, 250, 238)), "lilac": ((205, 190, 250), (240, 232, 255)),
    "lemon": ((255, 235, 140), (255, 249, 215)),
}


def font(size, emoji=False):
    cands = ["/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"] if emoji else [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, 109 if emoji else size)
    return ImageFont.load_default()


# ---------------------------------------------------------------- TTS
def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def _fake(text, out):
    n = max(1.0, len(text.split()) * 0.33)
    with wave.open(out, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
        w.writeframes(b"".join(struct.pack("<h", int(2500 * math.sin(2 * math.pi * 330 * i / 24000)
                              * (0.5 + 0.5 * math.sin(i / 2200)))) for i in range(int(24000 * n))))


async def _edge(text, v, mp3, plain=False, prosody=None):
    import edge_tts
    kw = {} if plain else dict(rate=(prosody or (v["rate"], v["pitch"]))[0], pitch=(prosody or (v["rate"], v["pitch"]))[1])
    await asyncio.wait_for(edge_tts.Communicate(text, v["voice"], **kw).save(mp3), 30)


def _clean(text):
    """Bỏ emoji/ký tự lạ làm edge-tts báo NoAudioReceived; giữ chữ, số và dấu câu thường."""
    t = re.sub(r"[^\w\s,.!?:;'\-()%]", " ", text)
    return re.sub(r"\s+", " ", t).strip() or text


PROSODY = {"happy": (0, 0), "excited": (10, 8), "surprised": (4, 14), "thinking": (-12, -6), "sad": (-15, -10)}  # (tốc độ %, cao độ Hz)


def _prosody(v, emotion, text):
    dr, dp = PROSODY.get(emotion, (0, 0))
    if text.strip().endswith("?"):
        dp += 5
    if text.strip().endswith("!"):
        dr += 3
    r = int(v["rate"].rstrip("%")) + dr
    p = int(v["pitch"].replace("Hz", "")) + dp
    return f"{r:+d}%", f"{p:+d}Hz"


def tts(who, text, mode, emotion="happy"):
    os.makedirs(WORK, exist_ok=True)
    h = hashlib.md5(f"{mode}|{who}|{emotion}|{text}".encode()).hexdigest()[:12]
    wav = os.path.join(WORK, f"{h}.wav")
    if os.path.exists(wav):
        return wav
    mp3 = os.path.join(WORK, f"{h}.mp3")
    if mode == "fake":
        _fake(text, wav); return wav
    v = VOICES[who]
    if mode != "gtts":
        clean = _clean(text)
        for k, (plain, wait) in enumerate(((False, 0), (False, 2), (True, 3), (True, 6))):  # thử lại, rồi bỏ cao độ/tốc độ, rồi mới gTTS
            try:
                time.sleep(wait)
                asyncio.run(_edge(clean, v, mp3, plain, _prosody(v, emotion, text)))
                if os.path.exists(mp3) and os.path.getsize(mp3) > 500:
                    run(["ffmpeg", "-y", "-i", mp3, "-ar", "24000", "-ac", "1", wav])
                    return wav
            except Exception as e:
                print(f"  edge-tts lần {k + 1} lỗi ({e.__class__.__name__}) với: {clean[:50]!r}", flush=True)
        print("  edge-tts hỏng cả 4 lần, chuyển sang gTTS", flush=True)
    from gtts import gTTS
    gTTS(text, lang="vi").save(mp3)
    t = v["tempo"]  # đổi cao độ: asetrate tăng + atempo bù lại tốc độ
    run(["ffmpeg", "-y", "-i", mp3, "-af", f"asetrate=24000*{t},aresample=24000,atempo={1 / t:.4f}", "-ac", "1", wav])
    return wav



def _env(path, hz=30):
    """Đường bao âm lượng (0..1) mỗi 1/hz giây để môi nhép theo giọng nói thật."""
    try:
        import numpy as np, sfx
        v = np.abs(sfx.read_wav_array(path)); n = int(sfx.SR / hz)
        k = len(v) // n
        if k < 2:
            return None
        e = np.sqrt((v[:k * n].reshape(k, n) ** 2).mean(axis=1))
        ref = np.percentile(e, 92) or 1.0
        return [round(float(min(1.0, x / ref)), 2) for x in e]
    except Exception:
        return None

PRAISE = ["Bé giỏi quá!", "Hoan hô bé!", "Đúng rồi, tuyệt vời!", "Bé thông minh ghê!", "Giỏi lắm, vỗ tay nào!"]
LEAD = 0.3  # giây dạo đầu: tiếng "tách" mở màn trước câu thoại đầu tiên



# Câu giới thiệu (nói ở cuối cảnh mở đầu) và câu chào cuối riêng cho từng loạt; xoay vòng theo số tập để không lặp
BUMPER = {
    "dem": [("tom", "Bé Tập Đếm đây! Một, hai, ba, vào học thôi!"), ("vani", "Giờ đếm vui đến rồi! Bé đếm cùng anh em nhé!"),
            ("tom", "Tôm và Vani mở lớp đếm số nè! Chuẩn bị ngón tay nào!"), ("vani", "Bé Tập Đếm bắt đầu! Ba, hai, một, đếm!")],
    "chu": [("vani", "Bé Học Chữ Cái đây! Cùng tìm chữ nào!"), ("tom", "Giờ học chữ vui đến rồi! Bé đọc to cùng anh em nhé!"),
            ("vani", "Chữ cái ơi, ra đây chơi nào! Bé Học Chữ Cái!"), ("tom", "Tôm và Vani mở lớp chữ nè! Đọc to lên nào!")],
    "kham": [("tom", "Bé Khám Phá đây! Đi tìm điều kỳ diệu nào!"), ("vani", "Có bí mật mới rồi! Bé Khám Phá bắt đầu!"),
             ("tom", "Mang kính lúp theo nào! Bé Khám Phá xuất phát!"), ("vani", "Hôm nay mình biết thêm điều mới nè! Đi thôi!")],
    "ky": [("vani", "Bé Học Kỹ Năng đây! Bé làm giỏi cùng anh em nhé!"), ("tom", "Kỹ năng nhỏ, bé giỏi to! Cùng học nào!"),
           ("vani", "Bé tự làm được mà! Bé Học Kỹ Năng bắt đầu!"), ("tom", "Tôm và Vani dạy bé làm giỏi nè! Vào thôi!")],
}
OUTRO = {
    "dem": [[("tom", "excited", "Mai mình đếm tiếp nhé!"), ("vani", "happy", "Bye bye bé, một hai ba!")],
            [("vani", "excited", "Bé đếm giỏi lắm! Hẹn gặp lại!"), ("tom", "happy", "Bye bye bé nhé!")]],
    "chu": [[("vani", "excited", "Mai mình tìm chữ mới nhé!"), ("tom", "happy", "Bye bye bé, cờ, bê, a!")],
            [("tom", "excited", "Bé đọc chữ giỏi lắm! Hẹn gặp lại!"), ("vani", "happy", "Bye bye bé nhé!")]],
    "kham": [[("tom", "excited", "Mai còn nhiều điều thú vị lắm nhé!"), ("vani", "happy", "Bye bye bé, hẹn gặp lại!")],
             [("vani", "excited", "Bé khám phá giỏi quá! Hẹn gặp lại!"), ("tom", "happy", "Bye bye bé nhé!")]],
    "ky": [[("vani", "excited", "Bé tự làm giỏi lắm! Hẹn gặp lại!"), ("tom", "happy", "Bye bye bé nhé!")],
           [("tom", "excited", "Mai mình học kỹ năng mới nhé!"), ("vani", "happy", "Bye bye bé, bé giỏi lắm!")]],
}

def add_extras(script):
    """Thêm lời khen sau khi bé trả lời và cảnh chào cuối (chỉ một lần cho mỗi kịch bản)."""
    if script.get("_extras"):
        return script
    sc = script["scenes"]
    ep = int(script.get("ep_no", 0) or 0)
    for i, s_ in enumerate(sc[:-1]):
        if float(s_.get("pause_seconds", 0) or 0) > 0:
            nxt = sc[i + 1]
            who = "vani" if (nxt["lines"] and nxt["lines"][0]["who"] == "tom") else "tom"
            nxt["lines"].insert(0, {"who": who, "emotion": "excited", "text": PRAISE[ep % len(PRAISE)], "_praise": True})
            break
    WOW = ["Ô!", "Oa!", "Woa!", "Ồ!", "Ôi hay quá!", "Hay ghê!", "Ồ, thích quá!", "Tuyệt quá!"]
    cnt = 0
    for i, s_ in enumerate(sc):
        if cnt >= 3 or s_.get("phase") not in ("problem", "explore", "answer") or not s_["lines"]:
            continue
        L_ = s_["lines"]
        idx = next((j for j, l_ in enumerate(L_) if l_.get("emotion") in ("excited", "surprised")
                    and not l_.get("_praise") and not l_.get("_wow") and len(l_["text"].split()) >= 3), None)
        if idx is None or (idx == len(L_) - 1 and len(sc) > i + 1 and sc[i + 1]["lines"]
                           and sc[i + 1]["lines"][0].get("_praise")):
            continue
        ln = L_[idx]; w_ = WOW[(ep + cnt * 3 + i) % len(WOW)]
        if idx + 1 < len(L_) and L_[idx + 1]["who"] != ln["who"]:
            nx = L_[idx + 1]  # người kia kêu lên rồi nói tiếp ngay trong một lượt
            if not nx.get("_wow"):
                nx["text"] = w_ + " " + nx["text"]; nx["emotion"] = "surprised"
        else:
            L_.insert(idx + 1, {"who": "vani" if ln["who"] == "tom" else "tom", "emotion": "surprised", "text": w_, "_wow": True})
        cnt += 1
    marked = any("[cười" in l_["text"] for s_ in sc for l_ in s_["lines"])
    if not marked:  # kịch bản chưa có chỗ cười riêng: tự thêm một tiếng cười giữa tập và một tràng cười chung cuối tập
        for s_ in sc:
            if s_.get("phase") == "explore" and s_["lines"] and not s_.get("pause_seconds"):
                s_["lines"][-1]["text"] += " [cười]"
                break
        sc[-1]["lines"][-1]["text"] += " [cười chung]"
    ser_ = script.get("series")
    if ser_ in BUMPER and sc and sc[0]["lines"] and not any(l_.get("_bump") for l_ in sc[0]["lines"]):
        b = BUMPER[ser_][ep % len(BUMPER[ser_])]
        sc[0]["lines"].append({"who": b[0], "emotion": "excited", "text": b[1], "_bump": True})
    outro = OUTRO.get(ser_, [("tom", "excited", "Hẹn gặp lại bé nhé!"), ("vani", "happy", "Bye bye bé!")])
    outro = outro[ep % len(outro)] if isinstance(outro[0], list) else outro
    FOLLOW = ["Ba mẹ nhớ bấm theo dõi nhé!", "Ba mẹ bấm theo dõi, mai có video mới nè!", "Bấm theo dõi để không lỡ tập mới nhé ba mẹ!"]
    outro = list(outro)
    if len(outro) >= 2:
        outro.insert(1, ("tom" if outro[0][0] == "vani" else "vani", "excited", FOLLOW[ep % len(FOLLOW)]))
    last = sc[-1]
    sc.append({"phase": "outro", "bg": last.get("bg", "sky"), "props": ["👋", "💛"], "big": "", "count_up": False,
               "pause_seconds": 0, "lines": [{"who": w_, "emotion": e_, "text": t_} for w_, e_, t_ in outro]})
    script["_extras"] = True
    return script


def sfx_events(script, segs):
    ev, seen_scene = [], set()
    first = segs[0]
    ev.append((0.02, "jingle", 1.0))
    if first.get("emotion") in ("sad", "surprised"):
        ev.append((0.35, {"sad": "uhoh", "surprised": "ooh"}[first["emotion"]], 0.8))
    k = 0
    for s in segs:
        si = s["scene"]; sc = script["scenes"][si]
        if si not in seen_scene:
            seen_scene.add(si)
            if si > 0:
                ev.append((max(0, s["start"] - 0.14), "whoosh", 0.55))
            if sc.get("phase") == "answer":
                ev.append((s["start"] - 0.05, "ding", 1.0)); ev.append((s["start"], "sparkle", 0.8))  # kiến thức
            if sc.get("phase") == "interact":
                ev.append((s["start"] - 0.05, "ooh", 0.9)); ev.append((s["start"] + 0.1, "ding", 0.9))  # câu hỏi
            if sc.get("phase") == "outro":
                ev.append((s["start"], "sparkle", 0.6)); ev.append((s["end"] - 0.2, "bye", 0.6))
        if s["kind"] == "pause":
            tt, j = s["start"], 0
            while tt < s["end"] - 0.3:
                ev.append((tt, "tick" if j % 2 == 0 else "tock", 0.7)); tt += 0.6; j += 1
            ev.append((s["end"] - 0.05, "ding", 0.8))
            continue
        em = s.get("emotion", "happy")
        if s.get("praise"):
            ev.append((s["start"] - 0.02, "clap", 0.7)); ev.append((s["start"], "sparkle", 0.6))
        elif s.get("laugh"):
            pass
        elif em == "surprised":
            ev.append((s["start"] - 0.05, "ooh", 0.5))
        elif em == "sad":
            ev.append((s["start"] - 0.05, "wah", 0.45))
        elif em == "excited":
            k += 1
            if k % 2 == 0:
                ev.append((s["start"] - 0.05, "sparkle", 0.4))
    for si, sc in enumerate(script["scenes"]):  # tiếng "bụp" mỗi khi một đồ vật hiện ra
        props = sc.get("props") or []
        if not (sc.get("count_up") and len(props) > 1):
            continue
        sg = [x for x in segs if x["scene"] == si]
        a, b = sg[0]["start"], sg[-1]["end"]
        rt = reveal_times(segs, si) if sc.get("numbers", True) else []
        n = len(props)
        if rt:
            got = set()
            for tt, kk in rt:
                if kk <= n and kk not in got:
                    got.add(kk); ev.append((tt, "pop", 0.8))
        else:
            for kk in range(2, n + 1):
                ev.append((a + (kk - 1) / (n + 1) * (b - a), "pop", 0.8))
    ev.append((segs[-1]["end"] + 0.1, "tada" if script["scenes"][segs[-1]["scene"]].get("phase") != "outro" else "swish", 0.5))
    return ev


def build_audio(script, mode):
    """Trả về (segments, audio_wav, tổng_giây)."""
    add_extras(script)
    segs, t, files = [], LEAD, []
    sil = os.path.join(WORK, "sil_gap.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(GAP), sil])
    lead = os.path.join(WORK, "sil_lead.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(LEAD), lead])
    files.append(lead)
    for si, sc in enumerate(script["scenes"]):
        for ln in sc["lines"]:
            emo = ln.get("emotion", "happy")
            raw = ln["text"]
            mk = re.search(r"\[cười( chung)?\]", raw)
            spoken = re.sub(r"\s*\[cười( chung)?\]\s*", " ", raw).strip()
            if spoken:
                wav = tts(ln["who"], spoken, mode, emo)
                d = duration(wav)
                segs.append(dict(kind="line", start=t, end=t + d, scene=si, who=ln["who"], text=spoken,
                                 emotion=emo, praise=bool(ln.get("_praise")), env=_env(wav)))
                files += [wav, sil]; t += d + GAP
            if mk:
                import numpy as np, sfx
                ser_ = script.get("series", "x"); ep_ = int(script.get("ep_no", 0) or 0)
                tag = hashlib.md5(f"{ser_}{ep_}{si}{raw}".encode()).hexdigest()[:8]
                lw = os.path.join(WORK, f"laugh_{tag}.wav")
                v1 = sfx.make_laugh(ln["who"], int(tag, 16) % 97)
                if mk.group(1):
                    other = "tom" if ln["who"] == "vani" else "vani"
                    v2 = sfx.make_laugh(other, int(tag, 16) % 89 + 1)
                    L_ = max(len(v1), len(v2) + int(0.12 * sfx.SR)); mixv = np.zeros(L_)
                    mixv[:len(v1)] += v1; mixv[int(0.12 * sfx.SR):int(0.12 * sfx.SR) + len(v2)] += v2 * 0.9
                    v1 = mixv / max(1e-6, np.abs(mixv).max()) * 0.88
                sfx.write_wav(lw, v1)
                d = len(v1) / sfx.SR
                segs.append(dict(kind="line", start=t, end=t + d, scene=si, who=ln["who"],
                                 text=("Ha ha ha!" if ln["who"] == "tom" else "Hi hi hi!"), emotion="excited", laugh=True, env=_env(lw)))
                files += [lw, sil]; t += d + GAP
        p = float(sc.get("pause_seconds", 0) or 0)
        if p > 0:
            f = os.path.join(WORK, f"sil_{p}.wav")
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(p), f])
            segs.append(dict(kind="pause", start=t, end=t + p, scene=si)); files.append(f); t += p
    lst = os.path.join(WORK, "list.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    voice = os.path.join(WORK, "voice.wav")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", voice])
    total = duration(voice) + 0.8
    mdir = os.path.join(HERE, "music")
    music = next((os.path.join(mdir, m) for m in sorted(os.listdir(mdir)) if m.lower().endswith((".mp3", ".wav", ".m4a"))), None) \
        if os.path.isdir(mdir) else None
    mixed = os.path.join(WORK, "mixed.wav")
    try:
        import numpy as np, sfx
        ser = script.get("series", "dem"); ep = int(script.get("ep_no", 0) or 0)
        v = sfx.read_wav_array(voice)
        v = np.concatenate([v, np.zeros(int(0.8 * sfx.SR))])
        # tập chẵn: nhạc tự tạo riêng chuyên mục; tập lẻ: bản nhạc có sẵn trong thư mục music (nếu có)
        use_file = bool(music) and ep % 2 == 1
        out = sfx.mix(v, sfx_events(script, segs), ser, music if use_file else None,
                      music_vol=0.10 if use_file else 0.15)
        sfx.write_wav(mixed + ".raw.wav", out)
        run(["ffmpeg", "-y", "-i", mixed + ".raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "24000", "-ac", "1", mixed])
    except ImportError:
        run(["ffmpeg", "-y", "-i", voice, "-af", "apad=pad_dur=0.8", "-ar", "24000", mixed])
    return segs, mixed, total


# ---------------------------------------------------------------- hình
_bg_cache, _emo_cache = {}, {}


def bg_image(name, seed):
    if (name, seed) in _bg_cache:
        return _bg_cache[(name, seed)]
    if name in scenes.SCENES:
        _bg_cache[(name, seed)] = scenes.draw_scene(name, seed)
        return _bg_cache[(name, seed)]
    top, bot = BG.get(name, BG["sky"])
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3)))
    rnd = random.Random(seed)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for _ in range(9):  # bong bóng mờ
        r = rnd.randint(30, 90); x, y = rnd.randint(0, W), rnd.randint(120, 900)
        od.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 60))
    od.rounded_rectangle([-40, H - 150, W + 40, H + 60], 60, fill=(120, 200, 120, 255))  # bãi cỏ
    od.rounded_rectangle([-40, H - 150, W + 40, H - 130], 20, fill=(150, 225, 140, 255))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    _bg_cache[(name, seed)] = img
    return img


def emoji_img(ch, size):
    k = (ch, size)
    if k not in _emo_cache:
        tmp = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((0, 0), ch, font=font(0, True), embedded_color=True)
        _emo_cache[k] = tmp.crop(tmp.getbbox() or (0, 0, 136, 128)).resize((size, size), Image.LANCZOS)
    return _emo_cache[k]


def wrap(text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur] if cur else lines


_NUM = {"không": 0, "một": 1, "mốt": 1, "hai": 2, "ba": 3, "bốn": 4, "tư": 4, "năm": 5, "lăm": 5, "sáu": 6, "bảy": 7, "tám": 8, "chín": 9, "mười": 10}


def reveal_times(segs, si):
    """Thời điểm mỗi số đếm được đọc trong cảnh si: [(giây, số)] — để emoji hiện đúng lúc nhân vật đếm."""
    out = []
    for s in segs:
        if s["scene"] != si or s["kind"] != "line":
            continue
        toks = [w.strip(".,!?:;").lower() for w in s["text"].split()]
        L = max(1, len(toks))
        i = 0
        while i < len(toks):
            w, val, used = toks[i], None, 1
            if w == "mười" and i + 1 < len(toks) and toks[i + 1] in ("một", "mốt", "hai", "ba", "bốn", "lăm", "năm", "sáu", "bảy", "tám", "chín"):
                val, used = 10 + _NUM[toks[i + 1]], 2
            elif w == "hai" and i + 1 < len(toks) and toks[i + 1] == "mươi":
                val, used = 20, 2
            elif w in _NUM and w not in ("tư", "lăm", "mốt"):
                val = _NUM[w]
            if val:
                out.append((s["start"] + (i + used) / L * (s["end"] - s["start"]) * 0.92, val))
            i += used
    return out


def frame(script, segs, t, total, nosub=False):
    seg = next((s for s in segs if s["start"] <= t < s["end"] + GAP), segs[0] if t < segs[0]["start"] else segs[-1])
    sc = script["scenes"][seg["scene"]]
    img = bg_image(sc.get("bg", "sky"), seg["scene"]).copy()
    d = ImageDraw.Draw(img, "RGBA")

    # logo + tiêu đề
    d.rounded_rectangle([20, 28, 700, 100], 36, fill=(255, 255, 255, 200))
    f = font(30); title = script["title"]
    while f.getlength(title) > 620 and f.size > 18:
        f = font(f.size - 2)
    d.text((W // 2, 64), title, font=f, fill=(90, 50, 30), anchor="mm")

    # nhãn chuyên mục
    si = SR.SERIES.get(script.get("series"))
    if si:
        lab = si["label"] + (f' · Tập {script["ep_no"]}' if script.get("ep_no") else "")
        f2 = font(27); tw = int(f2.getlength(lab)) + 56
        d.rounded_rectangle([W // 2 - tw // 2, 108, W // 2 + tw // 2, 154], 23, fill=si["color"] + (255,))
        d.text((W // 2, 131), lab, font=f2, fill="white", anchor="mm")

    # thẻ chữ/số lớn
    big = (sc.get("big") or "").strip()[:5]
    props = sc.get("props", [])
    rx0, rw = 0, W
    if big:
        col = si["color"] if si else (255, 130, 30)
        cw = 340 if not props else 290
        cx0 = (W - cw) // 2 if not props else 22
        cy0 = 180 if not props else 190
        d.rounded_rectangle([cx0 + 6, cy0 + 8, cx0 + cw + 6, cy0 + cw + 8], 44, fill=(0, 0, 0, 50))
        d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + cw], 44, fill=(255, 255, 255, 250), outline=col + (255,), width=12)
        pulse = 1 + 0.04 * math.sin(t * 6) if seg["kind"] == "line" else 1
        txt = big if big.isdigit() else (big[0].upper() + big[1:].lower() if len(big) == 1 else big)
        if len(big) == 1 and not big.isdigit():  # chữ hoa + chữ thường
            txt = big[0].upper() + big[0].lower()
        fsz = int(cw * (0.55 if len(txt) > 1 else 0.80) * pulse)
        while fsz > 24 and font(fsz).getlength(txt) > cw - 34:  # chữ dài (vần, phép tính) thì thu nhỏ cho vừa thẻ
            fsz -= 4
        fb = font(fsz)
        d.text((cx0 + cw // 2, cy0 + cw // 2 + 6), txt, font=fb, fill=col + (255,), anchor="mm")
        # nhãn nói rõ đang học gì
        if len(big) == 1:
            lab_ = ("Số " + big) if big.isdigit() else ("Chữ " + big.upper())
        elif big.isdigit():
            lab_ = "Số " + big
        else:
            lab_ = ""
        if lab_:
            fl = font(38); lw = int(fl.getlength(lab_)) + 44
            lx, ly = cx0 + cw // 2, cy0 + cw + 28
            d.rounded_rectangle([lx - lw // 2, ly - 24, lx + lw // 2, ly + 24], 24, fill=col + (255,))
            d.text((lx, ly), lab_, font=fl, fill="white", anchor="mm")
        if props:
            rx0, rw = cx0 + cw + 10, W - (cx0 + cw + 10) - 12

    # đồ vật (emoji) — vùng cao rộng, nảy ra, lắc lư, có vầng sáng
    if props:
        n = len(props)
        sc_segs = [x for x in segs if x["scene"] == seg["scene"]]
        a_, b_ = sc_segs[0]["start"], sc_segs[-1]["end"]
        rt = reveal_times(segs, seg["scene"]) if (sc.get("count_up") and sc.get("numbers", True)) else []
        first_rt = {}
        for tt, kk in rt:
            first_rt.setdefault(kk, tt)

        def appear(k):
            if not sc.get("count_up"):
                return a_ + 0.12 * (k - 1)
            if first_rt:
                return first_rt.get(k, a_ if k == 1 else a_ + (k - 1) / (n + 1) * (b_ - a_))
            return a_ if k == 1 else a_ + (k - 1) / (n + 1) * (b_ - a_)

        parsed = []
        for tok in props:
            m = re.fullmatch(r"(.+?)\^([0-9.]+)", tok)
            parsed.append((m.group(1), float(m.group(2))) if m else (tok, 1.0))
        chars_ = [p_[0] for p_ in parsed]; sc_list = [p_[1] for p_ in parsed]
        mx = max(sc_list)
        base = 300 if n <= 2 else 235 if n == 3 else 200 if n <= 6 else 150 if n <= 8 else 125 if n <= 12 else 100
        per_row = 3 if n <= 6 else 4 if n <= 12 else 5 if n <= 20 else 6
        zt, zb = 165, (590 if seg["kind"] == "pause" else 735)
        avail = rw - 20 if rw < W else W - 30
        rows = [parsed[i:i + per_row] for i in range(0, n, per_row)]
        size = min(base * (mx if mx > 1 else 1), avail // per_row - 16, (zb - zt) // len(rows) - 28)
        cell_w, cell_h = size + 16, size + 28
        y0 = (zt + zb) // 2 - len(rows) * cell_h // 2
        speak = seg["kind"] == "line"
        k = 0
        for r_, row in enumerate(rows):
            x0 = rx0 + rw // 2 - len(row) * cell_w // 2
            for c, (ch, rel) in enumerate(row):
                k += 1
                age = t - appear(k)
                if age < 0:
                    continue
                p = min(age / 0.45, 1.0)
                sc_ = 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2 if p < 1 else 1.0
                sc_ *= 1 + (0.05 * math.sin(t * 8 + k) if speak else 0.02 * math.sin(t * 3 + k))
                ang = (7 if speak else 4) * math.sin(t * (4.5 if speak else 2.2) + k * 1.3)
                bounce = int((14 if speak else 5) * abs(math.sin(t * 4 + k)))
                isz = max(30, int(size * rel / mx))
                cx_, cy_ = x0 + c * cell_w + cell_w // 2, y0 + r_ * cell_h + size - isz // 2 + 6
                rad = int(isz * 0.58 * sc_)
                d.ellipse([cx_ - rad, cy_ - rad - bounce, cx_ + rad, cy_ + rad - bounce], fill=(255, 255, 255, 105))
                d.ellipse([cx_ - rad // 2, cy_ + int(isz * 0.52) - 6, cx_ + rad // 2, cy_ + int(isz * 0.52) + 8],
                          fill=(0, 0, 0, 35))
                e = emoji_img(ch, isz)
                w2 = max(8, int(isz * sc_)); e = e.resize((w2, w2), Image.BILINEAR)
                if abs(ang) > 0.3:
                    e = e.rotate(ang, resample=Image.BICUBIC, expand=True)
                img.paste(e, (cx_ - e.width // 2, cy_ - e.height // 2 - bounce), e)
                if 0 <= age < 0.5:  # lấp lánh lúc vừa hiện ra
                    for j in range(3):
                        ax = j * 2.1 + k
                        rr = rad * (0.9 + 0.5 * age / 0.5)
                        sx, sy = cx_ + int(rr * math.cos(ax)), cy_ - bounce + int(rr * math.sin(ax))
                        sp_ = emoji_img("✨", 36); img.paste(sp_, (sx - 18, sy - 18), sp_)
                if sc.get("count_up") and n > 1 and sc.get("numbers", True):
                    d.text((cx_, y0 + r_ * cell_h + size + 26), str(k), font=font(34), fill=(90, 50, 30), anchor="mm")

    # đếm ngược suy nghĩ
    if seg["kind"] == "pause":
        left = max(0, seg["end"] - t)
        d.ellipse([W // 2 - 62, 603, W // 2 + 62, 727], fill=(255, 255, 255, 240), outline=(255, 140, 40, 255), width=8)
        d.text((W // 2, 665), str(int(math.ceil(left))), font=font(84), fill=(255, 120, 20), anchor="mm")
        d.text((W // 2 + 190, 665), "Nghĩ nhanh nào!", font=font(32), fill=(90, 50, 30), anchor="lm") if False else None
        d.text((W // 2, 748), "Nghĩ nhanh nào!", font=font(32), fill=(90, 50, 30), anchor="mm")

    # nhân vật
    speaking = seg["kind"] == "line" and seg["start"] <= t < seg["end"]
    scs = [x for x in segs if x["scene"] == seg["scene"]]
    since_scene = t - scs[0]["start"]
    joy = seg["kind"] == "line" and (seg.get("laugh") or seg.get("praise"))
    lvl = 0.0
    if speaking:
        ev_ = seg.get("env")
        if ev_:
            lvl = ev_[min(len(ev_) - 1, int((t - seg["start"]) * 30))]
        else:
            lvl = 1.0 if int(t * 8) % 2 == 0 else 0.0
    for who, cx, scale in (("tom", 195, 0.70), ("vani", 535, 0.62)):
        is_sp = speaking and seg["who"] == who
        sgn = 1 if who == "vani" else -1          # chiều nghiêng vào giữa
        if is_sp:
            emo = seg.get("emotion", "happy")
        elif seg["kind"] == "pause":
            emo = "thinking"
        elif speaking:  # người nghe phản ứng theo cảm xúc người nói
            emo = {"excited": "happy", "surprised": "surprised", "sad": "sad", "thinking": "thinking"}.get(seg.get("emotion"), "happy")
            if seg.get("laugh") or seg.get("praise"):
                emo = "excited"
        else:
            emo = "happy"
        if joy:
            emo = "excited"
        opened = is_sp and lvl > 0.33
        blink = ((t + (0.7 if who == "vani" else 0)) % 3.2 < 0.14) or ((t + 1.3) % 7.1 < 0.1 and who == "tom")
        sp = draw_char(who, emo, opened, blink, script.get(f'{who}_outfit', 'default'), sc.get(f'{who}_item', script.get(f'{who}_item', '')))
        breathe = 1 + 0.012 * math.sin(t * 2.4 + (1 if who == "vani" else 0))
        stretch = 1 + 0.05 * lvl if is_sp else 1
        sw, sh = int(sp.width * scale * (2 - stretch) * breathe), int(sp.height * scale * stretch * breathe)
        sp = sp.resize((sw, sh), Image.BILINEAR)
        k0 = (t - seg["start"]) if is_sp else 9
        hop = int(26 * math.sin(math.pi * min(1.0, k0 / 0.28))) if (is_sp and k0 < 0.28) else 0   # nhún lấy đà khi bắt đầu nói
        if joy:
            bob = int(30 * abs(math.sin(t * 10 + (0.8 if who == "vani" else 0))))
        elif is_sp:
            bob = int(8 * abs(math.sin(t * 9)) + 8 * lvl) + hop
        elif speaking:
            bob = int(3 * abs(math.sin(t * 5)) + 4 * lvl)  # gật gù theo
        else:
            bob = int(4 * math.sin(t * 2 + (1 if who == "vani" else 0)))
        if since_scene < 0.45:  # vào cảnh mới: nhảy lên chào
            q = since_scene / 0.45
            bob += int(34 * math.sin(math.pi * q) * (1 - 0.4 * q)) if seg["scene"] > 0 else int(160 * (1 - q) ** 2)
        if joy:
            tilt = 7 * math.sin(t * 8 + (1 if who == "vani" else 0))
        elif is_sp:
            tilt = sgn * 3 + 3.5 * math.sin(t * 7)
        elif speaking:
            tilt = sgn * 2.5 + 1.2 * math.sin(t * 3)
        else:
            tilt = 1.5 * math.sin(t * 1.7 + (1 if who == "vani" else 0))
        sp = sp.rotate(tilt, resample=Image.BILINEAR, expand=True)
        d.ellipse([cx - sw // 3, 1140 - 12, cx + sw // 3, 1140 + 14], fill=(0, 0, 0, max(20, 45 - bob)))  # bóng
        px_, py_ = cx - sp.width // 2, 1148 - sp.height - bob
        img.paste(sp, (px_, py_), sp)
        # dấu hiệu cảm xúc trên đầu
        hx_, hy_ = cx + sgn * -0 - 0, py_ + int(sp.height * 0.10)
        if emo == "sad" and (is_sp or speaking):
            ty_ = int((t * 160) % 90)
            d.ellipse([cx + 44, py_ + int(sp.height * 0.30) + ty_, cx + 62, py_ + int(sp.height * 0.30) + ty_ + 28], fill=(110, 190, 255, 230))
        elif emo == "thinking":
            for j, r_ in enumerate((7, 11, 17)):
                d.ellipse([cx + 52 + j * 18 - r_, hy_ - 4 - j * 20 - r_, cx + 52 + j * 18 + r_, hy_ - 4 - j * 20 + r_],
                          fill=(255, 255, 255, 235), outline=(150, 150, 170, 255), width=2)
            d.text((cx + 52 + 2 * 18, hy_ - 44 - 2), "?", font=font(26), fill=(120, 90, 200), anchor="mm")
        elif emo == "surprised" and is_sp and k0 < 0.6:
            d.text((cx + sgn * -50 + 40, hy_ - 4), "!", font=font(64 + int(14 * math.sin(k0 * 14))), fill=(255, 90, 40), anchor="mm")

    # lia máy: phóng nhẹ theo từng cảnh, giật nhẹ lúc bắt đầu mỗi câu
    k_sc = min(1.0, since_scene / 6.0)
    z = 1 + 0.028 * k_sc
    if seg["kind"] == "line":
        z += 0.018 * math.exp(-(t - seg["start"]) * 9)
    if t < 0.5:
        z += 0.06 * (1 - t / 0.5) ** 2
    if z > 1.001:
        cw_, ch_ = int(W / z), int(H / z)
        ax, ay = W // 2, 260
        x0_ = int(ax - (ax / W) * cw_); y0_ = int(ay - (ay / H) * ch_)
        img = img.crop((x0_, y0_, x0_ + cw_, y0_ + ch_)).resize((W, H), Image.BILINEAR)
        d = ImageDraw.Draw(img, "RGBA")

    # 2 giây đầu: câu hỏi mở màn thật to, bật lên như pháo
    if t < 2.4 and not nosub and seg["scene"] == 0:
        hook = script.get("cover_text") or script["title"]
        q = min(1.0, t / 0.22)
        sc_ = 1 + 0.28 * math.sin(q * math.pi) * (1 - q * 0.0) if t < 0.22 else 1 + 0.03 * math.sin(t * 12)
        fade = 1.0 if t < 1.9 else max(0.0, (2.4 - t) / 0.5)
        fh = font(int(54 * sc_)); ls_ = wrap(hook, fh, 600)
        bh_ = 36 + 66 * len(ls_)
        col_ = si["color"] if si else (255, 130, 30)
        x_, y_ = int(60 + (1 - q) * -500), 176
        d.rounded_rectangle([x_ + 6, y_ + 8, x_ + 654, y_ + bh_ + 8], 40, fill=(0, 0, 0, int(60 * fade)))
        d.rounded_rectangle([x_, y_, x_ + 648, y_ + bh_], 40, fill=col_ + (int(245 * fade),), outline=(255, 255, 255, int(255 * fade)), width=6)
        for i_, ln_ in enumerate(ls_):
            d.text((x_ + 324, y_ + 18 + 33 + i_ * 66), ln_, font=fh, fill=(255, 255, 255, int(255 * fade)), anchor="mm")
        if t < 0.18:
            d.rectangle([0, 0, W, H], fill=(255, 255, 255, int(170 * (1 - t / 0.18))))

    # cảnh chào cuối: nút theo dõi nhún nhảy
    if sc.get("phase") == "outro" and not nosub:
        pul = 1 + 0.07 * math.sin(t * 8)
        bw_, bh2 = int(400 * pul), int(96 * pul)
        cx_b, cy_b = W // 2, 330
        d.rounded_rectangle([cx_b - bw_ // 2 + 5, cy_b - bh2 // 2 + 7, cx_b + bw_ // 2 + 5, cy_b + bh2 // 2 + 7], 48, fill=(0, 0, 0, 60))
        d.rounded_rectangle([cx_b - bw_ // 2, cy_b - bh2 // 2, cx_b + bw_ // 2, cy_b + bh2 // 2], 48, fill=(230, 40, 40, 255), outline=(255, 255, 255, 255), width=6)
        d.text((cx_b + 22, cy_b), "THEO DÕI", font=font(int(46 * pul)), fill="white", anchor="mm")
        bell = emoji_img("🔔", int(66 * pul)); img.paste(bell, (cx_b - bw_ // 2 + 26, cy_b - bell.height // 2), bell)

    # pháo giấy khi bé được khen hoặc khi cả nhà cười
    if seg["kind"] == "line" and (seg.get("laugh") or seg.get("praise")) and not nosub:
        pal = [(255, 90, 90), (255, 190, 40), (70, 190, 120), (80, 150, 255), (190, 100, 230), (255, 120, 190)]
        for i in range(46):
            px = (i * 97 + int(30 * math.sin(t * 3 + i))) % W
            py = int((t * 260 + i * 61) % (H + 80)) - 40
            sz = 9 + (i * 7) % 12
            c_ = pal[i % len(pal)] + (235,)
            if i % 3 == 0:
                d.ellipse([px, py, px + sz, py + sz], fill=c_)
            else:
                a_ = t * 6 + i
                dx, dy = int(sz * math.cos(a_)), int(sz * 0.6 * math.sin(a_))
                d.polygon([(px - dx, py - dy), (px + dy + 4, py + dx), (px + dx, py + dy), (px - dy - 4, py - dx)], fill=c_)

    # emoji cảm xúc bay lên cạnh người đang nói
    if seg["kind"] == "line" and seg["start"] <= t < seg["end"] and not nosub:
        pool = REACT.get(seg.get("emotion", "happy"), REACT["happy"])
        h = int(hashlib.md5(seg["text"].encode()).hexdigest()[:6], 16)
        cx = 70 if seg["who"] == "tom" else 650
        k_ = (t - seg["start"]) / max(0.4, seg["end"] - seg["start"])
        for j in range(2):
            e = emoji_img(pool[(h + j * 3) % len(pool)], 70)
            yy = int(900 - 160 * ((k_ + j * 0.5) % 1.0)); xx = cx + int(18 * math.sin(t * 5 + j * 2)) - j * 12
            img.paste(e, (xx - 35, yy), e)

    # phụ đề
    if seg["kind"] == "line" and not nosub:
        f = font(36)
        ls = wrap(seg["text"], f, 610)
        bh = 24 + len(ls) * 46
        y = 1262 - (bh + 36)
        d.rounded_rectangle([40, y, W - 40, y + bh + 36], 34, fill=(255, 255, 255, 235), outline=TAG[seg["who"]] + (255,), width=5)
        d.rounded_rectangle([60, y - 22, 60 + 130, y + 24], 22, fill=TAG[seg["who"]] + (255,))
        d.text((125, y + 1), NAME[seg["who"]], font=font(30), fill="white", anchor="mm")
        allw = seg["text"].split(); nch = sum(len(w_) + 1 for w_ in allw)
        prog = min(1.0, max(0.0, (t - seg["start"]) / max(0.3, (seg["end"] - seg["start"]) * 0.92))) if not seg.get("laugh") else 1.0
        done_ch, cum = prog * nch, 0
        for i, ln in enumerate(ls):
            ws = ln.split(); widths = [f.getlength(w_ + " ") for w_ in ws]
            x_ = W // 2 - sum(widths) / 2
            for w_, wd in zip(ws, widths):
                on = cum < done_ch
                cum += len(w_) + 1
                d.text((x_, y + 48 + i * 46), w_, font=f, fill=(255, 100, 20) if on else (60, 40, 30), anchor="lm")
                x_ += wd
    return img


def render(script, out_mp4, mode="edge"):
    os.makedirs(WORK, exist_ok=True)
    segs, audio, total = build_audio(script, mode)
    n = int(total * FPS)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", audio, "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.2f}", "-movflags", "+faststart", out_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i in range(n):
        p.stdin.write(frame(script, segs, i / FPS, total).tobytes())
    p.stdin.close(); p.wait()
    # ảnh bìa = khung giây ~1.5 + chữ cover
    cover = frame(script, segs, min(1.5, total - 0.5), total, nosub=True)
    d = ImageDraw.Draw(cover, "RGBA")
    d.rounded_rectangle([40, 505, W - 40, 635], 40, fill=(255, 120, 20, 240))
    d.text((W // 2, 570), script.get("cover_text", script["title"]), font=font(56), fill="white", anchor="mm")
    cover.save(out_mp4.replace(".mp4", "_cover.jpg"), quality=90)
    return total
