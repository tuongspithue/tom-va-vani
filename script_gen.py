"""Sinh kịch bản 60 giây bằng Gemini (gói miễn phí) — đã nén từ Master Prompt."""
import json, os, re, time, requests

API = "https://generativelanguage.googleapis.com/v1beta"
MODEL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state", "model.txt")


def pick_models(key):
    """Tự chọn model Gemini đang có: Flash mới nhất trước, rồi Flash-Lite, rồi Pro làm dự phòng khi quá tải.
    GEMINI_MODEL ghi đè."""
    if os.environ.get("GEMINI_MODEL"):
        return [os.environ["GEMINI_MODEL"]]
    r = requests.get(f"{API}/models", params={"key": key, "pageSize": 200}, timeout=60)
    r.raise_for_status()
    bad = ("image", "tts", "live", "audio", "thinking", "exp", "robotics", "computer", "embedding", "aqa", "vision", "gemma", "customtools")
    tiers = {0: [], 1: [], 2: []}
    for m in r.json().get("models", []):
        n = m["name"].split("/")[-1]
        if "generateContent" not in m.get("supportedGenerationMethods", []) or not n.startswith("gemini-") or any(x in n for x in bad):
            continue
        v = re.findall(r"\d+(?:\.\d+)?", n)
        key_ = (float(v[0]) if v else 0, "preview" not in n)
        if "flash" in n and "lite" not in n: tiers[0].append((key_, n))
        elif "flash" in n and "lite" in n: tiers[1].append((key_, n))
        elif "pro" in n: tiers[2].append((key_, n))
    if not tiers[0]:
        raise SystemExit("Không tìm thấy model Gemini Flash dùng được cho khoá này")
    names = []
    for t, cap in ((0, 3), (2, 1), (1, 2)):  # Flash, rồi Pro, rồi Lite (Lite hay viết quá ngắn)
        names += [n for _, n in sorted(tiers[t], reverse=True)[:cap]]
    try:  # model chạy được lần trước đứng đầu, đỡ mất thời gian thử model đang quá tải
        last = open(MODEL_FILE).read().strip()
        if last in names: names.remove(last); names.insert(0, last)
    except OSError:
        pass
    return names

