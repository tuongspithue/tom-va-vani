"""Đọc kịch bản viết sẵn trong library/<series>_*.txt (định dạng gọn) -> dict kịch bản như Gemini trả về."""
import glob, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
EMO = {".": "happy", "!": "excited", "?": "surprised", "~": "thinking", "-": "sad"}
AGE = {"A": "A (2–3 tuổi)", "B": "B (4–5 tuổi)", "C": "C (6–7 tuổi)"}


def _props(s):
    out = []
    for tok in s.split():
        m = re.fullmatch(r"(.+?)x(\d+)", tok)
        out += [m.group(1)] * int(m.group(2)) if m else [tok]
    return out


def parse(block):
    sc = {"scenes": [], "hashtags": ["#TômVàVani"]}
    cur = None
    for raw in block.strip().splitlines():
        ln = raw.rstrip()
        if not ln or ln.startswith("//"):
            continue
        if ln.startswith("#") and "|" in ln:
            f = [x.strip() for x in ln[1:].split("|")] + [""] * 6
            cur = {"phase": f[0], "bg": f[1], "props": _props(f[2]), "big": f[3], "count_up": ("c" in f[4]) or ("r" in f[4]), "numbers": "r" not in f[4],
                   "pause_seconds": float(f[5] or 0), "lines": []}
            sc["scenes"].append(cur)
        elif re.match(r"^[TV][.!?~-] ", ln):
            cur["lines"].append({"who": "tom" if ln[0] == "T" else "vani", "emotion": EMO[ln[1]], "text": ln[3:].strip()})
        elif ":" in ln:
            k, v = ln.split(":", 1); k, v = k.strip(), v.strip()
            if k == "look":
                o, i = [x.split(",") for x in v.split("|")]
                sc.update(tom_outfit=o[0], vani_outfit=o[1], tom_item=i[0].strip(), vani_item=i[1].strip())
            elif k == "age": sc["age_group"] = AGE[v]
            elif k == "tags": sc["hashtags"] += v.split()
            else: sc[{"cover": "cover_text", "tip": "parent_tip", "desc": "description"}.get(k, k)] = v
    return sc


def problems(sc):
    """Lỗi cấu trúc nặng: kịch bản như vậy sẽ bị bỏ qua để không làm hỏng lượt đăng hằng ngày."""
    from scenes import SCENES
    e = []
    try:
        for k in ("title", "cover_text", "goal", "parent_tip", "description", "tom_outfit", "vani_outfit"):
            if not sc.get(k): e.append(f"thiếu {k}")
        if not 4 <= len(sc["scenes"]) <= 8: e.append("số cảnh cần 4-8")
        if not any(s["pause_seconds"] > 0 for s in sc["scenes"]): e.append("thiếu cảnh có pause")
        for s in sc["scenes"]:
            if not s["lines"]: e.append("cảnh không có lời thoại")
            if s["bg"] not in SCENES and s["bg"] not in ("sky", "peach", "mint", "lilac", "lemon"): e.append(f"bg lạ: {s['bg']}")
            if len(s["props"]) > 20: e.append("quá 20 emoji")
    except Exception as ex:
        e.append(f"cấu trúc: {ex}")
    return e


def load(series, strict=True):
    out = []
    for fn in sorted(glob.glob(os.path.join(HERE, f"{series}_*.txt"))):
        for b in re.split(r"^===.*$", open(fn, encoding="utf-8").read(), flags=re.M):
            try:
                sc = parse(b) if b.strip() else None
            except Exception as ex:
                print(f"  [thư viện] bỏ qua khối lỗi trong {os.path.basename(fn)}: {ex}")
                continue
            if sc and sc["scenes"]:
                pr = problems(sc)
                if pr and strict:
                    print(f"  [thư viện] bỏ qua '{sc.get('title', '?')}' ({os.path.basename(fn)}): {pr}")
                    continue
                out.append(sc)
    return out
