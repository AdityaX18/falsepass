"""Round 1 reader against round 2 (160 extra radio/button pairs). python -m falsepass.round2"""
from .hybrid import combine, line
from .stats import mcnemar, pct, read

if __name__ == "__main__":
    for sp in ("test_controls_new_screens", "test_new_defects", "test_new_screens", "test_seen"):
        ocr, r1, r2 = read("ocr", sp), read("reader", sp), read("reader_v2", sp); h1, h2 = combine(ocr, r1), combine(ocr, r2)
        print(f"\n### {sp}\n\n| system | false pass | false alarm | both twins right | text defects passed | visual defects passed |\n|---|---|---|---|---|---|")
        for n, r in (("VLM judge, tuned (round 1 data)", read("judge", sp)), ("OCR + string check", ocr), ("OCR + reader, round 1", h1), ("**OCR + reader, round 2**", h2)): print(line(n, r))
        ok = lambda R: {r["id"]: (r["score"] > 0) == (r["label"] == "FAIL") for r in R}; x, y = ok(h1), ok(h2)
        b, c = sum(x[i] and not y[i] for i in y), sum(y[i] and not x[i] for i in y)
        k1, k2 = ([v for r in R for v in r["read_ok"]] for R in (r1, r2))
        print(f"\nround 2 vs round 1: fixed {c}, broke {b}, exact McNemar p = {mcnemar(b, c):.1g}. Controls read correctly: {pct(sum(k1), len(k1))} to {pct(sum(k2), len(k2))}")
