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


def load(series):
    out = []
    for fn in sorted(glob.glob(os.path.join(HERE, f"{series}_*.txt"))):
        for b in re.split(r"^===.*$", open(fn, encoding="utf-8").read(), flags=re.M):
            sc = parse(b) if b.strip() else None
            if sc and sc["scenes"]:
                out.append(sc)
    return out
