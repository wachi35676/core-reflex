"""Every play file of the 33 games is the file the thesis runs used: its sha256 equals the one the runner pins (games/files.csv, runner/REGISTRY-F4.json).
The runs were played on Windows, so a pinned hash may be the one of the same text with Windows line ends."""
import csv
import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ROWS = list(csv.DictReader(open(ROOT / "games" / "files.csv", encoding="utf-8")))
REGISTRY = json.loads((ROOT / "runner" / "REGISTRY-F4.json").read_text(encoding="utf-8"))["games"]


def hashes(path: Path) -> set[str]:
    data = path.read_bytes()
    unix = data.replace(b"\r\n", b"\n")
    return {hashlib.sha256(x).hexdigest() for x in (data, unix, unix.replace(b"\n", b"\r\n"))}


@pytest.mark.parametrize("row", ROWS, ids=[f"{r['game']}:{Path(r['path in this repository']).name}" for r in ROWS])
def test_file_equals_the_played_one(row):
    assert row["sha256"] in hashes(ROOT / row["path in this repository"])


def test_every_pinned_file_is_listed():
    games = {r["game"] for r in ROWS}
    assert len(games) == 33
    listed = {(r["game"], r["path on the computer of the runs"], r["sha256"]) for r in ROWS}
    assert not [(g, f["path"]) for g in games for f in REGISTRY[g]["files"] if (g, f["path"], f["sha256"]) not in listed]


def test_run_files_fit_the_runner():
    files = sorted(f for leg in ("armed", "disarmed") for f in (ROOT / "runner" / "full-run" / "registrations").glob(f"*-{leg}.json"))
    assert len(files) == 66
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        assert d["listed_sha256"] in hashes(ROOT / "runner" / "LISTED-F4.json"), f.name
        for name, sha in d["runner_sha256"].items():
            assert sha in hashes(ROOT / "runner" / "runner_f4" / name), (f.name, name)


def test_coach_is_the_frozen_one():
    from oq_trial import frozen_coach as F
    for name, sha in F.RAW.items():
        assert sha in hashes(ROOT / "coach" / name), name
    for name, start in F.LF8.items():
        if name.startswith("coach/"):
            assert any(h.startswith(start) for h in hashes(ROOT / name)), name


def test_registry_equals_the_one_of_the_analysis_plan():
    plan = json.loads((ROOT / "analysis" / "analysis-plan.json").read_text(encoding="utf-8"))
    assert plan["registry_sha256"] in hashes(ROOT / "runner" / "REGISTRY-F4.json")
    assert plan["writer_sha256_lf"] in hashes(ROOT / "analysis" / "analyse_full_runs.py")
    for game, spec in plan["games"].items():
        for key, folder in (("list", "lists"), ("strict_list", "lists-strict")):
            assert plan["pins"][spec[key]] in hashes(ROOT / "runner" / folder / f"{game}.json"), game
