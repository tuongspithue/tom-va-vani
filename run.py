"""python run.py                → tập tiếp theo trong topics.json (cần GEMINI_API_KEY)
python run.py --topic "..."     → chủ đề tự chọn
python run.py --demo --fake-tts → chạy thử không cần mạng/khoá"""
import argparse, datetime, json, os, shutil
import render, script_gen, series as SR
from library import loader as LIB
from characters import OUTFITS, ITEMS
from scenes import SCENES

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state", "used.json")


def load_state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {"n": 0, "episodes": []}


def fix_looks(sc, n):
    """Đảm bảo trang phục/đồ cầm hợp lệ; thiếu thì luân phiên theo số tập để mỗi video một vẻ."""
    outs = [o for o in OUTFITS if o != "default"]
    for i, who in enumerate(("tom", "vani")):
        if sc.get(f"{who}_outfit") not in OUTFITS:
            sc[f"{who}_outfit"] = outs[(n + i) % len(outs)]
        if sc.get(f"{who}_item") not in ITEMS:
            sc[f"{who}_item"] = ITEMS[(n * 3 + i * 4 + n // 8) % len(ITEMS)]
    for s_ in sc.get("scenes", []):  # nền lạ -> nền theo trang phục
        if s_.get("bg") not in SCENES and s_.get("bg") not in ("sky", "peach", "mint", "lilac", "lemon"):
            s_["bg"] = "vuon"
    if sc["tom_item"] == sc["vani_item"]:
        sc["vani_item"] = ITEMS[(ITEMS.index(sc["tom_item"]) + 3) % len(ITEMS)]
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic"); ap.add_argument("--age", default="B (4–5 tuổi)")
    ap.add_argument("--series", choices=list(SR.SERIES), help="dem|chu|kham|ky (mặc định theo giờ Việt Nam)")
    ap.add_argument("--demo", action="store_true"); ap.add_argument("--fake-tts", action="store_true")
    ap.add_argument("--gtts", action="store_true", help="bỏ qua edge-tts, dùng gTTS")
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    st = load_state()
    mode = "fake" if a.fake_tts else "gtts" if a.gtts else "edge"

    now = datetime.datetime.utcnow() + datetime.timedelta(hours=7)
    ser = a.series or SR.pick_series(now.hour + now.minute / 60, now.weekday())
    ns = st.setdefault("series", {}).get(ser, 0)
    SI = SR.SERIES[ser]

    if a.demo:
        script = fix_looks(json.load(open(os.path.join(HERE, "demo_script.json"))), st["n"])
    else:
        lib = [] if a.topic else LIB.load(ser)
        if ns < len(lib):  # kịch bản viết sẵn: dùng trước, hết mới gọi Gemini
            script = fix_looks(lib[ns], st["n"])
            script["topic"] = f"{SI['label']} — {script['title']}"
            print(f"  thư viện: {ser} #{ns + 1}/{len(lib)} — {script['title']}", flush=True)
        else:
            gi = ns - len(lib)  # chỉ số khi dùng Gemini
            if a.topic: topic, age = a.topic, a.age
            elif ser in ("kham", "ky"):
                kt = SR.kham_topics() if ser == "kham" else SR.ky_topics(); t = kt[gi % len(kt)]
                topic, age = f"{SI['label']} — {t['cat']}: {t['topic']}", t["age"]
            else:
                topic, age, fmt = SR.lesson(ser, gi)
                topic += f"\nHÌNH THỨC TRÌNH BÀY (bắt buộc theo): {fmt}"
            recent = [e["title"] for e in st["episodes"]]
            eps = st["episodes"][-10:]
            avoid = ("ĐÃ DÙNG GẦN ĐÂY (tránh lặp): mở đầu: " + " | ".join(e.get("opening", "") for e in eps if e.get("opening")) +
                     "; emoji: " + " ".join(dict.fromkeys(x for e in eps for x in e.get("emoji", []))) +
                     "; bối cảnh: " + ", ".join(e.get("bg", "") for e in eps[-5:] if e.get("bg")))
            fb, script = "", None
            for attempt in range(5):
                sc = fix_looks(script_gen.generate(topic, age, recent, fb, avoid), st["n"])
                errs = script_gen.validate(sc)
                if not errs and not a.fake_tts: errs = script_gen.review(sc)
                if errs: fb = "LẦN TRƯỚC LỖI, hãy sửa: " + "; ".join(errs); print("  retry:", fb); continue
                total = render.render(sc, os.path.join(a.out, "tmp.mp4"), mode)
                if 40 <= total <= 75: script = sc; break
                fb = f"LẦN TRƯỚC video dài {total:.0f}s, cần 52-65s: " + ("rút gọn" if total > 70 else "thêm lời thoại")
                print("  retry:", fb)
            if script is None: raise SystemExit("Không đạt chuẩn sau 5 lần, bỏ qua tập này.")

    script["series"] = ser
    code = f"TV{st['n'] + 1:03d}"
    mp4 = os.path.join(a.out, f"{code}.mp4")
    script["ep_no"] = ns + 1  # số tập trong chuyên mục (hiện trên nhãn video)
    total = render.render(script, mp4, mode)
    shutil.copy(mp4.replace(".mp4", "_cover.jpg"), os.path.join(a.out, "cover.jpg"))
    shutil.copy(mp4, os.path.join(a.out, "latest.mp4"))
    meta = dict(code=code, series=ser, series_label=SI["label"], ep_no=ns + 1, duration=round(total, 1), **{k: script.get(k) for k in
                ("title", "topic", "age_group", "goal", "parent_tip", "description", "hashtags", "tom_outfit", "vani_outfit")})
    script["hashtags"] = list(dict.fromkeys(script.get("hashtags", []) + SI["tags"]))
    meta["hashtags"] = script["hashtags"]
    meta["lesson"] = script.get("goal", "")
    meta["caption"] = f"[{SI['label']} · Tập {ns + 1}] {script['title']}\n\n📌 Bài học hôm nay: {script.get('goal', '')}\n\n{script.get('description', '')}\n\nGợi ý cho ba mẹ: {script.get('parent_tip', '')}\n\n" + " ".join(script.get("hashtags", []))
    json.dump(meta, open(os.path.join(a.out, "meta.json"), "w"), ensure_ascii=False, indent=2)
    json.dump(script, open(os.path.join(a.out, f"{code}.json"), "w"), ensure_ascii=False, indent=2)
    if not a.demo:
        st["episodes"].append(dict(code=code, series=ser,
                                   opening=script["scenes"][0]["lines"][0]["text"], bg=script["scenes"][0].get("bg"),
                                   emoji=list(dict.fromkeys(e for s_ in script["scenes"] for e in s_.get("props", [])))[:8], title=script["title"], topic=script.get("topic"), age=script.get("age_group"),
                                   date=datetime.date.today().isoformat()))
        st["n"] += 1; st["series"][ser] = ns + 1
        json.dump(st, open(STATE, "w"), ensure_ascii=False, indent=1)
    print(f"{code}: {script['title']} — {total:.1f}s")


if __name__ == "__main__":
    main()
