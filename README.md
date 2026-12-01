<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
    <img alt="pulsemark: find every heartbeat in an ECG, and measure how often it is right" src="docs/assets/banner-light.png" width="100%">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-A3263A"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-A3263A">
  <a href="docs/RESULTS.md"><img alt="MIT-BIH sensitivity 0.9970" src="https://img.shields.io/badge/MIT--BIH%20Se-0.9970-A3263A"></a>
  <a href="docs/RESULTS.md"><img alt="MIT-BIH PPV 0.9899" src="https://img.shields.io/badge/MIT--BIH%20PPV-0.9899-A3263A"></a>
  <img alt="pytest: 12 passed" src="https://img.shields.io/badge/pytest-12%20passed-A3263A">
</p>

# pulsemark: an ECG R-peak and heartbeat detector in Python, benchmarked on all 48 MIT-BIH records

**pulsemark** finds the R-peaks (heartbeats) in a single-lead ECG and reports heart rate. It
comes with a one-command benchmark on all 48 records of the MIT-BIH Arrhythmia Database, so
every claim about accuracy can be checked. It is a teaching and research tool, **not a
medical device**.

**Project page:** [prafullj0shi.github.io/pulsemark](https://prafullj0shi.github.io/pulsemark/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/record-100-dark.png">
  <img alt="Eight seconds of MIT-BIH record 100 with detected beats" src="docs/assets/record-100.png" width="100%">
</picture>

## Why

Heart-rate features in cheap wearables and student projects usually start with "find the
beats". Detectors are easy to write and easy to get subtly wrong, and many projects never say
how often theirs fails. pulsemark is small enough to read in one sitting and is measured
beat by beat against cardiologist annotations.

## Status

Version 0.1.0. What is true today ([full results](docs/RESULTS.md)):

- On all 48 MIT-BIH records (109,494 annotated beats, 150 ms tolerance) it finds 99.70% of
  beats (sensitivity) and 98.99% of its detections are real beats (PPV). F1 0.9935.
- The XQRS detector from the `wfdb` package scores sensitivity 0.9919 and PPV 0.9930 on the
  same data: pulsemark misses fewer beats (327 against 892) but adds more false ones (1,110
  against 767).
- 42 of 48 records reach F1 0.99 or more. It fails on record 114 (V5 lead, tall T waves
  counted as beats, PPV 0.777) and record 207 (ventricular flutter, PPV 0.826).
- It processes the 24 hours of ECG in the database in about 6 seconds on a shared cloud CPU.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/record-114-dark.png">
  <img alt="Record 114: T waves counted as extra beats" src="docs/assets/record-114.png" width="100%">
</picture>

## Install

Python 3.10 or newer. On Windows (PowerShell):

```powershell
git clone https://github.com/PrafullJ0shi/pulsemark
cd pulsemark
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`.

## Quick start

```bash
pulsemark detect examples/mitdb-100-10s.csv --fs 360
# {"beats": 13, "mean_bpm": 74.4, "min_bpm": 60.3, "max_bpm": 91.9, "seconds": 10.0}

pulsemark bench                     # download MIT-BIH (about 90 MB) and score everything
pulsemark bench --records 100 114   # a quick subset
pulsemark plot data/mitdb/114 --start 1120 --seconds 8 -o 114.png
```

Your own recording: a CSV with one sample per row (or pick a column with `--column`) and its
sampling rate: `pulsemark detect my_ecg.csv --fs 250 --json`.

From Python:

```python
from pulsemark import detect, heart_rate
peaks = detect(signal, fs=360)       # sample indices of R-peaks
heart_rate(peaks, fs=360)            # {"beats": ..., "mean_bpm": ..., ...}
```

## How it works

Band-pass 5 to 15 Hz, differentiate, square, integrate over 150 ms, then adaptive signal and
noise thresholds with a 200 ms refractory period and search-back for missed beats (Pan and
Tompkins, 1985). Each beat is then moved to the R wave itself. No training data is used.
Details: [docs/METHOD.md](docs/METHOD.md).

```mermaid
flowchart LR
  E["ECG signal"] --> B["band-pass<br/>5-15 Hz"]
  B --> D["differentiate,<br/>square"]
  D --> I["integrate<br/>150 ms"]
  I --> T["adaptive thresholds,<br/>200 ms refractory,<br/>search-back"]
  T --> R["move to R wave"]
  R --> H["beats + heart rate"]
```

## Evaluation

The metric is beat-by-beat sensitivity and positive predictive value, with a detection
counted as correct when it is within 150 ms of a reference beat. The reference is every beat
annotation in MIT-BIH; the lead is channel 0. Full rules in
[docs/METHOD.md](docs/METHOD.md#evaluation), every record in
[docs/results/per_record.md](docs/results/per_record.md).

## Who benefits, and who could be harmed

It helps students, researchers and builders of low-cost heart-rate tools who need a detector
they can read and a failure rate they can trust. It could harm people if used for diagnosis:
it over-counts beats during ventricular flutter and on leads with tall T waves, so a heart
rate from it would be too high exactly when a rhythm is abnormal, and its data comes from 47
adults recorded in the 1970s. Full statement: [docs/IMPACT.md](docs/IMPACT.md).

## Tests

```bash
pytest -q
```

Result on 1 December 2026: 12 passed, 0 failed (with the MIT-BIH data downloaded).

12 tests: synthetic ECGs at 50, 72, 120 and 160 bpm with known beat times, the matching
logic, the CLI, and record 100 (skipped until the database is downloaded).

## Project layout

```text
src/pulsemark/detect.py   Pan-Tompkins detector and heart rate
src/pulsemark/bench.py    MIT-BIH download and beat-by-beat scoring
src/pulsemark/plot.py     ECG plots with detected beats
src/pulsemark/cli.py      the pulsemark command
examples/                 10 seconds of record 100 as CSV
docs/results/             per-record results
tests/                    pytest suite
```

## Documentation

[Method and evaluation](docs/METHOD.md) · [Results](docs/RESULTS.md) ·
[Impact](docs/IMPACT.md) · [Roadmap](docs/ROADMAP.md) · [Changelog](CHANGELOG.md) ·
[Design notes](DESIGN.md)

## Roadmap

- Choose the lead automatically, or use both, to fix records like 114.
- A T-wave check that rejects a beat whose slope is much lower than recent beats.
- Score on more databases: MIT-BIH Noise Stress Test, INCART and a wearable dataset.

Full list: [docs/ROADMAP.md](docs/ROADMAP.md).

## Limits

- Not a medical device. It over-counts beats during ventricular flutter (record 207, PPV 0.826) and on leads with tall T waves (record 114, PPV 0.777).
- It adds more false beats than the XQRS detector (1,110 against 767), though it misses fewer.
- Benchmarked on one database of 47 adults recorded in the 1970s; the full EC57 protocol is not followed yet.

## Data and credits

MIT-BIH Arrhythmia Database (Moody and Mark, 2001; Goldberger et al., PhysioNet, 2000),
Open Data Commons Attribution 1.0. `examples/mitdb-100-10s.csv` is the first 10 seconds of
record 100, lead MLII. Built with NumPy, SciPy, wfdb and Matplotlib. Fonts: Newsreader and IBM
Plex Mono (SIL Open Font License). This project was built with AI-assisted coding. Every
number in it comes from a script in this repository and can be re-run.

## Licence

MIT. See [LICENSE](LICENSE).
