"""Nhân vật Tôm & Vani vẽ bằng code (không cần công cụ tạo ảnh).
Muốn dùng hình riêng: bỏ PNG vào sprites/ theo tên  tom_happy_open.png, vani_sad_closed.png ...
(emotion: happy, excited, surprised, thinking, sad  |  mouth: open, closed)."""
import os
from PIL import Image, ImageDraw

W, H, S = 360, 520, 3
SKIN = (255, 214, 170)
OUT = (70, 45, 35)
EMOTIONS = ("happy", "excited", "surprised", "thinking", "sad")
_cache = {}
HERE = os.path.dirname(os.path.abspath(__file__))


def _p(v):
    return [x * S for x in v]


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
    shirt = (255, 140, 40) if tom else (255, 226, 140)   # cam tôm / vàng vani
    pants = (70, 110, 200) if tom else (255, 150, 190)
    hair = (35, 28, 28) if tom else (95, 55, 35)
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    up = emotion in ("happy", "excited", "surprised")

    # chân + giày
    for x in (125, 205):
        d.rounded_rectangle(_p([x, 450, x + 32, 505]), 10 * S, fill=SKIN, outline=OUT, width=3 * S)
        d.ellipse(_p([x - 8, 490, x + 44, 520]), fill=(250, 250, 250), outline=OUT, width=3 * S)
    # thân
    if tom:
        d.rounded_rectangle(_p([105, 285, 255, 465]), 36 * S, fill=shirt, outline=OUT, width=3 * S)
        d.rounded_rectangle(_p([105, 410, 255, 465]), 20 * S, fill=pants, outline=OUT, width=3 * S)
    else:
        d.polygon(_p([120, 285, 240, 285, 280, 470, 80, 470]), fill=shirt, outline=OUT)
        d.line(_p([120, 285, 80, 470, 280, 470, 240, 285, 120, 285]), fill=OUT, width=3 * S, joint="curve")
        d.ellipse(_p([160, 330, 200, 370]), fill=pants)
    # tay
    for side in (-1, 1):
        cx = 180 + side * 92
        if up:
            d.line(_p([180 + side * 70, 310, cx + side * 14, 250]), fill=SKIN, width=26 * S)
            d.ellipse(_p([cx + side * 14 - 20, 230, cx + side * 14 + 20, 270]), fill=SKIN, outline=OUT, width=3 * S)
        else:
            d.line(_p([180 + side * 70, 310, cx + side * 6, 385]), fill=SKIN, width=26 * S)
            d.ellipse(_p([cx + side * 6 - 20, 370, cx + side * 6 + 20, 410]), fill=SKIN, outline=OUT, width=3 * S)
    # tóc sau (Vani: hai bím)
    if not tom:
        for cx in (62, 298):
            d.ellipse(_p([cx - 40, 135, cx + 40, 235]), fill=hair, outline=OUT, width=3 * S)
    # đầu
    d.ellipse(_p([60, 50, 300, 290]), fill=SKIN, outline=OUT, width=3 * S)
    d.chord(_p([60, 50, 300, 290]), 198, 342, fill=hair)
    if tom:
        for x in (120, 165, 210):
            d.polygon(_p([x, 78, x + 22, 36, x + 44, 78]), fill=hair)
    else:
        for cx in (62, 298):  # nơ
            d.polygon(_p([cx - 30, 115, cx, 135, cx - 30, 155]), fill=(255, 105, 160))
            d.polygon(_p([cx + 30, 115, cx, 135, cx + 30, 155]), fill=(255, 105, 160))
            d.ellipse(_p([cx - 9, 126, cx + 9, 144]), fill=(255, 170, 205))
    # má hồng
    for x in (88, 232):
        d.ellipse(_p([x, 212, x + 40, 238]), fill=(255, 165, 160))

    # mắt
    for ex in (135, 225):
        if blink:
            d.arc(_p([ex - 20, 178, ex + 20, 204]), 200, 340, fill=OUT, width=4 * S)
        elif emotion == "excited":
            d.arc(_p([ex - 20, 175, ex + 20, 205]), 200, 340, fill=OUT, width=5 * S)
        else:
            rx, ry, pr = (24, 28, 8) if emotion == "surprised" else (20, 24, 11)
            d.ellipse(_p([ex - rx, 188 - ry, ex + rx, 188 + ry]), fill="white", outline=OUT, width=3 * S)
            off = (6, -6) if emotion == "thinking" else (0, 4 if emotion == "sad" else 0)
            d.ellipse(_p([ex - pr + off[0], 188 - pr + off[1], ex + pr + off[0], 188 + pr + off[1]]), fill=(25, 20, 20))
            d.ellipse(_p([ex - 3 + off[0], 183 + off[1], ex + 3 + off[0], 189 + off[1]]), fill="white")
    # lông mày
    bw = 4 * S
    if emotion == "surprised":
        d.line(_p([112, 140, 158, 136]), fill=OUT, width=bw); d.line(_p([202, 136, 248, 140]), fill=OUT, width=bw)
    elif emotion == "thinking":
        d.line(_p([112, 135, 158, 128]), fill=OUT, width=bw); d.line(_p([202, 150, 248, 150]), fill=OUT, width=bw)
    elif emotion == "sad":
        d.line(_p([112, 152, 158, 140]), fill=OUT, width=bw); d.line(_p([202, 140, 248, 152]), fill=OUT, width=bw)
    else:
        d.line(_p([112, 146, 158, 144]), fill=OUT, width=bw); d.line(_p([202, 144, 248, 146]), fill=OUT, width=bw)

    # miệng
    mo, mc = (150, 40, 55), (245, 120, 130)
    if emotion == "surprised":
        r = 17 if mouth_open else 12
        d.ellipse(_p([180 - r, 238 - r, 180 + r, 238 + r]), fill=mo, outline=OUT, width=3 * S)
    elif mouth_open or emotion == "excited":
        d.chord(_p([145, 205, 215, 262]), 0, 180, fill=mo, outline=OUT, width=3 * S)
        d.ellipse(_p([162, 240, 198, 258]), fill=mc)
    elif emotion == "sad":
        d.arc(_p([152, 236, 208, 268]), 200, 340, fill=OUT, width=4 * S)
    elif emotion == "thinking":
        d.line(_p([160, 240, 200, 234]), fill=OUT, width=4 * S)
    else:
        d.arc(_p([148, 212, 212, 252]), 20, 160, fill=OUT, width=4 * S)

    out = img.resize((W, H), Image.LANCZOS)
    _cache[key] = out
    return out
