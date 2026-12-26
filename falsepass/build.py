"""Render every split to PNG + JSONL. python -m falsepass.build"""
import json, pathlib, random, sys
from playwright.sync_api import sync_playwright
from . import screens as S

SPLITS = {  # name: (pairs, modules, defects, themes, seed)
    "train": (700, S.SEEN_MODULES, S.SEEN_DEFECTS, S.SEEN_THEMES, 1),
    "val": (40, S.SEEN_MODULES, S.SEEN_DEFECTS, S.SEEN_THEMES, 2),
    "test_seen": (150, S.SEEN_MODULES, S.SEEN_DEFECTS, S.SEEN_THEMES, 3),
    "test_new_screens": (150, S.UNSEEN_MODULES, S.SEEN_DEFECTS, S.UNSEEN_THEMES, 4),
    "test_new_defects": (150, S.SEEN_MODULES, S.UNSEEN_DEFECTS, S.SEEN_THEMES, 5),
    # second round: radio and button examples, and a test of them on unseen modules and themes
    "train_controls": (160, S.SEEN_MODULES, ["radio", "button"], S.SEEN_THEMES, 6),
    "test_controls_new_screens": (55, S.UNSEEN_MODULES, S.UNSEEN_DEFECTS, S.UNSEEN_THEMES, 7),
}

def main(out="data"):
    out = pathlib.Path(out); used = set()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if pathlib.Path("/usr/bin/google-chrome").exists() else None, args=["--no-sandbox"])
        pg = b.new_page(viewport=dict(width=640, height=384))
        for name, (n, mods, defs, themes, seed) in SPLITS.items():
            rng = random.Random(seed); (out / name).mkdir(parents=True, exist_ok=True); rows = []
            i = 0
            while i < n:
                d = defs[i % len(defs)]
                clean, bad, prompt, field, shown = S.make_pair(rng, rng.choice(mods), d, rng.choice(themes))
                if prompt in used: continue
                used.add(prompt)
                for lab, sc in (("PASS", clean), ("FAIL", bad)):
                    f = f"{name}/{i:04d}_{lab}.png"; pg.set_content(S.render_html(sc)); pg.screenshot(path=out / f)
                    rows.append(dict(id=f"{name}-{i:04d}-{lab}", pair=i, image=f, prompt=prompt, label=lab, defect=d, family="visual" if d in S.VISUAL else "text", module=clean["title"],
                                     field=field if lab == "FAIL" else None, shown=shown if lab == "FAIL" else None,
                                     controls=[dict(name=c[1], options=c[2], expected=c[2][c[3]], truth=c2[2][c2[3]]) for c, c2 in zip(clean["controls"], sc["controls"])]))
                i += 1
            (out / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(name, len(rows), flush=True)
        b.close()

if __name__ == "__main__": main(*sys.argv[1:])
