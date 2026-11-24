"""Nhân vật Tôm & Vani vẽ bằng code (không cần công cụ tạo ảnh).
Nét nhận diện:
  Tôm  - mũ len cam có hai "râu tôm", áo hoodie cam có huy hiệu chữ T, giày xanh.
  Vani - hai bím tóc to nơ kem chấm hồng, kẹp hoa vani, tàn nhang, váy kem có huy hiệu chữ V.
Muốn dùng hình riêng: bỏ PNG vào sprites/ theo tên  tom_happy_open.png, vani_sad_closed.png ...
(emotion: happy, excited, surprised, thinking, sad  |  mouth: open, closed)."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H, S = 360, 520, 4
SKIN = (255, 221, 188)
OUT = (92, 58, 44)
EMOTIONS = ("happy", "excited", "surprised", "thinking", "sad")
_cache = {}
HERE = os.path.dirname(os.path.abspath(__file__))


def _p(v):
    return [x * S for x in v]


def _font(size):
    for c in ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(c):
            return ImageFont.truetype(c, size * S)
    return ImageFont.load_default()


def draw_char(kind, emotion="happy", mouth_open=False, blink=False):
    emotion = emotion if emotion in EMOTIONS else "happy"
    custom = os.path.join(HERE, "sprites", f"{kind}_{emotion}_{'open' if mouth_open else 'closed'}.png")
    key = (kind, emotion, mouth_open, blink and not os.path.exists(custom))
    if key in _cache:
        return _cache[key]
    if os.path.exists(custom):
        img = Image.open(custom).convert("RGBA")
        _cache[key] = img
        return img

    tom = kind == "tom"
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    up = emotion in ("happy", "excited", "surprised")
    lw = 3 * S

    def ell(box, fill, outline=OUT, w=3):
        d.ellipse(_p(box), fill=fill, outline=outline, width=w * S if outline else 0)

    # ---------- chân, giày
    sock, shoe = ((255, 255, 255), (60, 130, 230)) if tom else ((255, 235, 240), (255, 120, 170))
    for x in (122, 206):
        d.rounded_rectangle(_p([x, 425, x + 34, 485]), 14 * S, fill=sock, outline=OUT, width=lw)
        d.rounded_rectangle(_p([x - 10, 475, x + 46, 512]), 18 * S, fill=shoe, outline=OUT, width=lw)
        d.arc(_p([x - 2, 480, x + 38, 506]), 200, 340, fill=(255, 255, 255), width=3 * S)  # bóng giày

    # ---------- thân
    if tom:
        body, trim = (255, 145, 45), (255, 190, 100)
        d.rounded_rectangle(_p([100, 285, 260, 450]), 50 * S, fill=body, outline=OUT, width=lw)
        d.rounded_rectangle(_p([128, 395, 232, 440]), 22 * S, fill=trim, outline=OUT, width=2 * S)  # túi hoodie
        d.arc(_p([145, 280, 215, 320]), 20, 160, fill=OUT, width=3 * S)   # cổ áo
        badge_c, letter = (255, 255, 255), "T"
    else:
        body, trim = (255, 240, 195), (255, 205, 220)
        d.polygon(_p([125, 290, 235, 290, 285, 450, 75, 450]), fill=body)
        for i in range(7):  # viền váy lượn sóng
            x0 = 75 + i * 30
            d.ellipse(_p([x0, 432, x0 + 30, 464]), fill=trim, outline=OUT, width=2 * S)
        d.line(_p([125, 290, 75, 450]), fill=OUT, width=lw); d.line(_p([235, 290, 285, 450]), fill=OUT, width=lw)
        d.rounded_rectangle(_p([118, 282, 242, 308]), 12 * S, fill=(255, 150, 190), outline=OUT, width=2 * S)  # đai váy
        badge_c, letter = (255, 255, 255), "V"
    bx, by = (180, 352) if tom else (180, 358)
    ell([bx - 24, by - 24, bx + 24, by + 24], badge_c, OUT, 3)
    f = _font(34)
    d.text((bx * S, (by + 1) * S), letter, font=f, fill=(255, 120, 30) if tom else (240, 90, 150), anchor="mm")

    # ---------- tay (ống tay + bàn tay tròn)
    sleeve = (255, 145, 45) if tom else (255, 205, 220)
    for side in (-1, 1):
        sx = 180 + side * 76
        if up:
            hx, hy = 180 + side * 128, 255
        else:
            hx, hy = 180 + side * 108, 398
        pts = _p([sx, 312, hx, hy + (18 if up else -14)])
        d.line(pts, fill=OUT, width=38 * S)
        d.line(pts, fill=sleeve, width=32 * S)
        ell([hx - 21, hy - 21, hx + 21, hy + 21], SKIN)

    # ---------- tóc sau (Vani: hai bím to)
    if not tom:
        hair = (150, 92, 55)
        for cx in (46, 314):
            side = -1 if cx < 180 else 1
            ell([cx - 42, 105, cx + 42, 245], hair)
            d.arc(_p([cx - 26, 125, cx + 26, 215]), 100 if side < 0 else -80, 260 if side < 0 else 80, fill=(190, 130, 85), width=4 * S)
            ell([cx - 14, 238, cx + 14, 262], hair)  # chóp bím
        # tai
    for cx in (48, 312):
        ell([cx - 20, 150, cx + 20, 205], SKIN)
        ell([cx - 9, 164, cx + 9, 192], (255, 190, 175), None)

    # ---------- đầu
    ell([42, 38, 318, 295], SKIN)

    # ---------- tóc / mũ
    if tom:
        hair = (80, 48, 32)
        for cx in (78, 282):  # tóc mai
            ell([cx - 16, 128, cx + 16, 178], hair, OUT, 2)
        d.chord(_p([42, 38, 318, 295]), 195, 345, fill=(255, 145, 45), outline=OUT, width=lw)
        # viền mũ len
        d.rounded_rectangle(_p([58, 108, 302, 142]), 17 * S, fill=(255, 190, 100), outline=OUT, width=lw)
        for x in range(76, 296, 22):
            d.line(_p([x, 112, x, 138]), fill=(235, 140, 50), width=3 * S)
        # râu tôm
        for side in (-1, 1):
            pts = [(180 + side * 24, 52), (180 + side * 52, 12), (180 + side * 88, 2), (180 + side * 112, 22)]
            d.line(_p([c for p in pts for c in p]), fill=OUT, width=9 * S, joint="curve")
            d.line(_p([c for p in pts for c in p]), fill=(255, 120, 60), width=5 * S, joint="curve")
            ell([180 + side * 112 - 11, 22 - 11, 180 + side * 112 + 11, 22 + 11], (255, 170, 190), OUT, 3)
        # tóc mái nhỏ dưới mũ
        for x in (150, 180, 210):
            d.pieslice(_p([x - 16, 128, x + 16, 168]), 0, 180, fill=hair, outline=OUT, width=2 * S)
    else:
        hair = (150, 92, 55)
        d.chord(_p([42, 38, 318, 295]), 190, 350, fill=hair, outline=OUT, width=lw)
        for x in range(76, 300, 38):  # mái bồng
            d.pieslice(_p([x - 26, 100, x + 26, 170]), 0, 180, fill=hair, outline=OUT, width=2 * S)
        d.arc(_p([86, 52, 232, 120]), 200, 300, fill=(200, 140, 95), width=5 * S)  # bóng tóc
        # nơ kem chấm hồng trên đỉnh hai bím
        for cx in (62, 298):
            d.polygon(_p([cx - 38, 98, cx, 120, cx - 38, 142]), fill=(255, 250, 235), outline=OUT)
            d.polygon(_p([cx + 38, 98, cx, 120, cx + 38, 142]), fill=(255, 250, 235), outline=OUT)
            d.line(_p([cx - 38, 98, cx, 120, cx - 38, 142, cx - 38, 98]), fill=OUT, width=2 * S)
            d.line(_p([cx + 38, 98, cx, 120, cx + 38, 142, cx + 38, 98]), fill=OUT, width=2 * S)
            for dx, dy in ((-24, 120), (24, 120)):
                ell([cx + dx - 5, dy - 5, cx + dx + 5, dy + 5], (255, 120, 170), None, 0)
            ell([cx - 11, 109, cx + 11, 131], (255, 215, 130), OUT, 2)
        # kẹp hoa vani
        fx, fy = 108, 100
        for a in range(5):
            import math
            px, py = fx + 17 * math.cos(a * 1.2566), fy + 17 * math.sin(a * 1.2566)
            ell([px - 11, py - 11, px + 11, py + 11], (255, 252, 240), OUT, 2)
        ell([fx - 8, fy - 8, fx + 8, fy + 8], (255, 205, 80), OUT, 2)

    # ---------- lớp mềm (má hồng, tàn nhang) với alpha
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for cx in (96, 264):
        od.ellipse(_p([cx - 30, 218, cx + 30, 252]), fill=(255, 120, 140, 150))
    if not tom:
        for cx in (96, 264):
            for dx, dy in ((-10, -4), (4, -8), (12, 2)):
                od.ellipse(_p([cx + dx - 3, 226 + dy - 3, cx + dx + 3, 226 + dy + 3]), fill=(190, 110, 80, 210))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)

    # ---------- mắt to long lanh
    for ex in (133, 227):
        ey = 190
        if blink:
            d.arc(_p([ex - 24, ey - 10, ex + 24, ey + 18]), 200, 340, fill=OUT, width=5 * S)
        elif emotion == "excited":
            d.arc(_p([ex - 24, ey - 14, ex + 24, ey + 20]), 200, 340, fill=OUT, width=6 * S)
        else:
            rx, ry, ir = (27, 34, 20) if emotion == "surprised" else (25, 31, 19)
            d.ellipse(_p([ex - rx, ey - ry, ex + rx, ey + ry]), fill="white", outline=OUT, width=3 * S)
            ox, oy = {"thinking": (6, -7), "sad": (0, 6)}.get(emotion, (0, 3))
            iris = (120, 70, 40) if tom else (95, 140, 90)
            d.ellipse(_p([ex - ir + ox, ey - ir + oy, ex + ir + ox, ey + ir + oy]), fill=iris)
            d.ellipse(_p([ex - 11 + ox, ey - 11 + oy, ex + 11 + ox, ey + 11 + oy]), fill=(25, 18, 18))
            d.ellipse(_p([ex - 10 + ox, ey - 16 + oy, ex + 2 + ox, ey - 4 + oy]), fill="white")   # ánh sáng lớn
            d.ellipse(_p([ex + 4 + ox, ey + 3 + oy, ex + 11 + ox, ey + 10 + oy]), fill="white")   # ánh sáng nhỏ
            d.arc(_p([ex - rx, ey - ry, ex + rx, ey + ry]), 195, 345, fill=OUT, width=6 * S)       # mí trên đậm
            if not tom:  # mi cong
                for k, dx in enumerate((-22, -12, 0)):
                    sgn = -1 if ex < 180 else 1
                    d.line(_p([ex + (rx - 2) * sgn, ey - 8, ex + (rx + 9) * sgn, ey - 16 - k * 3]), fill=OUT, width=3 * S)
    # lông mày
    bw = 5 * S
    L, R = (108, 158), (202, 252)
    if emotion == "surprised":
        d.line(_p([L[0], 140, L[1], 134]), fill=OUT, width=bw); d.line(_p([R[0], 134, R[1], 140]), fill=OUT, width=bw)
    elif emotion == "thinking":
        d.line(_p([L[0], 138, L[1], 128]), fill=OUT, width=bw); d.line(_p([R[0], 152, R[1], 152]), fill=OUT, width=bw)
    elif emotion == "sad":
        d.line(_p([L[0], 156, L[1], 142]), fill=OUT, width=bw); d.line(_p([R[0], 142, R[1], 156]), fill=OUT, width=bw)
    elif tom:
        d.line(_p([L[0], 148, L[1], 144]), fill=OUT, width=bw); d.line(_p([R[0], 144, R[1], 148]), fill=OUT, width=bw)
    else:
        d.arc(_p([L[0], 138, L[1], 160]), 200, 340, fill=OUT, width=bw); d.arc(_p([R[0], 138, R[1], 160]), 200, 340, fill=OUT, width=bw)

    # mũi nhỏ
    d.arc(_p([170, 218, 190, 234]), 20, 160, fill=(200, 130, 100), width=3 * S)

    # ---------- miệng
    mo, tg = (140, 35, 50), (255, 125, 135)
    if emotion == "surprised":
        r = 19 if mouth_open else 13
        ell([180 - r, 250 - r, 180 + r, 250 + r], mo, OUT, 3)
        d.ellipse(_p([170, 252, 190, 266]), fill=tg) if mouth_open else None
    elif mouth_open or emotion == "excited":
        d.chord(_p([140, 222, 220, 282]), 0, 180, fill=mo, outline=OUT, width=lw)
        d.pieslice(_p([156, 224, 204, 244]), 0, 180, fill="white")  # răng cửa
        d.ellipse(_p([160, 258, 200, 280]), fill=tg)
    elif emotion == "sad":
        d.arc(_p([150, 256, 210, 290]), 200, 340, fill=OUT, width=5 * S)
    elif emotion == "thinking":
        d.line(_p([160, 258, 200, 250]), fill=OUT, width=5 * S)
    else:
        d.arc(_p([146, 226, 214, 272]), 20, 160, fill=OUT, width=5 * S)

    out = img.resize((W, H), Image.LANCZOS)
    _cache[key] = out
    return out
