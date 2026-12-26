
### test_controls_new_screens

| system | false pass | false alarm | both twins right | text defects passed | visual defects passed |
|---|---|---|---|---|---|
| VLM judge, tuned (round 1 data) | 67.3% (37/55) [54.1, 78.2] | 16.4% (9/55) [8.9, 28.3] | 21.8% (12/55) [12.9, 34.4] | 21/33 | 16/22 |
| OCR + string check | 40.0% (22/55) [28.1, 53.2] | 1.8% (1/55) [0.3, 9.6] | 58.2% (32/55) [45.0, 70.3] | 0/33 | 22/22 |
| OCR + reader, round 1 | 12.7% (7/55) [6.3, 24.0] | 70.9% (39/55) [57.9, 81.2] | 16.4% (9/55) [8.9, 28.3] | 0/33 | 7/22 |
| **OCR + reader, round 2** | 0.0% (0/55) [0.0, 6.5] | 3.6% (2/55) [1.0, 12.3] | 96.4% (53/55) [87.7, 99.0] | 0/33 | 0/22 |

round 2 vs round 1: fixed 45, broke 1, exact McNemar p = 1e-12. Controls read correctly: 68.8% (227/330) [63.6, 73.5] to 99.1% (327/330) [97.4, 99.7]

### test_new_defects

| system | false pass | false alarm | both twins right | text defects passed | visual defects passed |
|---|---|---|---|---|---|
| VLM judge, tuned (round 1 data) | 72.7% (40/55) [59.8, 82.7] | 3.6% (2/55) [1.0, 12.3] | 25.5% (14/55) [15.8, 38.3] | 20/33 | 20/22 |
| OCR + string check | 40.0% (22/55) [28.1, 53.2] | 1.8% (1/55) [0.3, 9.6] | 58.2% (32/55) [45.0, 70.3] | 0/33 | 22/22 |
| OCR + reader, round 1 | 5.5% (3/55) [1.9, 14.9] | 80.0% (44/55) [67.6, 88.4] | 14.5% (8/55) [7.6, 26.2] | 0/33 | 3/22 |
| **OCR + reader, round 2** | 0.0% (0/55) [0.0, 6.5] | 1.8% (1/55) [0.3, 9.6] | 98.2% (54/55) [90.4, 99.7] | 0/33 | 0/22 |

round 2 vs round 1: fixed 46, broke 0, exact McNemar p = 3e-14. Controls read correctly: 66.1% (218/330) [60.8, 71.0] to 98.5% (325/330) [96.5, 99.4]

### test_new_screens

| system | false pass | false alarm | both twins right | text defects passed | visual defects passed |
|---|---|---|---|---|---|
| VLM judge, tuned (round 1 data) | 56.4% (31/55) [43.3, 68.6] | 23.6% (13/55) [14.4, 36.3] | 21.8% (12/55) [12.9, 34.4] | 11/25 | 20/30 |
| OCR + string check | 58.2% (32/55) [45.0, 70.3] | 0.0% (0/55) [0.0, 6.5] | 41.8% (23/55) [29.7, 55.0] | 2/25 | 30/30 |
| OCR + reader, round 1 | 5.5% (3/55) [1.9, 14.9] | 5.5% (3/55) [1.9, 14.9] | 89.1% (49/55) [78.2, 94.9] | 2/25 | 1/30 |
| **OCR + reader, round 2** | 5.5% (3/55) [1.9, 14.9] | 12.7% (7/55) [6.3, 24.0] | 81.8% (45/55) [69.7, 89.8] | 2/25 | 1/30 |

round 2 vs round 1: fixed 1, broke 5, exact McNemar p = 0.2. Controls read correctly: 97.9% (323/330) [95.7, 99.0] to 95.5% (315/330) [92.6, 97.2]

### test_seen

| system | false pass | false alarm | both twins right | text defects passed | visual defects passed |
|---|---|---|---|---|---|
| VLM judge, tuned (round 1 data) | 58.2% (32/55) [45.0, 70.3] | 38.2% (21/55) [26.5, 51.4] | 14.5% (8/55) [7.6, 26.2] | 16/25 | 16/30 |
| OCR + string check | 52.7% (29/55) [39.8, 65.3] | 1.8% (1/55) [0.3, 9.6] | 45.5% (25/55) [33.0, 58.5] | 0/25 | 29/30 |
| OCR + reader, round 1 | 0.0% (0/55) [0.0, 6.5] | 3.6% (2/55) [1.0, 12.3] | 96.4% (53/55) [87.7, 99.0] | 0/25 | 0/30 |
| **OCR + reader, round 2** | 1.8% (1/55) [0.3, 9.6] | 3.6% (2/55) [1.0, 12.3] | 94.5% (52/55) [85.1, 98.1] | 0/25 | 1/30 |

round 2 vs round 1: fixed 1, broke 2, exact McNemar p = 1. Controls read correctly: 99.7% (329/330) [98.3, 99.9] to 99.1% (327/330) [97.4, 99.7]
