"""Benchmark against the MIT-BIH Arrhythmia Database (PhysioNet, ODC-By 1.0).

Beat-by-beat comparison in the style of ANSI/AAMI EC57: a detection matches a reference beat
when it is within 150 ms; sensitivity = TP / (TP + FN), positive predictive value =
TP / (TP + FP). Lead: channel 0 (MLII in 46 of 48 records).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from .detect import detect

RECORDS = [
    "100", "101", "102", "103", "104", "105", "106", "107", "108", "109", "111", "112", "113",
    "114", "115", "116", "117", "118", "119", "121", "122", "123", "124", "200", "201", "202",
    "203", "205", "207", "208", "209", "210", "212", "213", "214", "215", "217", "219", "220",
    "221", "222", "223", "228", "230", "231", "232", "233", "234",
]
PACED = {"102", "104", "107", "217"}
BEAT_SYMBOLS = set("NLRBAaJSVrFejnE/fQ?")
TOLERANCE_S = 0.150


def download(dest: Path) -> None:
    import wfdb

    dest.mkdir(parents=True, exist_ok=True)
    missing = [r for r in RECORDS if not (dest / f"{r}.dat").exists()]
    if missing:
        wfdb.dl_database("mitdb", dl_dir=str(dest), records=missing)


def load(record: str, root: Path):
    import wfdb

    rec = wfdb.rdrecord(str(root / record))
    ann = wfdb.rdann(str(root / record), "atr")
    beats = np.array([s for s, sym in zip(ann.sample, ann.symbol) if sym in BEAT_SYMBOLS])
    return rec.p_signal[:, 0], float(rec.fs), beats, rec.sig_name[0]


def match(ref: np.ndarray, test: np.ndarray, tol: int) -> tuple[int, int, int]:
    """Greedy one-to-one matching of sorted index arrays within tol samples."""
    i = j = tp = 0
    while i < ref.size and j < test.size:
        d = test[j] - ref[i]
        if abs(d) <= tol:
            tp += 1
            i += 1
            j += 1
        elif d < 0:
            j += 1
        else:
            i += 1
    return tp, int(ref.size - tp), int(test.size - tp)


def score(tp: int, fn: int, fp: int) -> dict:
    se = tp / (tp + fn) if tp + fn else 0.0
    ppv = tp / (tp + fp) if tp + fp else 0.0
    f1 = 2 * se * ppv / (se + ppv) if se + ppv else 0.0
    return {"tp": tp, "fn": fn, "fp": fp, "sensitivity": round(se, 4), "ppv": round(ppv, 4),
            "f1": round(f1, 4)}


def run(root: Path, detectors: dict, records=RECORDS) -> dict:
    per = []
    totals = {name: [0, 0, 0] for name in detectors}
    totals_np = {name: [0, 0, 0] for name in detectors}
    seconds = {name: 0.0 for name in detectors}
    for r in records:
        sig, fs, ref, lead = load(r, root)
        row = {"record": r, "lead": lead, "reference_beats": int(ref.size), "paced": r in PACED}
        for name, fn in detectors.items():
            t0 = time.perf_counter()
            peaks = np.sort(np.asarray(fn(sig, fs), dtype=int))
            seconds[name] += time.perf_counter() - t0
            tp, fneg, fp = match(ref, peaks, int(round(TOLERANCE_S * fs)))
            row[name] = score(tp, fneg, fp)
            for tot in ([totals[name]] + ([] if r in PACED else [totals_np[name]])):
                tot[0] += tp
                tot[1] += fneg
                tot[2] += fp
        per.append(row)
    return {
        "database": "MIT-BIH Arrhythmia Database v1.0.0",
        "lead": "channel 0",
        "tolerance_ms": int(TOLERANCE_S * 1000),
        "records": len(per),
        "summary": {n: score(*totals[n]) for n in detectors},
        "summary_non_paced": {n: score(*totals_np[n]) for n in detectors},
        "seconds": {n: round(s, 1) for n, s in seconds.items()},
        "per_record": per,
    }


def xqrs(sig, fs):
    """Baseline: the XQRS detector shipped with the wfdb package."""
    from wfdb import processing

    return processing.xqrs_detect(sig=sig, fs=fs, verbose=False)


def write(result: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "mitdb.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    names = list(result["summary"])
    lines = ["| Record | Beats | " + " | ".join(f"{n} Se | {n} PPV" for n in names) + " |",
             "|---|---|" + "---|---|" * len(names)]
    for row in result["per_record"]:
        cells = " | ".join(f"{row[n]['sensitivity']:.4f} | {row[n]['ppv']:.4f}" for n in names)
        tag = " (paced)" if row["paced"] else ""
        lines.append(f"| {row['record']}{tag} | {row['reference_beats']} | {cells} |")
    (out / "per_record.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
