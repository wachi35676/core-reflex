r"""Runner F4 (2026-12-16), the full run runner. UNFROZEN until reviewed.

  run_f4.py --game G --mode clean|disarmed|armed --arms a,b --groups g1,g2 --k 3 --launch-seed N --root DIR [--steps 1000]
            [--registration FILE] [--check-only] [--evaluate]

Plays a list of arms on one game, one after another, through the game's own pinned batch file and run driver (the copies that confirmed the
v3 bug sets). The batch file runs in this process, unchanged; only its process starts are intercepted: the run driver goes through
inner_f4.py with the runner's own arm folder, the arming proof is the one the row names, and anything else the batch tries to start refuses.
So each game keeps its own lane wait, cut and lost group rules, resume rule and arming proof.

The registry REGISTRY-F4.json is the only place that knows a game. See common_f4.py for the refusals. --check-only runs every check and
starts nothing. Exit codes: 0 done, 1 refused, 5 disk, 6 memory, else the batch's own."""
from __future__ import annotations

import argparse
import builtins
import json
import os
import runpy
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_f4 as C

CLEAN_ENV = ("PYTHONPATH", "PYTHONHOME", "CORE_GATE_MODULE", "CORE_GATE_EXCLUSIVE", "CORE_GATE_SMOKE", "CORE_TEST_RUN", "UFA_ADAPTER_FIXES")


def parse():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for x in ("--game", "--arms", "--groups", "--root"):
        ap.add_argument(x, required=True)
    ap.add_argument("--mode", required=True, choices=("clean", "disarmed", "armed"))
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--launch-seed", type=int, required=True)
    ap.add_argument("--registration")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--evaluate", action="store_true")
    return ap.parse_args()


def same(a, b):
    return os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(os.path.normpath(str(b)))


def main() -> int:
    a = parse()
    try:
        groups = [int(g) for g in a.groups.split(",")]
    except ValueError:
        C.refuse(f"groups {a.groups!r} are not numbers")
    unit = {"game": a.game, "mode": a.mode, "arms": a.arms.split(","), "groups": groups, "k": a.k, "steps": a.steps, "launch": a.launch_seed,
            "registration": a.registration, "root": str(Path(a.root).resolve())}
    c = C.full_check(unit)
    row, root = c["row"], c["root"]
    if a.check_only:
        print(json.dumps({"check": "PASS", "unit": unit, "seeds": c["seeds"], "build": row["build"]["tag"], "armed": len(row["armed"]),
                          "kept": {k: len(v) for k, v in row["kept"].items()}, "evaluator": C.role(row, "evaluator")}, indent=1))
        return 0
    if C.free_gb() < 8:
        print("free commit under 8 GB, not started")
        return 6
    root.mkdir(parents=True, exist_ok=True)
    up = root / "unit-f4.json"
    if up.exists() and json.loads(up.read_text(encoding="utf-8"))["unit"] != unit:
        C.refuse(f"{root} already holds another unit")
    up.write_text(json.dumps({"unit": unit, "at": time.strftime("%F %T"), "runner": C.VERSION, "runner_sha256": C.code_sha(), "seeds": c["seeds"],
                              "registry_sha256": c["pins"]["registry_sha256"], "row_sha256": c["pins"]["rows"][a.game]}, indent=1), encoding="utf-8")
    inner_unit = root / "unit-f4-inner.json"
    inner_unit.write_text(json.dumps(unit), encoding="utf-8")
    for k in list(os.environ):
        if k in CLEAN_ENV or k.startswith("UFA_BUG"):
            del os.environ[k]
    m = a.mode
    batch, drv, arming = (C.role(row, x, m) for x in ("batch", "driver", "arming"))
    bdrv, barm = C.role(row, "batch_driver", m) or drv, C.role(row, "batch_arming", m) or arming
    real_call, real_open = subprocess.call, builtins.open

    def call(cmd, **k):
        cmd = [str(x) for x in cmd]
        i = next((n for n, x in enumerate(cmd) if x.endswith(".py")), None)
        if i is None or not same(cmd[0], C.PY):
            C.refuse(f"the batch tried to start {cmd[:3]}")
        env = dict(k.pop("env"))
        if same(cmd[i], bdrv):
            if shutil.disk_usage("C:/").free < 8 * 2 ** 30 or shutil.disk_usage("D:/").free < 20 * 2 ** 30:
                (root / "FAILED").write_text("disk stop " + time.strftime("%F %T") + "\n")
                raise SystemExit(5)
            if C.free_gb() < 5:
                (root / "FAILED").write_text("free commit under 5 GB " + time.strftime("%F %T") + "\n")
                raise SystemExit(6)
            pp = [str(C.VENDOR) if (Path(x) / "mixlab").is_dir() else x for x in env["PYTHONPATH"].split(";")]
            if pp.count(str(C.VENDOR)) != 1:
                C.refuse(f"the batch's PYTHONPATH names {pp.count(str(C.VENDOR))} arm folders")
            env.update(PYTHONPATH=";".join(pp), CORE_GATE_TAG=f"runner-f4-{a.game}", PYTHONDONTWRITEBYTECODE="1")
            cmd = [C.PY, "-B", str(C.HERE / "inner_f4.py"), *cmd[i + 1:], "--f4-unit", str(inner_unit)]
        elif barm and same(cmd[i], barm):
            cmd = [C.PY, "-B", arming, *cmd[i + 1:]]
        else:
            C.refuse(f"the batch tried to start {cmd[i]}")
        return real_call(cmd, env=env, **k)

    def opener(f, mode="r", *x, **k):
        if not isinstance(f, int) and "pool-status" in str(f) and any(m in mode for m in "wax+"):
            f = C.OUT / "batch-status.log"                              # the batch's status lines go to the runner's own log
        return real_open(f, mode, *x, **k)

    argv = sys.argv
    sys.argv = [batch, "--root", str(root), "--mode", a.mode, "--arms", a.arms, "--groups", a.groups, "--k", str(a.k), "--steps", str(a.steps),
                "--launch-seed", str(a.launch_seed), *row["batch_args"]]
    subprocess.call, builtins.open = call, opener
    rc = 0
    try:
        sys.path.insert(0, str(Path(batch).parent))
        runpy.run_path(batch, run_name="__main__")
    except C.Refused:
        raise
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        if not isinstance(e.code, (int, type(None))):
            print(e.code)
    finally:
        subprocess.call, builtins.open, sys.argv = real_call, real_open, argv
    if rc == 0 and not (root / "DONE").exists():
        rc = 1
    print(f"runner F4 {a.game} {a.mode} rc {rc} {time.strftime('%F %T')}", flush=True)
    if rc == 0 and a.evaluate:
        rc = subprocess.call([C.PY, "-B", str(C.HERE / "evaluate_f4.py"), "--game", a.game, "--root", str(root)])
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
