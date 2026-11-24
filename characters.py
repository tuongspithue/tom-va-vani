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


def draw_char(kind, emotion="happy", mouth_open=False, blink=False, outfit="default", item=""):
    emotion = emotion if emotion in EMOTIONS else "happy"
    outfit = outfit if outfit in OUTFITS else "default"
    item = item if item in ITEMS else ""
    custom = os.path.join(HERE, "sprites", f"{kind}_{emotion}_{'open' if mouth_open else 'closed'}.png")
    if outfit != "default" or item:
        custom = ""
    key = (kind, emotion, mouth_open, blink and not (custom and os.path.exists(custom)), outfit, item)
    if key in _cache:
        return _cache[key]
    if custom and os.path.exists(custom):
        img = Image.open(custom).convert("RGBA")
        _cache[key] = img
        return img

    tom = kind == "tom"
    of = OUTFITS[outfit]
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
        body, trim = of.get("body", (255, 145, 45)), of.get("trim", (255, 190, 100))
        d.rounded_rectangle(_p([100, 285, 260, 450]), 50 * S, fill=body, outline=OUT, width=lw)
        d.rounded_rectangle(_p([128, 395, 232, 440]), 22 * S, fill=trim, outline=OUT, width=2 * S)  # túi hoodie
        d.arc(_p([145, 280, 215, 320]), 20, 160, fill=OUT, width=3 * S)   # cổ áo
        badge_c, letter = (255, 255, 255), "T"
    else:
        body, trim = of.get("body", (255, 240, 195)), of.get("trim", (255, 205, 220))
        d.polygon(_p([125, 290, 235, 290, 285, 450, 75, 450]), fill=body)
        for i in range(7):  # viền váy lượn sóng
            x0 = 75 + i * 30
            d.ellipse(_p([x0, 432, x0 + 30, 464]), fill=trim, outline=OUT, width=2 * S)
        d.line(_p([125, 290, 75, 450]), fill=OUT, width=lw); d.line(_p([235, 290, 285, 450]), fill=OUT, width=lw)
        d.rounded_rectangle(_p([118, 282, 242, 308]), 12 * S, fill=(255, 150, 190), outline=OUT, width=2 * S)  # đai váy
        badge_c, letter = (255, 255, 255), "V"
    _body_extra(d, outfit, tom)
    bx, by = (180, 352) if tom else (180, 358)
    ell([bx - 24, by - 24, bx + 24, by + 24], badge_c, OUT, 3)
    f = _font(34)
    d.text((bx * S, (by + 1) * S), letter, font=f, fill=(255, 120, 30) if tom else (240, 90, 150), anchor="mm")

    # ---------- tay (ống tay + bàn tay tròn)
    sleeve = of.get("sleeve", (255, 145, 45) if tom else (255, 205, 220))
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
        if of.get("hat"):
            d.chord(_p([42, 38, 318, 295]), 190, 350, fill=hair, outline=OUT, width=lw)
            _hat(d, outfit)
        else:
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
        if of.get("hat"):  # râu tôm luôn thò ra khỏi mũ: nét nhận diện của Tôm
            for side in (-1, 1):
                pts = [(180 + side * 24, 40), (180 + side * 46, 8), (180 + side * 72, 0), (180 + side * 92, 18)]
                d.line(_p([c for p in pts for c in p]), fill=OUT, width=9 * S, joint="curve")
                d.line(_p([c for p in pts for c in p]), fill=(255, 120, 60), width=5 * S, joint="curve")
                ell([180 + side * 92 - 10, 18 - 10, 180 + side * 92 + 10, 18 + 10], (255, 170, 190), OUT, 3)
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
        if of.get("hat"):
            _hat(d, outfit)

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

    if item:
        sd = -1 if not tom else 1   # tay phía trong, gần nhau
        hx = 180 + sd * 128 if up else 180 + sd * 108
        hy = 255 if up else 398
        _item(d, item, hx, hy, -sd)  # đồ vật nghiêng vào trong cho khỏi tràn khung
        ell([hx - 20, hy - 20, hx + 20, hy + 20], SKIN)  # nắm tay đè lên cán
        d.arc(_p([hx - 12, hy - 12, hx + 12, hy + 4]), 200, 340, fill=OUT, width=2 * S)

    out = img.resize((W, H), Image.LANCZOS)
    _cache[key] = out
    return out


