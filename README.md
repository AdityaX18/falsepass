# FalsePass

**A test tool that says PASS on a broken screen is worse than no test.** FalsePass measures how often a small vision-language model (VLM) does that on ERP screens, and fixes most of it by changing what the model is asked.

![Two twin screens: every word is the same, one control differs](assets/twins.png)

## Result

Screens from ERP modules and colour themes that were never in training (55 broken, 55 good):

| System | Broken screens wrongly passed | Good screens wrongly failed | Both twins right |
|---|---|---|---|
| VLM as judge, untuned | 55/55 (100%) | 0/55 | 0/55 |
| VLM as judge, LoRA-tuned | 31/55 (56%) | 13/55 (24%) | 12/55 (22%) |
| OCR + string check, no model | 32/55 (58%) | 0/55 | 23/55 (42%) |
| **OCR + VLM reader + code** | **3/55 (5.5%)** | 3/55 (5.5%) | **49/55 (89%)** |

Judge and reader are the same model (LFM2.5-VL-450M) with the same 240 training pairs, 120 steps and learning rate. Final system against tuned judge: 42 screens fixed, 4 broken, exact McNemar p = 5e-9. 95% intervals and all three test sets are in [`results/table.md`](results/table.md).

## What changed

1. **Judge.** The model sees the screenshot and the expected values, and answers PASS or FAIL. Untuned, it passed everything. Tuning helped a little.
2. **Is a VLM needed at all?** For wrong text, no. Tesseract plus an exact string check caught 81 of 83 wrong-text screens with no training. It missed 81 of 82 wrong checkbox, toggle, step, radio and button states, because the words on both screens are the same.
3. **Reader.** So OCR checks the words. The VLM only reports what each control shows, and it is never told what was expected. Plain code compares and decides. A reply that names no valid state counts as a FAIL.

## Why the test is hard to cheat

Screens come in twins that differ in exactly one thing and share one prompt, so ignoring the image scores 50%. Half the screens carry a green "Saved successfully" banner, on good and broken twins alike. The prompt always says the agent reported success.

## Limits

- **It does not handle control types it was not trained on.** Radio buttons and action buttons were held out. It read radios right 61 of 110 times and buttons 52 of 110, about chance. With those on screen the full system failed 44 of 55 good screens. New control types need training examples.
- Screens are synthetic and simple. Nothing here was measured on Oracle, Workday or SAP.
- The test sets are small (110 screens each); read the intervals. The judge might improve with a larger training budget.
- Where the page's DOM is available, read the state from it. This is for when only pixels are available (Citrix, remote desktops, canvas apps).

## Related work

[OSReward](https://arxiv.org/abs/2607.28609) shows that VLM judges of computer-use agents accept false successes. [COMMITJIT](https://arxiv.org/abs/2611.39728) reads the interface back at commit points. [GUITAR-Bench](https://arxiv.org/abs/2611.35635) seeds defects into web apps to test agents. This project is a small controlled comparison of judging against reading, on ERP-style twins, for a model small enough to run on a laptop.

## Run it

```bash
pip install torch transformers peft pillow playwright pytest     # plus Tesseract and ImageMagick for the OCR baseline
python -m pytest -q
./run_cpu.sh                          # trains both adapters and scores everything; about 75 minutes on 2 CPU cores
python -m falsepass.hybrid            # prints the tables from results/
```

`train_t4.ipynb` runs a larger version on a free T4 (not yet run). The zip carries all the test screens; `python -m falsepass.build` redraws the screens; fonts differ between machines, so use the supplied `data/` to compare numbers.

| File | What it does |
|---|---|
| `falsepass/screens.py` | Makes the twins |
| `falsepass/train.py` | LoRA training, `--mode read` or `judge` |
| `falsepass/evaluate.py` | Prompts, parsing, scoring |
| `falsepass/ocr_baseline.py` | The no-model baseline |
| `falsepass/hybrid.py`, `stats.py` | Final system, Wilson intervals, exact McNemar |

The base model has its own licence (LFM Open License), with a revenue threshold for commercial use. Built with AI assistance.
