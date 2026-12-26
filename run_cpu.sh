#!/bin/sh
# The full CPU experiment: two adapters with the same budget, then every score in the README.
set -e
M=${1:-LiquidAI/LFM2.5-VL-450M}; N=${2:-110}; T="test_seen test_new_screens test_new_defects"
export OMP_NUM_THREADS=2
python3 -m falsepass.train --model $M --out adapters/reader --mode read --bs 4 --pairs 240 --lr 3e-4
python3 -m falsepass.evaluate --model $M --adapter adapters/reader --mode read --split $T --limit $N --tag reader
python3 -m falsepass.evaluate --model $M --mode judge --split $T --limit $N --tag base_judge
python3 -m falsepass.train --model $M --out adapters/judge --mode judge --bs 4 --pairs 240 --lr 3e-4
python3 -m falsepass.evaluate --model $M --adapter adapters/judge --mode judge --split $T --limit $N --tag judge
python3 -m falsepass.ocr_baseline $N
