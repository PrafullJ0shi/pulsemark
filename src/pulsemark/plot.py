"""Figures in the project's design tokens."""
from __future__ import annotations

from pathlib import Path

import numpy as np

LIGHT = {"paper": "#FAF9F6", "ink": "#1B1D22", "muted": "#5B606B", "rule": "#DAD7CF", "accent": "#A3263A"}
DARK = {"paper": "#14161A", "ink": "#ECEAE5", "muted": "#A2A6AF", "rule": "#2C2F36", "accent": "#F08A9A"}


def plot_record(record: str, start: float, seconds: float, out: Path, dark: bool = False) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import wfdb

    from .bench import BEAT_SYMBOLS
    from .detect import detect

    c = DARK if dark else LIGHT
    rec = wfdb.rdrecord(record)
    ann = wfdb.rdann(record, "atr")
    fs = float(rec.fs)
    sig = rec.p_signal[:, 0]
    peaks = detect(sig, fs)
    a, b = int(start * fs), int((start + seconds) * fs)
    t = np.arange(a, b) / fs
    ref = np.array([s for s, y in zip(ann.sample, ann.symbol) if y in BEAT_SYMBOLS and a <= s < b])
    det = peaks[(peaks >= a) & (peaks < b)]

    plt.rcParams.update({"font.family": ["IBM Plex Mono", "DejaVu Sans Mono"], "font.size": 9})
    fig, ax = plt.subplots(figsize=(10, 3.2), dpi=150)
    fig.patch.set_facecolor(c["paper"])
    ax.set_facecolor(c["paper"])
    ax.plot(t, sig[a:b], color=c["ink"], lw=0.9)
    if ref.size:
        ax.scatter(ref / fs, sig[ref] + 0.35, s=36, facecolors="none", edgecolors=c["muted"], lw=1, label="reference beat")
    ax.scatter(det / fs, sig[det], s=18, color=c["accent"], zorder=3, label="pulsemark")
    ax.set_xlabel("seconds", color=c["muted"])
    ax.set_ylabel(rec.units[0] if rec.units else "mV", color=c["muted"])
    ax.set_title(f"MIT-BIH record {Path(record).name}, {rec.sig_name[0]}", color=c["ink"], loc="left",
                 fontfamily="Newsreader", fontsize=12)
    ax.tick_params(colors=c["muted"])
    for s in ax.spines.values():
        s.set_color(c["rule"])
    ax.grid(color=c["rule"], lw=0.5)
    leg = ax.legend(loc="lower right", frameon=False)
    for txt in leg.get_texts():
        txt.set_color(c["muted"])
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor=c["paper"])
    plt.close(fig)
