"""LoRA on the language layers and projector, vision tower frozen, loss on the answer tokens only.
python -m falsepass.train --model M --out adapters/run1 [--pairs 500] [--bs 4] [--from-layer 8]
On a small CPU, --from-layer skips gradients (and memory) for the lower layers.
Each batch holds both twins of a pair, so the gradient is about the one thing that differs."""
import argparse, json, math, pathlib, random, re, time
import torch
from PIL import Image
from peft import LoraConfig, get_peft_model
from .evaluate import chat, load, read_answer, read_prompt

def judge_answer(r): return "PASS" if r["label"] == "PASS" else f"FAIL: {r['field']} shows {r['shown']}"

def collate(proc, rows, root, mode="read"):
    answer = read_answer if mode == "read" else judge_answer
    end = "<|im_end|>"; pre = [chat(proc, read_prompt(r) if mode == "read" else r["prompt"]) for r in rows]
    ims = [Image.open(root / r["image"]).convert("RGB") for r in rows]
    proc.tokenizer.padding_side = "right"
    x = proc(text=[p + answer(r) + end for p, r in zip(pre, rows)], images=[[i] for i in ims], return_tensors="pt", padding=True, add_special_tokens=False)
    lab = torch.full_like(x["input_ids"], -100)
    for i, r in enumerate(rows):
        n = int(x["attention_mask"][i].sum()); k = len(proc.tokenizer.encode(answer(r) + end, add_special_tokens=False))
        lab[i, n - k:n] = x["input_ids"][i, n - k:n]
    return x, lab

def targets(m, start):
    """Every linear layer in the language blocks (from `start` up) plus the image-to-text projector."""
    out = []
    for n, k in m.named_modules():
        hit = re.search(r"language_model\.layers\.(\d+)\.", n)
        if isinstance(k, torch.nn.Linear) and ((hit and int(hit[1]) >= start) or "multi_modal_projector" in n): out.append(n)
    return out

def main():
    a = argparse.ArgumentParser(); a.add_argument("--model", required=True); a.add_argument("--out", required=True); a.add_argument("--data", default="data")
    a.add_argument("--pairs", type=int, default=700); a.add_argument("--controls", type=int, default=0, help="extra radio/button pairs"); a.add_argument("--epochs", type=int, default=1); a.add_argument("--bs", type=int, default=4)
    a.add_argument("--lr", type=float, default=2e-4); a.add_argument("--r", type=int, default=16); a.add_argument("--max-steps", type=int); a.add_argument("--mode", choices=["read", "judge"], default="read"); a.add_argument("--ckpt", action="store_true"); a.add_argument("--accum", type=int, default=1); a.add_argument("--from-layer", type=int, default=0); a.add_argument("--seed", type=int, default=0)
    a = a.parse_args(); torch.manual_seed(a.seed); rng = random.Random(a.seed); root = pathlib.Path(a.data)
    rows = [json.loads(l) for l in open(root / "train.jsonl")]; pairs = [rows[i:i + 2] for i in range(0, 2 * a.pairs, 2)]
    if a.controls:
        extra = [json.loads(l) for l in open(root / "train_controls.jsonl")]; pairs += [extra[i:i + 2] for i in range(0, 2 * a.controls, 2)]
    proc, m, dev = load(a.model)
    cfg = LoraConfig(r=a.r, lora_alpha=2 * a.r, lora_dropout=0.0, target_modules=targets(m, a.from_layer))
    if a.ckpt: m.gradient_checkpointing_enable(gradient_checkpointing_kwargs=dict(use_reentrant=False)); m.train()
    m = get_peft_model(m, cfg); m.print_trainable_parameters()
    ps = [p for p in m.parameters() if p.requires_grad]
    for p in ps: p.data = p.data.float()
    opt = torch.optim.AdamW(ps, lr=a.lr, weight_decay=0.01)
    scaler = torch.amp.GradScaler(dev, enabled=dev == "cuda")          # fp16 on a T4 underflows without it
    k = a.bs // 2; total = a.max_steps or a.epochs * (len(pairs) // k); step = 0; t = time.time(); log = []
    while step < total:
        rng.shuffle(pairs)
        for i in range(0, len(pairs) - k + 1, k):
            if step >= total: break
            x, lab = collate(proc, [r for p in pairs[i:i + k] for r in p], root, a.mode); x = x.to(dev); lab = lab.to(dev)
            for g in opt.param_groups: g["lr"] = a.lr * min(1, (step + 1) / 10) * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * step / total)))
            with torch.autocast(dev, dtype=torch.float16 if dev == "cuda" else torch.bfloat16):
                keep = int((lab != -100).sum(0).nonzero()[0]) - 1
                lg = m(**x, logits_to_keep=x["input_ids"].shape[1] - keep).logits.float()
            tgt = lab[:, keep + 1:]; ce = torch.nn.functional.cross_entropy(lg[:, :-1].transpose(1, 2), tgt, ignore_index=-100, reduction="none")
            w = (tgt != -100).float(); first = w.cumsum(1).eq(1) & w.bool(); w[first] = 3.0 if a.mode == "judge" else 1.0      # a verdict is one token; a reading is all of them
            loss = (ce * w).sum() / w.sum(); vloss = ce[first].mean().item(); scaler.scale(loss / a.accum).backward(); step += 1
            if step % a.accum == 0: scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(ps, 1.0); scaler.step(opt); scaler.update(); opt.zero_grad(set_to_none=True)
            log.append(dict(step=step, loss=round(loss.item(), 4), first_token_loss=round(vloss, 4), s=round(time.time() - t, 1)))
            if step % 5 == 0 or step < 4: print(log[-1], flush=True)
            if step % 50 == 0: m.save_pretrained(a.out)
    m.save_pretrained(a.out); (pathlib.Path(a.out) / "train_log.json").write_text(json.dumps(dict(args=vars(a), log=log), indent=0))

if __name__ == "__main__": main()
