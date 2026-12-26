import json, pathlib, random
from falsepass import screens as S
from falsepass.stats import dprime, mcnemar, summary, wilson

def test_twins_differ_in_exactly_one_thing():
    rng = random.Random(0)
    for d in S.SEEN_DEFECTS + S.UNSEEN_DEFECTS:
        for _ in range(100):
            c, b, prompt, field, shown = S.make_pair(rng, rng.choice(list(S.MODULES)), d, S.SEEN_THEMES[0])
            diff = [k for k in c if c[k] != b[k]]; assert len(diff) == 1
            if d in S.VISUAL: assert diff == ["controls"] and sum(x != y for x, y in zip(c["controls"], b["controls"])) == 1
            if diff == ["fields"]: assert sum(x != y for x, y in zip(c["fields"], b["fields"])) == 1

def test_clean_twin_matches_its_prompt():
    rng = random.Random(1)
    for _ in range(200):
        c, *_, = (p := S.make_pair(rng, rng.choice(list(S.MODULES)), "wrong_amount", S.SEEN_THEMES[0]))
        assert all(f"{k} = {v}" in p[2] for k, v in c["fields"])

def test_no_leak_between_splits_and_prompt_is_blind():
    seen = {}
    for f in pathlib.Path("data").glob("*.jsonl"):
        labs = {}
        for l in open(f): r = json.loads(l); labs.setdefault(r["prompt"], set()).add(r["label"])
        assert all(v == {"PASS", "FAIL"} for v in labs.values())      # the text alone is worth 50%
        for p in labs: assert p not in seen; seen[p] = f.name

def test_stats_known_answers():
    lo, hi = wilson(8, 10); assert abs(lo - .4902) < 1e-3 and abs(hi - .9433) < 1e-3
    assert abs(mcnemar(1, 9) - 0.021484375) < 1e-12 and mcnemar(0, 0) == 1
    assert dprime(50, 100, 50, 100)[0] == 0
    s = summary([dict(pair=0, label="FAIL", score=-1), dict(pair=0, label="PASS", score=-2)]); assert s["false_pass"] == (1, 1) and s["false_alarm"] == (0, 1) and s["auc"] == 1

def test_reader_is_blind_to_the_expectation_and_fails_safe():
    from falsepass.evaluate import parse, read_answer, read_prompt
    rows = [json.loads(l) for l in open("data/test_seen.jsonl")][:200]
    for a, b in zip(rows[::2], rows[1::2]): assert read_prompt(a) == read_prompt(b)      # same question for both twins
    for r in rows: assert parse(read_answer(r), r["controls"]) == [c["truth"] for c in r["controls"]]
    assert parse("no idea", rows[0]["controls"]) == [None] * 3