# ======================================================================
# TRANG PHỤC + PHỤ KIỆN CẦM TAY
# ======================================================================
OUTFITS = {
    "default": {},
    "chef": dict(body=(255, 255, 255), trim=(235, 235, 235), sleeve=(255, 255, 255), hat=True),
    "doctor": dict(body=(245, 250, 255), trim=(170, 215, 245), sleeve=(245, 250, 255), hat=True),
    "explorer": dict(body=(140, 190, 90), trim=(190, 225, 140), sleeve=(140, 190, 90), hat=True),
    "rain": dict(body=(255, 215, 50), trim=(255, 235, 120), sleeve=(255, 215, 50), hat=True),
    "pajama": dict(body=(150, 190, 255), trim=(205, 222, 255), sleeve=(150, 190, 255), hat=True),
    "sport": dict(body=(240, 80, 80), trim=(255, 255, 255), sleeve=(240, 80, 80), hat=True),
    "party": dict(body=(180, 120, 235), trim=(255, 170, 215), sleeve=(180, 120, 235), hat=True),
}
ITEMS = ("magnifier", "balloon", "wand", "flower", "book", "flag", "brush", "umbrella")


def _star(d, cx, cy, r, fill, outline=OUT, w=2):
    import math
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts += [cx + rr * math.cos(a), cy + rr * math.sin(a)]
    d.polygon(_p(pts), fill=fill, outline=outline)
    if outline:
        d.line(_p(pts + pts[:2]), fill=outline, width=w * S)


def _body_extra(d, outfit, tom):
    lw = 3 * S
    x0, x1 = (106, 254) if tom else (94, 266)
    if outfit == "chef":
        d.rounded_rectangle(_p([122, 300, 238, 448]), 20 * S, fill=(255, 255, 255), outline=OUT, width=lw)
        d.line(_p([150, 300, 150, 288]), fill=OUT, width=2 * S); d.line(_p([210, 300, 210, 288]), fill=OUT, width=2 * S)
    elif outfit == "doctor":
        d.line(_p([146, 296, 150, 340, 138, 384]), fill=(120, 130, 145), width=5 * S, joint="curve")
        d.ellipse(_p([128, 380, 150, 402]), fill=(200, 210, 220), outline=OUT, width=2 * S)
        d.line(_p([180, 300, 180, 446]), fill=(170, 215, 245), width=3 * S)
    elif outfit == "explorer":
        if tom:
            polys = [[(108, 300), (152, 300), (152, 430), (110, 430)], [(208, 300), (252, 300), (250, 430), (208, 430)]]
        else:
            polys = [[(126, 298), (152, 298), (152, 400), (112, 400)], [(208, 298), (234, 298), (248, 400), (208, 400)]]
        for p in polys:
            d.polygon(_p([c for q in p for c in q]), fill=(176, 128, 72), outline=OUT)
            d.line(_p([c for q in p + [p[0]] for c in q]), fill=OUT, width=3 * S)
        for px in ((118, 392), (214, 392)) if tom else ((122, 362), (212, 362)):
            d.rounded_rectangle(_p([px[0], px[1], px[0] + 28, px[1] + 26]), 6 * S, fill=(210, 165, 100), outline=OUT, width=2 * S)
    elif outfit == "rain":
        d.line(_p([180, 300, 180, 446]), fill=OUT, width=3 * S)
        for yy in (330, 370, 410):
            d.ellipse(_p([172, yy - 5, 188, yy + 11]), fill=(230, 120, 40), outline=OUT, width=2 * S)
    elif outfit == "pajama":
        for sx, sy, r in ((124, 330, 11), (232, 322, 9), (140, 410, 9), (222, 405, 12), (180, 440, 8)):
            _star(d, sx, sy, r, (255, 240, 140), OUT, 2)
    elif outfit == "sport":
        d.line(_p([x0, 412, x1, 412]), fill=(255, 255, 255), width=9 * S)
        d.line(_p([x0 + 3, 428, x1 - 3, 428]), fill=(255, 255, 255), width=6 * S)
    elif outfit == "party":
        for sx, sy, c in ((126, 322, (255, 230, 90)), (234, 330, (110, 220, 245)), (136, 405, (255, 140, 190)),
                          (226, 410, (255, 230, 90)), (180, 438, (110, 220, 245))):
            d.ellipse(_p([sx - 7, sy - 7, sx + 7, sy + 7]), fill=c, outline=OUT, width=2 * S)


