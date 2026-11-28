import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import script_gen
from library import loader
for ser in sys.argv[1:] or ("dem", "chu", "kham"):
    for i, s in enumerate(loader.load(ser)):
        w = script_gen.words(s)
        errs = [e for e in script_gen.validate(s) if "lời thoại" not in e]
        flag = "" if 70 <= w <= 150 and not errs else "  <<<"
        print(ser, i + 1, s["title"][:34].ljust(34), w, "từ", len(s["scenes"]), "cảnh", errs or "", flag)
