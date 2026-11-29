"""Lập danh sách kịch bản: library/DANH_SACH_KICH_BAN.md (chạy: python3 library/catalog.py).
Trạng thái 'Đã đăng' lấy từ state/used.json (bộ đếm từng chuyên mục: bài thứ N < bộ đếm là đã đăng)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import loader
NAMES = {"dem": "BÉ TẬP ĐẾM", "chu": "BÉ HỌC CHỮ CÁI", "kham": "BÉ KHÁM PHÁ", "ky": "BÉ HỌC KỸ NĂNG"}
try: used = json.load(open(os.path.join(ROOT, "state", "used.json"), encoding="utf-8")).get("series", {})
except Exception: used = {}
out = ["# Danh sách kịch bản", "", "Tạo tự động bằng `python3 library/catalog.py` (đừng sửa tay). ✅ = đã đăng, ⏳ = chưa đăng (đăng theo thứ tự số).", ""]
tot = done = 0
sec = []
for s, nm in NAMES.items():
    items = loader.load(s); n = used.get(s, 0)
    tot += len(items); d = min(n, len(items)); done += d
    sec += [f"## {nm} (`{s}`): {len(items)} bài, đã đăng {d}, còn {len(items) - d}", "",
            "| Tập | Trạng thái | Tiêu đề | Lĩnh vực | Mẫu kịch bản | Mục tiêu | Tuổi |", "|---|---|---|---|---|---|---|"]
    for i, sc in enumerate(items):
        g = sc.get("goal", "").replace("|", "/")
        sec.append(f"| {i + 1} | {'✅' if i < n else '⏳'} | {sc.get('title', '').replace('|', '/')} | {sc.get('field', '')} | {sc.get('mau', '')} | {g} | {sc.get('age_group', '')[:1]} |")
    sec.append("")
out.insert(3, f"**Tổng: {tot} bài, đã đăng {done}, còn {tot - done}.**"); out.insert(4, "")
open(os.path.join(HERE, "DANH_SACH_KICH_BAN.md"), "w", encoding="utf-8").write("\n".join(out + sec))
print(f"Đã ghi DANH_SACH_KICH_BAN.md: {tot} bài, đã đăng {done}")