def _hat(d, outfit):
    lw = 3 * S
    if outfit == "chef":
        for box in ([86, 24, 172, 104], [138, 4, 224, 96], [190, 24, 274, 104]):
            d.ellipse(_p(box), fill=(255, 255, 255), outline=OUT, width=lw)
        d.rounded_rectangle(_p([92, 88, 268, 134]), 16 * S, fill=(255, 255, 255), outline=OUT, width=lw)
        d.line(_p([130, 100, 130, 124]), fill=(220, 220, 220), width=3 * S); d.line(_p([180, 100, 180, 124]), fill=(220, 220, 220), width=3 * S)
        d.line(_p([230, 100, 230, 124]), fill=(220, 220, 220), width=3 * S)
    elif outfit == "doctor":
        d.rounded_rectangle(_p([96, 66, 264, 134]), 22 * S, fill=(255, 255, 255), outline=OUT, width=lw)
        d.rounded_rectangle(_p([168, 82, 192, 120]), 4 * S, fill=(235, 60, 70))
        d.rounded_rectangle(_p([156, 94, 204, 108]), 4 * S, fill=(235, 60, 70))
    elif outfit in ("explorer", "rain"):
        crown, band = ((205, 170, 100), (130, 85, 50)) if outfit == "explorer" else ((255, 205, 40), (240, 130, 30))
        d.pieslice(_p([98, 28, 262, 160]), 180, 360, fill=crown, outline=OUT, width=lw)
        d.rectangle(_p([100, 90, 260, 108]), fill=band, outline=OUT, width=2 * S)
        d.ellipse(_p([46, 98, 314, 144]), fill=crown, outline=OUT, width=lw)
        d.arc(_p([120, 44, 240, 100]), 200, 290, fill=(255, 255, 255), width=4 * S)
    elif outfit == "pajama":
        d.polygon(_p([92, 130, 100, 84, 158, 50, 236, 44, 296, 66, 330, 104, 268, 130]), fill=(110, 150, 240), outline=OUT)
        d.line(_p([92, 130, 100, 84, 158, 50, 236, 44, 296, 66, 330, 104, 268, 130]), fill=OUT, width=lw)
        d.ellipse(_p([318, 92, 352, 126]), fill=(255, 255, 255), outline=OUT, width=lw)
        d.rounded_rectangle(_p([86, 112, 276, 140]), 14 * S, fill=(255, 255, 255), outline=OUT, width=lw)
        _star(d, 190, 84, 18, (255, 235, 120))
    elif outfit == "sport":
        d.rounded_rectangle(_p([56, 98, 304, 130]), 14 * S, fill=(235, 70, 70), outline=OUT, width=lw)
        d.line(_p([60, 108, 300, 108]), fill=(255, 255, 255), width=4 * S)
        d.line(_p([60, 120, 300, 120]), fill=(255, 255, 255), width=4 * S)
    elif outfit == "party":
        d.polygon(_p([132, 108, 228, 108, 180, 16]), fill=(255, 120, 170), outline=OUT)
        d.line(_p([132, 108, 228, 108, 180, 16, 132, 108]), fill=OUT, width=lw)
        for cx, cy, c in ((172, 80, (255, 235, 100)), (192, 56, (110, 220, 245)), (160, 100, (110, 220, 245)), (200, 90, (255, 235, 100))):
            d.ellipse(_p([cx - 6, cy - 6, cx + 6, cy + 6]), fill=c)
        d.ellipse(_p([166, 2, 194, 30]), fill=(255, 220, 80), outline=OUT, width=2 * S)


