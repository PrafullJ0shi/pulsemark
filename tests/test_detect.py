import numpy as np
import pytest

from pulsemark.bench import match, score
from pulsemark.detect import detect, heart_rate


def synthetic_ecg(fs=360, seconds=30, bpm=72, noise=0.05, seed=0):
    """Narrow Gaussian R waves at known times, plus baseline wander and noise."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(fs * seconds)) / fs
    period = 60 / bpm
    times = np.arange(0.5, seconds - 0.5, period) + rng.normal(0, 0.02, int((seconds - 1) / period) + 1)[: len(np.arange(0.5, seconds - 0.5, period))]
    x = 0.3 * np.sin(2 * np.pi * 0.3 * t)  # breathing wander
    for c in times:
        x += 1.2 * np.exp(-((t - c) ** 2) / (2 * 0.010 ** 2))  # R wave
        x += 0.25 * np.exp(-((t - c - 0.25) ** 2) / (2 * 0.04 ** 2))  # T wave
    x += rng.normal(0, noise, t.size)
    return x, fs, np.round(times * fs).astype(int)


@pytest.mark.parametrize("bpm", [50, 72, 120, 160])
def test_finds_every_synthetic_beat(bpm):
    x, fs, truth = synthetic_ecg(bpm=bpm)
    peaks = detect(x, fs)
    tp, fn, fp = match(truth, peaks, int(0.15 * fs))
    assert fn <= 1 and fp <= 1, (tp, fn, fp)


def test_heart_rate_close_to_truth():
    x, fs, _ = synthetic_ecg(bpm=90, noise=0.02)
    hr = heart_rate(detect(x, fs), fs)
    assert abs(hr["mean_bpm"] - 90) < 3


def test_rejects_short_or_2d_input():
    with pytest.raises(ValueError):
        detect(np.zeros(100), 360)
    with pytest.raises(ValueError):
        detect(np.zeros((1000, 2)), 360)


def test_flat_signal_has_no_beats():
    assert detect(np.zeros(3600), 360).size <= 1


def test_match_counts():
    ref = np.array([100, 400, 700, 1000])
    test = np.array([105, 395, 900, 1001])
    assert match(ref, test, 10) == (3, 1, 1)
    s = score(3, 1, 1)
    assert s["sensitivity"] == 0.75 and s["ppv"] == 0.75


def test_heart_rate_needs_two_beats():
    assert heart_rate(np.array([10]), 360)["mean_bpm"] is None
