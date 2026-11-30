"""Pan-Tompkins style R-peak detector (Pan and Tompkins, 1985), written from the paper.

Steps: band-pass 5-15 Hz, derivative, squaring, 150 ms moving-window integration, then
adaptive signal/noise thresholds with a 200 ms refractory period and search-back for missed
beats. Each detection is moved to the largest absolute deviation of the band-passed signal
within 75 ms, so it lands on the R wave rather than on the integrated hump.
"""
from __future__ import annotations

import numpy as np
from scipy.signal import butter, filtfilt


def bandpass(x: np.ndarray, fs: float, lo: float = 5.0, hi: float = 15.0) -> np.ndarray:
    b, a = butter(2, [lo / (fs / 2), hi / (fs / 2)], btype="band")
    return filtfilt(b, a, x)


def integrate(x: np.ndarray, fs: float) -> np.ndarray:
    """Derivative, square and 150 ms moving average."""
    d = np.gradient(x)
    s = d * d
    w = max(1, int(round(0.150 * fs)))
    return np.convolve(s, np.ones(w) / w, mode="same")


def _local_maxima(x: np.ndarray, min_gap: int) -> np.ndarray:
    """Indices of local maxima at least min_gap apart (keeps the larger of close pairs)."""
    idx = np.flatnonzero((x[1:-1] > x[:-2]) & (x[1:-1] >= x[2:])) + 1
    if idx.size == 0:
        return idx
    keep = [idx[0]]
    for i in idx[1:]:
        if i - keep[-1] >= min_gap:
            keep.append(i)
        elif x[i] > x[keep[-1]]:
            keep[-1] = i
    return np.asarray(keep)


def detect(signal, fs: float) -> np.ndarray:
    """Return sample indices of R-peaks in a single-lead ECG sampled at fs Hz."""
    x = np.asarray(signal, dtype=float)
    if x.ndim != 1:
        raise ValueError("signal must be one-dimensional")
    if x.size < int(2 * fs):
        raise ValueError("need at least two seconds of signal")
    x = np.nan_to_num(x - np.median(x))
    f = bandpass(x, fs)
    m = integrate(f, fs)
    refractory = int(0.200 * fs)
    cands = _local_maxima(m, int(0.050 * fs))

    # learn initial levels from the first two seconds
    first = m[: int(2 * fs)]
    spk = 0.25 * first.max()
    npk = 0.5 * first.mean()
    thr = npk + 0.25 * (spk - npk)

    beats: list[int] = []
    rr: list[int] = []
    last_cand = 0
    for c in cands:
        if beats and c - beats[-1] < refractory:
            # refractory: keep the higher of the two
            if m[c] > m[beats[-1]] and m[c] > thr:
                beats[-1] = c
            continue
        # search-back: no beat for 1.66 x mean RR -> accept the best skipped candidate
        if beats and len(rr) >= 2:
            mean_rr = float(np.mean(rr[-8:]))
            if c - beats[-1] > 1.66 * mean_rr:
                lo, hi = beats[-1] + refractory, c - refractory
                window = cands[(cands > lo) & (cands < hi)]
                if window.size:
                    best = window[np.argmax(m[window])]
                    if m[best] > 0.5 * thr:
                        rr.append(best - beats[-1])
                        beats.append(int(best))
                        spk = 0.25 * m[best] + 0.75 * spk
                        thr = npk + 0.25 * (spk - npk)
        if m[c] > thr:
            if beats:
                rr.append(c - beats[-1])
            beats.append(int(c))
            spk = 0.125 * m[c] + 0.875 * spk
        else:
            npk = 0.125 * m[c] + 0.875 * npk
        thr = npk + 0.25 * (spk - npk)
        last_cand = c

    # move each beat to the R wave on the band-passed signal
    half = int(0.075 * fs)
    out = []
    for b in beats:
        lo, hi = max(0, b - half), min(f.size, b + half + 1)
        out.append(lo + int(np.argmax(np.abs(f[lo:hi]))))
    out = np.unique(np.asarray(out, dtype=int))
    # merge duplicates that collapsed within the refractory period
    if out.size:
        keep = [out[0]]
        for b in out[1:]:
            if b - keep[-1] >= refractory:
                keep.append(b)
            elif abs(f[b]) > abs(f[keep[-1]]):
                keep[-1] = b
        out = np.asarray(keep, dtype=int)
    return out


def heart_rate(peaks: np.ndarray, fs: float) -> dict:
    """Mean, minimum and maximum heart rate in beats per minute from R-peak indices."""
    peaks = np.asarray(peaks)
    if peaks.size < 2:
        return {"beats": int(peaks.size), "mean_bpm": None, "min_bpm": None, "max_bpm": None}
    rr = np.diff(peaks) / fs
    bpm = 60.0 / rr
    return {
        "beats": int(peaks.size),
        "mean_bpm": round(float(60.0 / rr.mean()), 1),
        "min_bpm": round(float(bpm.min()), 1),
        "max_bpm": round(float(bpm.max()), 1),
    }
