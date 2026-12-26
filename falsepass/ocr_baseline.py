"""The baseline a sceptic asks for: Tesseract, then exact string checks. No model, no training.
FAIL if an expected value is missing from the text, or an error/dialog phrase is present."""
import json, pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

def norm(s): return re.sub(r"\s+", "", s).lower()

def main(limit=None, splits=("test_seen", "test_new_screens", "test_new_defects", "test_controls_new_screens")):
    for sp in splits:
        rows = [json.loads(l) for l in open(f"data/{sp}.jsonl")][:limit]
        def one(r):
            t = norm(subprocess.run(["sh", "-c", f"convert data/{r['image']} -resize 300% png:- | tesseract - - --psm 11 2>/dev/null"], capture_output=True, text=True).stdout)
            exp = re.search(r"Expected screen: (.*); no error", r["prompt"]).group(1)
            miss = [p for p in exp.split("; ")[:5] if norm(p.split(" = ")[1]) not in t]
            bad = bool(miss) or bool(re.search(r"error:|expired|unsavedchanges|timedout", t))
            return dict(id=r["id"], pair=r["pair"], defect=r["defect"], family=r["family"], label=r["label"], score=1.0 if bad else -1.0, miss=miss)
        with ThreadPoolExecutor(1) as ex: out = list(ex.map(one, rows))
        pathlib.Path(f"results/ocr__{sp}.jsonl").write_text("".join(json.dumps(o) + "\n" for o in out))

if __name__ == "__main__": main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
