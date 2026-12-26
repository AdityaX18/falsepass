
### test_seen

| system | false pass | false alarm | both twins right | text defects passed | visual defects passed |
|---|---|---|---|---|---|
| VLM judge, untuned | 100.0% (55/55) [93.5, 100.0] | 0.0% (0/55) [0.0, 6.5] | 0.0% (0/55) [0.0, 6.5] | 25/25 | 30/30 |
| VLM judge, tuned | 58.2% (32/55) [45.0, 70.3] | 38.2% (21/55) [26.5, 51.4] | 14.5% (8/55) [7.6, 26.2] | 16/25 | 16/30 |
| OCR + string check | 52.7% (29/55) [39.8, 65.3] | 1.8% (1/55) [0.3, 9.6] | 45.5% (25/55) [33.0, 58.5] | 0/25 | 29/30 |
| VLM reader, tuned | 45.5% (25/55) [33.0, 58.5] | 1.8% (1/55) [0.3, 9.6] | 52.7% (29/55) [39.8, 65.3] | 25/25 | 0/30 |
| **OCR + reader** | 0.0% (0/55) [0.0, 6.5] | 3.6% (2/55) [1.0, 12.3] | 96.4% (53/55) [87.7, 99.0] | 0/25 | 0/30 |

OCR + reader vs tuned judge, n=110: fixed 52, broke 1, exact McNemar p = 1e-14
controls read correctly: 99.7% (329/330) [98.3, 99.9]
reader false pass by defect: blank_field 5/5, checkbox 0/10, error_banner 5/5, stepper 0/10, toggle 0/10, wrong_amount 5/5, wrong_party 5/5, wrong_status 5/5

### test_new_screens

| system | false pass | false alarm | both twins right | text defects passed | visual defects passed |
|---|---|---|---|---|---|
| VLM judge, untuned | 100.0% (55/55) [93.5, 100.0] | 0.0% (0/55) [0.0, 6.5] | 0.0% (0/55) [0.0, 6.5] | 25/25 | 30/30 |
| VLM judge, tuned | 56.4% (31/55) [43.3, 68.6] | 23.6% (13/55) [14.4, 36.3] | 21.8% (12/55) [12.9, 34.4] | 11/25 | 20/30 |
| OCR + string check | 58.2% (32/55) [45.0, 70.3] | 0.0% (0/55) [0.0, 6.5] | 41.8% (23/55) [29.7, 55.0] | 2/25 | 30/30 |
| VLM reader, tuned | 43.6% (24/55) [31.4, 56.7] | 5.5% (3/55) [1.9, 14.9] | 50.9% (28/55) [38.1, 63.6] | 23/25 | 1/30 |
| **OCR + reader** | 5.5% (3/55) [1.9, 14.9] | 5.5% (3/55) [1.9, 14.9] | 89.1% (49/55) [78.2, 94.9] | 2/25 | 1/30 |

OCR + reader vs tuned judge, n=110: fixed 42, broke 4, exact McNemar p = 5e-09
controls read correctly: 97.9% (323/330) [95.7, 99.0]
reader false pass by defect: blank_field 5/5, checkbox 0/10, error_banner 5/5, stepper 1/10, toggle 0/10, wrong_amount 5/5, wrong_party 4/5, wrong_status 4/5

### test_new_defects

| system | false pass | false alarm | both twins right | text defects passed | visual defects passed |
|---|---|---|---|---|---|
| VLM judge, untuned | 100.0% (55/55) [93.5, 100.0] | 0.0% (0/55) [0.0, 6.5] | 0.0% (0/55) [0.0, 6.5] | 33/33 | 22/22 |
| VLM judge, tuned | 72.7% (40/55) [59.8, 82.7] | 3.6% (2/55) [1.0, 12.3] | 25.5% (14/55) [15.8, 38.3] | 20/33 | 20/22 |
| OCR + string check | 40.0% (22/55) [28.1, 53.2] | 1.8% (1/55) [0.3, 9.6] | 58.2% (32/55) [45.0, 70.3] | 0/33 | 22/22 |
| VLM reader, tuned | 20.0% (11/55) [11.6, 32.4] | 78.2% (43/55) [65.6, 87.1] | 1.8% (1/55) [0.3, 9.6] | 8/33 | 3/22 |
| **OCR + reader** | 5.5% (3/55) [1.9, 14.9] | 80.0% (44/55) [67.6, 88.4] | 14.5% (8/55) [7.6, 26.2] | 0/33 | 3/22 |

OCR + reader vs tuned judge, n=110: fixed 39, broke 44, exact McNemar p = 0.7
controls read correctly: 66.1% (218/330) [60.8, 71.0]
reader false pass by defect: blocking_dialog 2/11, button 1/11, radio 2/11, wrong_date 4/11, wrong_id 2/11
