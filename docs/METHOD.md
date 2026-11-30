# Method

## Task

Given a single-lead ECG and its sampling rate, return the sample index of every R-peak (the
tall spike of each heartbeat). Heart rate and RR intervals follow from those indices.

## Detector

A Pan-Tompkins style detector (J. Pan and W. J. Tompkins, "A Real-Time QRS Detection
Algorithm", IEEE Trans. Biomed. Eng., 1985), written from the paper in
[`src/pulsemark/detect.py`](../src/pulsemark/detect.py):

1. Subtract the median, then band-pass 5 to 15 Hz (2nd-order Butterworth, zero-phase).
2. Differentiate, square, and average over a 150 ms window.
3. Take local maxima at least 50 ms apart as candidates.
4. Keep running estimates of the signal peak level (SPK) and noise peak level (NPK), learned
   from the first two seconds. A candidate above `NPK + 0.25 (SPK - NPK)` is a beat.
5. Ignore a second candidate within 200 ms (refractory period) unless it is higher.
6. Search-back: when no beat has been found for 1.66 times the mean of the last 8 RR
   intervals, accept the highest skipped candidate if it is above half the threshold.
7. Move each beat to the largest absolute value of the band-passed signal within 75 ms.

There is no training step and no learned parameter; every constant above comes from the paper
or is stated here.

## Baseline

XQRS from the `wfdb` Python package (version used: see [RESULTS.md](RESULTS.md)), run with
its defaults on the same lead.

## Evaluation

- **Data.** All 48 half-hour records of the MIT-BIH Arrhythmia Database v1.0.0 (PhysioNet,
  Open Data Commons Attribution 1.0), 360 Hz. Channel 0, which is MLII in 45 records and V5 in
  records 102, 104 and 114 (see `lead` in `docs/results/mitdb.json`).
- **Reference.** Every beat annotation in the `.atr` files (symbols `N L R B A a J S V r F e j
  n E / f Q ?`); rhythm and signal-quality labels are ignored.
- **Matching.** A detection is a true positive when it falls within 150 ms of a reference
  beat, matched one to one in time order. Unmatched references are false negatives, unmatched
  detections false positives. This follows the beat-by-beat comparison in ANSI/AAMI EC57,
  but it is not a certified EC57 run (no excluded segments, no separate first-5-minute
  learning period).
- **Metrics.** Sensitivity Se = TP / (TP + FN); positive predictive value PPV = TP / (TP + FP);
  F1 = harmonic mean of the two. Gross totals over all beats, plus the same totals without the
  four paced records (102, 104, 107, 217).

Run it yourself with `pulsemark bench` (downloads about 90 MB the first time).
