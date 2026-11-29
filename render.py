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


async def _edge(text, v, mp3, plain=False):
    import edge_tts
    kw = {} if plain else dict(rate=v["rate"], pitch=v["pitch"])
    await asyncio.wait_for(edge_tts.Communicate(text, v["voice"], **kw).save(mp3), 30)


def _clean(text):
    """Bỏ emoji/ký tự lạ làm edge-tts báo NoAudioReceived; giữ chữ, số và dấu câu thường."""
    t = re.sub(r"[^\w\s,.!?:;'\-()%]", " ", text)
    return re.sub(r"\s+", " ", t).strip() or text


def tts(who, text, mode):
    os.makedirs(WORK, exist_ok=True)
    h = hashlib.md5(f"{mode}|{who}|{text}".encode()).hexdigest()[:12]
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
                asyncio.run(_edge(clean, v, mp3, plain))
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


def build_audio(script, mode):
    """Trả về (segments, audio_wav, tổng_giây)."""
    segs, t, files = [], 0.0, []
    sil = os.path.join(WORK, "sil_gap.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(GAP), sil])
    for si, sc in enumerate(script["scenes"]):
        for ln in sc["lines"]:
            wav = tts(ln["who"], ln["text"], mode)
            d = duration(wav)
            segs.append(dict(kind="line", start=t, end=t + d, scene=si, who=ln["who"], text=ln["text"],
                             emotion=ln.get("emotion", "happy")))
            files += [wav, sil]; t += d + GAP
        p = float(sc.get("pause_seconds", 0) or 0)
        if p > 0:
            f = os.path.join(WORK, f"sil_{p}.wav")
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(p), f])
            segs.append(dict(kind="pause", start=t, end=t + p, scene=si)); files.append(f); t += p
    lst = os.path.join(WORK, "list.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    voice = os.path.join(WORK, "voice.wav")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", voice])
    total = duration(voice) + 0.6
    music = next((os.path.join(HERE, "music", m) for m in sorted(os.listdir(os.path.join(HERE, "music")))
                  if m.lower().endswith((".mp3", ".wav", ".m4a"))), None) if os.path.isdir(os.path.join(HERE, "music")) else None
    mixed = os.path.join(WORK, "mixed.wav")
    if music:  # nhạc nền nhỏ, lặp vòng, không lấn lời
        run(["ffmpeg", "-y", "-i", voice, "-stream_loop", "-1", "-i", music, "-filter_complex",
             f"[0:a]apad=pad_dur=0.8[v];[1:a]volume=0.10,atrim=0:{total}[m];[v][m]amix=inputs=2:duration=first:normalize=0", "-ar", "24000", mixed])
    else:
        run(["ffmpeg", "-y", "-i", voice, "-af", "apad=pad_dur=0.6", "-ar", "24000", mixed])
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
    seg = next((s for s in segs if s["start"] <= t < s["end"] + GAP), segs[-1])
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
        cw = 250 if not props else 215
        cx0 = (W - cw) // 2 if not props else 28
        cy0 = 178 if not props else 190
        d.rounded_rectangle([cx0 + 6, cy0 + 8, cx0 + cw + 6, cy0 + cw + 8], 40, fill=(0, 0, 0, 50))
        d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + cw], 40, fill=(255, 255, 255, 250), outline=col + (255,), width=10)
        fb = font(int(cw * 0.78))
        pulse = 1 + 0.04 * math.sin(t * 6) if seg["kind"] == "line" else 1
        fb = font(int(cw * 0.78 * pulse))
        txt = big if big.isdigit() else (big[0].upper() + big[1:].lower() if len(big) == 1 else big)
        if len(big) == 1 and not big.isdigit():  # chữ hoa + chữ thường
            txt = big[0].upper() + big[0].lower()
        fsz = int(cw * (0.55 if len(txt) > 1 else 0.78) * pulse)
        while fsz > 24 and font(fsz).getlength(txt) > cw - 34:  # chữ dài (vần, phép tính) thì thu nhỏ cho vừa thẻ
            fsz -= 4
        fb = font(fsz)
        d.text((cx0 + cw // 2, cy0 + cw // 2 + 6), txt, font=fb, fill=col + (255,), anchor="mm")
        if props:
            rx0, rw = cx0 + cw + 10, W - (cx0 + cw + 10) - 12

    # đồ vật (emoji) — count_up: hiện dần từng cái trong cảnh
    if props:
        n = len(props)
        shown = n
        if sc.get("count_up"):
            sc_segs = [s for s in segs if s["scene"] == seg["scene"]]
            a, b = sc_segs[0]["start"], sc_segs[-1]["end"]
            rt = reveal_times(segs, seg["scene"]) if sc.get("numbers", True) else []
            if rt:  # hiện đúng theo số đang được đọc
                shown = min(n, max([1] + [k for tt, k in rt if t >= tt]))
            else:
                shown = min(n, max(1, int((t - a) / max(0.1, (b - a)) * (n + 1)) + 1)) if t >= a else 1
        size = 200 if n <= 3 else 150 if n <= 6 else 105
        per_row = 3 if n <= 6 else 5 if n <= 10 else 6 if n <= 12 else 7 if n <= 15 else 8
        avail = rw if rw < W else 680
        size = min(size, avail // per_row - 14)
        rows = [props[i:i + per_row] for i in range(0, n, per_row)]
        y0 = 300 - (len(rows) * (size + 10)) // 2 + 20
        k = 0
        for r_, row in enumerate(rows):
            x0 = rx0 + rw // 2 - (len(row) * (size + 16)) // 2
            for c, ch in enumerate(row):
                k += 1
                if k > shown:
                    continue
                bounce = int(10 * abs(math.sin(t * 4 + k))) if seg["kind"] == "line" else 0
                e = emoji_img(ch, size)
                img.paste(e, (x0 + c * (size + 16), y0 + r_ * (size + 10) - bounce), e)
                if sc.get("count_up") and n > 1 and sc.get("numbers", True):  # số đếm nhỏ dưới mỗi vật
                    d.text((x0 + c * (size + 16) + size // 2, y0 + r_ * (size + 10) + size + 2 - bounce),
                           str(k), font=font(34), fill=(90, 50, 30), anchor="mm")

    # đếm ngược suy nghĩ
    if seg["kind"] == "pause":
        left = max(0, seg["end"] - t)
        d.ellipse([W // 2 - 75, 500, W // 2 + 75, 650], fill=(255, 255, 255, 235), outline=(255, 140, 40, 255), width=8)
        d.text((W // 2, 575), str(int(math.ceil(left))), font=font(110), fill=(255, 120, 20), anchor="mm")
        d.text((W // 2, 685), "Nghĩ nhanh nào!", font=font(40), fill=(90, 50, 30), anchor="mm")

    # nhân vật
    speaking = seg["kind"] == "line" and seg["start"] <= t < seg["end"]
    for who, cx, scale in (("tom", 195, 0.70), ("vani", 535, 0.62)):
        is_sp = speaking and seg["who"] == who
        emo = seg.get("emotion", "happy") if is_sp else ("thinking" if seg["kind"] == "pause" else
                                                          ("happy" if seg["kind"] == "line" else "happy"))
        opened = is_sp and int(t * 8) % 2 == 0
        blink = (t + (0.7 if who == "vani" else 0)) % 3.2 < 0.14
        sp = draw_char(who, emo, opened, blink, script.get(f'{who}_outfit', 'default'), sc.get(f'{who}_item', script.get(f'{who}_item', '')))
        sw, sh = int(sp.width * scale), int(sp.height * scale)
        sp = sp.resize((sw, sh), Image.BILINEAR)
        bob = int(14 * abs(math.sin(t * 9))) if is_sp else int(4 * math.sin(t * 2 + (1 if who == "vani" else 0)))
        tilt = 4 * math.sin(t * 7) if is_sp else 0
        sp = sp.rotate(tilt, resample=Image.BILINEAR, expand=True)
        d.ellipse([cx - sw // 3, 1140 - 12, cx + sw // 3, 1140 + 14], fill=(0, 0, 0, 45))  # bóng
        img.paste(sp, (cx - sp.width // 2, 1148 - sp.height - bob), sp)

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
        f = font(38)
        ls = wrap(seg["text"], f, 600)
        bh = 36 + len(ls) * 50
        y = 488
        d.rounded_rectangle([40, y, W - 40, y + bh + 36], 34, fill=(255, 255, 255, 235), outline=TAG[seg["who"]] + (255,), width=5)
        d.rounded_rectangle([60, y - 22, 60 + 130, y + 24], 22, fill=TAG[seg["who"]] + (255,))
        d.text((125, y + 1), NAME[seg["who"]], font=font(30), fill="white", anchor="mm")
        for i, ln in enumerate(ls):
            d.text((W // 2, y + 44 + 22 + i * 50), ln, font=f, fill=(60, 40, 30), anchor="mm")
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