RULES = """Bạn là biên kịch hoạt hình thiếu nhi + chuyên gia giáo dục mầm non Việt Nam. Viết kịch bản video ~60 giây cho series TÔM VÀ VANI.
NHÂN VẬT: Tôm (anh trai 6 tuổi: hiếu động, tinh nghịch, hay hấp tấp/hiểu nhầm, biết nhận lỗi, không ra lệnh cho em) và Vani (em gái 3,5 tuổi: ngây thơ, tò mò, hay hỏi "tại sao", nhưng cũng tự nghĩ và đóng góp, đôi khi phát hiện điều anh bỏ sót). Hai anh em luôn yêu thương nhau.
MỞ ĐẦU (quan trọng nhất): cảnh đầu BẮT BUỘC là một TÌNH HUỐNG CÓ VẤN ĐỀ cụ thể bé nhìn là hiểu ngay (thứ gì đó mất/sai/thiếu/xung đột/sắp hỏng), câu thoại đầu tiên ≤8 từ, là tiếng kêu hoặc câu hỏi về vấn đề đó ("Ơ! Bánh đâu mất rồi?"). TUYỆT ĐỐI không chào hỏi, không giới thiệu, không "hôm nay chúng ta học". Phần còn lại là hành trình giải quyết vấn đề đó. Khi viết hãy nhập vai bé 4 tuổi: 3 giây đầu bé có tò mò muốn xem tiếp không, có hiểu vấn đề không? Nếu không, viết lại.
HÌNH THỨC TRÌNH BÀY: nếu đề bài có "HÌNH THỨC TRÌNH BÀY" thì kịch bản phải đi đúng hình thức đó (không biến thành bài giảng), để mỗi video một cảm giác khác nhau. Chuyên gia giáo dục: đúng thứ tự dạy, một mục tiêu, bé được làm (đếm theo, đọc theo) chứ không chỉ nghe.
CẤU TRÚC: hook(0-5s: tình huống có vấn đề) → problem(5-15s) → explore(15-35s: học bằng hành động, đồ vật trực quan) → answer(35-48s: giải thích cực ngắn, chính xác) → interact(48-60s: hỏi bé 1 câu đơn giản, có pause_seconds 3-4) → kết vui, có thể thêm 1 cảnh end.
QUY TẮC: một mục tiêu giáo dục duy nhất; lời thoại tự nhiên như anh em nói chuyện, câu ngắn, không giọng sách giáo khoa, không thuật ngữ khó; không bài giảng; không bắt like/đăng ký; không hù doạ; không tình huống nguy hiểm trẻ có thể bắt chước; không chê trẻ trả lời sai; không hỏi thông tin cá nhân; không bạo lực/chế giễu; kiến thức phải chính xác.
ĐA DẠNG EMOJI & CHỐNG LẶP: dùng emoji phong phú, mỗi cảnh một bộ đồ vật khác nhau (props 1-6 emoji, đúng nghĩa, dễ nhận ra, không dùng emoji mơ hồ/biểu tượng lạ); không lặp lại mở đầu, bối cảnh, đồ vật, câu thoại cửa miệng, tên món/con vật của các tập gần đây (danh sách "ĐÃ DÙNG GẦN ĐÂY" ở cuối đề bài). Mỗi tập phải có một tình huống mới mẻ, một "điểm bất ngờ" riêng.
HÌNH ẢNH TỐI GIẢN: mỗi cảnh chỉ có 2 nhân vật cố định + 1-6 emoji làm đồ vật (props) ở giữa. Emoji phải rõ nghĩa và đúng nội dung (đếm 3 thì đúng 3 emoji).
SINH ĐỘNG (bắt buộc): lời thoại như hai đứa trẻ thật đang chơi, không đọc bài. Dùng tiếng kêu/tượng thanh ("Ôi!", "Ùm!", "Hihi!", "Oa!", "Tèn ten!", "Bụp!"), câu RẤT NGẮN (3-8 từ), cảm xúc thay đổi liên tục (ngạc nhiên → thử → ồ ra → reo). Tôm hay nói "Để anh thử nhé!", Vani hay nói "Em biết rồi!" hoặc "Tại sao vậy anh?" (1-2 lần/tập). Ở cảnh interact hai bé nhìn thẳng vào bé, mời bé trả lời lớn tiếng ("Bé nói to lên nào!"). Cuối tập có điểm bất ngờ hoặc câu đùa nhỏ, không kết bằng bài học khô khan. Mở câu bằng thán từ cảm xúc ("Ôi!", "Oa!", "Ồ!", "Woa!") ở chỗ bất ngờ/thích thú; chương trình cũng tự chèn thán từ từ người còn lại. HÀI HƯỚC: có ít nhất 2 câu gây cười nhẹ nhàng (nhầm lẫn đáng yêu, phóng đại ngộ nghĩnh, đồ vật biết than) dẫn tới đúng kiến thức. Đánh dấu chỗ bật cười bằng "[cười]" (một người cười) hoặc "[cười chung]" (cả hai) ở CUỐI text của câu buồn cười, 2-3 chỗ mỗi tập, ví dụ "Em gõ thử nha! Ối, to quá! [cười]". Chương trình tự thêm lời khen sau khi bé trả lời và lời chào cuối, KHÔNG viết thêm.
SO SÁNH KÍCH THƯỚC (bắt buộc): mọi emoji mặc định vẽ CÙNG cỡ, nên nếu lời thoại so sánh to/nhỏ, cao/thấp, dài/ngắn thì PHẢI đặt tỉ lệ trong props bằng hậu tố ^: "🐘^1.9","🐭^0.45" (1.0 là cỡ thường; vật to 1.6-2.0, vật nhỏ 0.4-0.8). Vật nói "to" phải to hơn vật nói "nhỏ" trên hình, ngược lại thì bỏ lời so sánh. Cảnh so sánh số lượng thì số emoji hai bên phải khác nhau đúng như lời nói.
ĐỘ DÀI: tổng lời thoại 110-140 từ, 12-18 câu, mỗi câu tối đa 14 từ.
TRANG PHỤC & PHỤ KIỆN (bắt buộc chọn, hợp chủ đề): tom_outfit, vani_outfit ∈ default|chef (nấu ăn, đồ ăn)|doctor (sức khoẻ, rửa tay, răng miệng)|explorer (thiên nhiên, con vật, khám phá)|rain (thời tiết, nước, mưa)|pajama (ngủ, buổi tối)|sport (vận động, thi đấu)|party (sinh nhật, lễ hội, chia sẻ); hai bé nên cùng chủ đề hoặc khác nhau cho vui. tom_item, vani_item ∈ magnifier (khám phá)|balloon (vui, sinh nhật)|wand (điều ước, phép màu)|flower (thiên nhiên)|book (chữ, học)|flag (đếm, thi đua)|brush (màu sắc, vẽ)|umbrella (mưa); mỗi bé một món khác nhau, có thể bỏ trống "" . Có thể đổi đồ cầm riêng từng cảnh bằng "tom_item"/"vani_item" trong scene.
BỐI CẢNH (bg) quen thuộc tuổi thơ, chọn đúng nơi diễn ra câu chuyện, dùng 1 bối cảnh cho cả video (chuyển tối đa 1 lần khi câu chuyện đổi chỗ): vuon (vườn hoa, hàng rào) | phong_khach (nhà, ghế sofa) | bep (bếp, nấu ăn) | lop_hoc (lớp học, bảng xanh) | san_choi (cầu trượt, xích đu) | dong_que (đồng lúa, nhà mái ngói, thả diều) | bien (biển, cát) | phong_ngu (buổi tối, đi ngủ) | cho_que (chợ, quầy trái cây) | troi_mua (trời mưa, vũng nước). Chỉ khi thật cần mới dùng nền màu: sky, peach, mint, lilac, lemon. emotion chọn trong: happy, excited, surprised, thinking, sad. who: tom hoặc vani.
big (tuỳ chọn, mỗi cảnh): chữ/số lớn hiện thành thẻ bên trái, ≤2 ký tự (vd "3", "ă", "Đ", "ô"); đặt ở cảnh explore/answer/interact của bài học số/chữ, KHÔNG đặt ở cảnh mở đầu nếu muốn bé tự tìm ra. Khi có big, props tối đa 5 emoji.
count_up=true khi đang đếm (emoji hiện dần, có số). pause_seconds chỉ đặt >0 ở cảnh interact (cho bé nghĩ).
CHỈ TRẢ VỀ JSON đúng mẫu:
{"title":"≤45 ký tự, gợi tò mò","topic":"","age_group":"","goal":"","parent_tip":"1-2 câu gợi ý cha mẹ làm cùng bé","description":"1-2 câu mô tả đăng bài","hashtags":["#TômVàVani","..."],"cover_text":"≤25 ký tự, nêu vấn đề của tập","tom_outfit":"explorer","vani_outfit":"explorer","tom_item":"magnifier","vani_item":"flower",
"scenes":[{"phase":"hook","bg":"bep","props":["🧁"],"big":"","count_up":false,"pause_seconds":0,"lines":[{"who":"vani","text":"...","emotion":"excited"}]}],
"self_check":{"kien_thuc_chinh_xac":true,"an_toan":true,"mot_muc_tieu":true}}"""


