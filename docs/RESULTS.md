# Results

Produced by `pulsemark bench` on 1 December 2026 (Python 3.13, NumPy, SciPy 1.18.1, wfdb 5.11.0).
Raw output: [results/mitdb.json](results/mitdb.json); every record:
[results/per_record.md](results/per_record.md).

## All 48 records (109,494 reference beats, 150 ms tolerance)

| Detector | Sensitivity | PPV | F1 | Missed beats | False beats | Run time, 24 h of ECG |
|---|---|---|---|---|---|---|
| pulsemark | **0.9970** | 0.9899 | **0.9935** | 327 | 1,110 | 6.1 s |
| XQRS (wfdb) | 0.9919 | **0.9930** | 0.9924 | 892 | 767 | 3.7 s |

## 44 records without a pacemaker (100,733 reference beats)

| Detector | Sensitivity | PPV | F1 |
|---|---|---|---|
| pulsemark | 0.9969 | 0.9891 | 0.9930 |
| XQRS (wfdb) | 0.9913 | 0.9926 | 0.9919 |

For context, Pan and Tompkins reported Se 0.9976 and PPV 0.9956 on this database in 1985,
with their own lead choice and evaluation rules, so the numbers are not directly comparable.

## Per record

- Median F1 across records: 0.9994. 42 of 48 records reach F1 0.99 or more.
- pulsemark has the higher F1 on 29 of 48 records; XQRS on the rest or tied.
- Worst records for pulsemark:

| Record | Lead | Se | PPV | F1 | What goes wrong |
|---|---|---|---|---|---|
| 114 | V5 | 0.9670 | 0.7772 | 0.8618 | tall T waves in V5 are counted as beats (521 false beats) |
| 207 | MLII | 0.9973 | 0.8259 | 0.9036 | long ventricular flutter episode; flutter waves counted as beats |
| 108 | MLII | 0.9994 | 0.9623 | 0.9805 | large P waves and noise |
| 203 | MLII | 0.9842 | 0.9909 | 0.9875 | multiform ventricular beats, noise |
| 201 | MLII | 0.9766 | 1.0000 | 0.9881 | missed low-amplitude beats |

![Record 114, where T waves are counted as beats](assets/record-114.png)

## Tests

`pytest -q`: 12 tests pass (synthetic ECG at 50, 72, 120 and 160 bpm, matching logic, CLI,
and record 100 when the database has been downloaded).
