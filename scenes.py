"""Bối cảnh quen thuộc với tuổi thơ (vẽ bằng code, 720x1280). Nhân vật đứng trên nền đất y≈1125-1148,
đồ vật (emoji) ở giữa y≈180-430, phụ đề y≈488-700 nên chi tiết lớn đặt ở rìa và dải y 700-1125."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
GY = 1125  # mặt đất
OUT = (110, 80, 60)
SCENES = ("vuon", "phong_khach", "bep", "lop_hoc", "san_choi", "dong_que", "bien", "phong_ngu", "cho_que", "troi_mua")


def _font(size):
    for c in ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _grad(top, bot, y0=0, y1=H):
    img = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        k = (y - y0) / max(1, y1 - y0)
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - k) + bot[i] * k) for i in range(3)))
    return img


def _cloud(d, x, y, s=1.0, col=(255, 255, 255, 235)):
    for dx, dy, r in ((0, 0, 34), (36, -14, 42), (80, 0, 34), (40, 10, 34)):
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=col)


def _tree(d, x, base, s=1.0, crown=(80, 180, 90)):
    d.rounded_rectangle([x - 14 * s, base - 150 * s, x + 14 * s, base], 8, fill=(150, 100, 60), outline=OUT, width=3)
    for dx, dy, r in ((0, -190, 70), (-52, -140, 52), (52, -140, 52)):
        d.ellipse([x + (dx - r) * s, base + dy * s - r * s, x + (dx + r) * s, base + dy * s + r * s], fill=crown, outline=OUT, width=3)


def _flower(d, x, y, col=(255, 130, 170)):
    d.line([x, y, x, y + 34], fill=(70, 160, 70), width=4)
    for a in range(5):
        px, py = x + 10 * math.cos(a * 1.2566), y + 10 * math.sin(a * 1.2566)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col)
    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 220, 80))


def _sun(d, x, y, r=60):
    for i in range(12):
        a = i * math.pi / 6
        d.line([x + (r + 8) * math.cos(a), y + (r + 8) * math.sin(a), x + (r + 28) * math.cos(a), y + (r + 28) * math.sin(a)],
               fill=(255, 210, 70), width=6)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 225, 90), outline=(255, 190, 60), width=4)


def _ground(d, col, edge, y=GY):
    d.rectangle([0, y, W, H], fill=col)
    d.rectangle([0, y, W, y + 18], fill=edge)


def vuon(rnd):
    img = _grad((150, 215, 255), (225, 245, 255)); d = ImageDraw.Draw(img, "RGBA")
    _sun(d, 600, 190); _cloud(d, 70, 200, 1.0); _cloud(d, 400, 140, 0.8)
    d.ellipse([-200, 760, 520, 1300], fill=(140, 210, 120)); d.ellipse([260, 820, 960, 1300], fill=(120, 195, 110))
    _tree(d, 90, 1000, 1.2)
    _ground(d, (110, 195, 100), (150, 225, 130))
    for x in range(-10, W, 54):  # hàng rào gỗ
        d.polygon([x, 1010, x + 20, 985, x + 40, 1010, x + 40, 1130, x, 1130], fill=(255, 250, 235), outline=OUT)
    d.rectangle([0, 1040, W, 1054], fill=(255, 250, 235), outline=OUT); d.rectangle([0, 1090, W, 1104], fill=(255, 250, 235), outline=OUT)
    for _ in range(14):
        _flower(d, rnd.randint(10, 700), rnd.randint(1135, 1250), rnd.choice([(255, 130, 170), (255, 200, 70), (255, 255, 255), (170, 140, 255)]))
    return img


def phong_khach(rnd):
    img = Image.new("RGB", (W, H), (255, 236, 205)); d = ImageDraw.Draw(img, "RGBA")
    for y in range(120, 1000, 80):
        for x in range(20 + (y // 80 % 2) * 40, W, 80):
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 205, 175, 160))
    d.rectangle([0, 900, W, GY], fill=(245, 205, 150))                       # ốp tường
    d.rounded_rectangle([430, 150, 670, 400], 14, fill=(170, 225, 255), outline=OUT, width=6)   # cửa sổ
    d.line([550, 150, 550, 400], fill=OUT, width=5); d.line([430, 275, 670, 275], fill=OUT, width=5)
    d.polygon([430, 150, 500, 150, 470, 400, 430, 400], fill=(255, 150, 170)); d.polygon([670, 150, 600, 150, 630, 400, 670, 400], fill=(255, 150, 170))
    for x, y, c in ((40, 150, (255, 200, 120)), (150, 170, (190, 225, 190))):  # khung ảnh
        d.rounded_rectangle([x, y, x + 90, y + 110], 8, fill=(255, 255, 255), outline=(150, 100, 60), width=6)
        d.ellipse([x + 22, y + 24, x + 68, y + 70], fill=c)
    _ground(d, (190, 140, 90), (215, 165, 110))
    for x in range(0, W, 120):
        d.line([x, GY + 18, x - 40, H], fill=(165, 115, 70), width=3)
    d.rounded_rectangle([60, 830, 660, GY + 6], 50, fill=(120, 190, 200), outline=OUT, width=4)       # ghế sofa
    d.rounded_rectangle([20, 900, 120, GY + 10], 30, fill=(95, 165, 180), outline=OUT, width=4)
    d.rounded_rectangle([600, 900, 700, GY + 10], 30, fill=(95, 165, 180), outline=OUT, width=4)
    d.rounded_rectangle([250, 855, 360, 940], 24, fill=(255, 200, 120), outline=OUT, width=3)
    d.rounded_rectangle([390, 855, 500, 940], 24, fill=(255, 150, 170), outline=OUT, width=3)
    d.rectangle([20, 600, 34, 900], fill=(150, 100, 60)); d.polygon([-10, 600, 70, 600, 52, 520, 8, 520], fill=(255, 235, 150), outline=OUT)  # đèn
    return img


def bep(rnd):
    img = Image.new("RGB", (W, H), (205, 235, 250)); d = ImageDraw.Draw(img, "RGBA")
    for y in range(110, 960, 70):
        for x in range(0, W, 70):
            d.rectangle([x, y, x + 66, y + 66], outline=(170, 210, 235), width=3)
    d.rectangle([0, 110, W, 130], fill=(150, 100, 60))   # thanh treo
    for x, c in ((70, (230, 110, 90)), (200, (170, 180, 190)), (340, (255, 190, 80))):
        d.line([x, 130, x, 170], fill=OUT, width=4); d.ellipse([x - 38, 165, x + 38, 235], fill=c, outline=OUT, width=4)
    d.rounded_rectangle([450, 150, 670, 400], 14, fill=(170, 225, 255), outline=OUT, width=6); _sun(d, 560, 270, 36)
    d.rounded_rectangle([450, 150, 670, 400], 14, outline=OUT, width=6)
    _ground(d, (235, 200, 150), (250, 225, 180))
    d.rounded_rectangle([-20, 880, W + 20, GY + 8], 14, fill=(255, 190, 120), outline=OUT, width=4)   # quầy bếp
    d.rectangle([-20, 862, W + 20, 892], fill=(250, 245, 235), outline=OUT, width=4)
    for x in range(40, W, 160):
        d.rounded_rectangle([x, 920, x + 120, 1100], 12, outline=OUT, width=3); d.ellipse([x + 100, 1000, x + 110, 1010], fill=OUT)
    d.rounded_rectangle([540, 770, 640, 862], 10, fill=(240, 90, 90), outline=OUT, width=4); d.rectangle([530, 760, 650, 776], fill=(200, 60, 60), outline=OUT, width=3)  # nồi
    d.rectangle([60, 800, 120, 862], fill=(255, 235, 150), outline=OUT, width=3)
    return img


def lop_hoc(rnd):
    img = Image.new("RGB", (W, H), (255, 244, 205)); d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 740, W, GY], fill=(250, 225, 160))
    d.rounded_rectangle([30, 130, 690, 470], 18, fill=(60, 130, 100), outline=(160, 105, 60), width=14)
    d.rectangle([60, 462, 660, 478], fill=(160, 105, 60))
    f = _font(60)
    for t, x, y in (("A B C", 120, 190), ("1 2 3", 520, 190), ("♥", 100, 400), ("☆", 610, 400)):
        d.text((x, y), t, font=f, fill=(255, 255, 255, 120), anchor="mm")
    d.ellipse([610, 60, 690, 140], fill=(255, 255, 255), outline=OUT, width=5); d.line([650, 100, 650, 78], fill=OUT, width=4); d.line([650, 100, 668, 106], fill=OUT, width=4)  # đồng hồ
    _ground(d, (205, 150, 95), (230, 180, 120))
    for x in (30, 480):  # bàn học nhỏ
        d.rounded_rectangle([x, 960, x + 200, 1000], 10, fill=(240, 190, 120), outline=OUT, width=4)
        d.rectangle([x + 16, 1000, x + 30, 1128], fill=OUT); d.rectangle([x + 170, 1000, x + 184, 1128], fill=OUT)
        d.rectangle([x + 30, 930, x + 90, 960], fill=(255, 120, 130), outline=OUT, width=3)
    d.polygon([330, 760, 400, 760, 395, 880, 335, 880], fill=(255, 255, 255)); d.ellipse([340, 740, 392, 780], fill=(255, 120, 130))  # bóng đèn/cờ nhỏ
    d.rectangle([-10, 700, W + 10, 716], fill=(200, 150, 100))
    return img


def san_choi(rnd):
    img = _grad((150, 215, 255), (230, 248, 255)); d = ImageDraw.Draw(img, "RGBA")
    _sun(d, 90, 190, 50); _cloud(d, 330, 170, 1.0); _cloud(d, 560, 260, 0.7)
    d.ellipse([-100, 800, 800, 1400], fill=(150, 215, 130))
    _tree(d, 640, 1040, 1.1)
    _ground(d, (240, 215, 150), (255, 235, 175))   # cát
    # cầu trượt (phải)
    d.polygon([420, 760, 470, 760, 470, 1125, 440, 1125, 440, 790, 420, 790], fill=(255, 110, 110), outline=OUT)
    d.polygon([470, 770, 500, 760, 620, 1110, 570, 1125, 470, 800], fill=(255, 200, 70), outline=OUT)
    d.line([440, 770, 440, 1125], fill=OUT, width=6)
    # xích đu (trái)
    d.line([40, 1125, 120, 740], fill=OUT, width=10); d.line([300, 1125, 220, 740], fill=OUT, width=10); d.line([110, 745, 230, 745], fill=OUT, width=12)
    for x in (140, 210):
        d.line([x, 745, x, 980], fill=OUT, width=4)
    d.rounded_rectangle([128, 975, 222, 995], 8, fill=(80, 170, 240), outline=OUT, width=3)
    return img


def dong_que(rnd):
    img = _grad((255, 220, 170), (200, 235, 255)); d = ImageDraw.Draw(img, "RGBA")
    _sun(d, 540, 260, 54); _cloud(d, 40, 180, 0.9)
    d.polygon([-20, 620, 120, 470, 250, 620], fill=(150, 190, 190)); d.polygon([150, 620, 330, 430, 520, 620], fill=(130, 175, 175)); d.polygon([420, 620, 600, 500, 760, 620], fill=(155, 195, 190))
    d.rectangle([0, 620, W, 1130], fill=(150, 210, 110))
    for i, y in enumerate(range(640, 1100, 46)):   # ruộng lúa bậc
        c = (140 + (i % 2) * 20, 205 + (i % 2) * 15, 100 + (i % 2) * 10)
        d.rectangle([0, y, W, y + 46], fill=c)
        for x in range(8 + (i % 2) * 20, W, 40):
            d.line([x, y + 40, x - 4, y + 12], fill=(100, 170, 70), width=3); d.line([x + 8, y + 40, x + 12, y + 14], fill=(110, 180, 80), width=3)
    # nhà mái ngói + cây chuối
    d.rectangle([480, 800, 640, 920], fill=(255, 238, 205), outline=OUT, width=4); d.polygon([460, 810, 560, 730, 660, 810], fill=(215, 95, 70), outline=OUT)
    d.rectangle([535, 850, 585, 920], fill=(160, 105, 60), outline=OUT, width=3)
    d.line([80, 760, 80, 920], fill=(120, 150, 70), width=12)
    for a in (-60, -20, 20, 60):
        d.polygon([80, 760, 80 + 90 * math.sin(math.radians(a)), 760 - 20 + 40 * abs(math.sin(math.radians(a * 2))) , 80 + 40 * math.sin(math.radians(a)), 800], fill=(90, 175, 80), outline=OUT)
    # diều bay
    d.polygon([300, 200, 340, 250, 300, 300, 260, 250], fill=(255, 100, 120), outline=OUT, width=3); d.line([300, 200, 300, 300], fill=OUT, width=2); d.line([260, 250, 340, 250], fill=OUT, width=2)
    d.line([300, 300, 310, 360, 290, 420, 330, 480], fill=(120, 90, 70), width=2)
    _ground(d, (140, 200, 100), (180, 225, 130))
    return img


def bien(rnd):
    img = _grad((140, 210, 255), (225, 245, 255)); d = ImageDraw.Draw(img, "RGBA")
    _sun(d, 600, 190); _cloud(d, 60, 200, 1.0); _cloud(d, 360, 150, 0.7)
    d.rectangle([0, 620, W, 960], fill=(70, 175, 225)); d.rectangle([0, 620, W, 640], fill=(110, 205, 240))
    for y in (700, 780, 860):
        for x in range(-20 + (y // 80 % 2) * 40, W, 100):
            d.arc([x, y, x + 60, y + 24], 200, 340, fill=(255, 255, 255, 220), width=5)
    d.polygon([-10, 960, W + 10, 960, W + 10, 1000, -10, 1040], fill=(255, 245, 215, 255))
    _ground(d, (250, 228, 170), (255, 241, 200), 1000)
    d.rectangle([60, 930, 70, 1090], fill=(150, 100, 60))   # dù
    d.pieslice([-20, 850, 160, 990], 180, 360, fill=(255, 100, 110), outline=OUT, width=3)
    d.pieslice([30, 850, 160, 990], 270, 360, fill=(255, 255, 255))
    d.pieslice([-20, 850, 160, 990], 180, 360, outline=OUT, width=3)
    d.polygon([590, 1080, 700, 1080, 690, 1020, 600, 1020], fill=(240, 205, 140), outline=OUT, width=3)   # lâu đài cát
    for x in (600, 640, 680):
        d.rectangle([x - 10, 995, x + 10, 1020], fill=(240, 205, 140), outline=OUT, width=3)
    d.ellipse([380, 1060, 440, 1100], fill=(255, 150, 170), outline=OUT, width=3)  # sao biển/vỏ sò
    d.arc([300, 560, 420, 640], 200, 340, fill=OUT, width=3); d.arc([340, 540, 440, 600], 200, 340, fill=OUT, width=3)  # chim
    return img


def phong_ngu(rnd):
    img = _grad((70, 85, 150), (120, 120, 190)); d = ImageDraw.Draw(img, "RGBA")
    for _ in range(40):
        x, y = rnd.randint(10, 710), rnd.randint(110, 700); r = rnd.choice((2, 3, 4))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 245, 190, 200))
    d.ellipse([480, 160, 600, 280], fill=(255, 245, 190)); d.ellipse([515, 150, 635, 270], fill=(80, 95, 160))      # trăng khuyết
    d.rounded_rectangle([440, 120, 680, 420], 14, outline=(240, 220, 190), width=10)
    _ground(d, (150, 120, 190), (175, 145, 210))
    d.rectangle([0, 820, W, 840], fill=(160, 105, 60)); d.rectangle([0, 840, W, GY], fill=(255, 190, 200))   # giường + chăn
    d.rounded_rectangle([-10, 770, 30, 1130], 14, fill=(170, 110, 70), outline=OUT, width=4)
    d.rounded_rectangle([40, 790, 220, 870], 36, fill=(255, 255, 255), outline=OUT, width=4)   # gối
    for x in range(40, W, 80):
        d.ellipse([x, 900, x + 30, 930], fill=(255, 255, 255, 190)); d.ellipse([x + 30, 990, x + 56, 1016], fill=(255, 235, 150, 220))
    d.ellipse([560, 740, 700, 880], fill=(200, 150, 100), outline=OUT, width=4); d.ellipse([570, 715, 610, 755], fill=(200, 150, 100), outline=OUT, width=4)   # gấu bông
    d.ellipse([650, 715, 690, 755], fill=(200, 150, 100), outline=OUT, width=4); d.ellipse([605, 780, 625, 800], fill=OUT); d.ellipse([640, 780, 660, 800], fill=OUT)
    return img


def cho_que(rnd):
    img = _grad((255, 240, 205), (255, 250, 235)); d = ImageDraw.Draw(img, "RGBA")
    for i, x in enumerate(range(-20, W + 40, 70)):   # mái bạt sọc
        d.polygon([x, 110, x + 70, 110, x + 80, 200, x - 10, 200], fill=(240, 90, 90) if i % 2 == 0 else (255, 255, 255), outline=OUT)
    d.rectangle([0, 200, W, 214], fill=(150, 100, 60))
    _ground(d, (225, 195, 150), (240, 215, 175))
    d.rectangle([-10, 900, W + 10, 1000], fill=(190, 130, 80), outline=OUT, width=4)   # quầy
    cols = [(255, 120, 90), (255, 210, 70), (130, 200, 90), (170, 100, 200), (255, 150, 60)]
    for i, x in enumerate(range(40, W, 70)):
        for k in range(3):
            c = cols[(i + k) % 5]
            d.ellipse([x - 30 + k * 10, 850 - k * 26 + (k % 2) * 6, x + 18 + k * 10, 898 - k * 26 + (k % 2) * 6], fill=c, outline=OUT, width=3)
    d.rectangle([-10, 1000, W + 10, 1125], fill=(160, 105, 65))
    for x in range(0, W, 90):
        d.line([x, 1000, x, 1125], fill=(130, 85, 50), width=3)
    d.polygon([300, 760, 420, 760, 400, 840, 320, 840], fill=(235, 195, 120), outline=OUT, width=3)  # rổ
    return img


def troi_mua(rnd):
    img = _grad((150, 170, 195), (200, 215, 230)); d = ImageDraw.Draw(img, "RGBA")
    for x, y, s in ((60, 170, 1.3), (300, 130, 1.1), (520, 200, 1.4)):
        _cloud(d, x, y, s, (225, 232, 242, 245))
    for _ in range(90):
        x, y = rnd.randint(0, W), rnd.randint(260, 1120)
        d.line([x, y, x - 8, y + 30], fill=(120, 170, 235, 190), width=4)
    d.rounded_rectangle([-20, 760, 340, 1130], 14, fill=(255, 225, 190), outline=OUT, width=4)   # nhà
    d.polygon([-40, 770, 160, 650, 360, 770], fill=(200, 90, 80), outline=OUT)
    d.rounded_rectangle([60, 860, 150, 960], 8, fill=(255, 245, 160), outline=OUT, width=4)
    d.rounded_rectangle([430, 880, 520, 1130], 10, fill=(150, 100, 60), outline=OUT, width=3)  # hàng cây
    d.ellipse([385, 760, 565, 930], fill=(90, 160, 110), outline=OUT, width=3)
    _ground(d, (120, 150, 130), (150, 180, 160))
    for x, y in ((120, 1190), (360, 1215), (580, 1170)):   # vũng nước
        d.ellipse([x - 90, y - 24, x + 90, y + 24], fill=(150, 195, 240, 255))
        d.ellipse([x - 50, y - 12, x + 50, y + 12], outline=(255, 255, 255, 200), width=3)
    return img


_FN = dict(vuon=vuon, phong_khach=phong_khach, bep=bep, lop_hoc=lop_hoc, san_choi=san_choi, dong_que=dong_que,
           bien=bien, phong_ngu=phong_ngu, cho_que=cho_que, troi_mua=troi_mua)


def draw_scene(name, seed=0):
    return _FN[name](random.Random(seed)).convert("RGB")
