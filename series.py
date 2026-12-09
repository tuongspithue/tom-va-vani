"""4 chuyên mục/ngày: ĐẾM (08h) · CHỮ CÁI (12h) · KHÁM PHÁ (16h) · KỸ NĂNG (20h). Mỗi bài có giáo trình + hình thức riêng."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

SERIES = {
    "dem": dict(label="BÉ TẬP ĐẾM", color=(255, 130, 30), tags=["#BéTậpĐếm", "#DạyBéĐếm", "#ToánMầmNon"]),
    "chu": dict(label="BÉ HỌC CHỮ CÁI", color=(70, 120, 235), tags=["#BéHọcChữCái", "#DạyBéĐọcChữ", "#TiềnTiểuHọc"]),
    "ky": dict(label="BÉ HỌC KỸ NĂNG", color=(150, 90, 220), tags=["#BéHọcKỹNăng", "#KỹNăngSống", "#DạyConTựLập"]),
    "kham": dict(label="BÉ KHÁM PHÁ", color=(45, 170, 110), tags=["#BéKhámPhá", "#KỹNăngSống"]),
}


def pick_series(hour, weekday=0):
    """Khung giờ Việt Nam. Giờ sáng: 'đếm' chỉ 2 ngày/tuần (thứ 3, thứ 7), còn lại xen kẽ khám phá/kỹ năng."""
    if hour < 10:
        return "dem" if weekday in (1, 5) else ("kham" if weekday in (0, 3, 6) else "ky")
    return "chu" if hour < 14 else "kham" if hour < 18 else "ky"


# ---------------------------------------------------------------- BÉ TẬP ĐẾM (age, bài, ghi chú sư phạm)
A, B = "A (2–3 tuổi)", "B (4–5 tuổi)"
DEM = [
    (A, "Số 1 và số 2: một và hai", "big=1 rồi 2; đếm bằng ngón tay + đồ vật"),
    (A, "Số 3: đếm 1-2-3", "big=3; vỗ tay 3 cái"),
    (A, "Đếm 1 đến 3 và nói 'có tất cả mấy'", "nhấn mạnh số cuối là số lượng"),
    (A, "Số 4", "big=4; 4 chân của con vật/ghế"),
    (A, "Số 5: bàn tay có 5 ngón", "big=5; đếm ngón tay"),
    (A, "Đếm 1 đến 5 bằng đồ chơi", "mỗi vật chỉ đếm một lần"),
    (A, "Số 0: không còn gì cả", "big=0; ăn hết bánh, ao hết cá"),
    (B, "Số 6: sáu", "big=6; 6 chân côn trùng/6 quả trứng"),
    (B, "Số 7: bảy", "big=7; 7 ngày trong tuần/7 sắc cầu vồng"),
    (B, "Số 8: tám", "big=8; 8 chân nhện/bạch tuộc"),
    (B, "Số 9: chín", "big=9; nhận ra 9 khác 6"),
    (B, "Số 10: mười, hai bàn tay", "big=10; 10 ngón tay"),
    (B, "Đếm 1 đến 10 trôi chảy", "ôn cả dãy, nhịp nhàng"),
    (B, "Đếm đúng từng món một, không sót không lặp", "chỉ tay từng vật, đánh dấu vật đã đếm"),
    (B, "Nhiều hơn, ít hơn, bằng nhau", "so sánh hai nhóm bằng cách ghép đôi"),
    (B, "Đếm ngược 5-4-3-2-1 phóng tên lửa", "big là số đang đếm"),
    (B, "Thứ nhất, thứ hai, thứ ba: số thứ tự", "xếp hàng, về đích"),
    (B, "Thêm vào: 2 thêm 1 là 3", "phép cộng trong phạm vi 5 bằng đồ vật thật"),
    (B, "Bớt đi: 3 bớt 1 còn 2", "phép trừ trong phạm vi 5, ăn bớt/bay mất"),
    (B, "Đếm theo đôi: 2, 4, 6", "đôi giày, đôi tất, đôi tay"),
    (B, "Số 11 đến 15", "mười và một..., nhóm 10 + lẻ"),
    (B, "Số 16 đến 20", "đếm tiếp qua 15, nhóm 10"),
    (B, "Đếm nhóm 5 cho nhanh", "chia thành nhóm 5 rồi đếm"),
    (B, "Tìm số còn thiếu trên đường số", "1 2 _ 4 5"),
    (B, "Nhóm nào nhiều nhất?", "so sánh 3 nhóm, nhận ra bằng cách đếm"),
    (B, "Đếm âm thanh: tiếng vỗ, tiếng gõ", "đếm bằng tai, nhắm mắt đếm"),
    (B, "Chia đều cho hai bạn", "mỗi bạn bằng nhau, chia kẹo/bánh"),
    (B, "Ôn tập: đếm giỏi như thế nào", "ôn tổng hợp số 1-10 bằng trò thử thách"),
]
DEM_FORMATS = [
    "BÍ ẨN THIẾU MẤT: một món đồ biến mất; phải đếm để biết thiếu mấy",
    "TÔM ĐẾM SAI: Tôm đếm hấp tấp (sót/đếm lặp); Vani phát hiện, cả hai chỉ từng món đếm lại chậm",
    "NHIỆM VỤ KHẨN: cần đúng số lượng mới hoàn thành (mở cửa, phóng tên lửa, đủ phần cho bạn)",
    "CỬA HÀNG/CHỢ: đi mua đúng số lượng, người bán hàng bị bối rối",
    "THÁM TỬ ĐẾM: tìm có bao nhiêu thứ trong cảnh, vừa đếm vừa tìm manh mối",
    "VẦN ĐIỆU ĐẾM: một vần điệu 4 câu ngắn tự sáng tác, đếm theo nhịp, có vỗ tay",
    "THÁCH ĐỐ: anh em đố nhau, đồ vật hiện dần, bé tham gia trả lời",
    "CHIA PHẦN: chia bánh/kẹo cho thú bông, ai cũng phải đủ",
]

# ---------------------------------------------------------------- BÉ HỌC CHỮ CÁI
LETTER_WORDS = {  # gợi ý từ khoá có emoji; âm đọc dùng trong lời thoại
    "a": "áo 👕, ba ba 🐢, cà chua 🍅", "ă": "ăn cơm 🍚, trăng 🌙, răng 🦷", "â": "ấm trà 🫖, nấm 🍄, mây 🌥️",
    "b": "bóng ⚽, bò 🐄, bánh 🍰", "c": "cá 🐟, cam 🍊, cà rốt 🥕", "d": "dê 🐐, dưa hấu 🍉, dép 🩴",
    "đ": "đèn 💡, đào 🍑, đồng hồ ⏰", "e": "xe 🚗, em bé 👶, me", "ê": "ếch 🐸, bê 🐮, lê 🍐",
    "g": "gà 🐔, gấu 🐻, gạo 🍚", "h": "hoa 🌸, hổ 🐯, hộp 🎁", "i": "ti vi 📺, bi, kì lân", "k": "kẹo 🍬, kem 🍦, kéo ✂️",
    "l": "lá 🍃, lợn 🐷, lê 🍐", "m": "mèo 🐱, mưa 🌧️, mũ 🧢", "n": "nho 🍇, nấm 🍄, nón", "o": "ong 🐝, ô tô 🚗, bò 🐄",
    "ô": "ô tô 🚗, ốc 🐌, cô giáo", "ơ": "ớt 🌶️, mơ, bơ 🥑", "p": "pin 🔋, pi-a-nô 🎹, páp", "q": "quả cam 🍊, quạt, quà 🎁",
    "r": "rùa 🐢, rồng 🐉, rau 🥬", "s": "sao ⭐, sâu 🐛, sư tử 🦁", "t": "tôm 🦐, táo 🍎, thỏ 🐰", "u": "bút ✏️, mũ, su su",
    "ư": "sư tử 🦁, thư ✉️, cử", "v": "vịt 🦆, voi 🐘, vỏ sò 🐚", "x": "xe 🚗, xoài 🥭, xô", "y": "y tá 👩‍⚕️, yến 🐦, ý",
}
SOUND = {  # tên đọc của chữ theo cách đọc ở trường mầm non/lớp 1
    "a": "a", "ă": "á", "â": "ớ", "b": "bờ", "c": "cờ", "d": "dờ", "đ": "đờ", "e": "e", "ê": "ê", "g": "gờ", "h": "hờ",
    "i": "i", "k": "ca", "l": "lờ", "m": "mờ", "n": "nờ", "o": "o", "ô": "ô", "ơ": "ơ", "p": "pờ", "q": "cu", "r": "rờ",
    "s": "sờ", "t": "tờ", "u": "u", "ư": "ư", "v": "vờ", "x": "xờ", "y": "i dài",
}
CHU_ORDER = ["a", "o", "ô", "ơ", "c", "ÔN:a o ô ơ c", "ă", "â", "e", "ê", "b", "d", "đ", "SO:d và đ", "i", "u", "ư", "t", "l", "h",
             "k", "m", "n", "g", "r", "s", "v", "x", "p", "q", "y", "ÔN:cả bảng chữ cái"]
CHU_FORMATS = [
    "CHỮ MẤT TÍCH: chữ cái trên bảng/biển tên biến mất; phải tìm ra chữ còn thiếu",
    "THÁM TỬ CHỮ: trong cảnh có vài đồ vật, tìm đồ vật có âm đầu đúng, loại đồ vật sai",
    "HỘP BÍ MẬT: nghe gợi ý về âm đầu, đoán đồ vật trong hộp (emoji hiện ra khi đoán đúng)",
    "TÔM ĐỌC NHẦM: Tôm nhầm hai chữ gần giống; Vani chỉ ra điểm khác (nét, dấu mũ, dấu móc)",
    "CHỮ BIẾN HÌNH: dùng tay/dây/đồ vật tạo hình chữ, vừa tạo vừa đọc âm",
    "THƯ TỪ AI ĐÓ: nhận bức thư, tên người gửi bắt đầu bằng chữ; cần nhận ra chữ để biết ai gửi",
    "VẦN ĐIỆU CHỮ: câu vần 4 câu ngắn tự sáng tác về âm của chữ, đọc theo nhịp",
    "THÁCH ĐỐ NHANH: anh em đố nhau, mỗi lần hiện một đồ vật, bé chọn có âm đầu đúng hay không",
]


COUNTABLE = ["🍓", "🐞", "⭐", "🍎", "🐟", "🎈", "🧁", "🐥", "🌻", "🚗", "🦋", "🍪", "🐢", "🍊", "🎁", "🐝", "🍇", "🐸", "🧸", "🍌",
             "🥕", "🐰", "🍦", "🪁", "🐙", "🍉", "🐌", "🌈", "🚀", "🐘", "🍩", "🐧", "🎨", "⚽", "🍒", "🦆", "🌸", "🍭", "🐶", "🥚"]
LETTER_EXTRA = ["🔤", "✏️", "📖", "🖍️", "🎒", "🔍", "🎶", "💌", "🧩", "🪄"]


def pick_emoji(n, k=6, pool=None):
    pool = pool or COUNTABLE
    return [pool[(n * 5 + i * 7 + n // len(pool)) % len(pool)] for i in range(k)]


def lesson(series, n):
    """Trả về (topic_text, age, fmt, big) cho bài thứ n (từ 0) của chuyên mục."""
    s = SERIES[series]
    if series == "dem":
        age, name, note = DEM[n % len(DEM)]
        fmt = DEM_FORMATS[(n * 3 + n // len(DEM)) % len(DEM_FORMATS)]
        return (f"{s['label']} — Bài {n % len(DEM) + 1}: {name}\nGhi chú sư phạm: {note}. Đếm đúng số lượng emoji ở props. EMOJI ĐỒ VẬT tập này ưu tiên dùng: {' '.join(pick_emoji(n, 5))} (mỗi cảnh dùng 1-2 loại khác nhau, cảnh sau khác cảnh trước).",
                age, fmt)
    if series == "chu":
        k = CHU_ORDER[n % len(CHU_ORDER)]
        fmt = CHU_FORMATS[(n * 3 + n // len(CHU_ORDER)) % len(CHU_FORMATS)]
        if k.startswith("ÔN:"):
            txt = f"Ôn tập các chữ: {k[3:]}. Mỗi chữ nhắc lại âm đọc + một từ quen."
            age = B
        elif k.startswith("SO:"):
            txt = (f"Phân biệt {k[3:]} (d đọc 'dờ', đ đọc 'đờ'; đ có gạch ngang). big=d hoặc đ. "
                   f"Từ gợi ý: d: {LETTER_WORDS['d']}; đ: {LETTER_WORDS['đ']}")
            age = B
        else:
            txt = (f"Chữ '{k}' (chữ thường '{k}', chữ hoa '{k.upper()}'), đọc là '{SOUND[k]}'. "
                   f"Từ khoá gợi ý (chọn 2-3, đúng và dễ vẽ bằng emoji): {LETTER_WORDS[k]}. Emoji trang trí/đồ vật khác tuỳ chọn: {' '.join(pick_emoji(n, 3, LETTER_EXTRA))}. "
                   f"Trong lời thoại đọc chữ bằng âm '{SOUND[k]}', không viết chữ trơ trọi (giọng đọc sẽ đọc sai).")
            age = A if k in "aoôơcăâeê" else B
        return (f"{s['label']} — Bài {n % len(CHU_ORDER) + 1}: {txt}", age, fmt)
    return None


def ky_topics():
    from library import loader
    return [dict(cat="Kỹ năng sống", age=x.get("age_group", B), topic=f"{x['goal']} (viết tình huống MỚI, khác các tập trước)")
            for x in loader.load("ky")]


def kham_topics():
    t = json.load(open(os.path.join(HERE, "topics.json")))
    return [x for x in t if x["cat"] != "Bé học đếm"]
