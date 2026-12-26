#!/bin/sh
# Run after run_cpu.sh. Round 2: same recipe plus 160 radio/button pairs, scored on every test set.
set -e
M=${1:-LiquidAI/LFM2.5-VL-450M}; N=${2:-110}; export OMP_NUM_THREADS=2
python3 -m falsepass.train --model $M --out adapters/reader_v2 --mode read --bs 4 --pairs 240 --controls 160 --lr 3e-4
python3 -m falsepass.evaluate --model $M --adapter adapters/reader_v2 --mode read --split test_controls_new_screens test_new_defects test_new_screens test_seen --limit $N --tag reader_v2
python3 -m falsepass.evaluate --model $M --adapter adapters/reader --mode read --split test_controls_new_screens --limit $N --tag reader
python3 -m falsepass.evaluate --model $M --adapter adapters/judge --mode judge --split test_controls_new_screens --limit $N --tag judge
python3 -c "from falsepass.ocr_baseline import main; main($N, ['test_controls_new_screens'])"
