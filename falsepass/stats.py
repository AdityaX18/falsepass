"""Metrics for verdicts, and the table. python -m falsepass.stats base tuned"""
import json, math, pathlib, sys
from statistics import NormalDist
Z = NormalDist()

def wilson(k, n, z=1.959964):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - h) / d), min(1.0, (c + h) / d)

def mcnemar(b, c):
    """Exact two-sided test on the pairs of answers that disagree."""
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)

def dprime(hit, nf, fa, np):
    """Sensitivity and bias, log-linear corrected. Positive bias = leans towards PASS."""
    h, f = Z.inv_cdf((hit + .5) / (nf + 1)), Z.inv_cdf((fa + .5) / (np + 1)); return h - f, -(h + f) / 2

def summary(rows, cut=0.0):
    F = [r for r in rows if r["label"] == "FAIL"]; P = [r for r in rows if r["label"] == "PASS"]
    fp = sum(r["score"] <= cut for r in F); fa = sum(r["score"] > cut for r in P); by = {}
    for r in rows: by.setdefault(r["pair"], []).append((r["score"] > cut) == (r["label"] == "FAIL"))
    d, c = dprime(len(F) - fp, len(F), fa, len(P))
    auc = sum((f["score"] > p["score"]) + .5 * (f["score"] == p["score"]) for f in F for p in P) / (len(F) * len(P))
    return dict(n=len(rows), false_pass=(fp, len(F)), false_alarm=(fa, len(P)), pairs=(sum(all(v) and len(v) == 2 for v in by.values()), len(by)), d=d, bias=c, auc=auc)

def read(tag, sp): return [json.loads(l) for l in open(pathlib.Path("results") / f"{tag}__{sp}.jsonl")]
def pct(k, n): lo, hi = wilson(k, n); return f"{100 * k / n:.1f}% ({k}/{n}) [{100 * lo:.1f}, {100 * hi:.1f}]"

if __name__ == "__main__":
    tags = sys.argv[1:] or ["base", "tuned"]
    for sp in ("test_seen", "test_new_screens", "test_new_defects"):
        print(f"\n### {sp}\n\n| model | false pass | false alarm | both twins right | d' | bias | AUC |\n|---|---|---|---|---|---|---|"); R = {}
        for t in tags:
            if not (pathlib.Path("results") / f"{t}__{sp}.jsonl").exists(): continue
            R[t] = read(t, sp); s = summary(R[t]); print(f"| {t} | {pct(*s['false_pass'])} | {pct(*s['false_alarm'])} | {pct(*s['pairs'])} | {s['d']:.2f} | {s['bias']:+.2f} | {s['auc']:.3f} |")
        if len(R) >= 2:
            x, y = ({r["id"]: (r["score"] > 0) == (r["label"] == "FAIL") for r in R[t]} for t in list(R)[:2]); ids = x.keys() & y.keys()
            b = sum(x[i] and not y[i] for i in ids); c = sum(y[i] and not x[i] for i in ids); print(f"\npaired, n={len(ids)}: fixed {c}, broke {b}, exact McNemar p = {mcnemar(b, c):.2g}")
        print("\nfalse pass by defect: " + " | ".join(f"{t}: " + ", ".join(f"{d} {sum(r['score'] <= 0 for r in v)}/{len(v)}" for d in sorted({r['defect'] for r in R[t]}) for v in [[r for r in R[t] if r['defect'] == d and r['label'] == 'FAIL']]) for t in R))