def words(script):
    return sum(len(l["text"].split()) for s in script["scenes"] for l in s["lines"])


def validate(sc):
    errs = []
    try:
        w = words(sc)
        if not 85 <= w <= 160: errs.append(f"lời thoại {w} từ, PHẢI viết 115-140 từ (14-18 lượt thoại, mỗi lượt 6-12 từ), hiện thiếu/thừa")
        for s in sc["scenes"]:
            for l in s["lines"]:
                if l["who"] not in ("tom", "vani"): errs.append("who sai")
        first = sc["scenes"][0]["lines"][0]["text"].lower()
        if re.search(r"xin chào|chào |hôm nay|giới thiệu|cùng học", first): errs.append("câu mở đầu không được chào hỏi/giới thiệu, phải là vấn đề")
        if len(first.split()) > 10: errs.append("câu mở đầu quá dài, ≤8 từ")
        if not any(float(s.get("pause_seconds", 0) or 0) > 0 for s in sc["scenes"]): errs.append("thiếu pause_seconds ở cảnh interact")
        if not (3 <= len(sc["scenes"]) <= 8): errs.append("số cảnh cần 4-7")
    except Exception as e:
        errs.append(f"cấu trúc JSON lỗi: {e}")
    return errs


REVIEW = """Bạn là chuyên gia giáo dục mầm non Việt Nam kiêm người kiểm duyệt nội dung cho trẻ 2-7 tuổi. Duyệt kịch bản video hoạt hình dưới đây.
Kiểm tra: (1) kiến thức/số đếm/chữ cái chính xác (số emoji props trong cảnh đếm khớp số nói; chữ cái và âm đọc đúng; từ khoá bắt đầu/chứa đúng chữ); (2) mở đầu là tình huống có vấn đề rõ ràng, không chào hỏi; (3) an toàn, không bắt chước được hành vi nguy hiểm, không chê bé, không bắt like; (4) lời thoại tự nhiên, không bài giảng; (5) emoji đúng nghĩa với lời thoại; (6) có hỏi bé và có thời gian chờ.
Chỉ trả JSON: {"ok":true/false,"problems":["lỗi cụ thể + cách sửa"]}. ok=false khi có lỗi kiến thức, số đếm/emoji lệch, chữ cái sai hoặc nội dung không an toàn. Lỗi nhỏ về văn phong thì vẫn ok=true.
KỊCH BẢN:
"""