def _item(d, name, x, y, sd):
    lw = 3 * S
    ln = lambda pts, col, w: d.line(_p(pts), fill=col, width=w * S)
    el = lambda b, f, o=OUT, w=3: d.ellipse(_p(b), fill=f, outline=o, width=w * S if o else 0)
    if name == "magnifier":
        ln([x, y, x + sd * 10, y - 46], OUT, 14); ln([x, y, x + sd * 10, y - 46], (150, 95, 55), 9)
        cx, cy = x + sd * 18, y - 84
        el([cx - 36, cy - 36, cx + 36, cy + 36], (255, 195, 60))
        el([cx - 27, cy - 27, cx + 27, cy + 27], (215, 242, 255), OUT, 2)
        d.arc(_p([cx - 17, cy - 17, cx + 17, cy + 17]), 200, 260, fill=(255, 255, 255), width=5 * S)
    elif name == "balloon":
        ln([x, y, x + sd * 4, y - 70, x + sd * 14, y - 100], (120, 110, 110), 2)
        cx, cy = x + sd * 16, y - 150
        d.polygon(_p([cx - 8, cy + 42, cx + 8, cy + 42, cx, cy + 54]), fill=(235, 60, 80), outline=OUT)
        el([cx - 38, cy - 48, cx + 38, cy + 46], (250, 70, 90))
        d.arc(_p([cx - 24, cy - 34, cx + 4, cy - 8]), 200, 280, fill=(255, 255, 255), width=5 * S)
    elif name == "wand":
        ln([x, y + 6, x + sd * 10, y - 78], OUT, 12); ln([x, y + 6, x + sd * 10, y - 78], (255, 150, 200), 7)
        _star(d, x + sd * 12, y - 104, 36, (255, 225, 70), OUT, 3)
        for dx, dy in ((-34, -128), (40, -92), (28, -142)):
            _star(d, x + sd * 12 + dx, y + dy + 10, 9, (255, 245, 170), None)
    elif name == "flower":
        ln([x, y, x + sd * 6, y - 78], OUT, 10); ln([x, y, x + sd * 6, y - 78], (80, 175, 80), 6)
        d.polygon(_p([x + sd * 3, y - 40, x + sd * 34, y - 56, x + sd * 10, y - 26]), fill=(100, 195, 90), outline=OUT)
        import math
        cx, cy = x + sd * 6, y - 100
        for a in range(6):
            px, py = cx + 22 * math.cos(a * 1.0472), cy + 22 * math.sin(a * 1.0472)
            el([px - 16, py - 16, px + 16, py + 16], (255, 140, 185), OUT, 2)
        el([cx - 13, cy - 13, cx + 13, cy + 13], (255, 215, 70), OUT, 2)
    elif name == "book":
        d.rounded_rectangle(_p([x - 36, y - 84, x + 36, y - 4]), 8 * S, fill=(70, 140, 235), outline=OUT, width=lw)
        d.rectangle(_p([x - 30, y - 8, x + 34, y - 2]), fill=(255, 255, 255), outline=OUT, width=2 * S)
        ln([x - 26, y - 84, x - 26, y - 4], OUT, 2)
        _star(d, x + 4, y - 44, 16, (255, 225, 70), OUT, 2)
    elif name == "flag":
        ln([x, y + 10, x, y - 118], OUT, 10); ln([x, y + 10, x, y - 118], (150, 95, 55), 6)
        pts = [x, y - 118, x + sd * 66, y - 100, x, y - 72]
        d.polygon(_p(pts), fill=(250, 80, 90), outline=OUT)
        d.line(_p(pts + pts[:2]), fill=OUT, width=lw)
        _star(d, x + sd * 22, y - 99, 9, (255, 235, 120), None)
    elif name == "brush":
        ln([x, y + 4, x + sd * 8, y - 66], OUT, 12); ln([x, y + 4, x + sd * 8, y - 66], (225, 160, 80), 7)
        d.polygon(_p([x + sd * 3, y - 54, x + sd * 13, y - 54, x + sd * 14, y - 76, x + sd * 2, y - 76]), fill=(190, 195, 205), outline=OUT)
        el([x + sd * 8 - 14, y - 106, x + sd * 8 + 14, y - 70], (255, 90, 160), OUT, 2)
        el([x + sd * 36 - 7, y - 34 - 7, x + sd * 36 + 7, y - 34 + 7], (255, 90, 160), None)
    elif name == "umbrella":
        cx = x + sd * 22
        ln([x, y + 12, cx, y - 92], OUT, 9); ln([x, y + 12, cx, y - 92], (120, 90, 70), 5)
        cols = [(250, 90, 100), (255, 255, 255)] * 3
        for i, c in enumerate(cols):
            d.pieslice(_p([cx - 58, y - 156, cx + 58, y - 40]), 180 + i * 30, 210 + i * 30, fill=c, outline=OUT)
        d.arc(_p([cx - 58, y - 156, cx + 58, y - 40]), 180, 360, fill=OUT, width=lw)
        d.line(_p([cx - 58, y - 98, cx + 58, y - 98]), fill=OUT, width=2 * S)
