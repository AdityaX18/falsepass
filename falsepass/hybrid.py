"""OCR for words, the VLM reader for control states, code for the verdict: FAIL if either finds a mismatch."""
from .stats import mcnemar, pct, read, summary
SPLITS = ("test_seen", "test_new_screens", "test_new_defects")

def combine(a, b):
    b = {r["id"]: r for r in b}; return [{**r, "score": max(r["score"], b[r["id"]]["score"])} for r in a if r["id"] in b]

def line(name, rows):
    s = summary(rows); out = f"| {name} | {pct(*s['false_pass'])} | {pct(*s['false_alarm'])} | {pct(*s['pairs'])} |"
    for fam in ("text", "visual"):
        F = [r for r in rows if r["label"] == "FAIL" and r["family"] == fam]; out += f" {sum(r['score'] <= 0 for r in F)}/{len(F)} |"
    return out

if __name__ == "__main__":
    for sp in SPLITS:
        ocr, rd = read("ocr", sp), read("reader", sp); hy = combine(ocr, rd)
        print(f"\n### {sp}\n\n| system | false pass | false alarm | both twins right | text defects passed | visual defects passed |\n|---|---|---|---|---|---|")
        for n, r in (("VLM judge, untuned", read("base_judge", sp)), ("VLM judge, tuned", read("judge", sp)), ("OCR + string check", ocr), ("VLM reader, tuned", rd), ("**OCR + reader**", hy)): print(line(n, r))
        ok = lambda R: {r["id"]: (r["score"] > 0) == (r["label"] == "FAIL") for r in R}
        x, y = ok(read("judge", sp)), ok(hy)
        b, c = sum(x[i] and not y[i] for i in y), sum(y[i] and not x[i] for i in y); print(f"\nOCR + reader vs tuned judge, n={len(y)}: fixed {c}, broke {b}, exact McNemar p = {mcnemar(b, c):.1g}")
        k = [v for r in rd for v in r["read_ok"]]; print(f"controls read correctly: {pct(sum(k), len(k))}")
        by = {}
        for r in rd:
            if r["label"] == "FAIL": by.setdefault(r["defect"], []).append(r["score"] <= 0)
        print("reader false pass by defect: " + ", ".join(f"{d} {sum(v)}/{len(v)}" for d, v in sorted(by.items())))