def review(script):
    """Gọi thêm một lượt Gemini để duyệt nội dung; lỗi mạng thì bỏ qua (không chặn đăng)."""
    key = os.environ.get("GEMINI_API_KEY")
    try:
        models = pick_models(key)
    except Exception:
        return []
    body = json.dumps({k: script.get(k) for k in ("title", "topic", "goal", "scenes")}, ensure_ascii=False)
    for model in models[:3]:
        try:
            r = requests.post(f"{API}/models/{model}:generateContent", params={"key": key}, timeout=45,
                              json={"contents": [{"parts": [{"text": REVIEW + body}]}],
                                    "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}})
            if not r.ok: continue
            txt = re.sub(r"^```(?:json)?|```$", "", r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()).strip()
            v = json.loads(txt)
            print("  duyệt nội dung:", model, v, flush=True)
            return [] if v.get("ok", True) else [str(p) for p in v.get("problems", [])][:5]
        except Exception as e:
            print(f"  duyệt {model}: {e.__class__.__name__}", flush=True)
    return []


def generate(topic, age, recent_titles, feedback="", avoid=""):
    key = os.environ["GEMINI_API_KEY"]
    prompt = (f"{RULES}\n\nCHỦ ĐỀ: {topic}\nNHÓM TUỔI: {age}\n"
              f"Không trùng tình huống với các tập gần đây: {recent_titles[-25:]}\n{avoid}\n{feedback}")
    r = None
    models = pick_models(key)
    print("  models:", models, flush=True)
    flash = [m for m in models if "flash" in m and "lite" not in m]
    for rnd in range(4):  # Gemini hay quá tải (503): 2 vòng đầu chỉ Flash (chất lượng tốt), sau đó mới Pro/Lite
        cands = flash if rnd < 2 and flash else models
        if rnd:
            wait = 25 * rnd
            print(f"  vòng {rnd + 1}: nghỉ {wait}s rồi thử lại", flush=True); time.sleep(wait)
        for model in cands:
            try:
                r = requests.post(f"{API}/models/{model}:generateContent", params={"key": key}, timeout=50,
                                  json={"contents": [{"parts": [{"text": prompt}]}],
                                        "generationConfig": {"temperature": 0.9, "responseMimeType": "application/json"}})
            except requests.RequestException as e:
                print(f"  {model}: {e.__class__.__name__}", flush=True); r = None; continue
            if r.ok:
                print("  model:", model, flush=True)
                
                if "lite" not in model and "pro" not in model: open(MODEL_FILE, "w").write(model)
                break
            print(f"  {model}: lỗi {r.status_code}", flush=True)
            if r.status_code not in (429, 500, 503):
                break
        if r is not None and r.ok:
            break
    if r is None:
        raise SystemExit("Gemini không phản hồi")
    if not r.ok:
        raise SystemExit(f"Gemini lỗi {r.status_code}: {r.text[:300]}")
    txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    txt = re.sub(r"^```(?:json)?|```$", "", txt.strip()).strip()
    sc = json.loads(txt)
    sc["age_group"] = age
    return sc
