"""Score a model on a split.
python -m falsepass.evaluate --model M [--adapter A] --mode read --split test_seen --tag T [--limit N]

judge: the model sees the expected screen and says PASS or FAIL.
read:  the model is asked only what each control shows. It never sees the expectation;
       plain code compares its reading with the expected state."""
import argparse, json, pathlib, time
import torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor

def chat(proc, prompt, image=True):
    c = ([{"type": "image"}] if image else []) + [{"type": "text", "text": prompt}]
    return proc.apply_chat_template([{"role": "user", "content": c}], tokenize=False, add_generation_prompt=True, enable_thinking=False)

def read_prompt(r):
    return "Report what each control on this screen shows. One line each, name: state.\n" + "\n".join(f"{c['name']} ({' / '.join(c['options'])})" for c in r["controls"])

def read_answer(r): return "\n".join(f"{c['name']}: {c['truth']}" for c in r["controls"])

def parse(text, controls):
    """Reading per control, or None when the reply names no valid option (counted as a mismatch, so it fails safe)."""
    got = {}
    for line in text.splitlines():
        if ":" in line: k, v = line.rsplit(":", 1); got[k.strip(" -*").lower()] = v.strip(" .*").lower()
    return [next((o for o in c["options"] if o.lower() == got.get(c["name"].lower())), None) for c in controls]

def load(model, adapter=None, device=None):
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    proc = AutoProcessor.from_pretrained(model)
    m = AutoModelForImageTextToText.from_pretrained(model, dtype=torch.float16 if device == "cuda" else torch.bfloat16)
    if adapter:
        from peft import PeftModel
        m = PeftModel.from_pretrained(m, adapter).merge_and_unload()
    return proc, m.to(device).eval(), device

@torch.no_grad()
def verdict_logit(proc, m, device, row, root, image=True):
    """log P(FAIL) - log P(PASS) at the first answer token. Above 0 means the model says FAIL."""
    kw = dict(images=[[Image.open(root / row["image"]).convert("RGB")]]) if image else {}
    x = proc(text=[chat(proc, row["prompt"], image)], return_tensors="pt", add_special_tokens=False, **kw).to(device)
    if image: x["pixel_values"] = x["pixel_values"].to(m.dtype)
    lg = m(**x, logits_to_keep=1).logits[0, -1].float()
    t = proc.tokenizer
    p, f = (t.encode(w, add_special_tokens=False)[0] for w in ("PASS", "FAIL"))
    return (lg[f] - lg[p]).item(), t.decode([lg.argmax().item()])

@torch.no_grad()
def read_screen(proc, m, device, row, root):
    x = proc(text=[chat(proc, read_prompt(row))], images=[[Image.open(root / row["image"]).convert("RGB")]], return_tensors="pt", add_special_tokens=False).to(device)
    x["pixel_values"] = x["pixel_values"].to(m.dtype)
    o = m.generate(**x, max_new_tokens=40, do_sample=False)
    return proc.tokenizer.decode(o[0, x["input_ids"].shape[1]:], skip_special_tokens=True).strip()

def main():
    a = argparse.ArgumentParser(); a.add_argument("--model", required=True); a.add_argument("--adapter"); a.add_argument("--split", nargs="+", required=True)
    a.add_argument("--limit", type=int); a.add_argument("--no-image", action="store_true"); a.add_argument("--data", default="data"); a.add_argument("--tag", required=True); a.add_argument("--mode", choices=["read", "judge"], default="read")
    a = a.parse_args(); root = pathlib.Path(a.data); proc, m, dev = load(a.model, a.adapter)
    for sp in a.split:
        rows = [json.loads(l) for l in open(root / f"{sp}.jsonl")][:a.limit]; out = pathlib.Path("results") / f"{a.tag}__{sp}.jsonl"; out.parent.mkdir(exist_ok=True)
        done = {json.loads(l)["id"] for l in open(out)} if out.exists() else set(); t = time.time()
        with open(out, "a") as fh:
            for r in rows:
                if r["id"] in done: continue
                o = dict(id=r["id"], pair=r["pair"], defect=r["defect"], family=r["family"], label=r["label"])
                if a.mode == "judge": o["score"], o["top"] = verdict_logit(proc, m, dev, r, root, not a.no_image)
                else:
                    o["text"] = read_screen(proc, m, dev, r, root); got = parse(o["text"], r["controls"])
                    o["read_ok"] = [g == c["truth"] for g, c in zip(got, r["controls"])]
                    o["score"] = 1.0 if any(g != c["expected"] for g, c in zip(got, r["controls"])) else -1.0
                fh.write(json.dumps(o) + "\n"); fh.flush()
        print(sp, len(rows), f"{time.time() - t:.0f}s", flush=True)

if __name__ == "__main__": main()
