import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from library import loader
NUM = {"không": 0, "một": 1, "hai": 2, "ba": 3, "bốn": 4, "năm": 5, "sáu": 6, "bảy": 7, "tám": 8, "chín": 9, "mười": 10}
WORDS = {"táo": "🍎", "cam": "🍊", "chuối": "🍌", "dâu": "🍓", "nho": "🍇", "kẹo": "🍬", "bánh quy": "🍪", "vịt": "🦆", "gà con": "🐥",
         "cá": "🐟", "chim": "🐦", "ong": "🐝", "mèo": "🐱", "chó": "🐶", "bò": "🐄", "voi": "🐘", "thỏ": "🐰", "rùa": "🐢", "ếch": "🐸",
         "sao": "⭐", "diều": "🪁", "bóng": "⚽", "trứng": "🥚", "hoa": "🌸", "xe": "🚗", "giày": "👟", "tất": "🧦", "ngọc": "💎",
         "gấu bông": "🧸", "cà rốt": "🥕", "dưa hấu": "🍉", "đèn": "💡", "áo": "👕", "tên lửa": "🚀", "nhện": "🕷️", "cầu vồng": "🌈"}
CMP = r"(to hơn|to nhất|cao hơn|cao nhất|thấp hơn|thấp nhất|dài hơn|dài nhất|ngắn hơn|ngắn nhất|to và nhỏ|nào to|nào nhỏ|nào cao|nào thấp|nào dài|nào ngắn|thì to|thì nhỏ|thì cao|thì thấp|thì dài|thì ngắn|to hay nhỏ|dài hay ngắn|cao hay thấp|rất to|rất nhỏ|to quá|nhỏ xíu|bé xíu|to đùng|khổng lồ)"
for ser in sys.argv[1:] or ("dem", "chu", "kham", "ky"):
    for i, s in enumerate(loader.load(ser)):
        for si, sc in enumerate(s["scenes"]):
            text = " ".join(l["text"].lower() for l in sc["lines"])
            props = [p.split("^")[0] for p in sc["props"]]
            rel = [p for p in sc["props"] if "^" in p]
            flags = []
            if ser == "dem" and props and len(set(props)) == 1:
                nums = [NUM[w] for w in re.findall(r"[\wàáảãạăắằẳẵặâấầẩẫậđéèẻẽẹêếềểễệíìỉĩịóòỏõọôốồổỗộơớờởỡợúùủũụưứừửữựýỳỷỹỵ]+", text) if w in NUM]
                if nums and sc["phase"] in ("explore", "answer", "end") and max(nums) != len(props) and not sc.get("count_up") is False:
                    flags.append(f"số nói max={max(nums)} nhưng props={len(props)}")
            for w, e in WORDS.items():
                if re.search(rf"(?<!\w){w}(?!\w)", text) and e not in props and sc["phase"] in ("explore", "answer", "end", "interact") and props:
                    if any(e in x["props"] for x in s["scenes"]):
                        flags.append(f"nói '{w}' nhưng props thiếu {e}")
            if len(props) >= 2 and not rel and re.search(CMP, text):
                flags.append("SO SÁNH KÍCH THƯỚC nhưng các vật bằng nhau: dùng emoji^1.8 (to) và emoji^0.5 (nhỏ), hoặc bỏ lời so sánh")
            if not props:
                flags.append("cảnh không có emoji (thêm emoji minh hoạ cho lời thoại)")
            if flags:
                print(ser, i + 1, s["title"][:28], f"[{sc['phase']}]", flags)
