"""Command line: pulsemark bench | detect | plot."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from . import __version__
from .detect import detect, heart_rate


def _read_csv(path: Path, column: int) -> np.ndarray:
    data = np.genfromtxt(path, delimiter=",", skip_header=0)
    if data.ndim == 1:
        return data[~np.isnan(data)]
    col = data[:, column]
    return col[~np.isnan(col)]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="pulsemark", description="R-peak detection and benchmark")
    p.add_argument("--version", action="version", version=f"pulsemark {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("bench", help="download MIT-BIH and score pulsemark (and XQRS) on it")
    b.add_argument("--data", type=Path, default=Path("data/mitdb"))
    b.add_argument("--out", type=Path, default=Path("docs/results"))
    b.add_argument("--records", nargs="*", help="subset of record names, e.g. 100 101")
    b.add_argument("--no-baseline", action="store_true", help="skip the XQRS comparison")

    d = sub.add_parser("detect", help="find beats in a CSV file or a WFDB record")
    d.add_argument("source", help="CSV path, or a WFDB record path without extension")
    d.add_argument("--fs", type=float, help="sampling rate in Hz (required for CSV)")
    d.add_argument("--column", type=int, default=0, help="CSV column holding the ECG")
    d.add_argument("--json", action="store_true", help="also print every beat index")

    pl = sub.add_parser("plot", help="plot a stretch of a WFDB record with detected beats")
    pl.add_argument("record", help="WFDB record path without extension, e.g. data/mitdb/100")
    pl.add_argument("--start", type=float, default=0.0, help="start time in seconds")
    pl.add_argument("--seconds", type=float, default=10.0)
    pl.add_argument("-o", "--out", type=Path, default=Path("plot.png"))
    pl.add_argument("--dark", action="store_true")

    a = p.parse_args(argv)
    if a.cmd == "bench":
        from .bench import RECORDS, download, run, write, xqrs

        download(a.data)
        dets = {"pulsemark": detect}
        if not a.no_baseline:
            dets["xqrs"] = xqrs
        res = run(a.data, dets, a.records or RECORDS)
        write(res, a.out)
        print(json.dumps({k: res[k] for k in ("records", "summary", "summary_non_paced", "seconds")}, indent=2))
    elif a.cmd == "detect":
        src = Path(a.source)
        if src.suffix.lower() == ".csv":
            if not a.fs:
                p.error("--fs is required for CSV input")
            sig, fs = _read_csv(src, a.column), a.fs
        else:
            import wfdb

            rec = wfdb.rdrecord(str(src))
            sig, fs = rec.p_signal[:, 0], float(rec.fs)
        peaks = detect(sig, fs)
        out = heart_rate(peaks, fs)
        out["seconds"] = round(sig.size / fs, 1)
        if a.json:
            out["peaks"] = peaks.tolist()
        print(json.dumps(out))
    elif a.cmd == "plot":
        from .plot import plot_record

        plot_record(a.record, a.start, a.seconds, a.out, dark=a.dark)
        print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
