import json
from pathlib import Path

import pytest

from pulsemark.cli import main

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "examples" / "mitdb-100-10s.csv"
MITDB = ROOT / "data" / "mitdb"


def test_detect_csv(capsys):
    assert main(["detect", str(CSV), "--fs", "360"]) == 0
    out = json.loads(capsys.readouterr().out)
    # record 100 has 13 annotated beats in its first 10 s (checked with wfdb.rdann)
    assert 11 <= out["beats"] <= 13
    assert 60 < out["mean_bpm"] < 90


def test_csv_needs_fs():
    with pytest.raises(SystemExit):
        main(["detect", str(CSV)])


@pytest.mark.skipif(not (MITDB / "100.dat").exists(), reason="MIT-BIH not downloaded")
def test_record_100_scores_high():
    from pulsemark.bench import RECORDS, run
    from pulsemark.detect import detect

    res = run(MITDB, {"pulsemark": detect}, ["100"])
    s = res["summary"]["pulsemark"]
    assert s["sensitivity"] > 0.99 and s["ppv"] > 0.99
