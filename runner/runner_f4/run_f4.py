r"""Runner F4 (2026-12-16), the full run runner. UNFROZEN until reviewed.

  run_f4.py --game G --mode clean|disarmed|armed --arms a,b --groups g1,g2 --k 3 --launch-seed N --root DIR [--steps 1000]
            [--registration FILE] [--check-only] [--evaluate]

Plays a list of arms on one game, one after another, through the game's own pinned batch file and run driver (the copies that confirmed the
v3 bug sets). The batch file runs in this process, unchanged; only its process starts are intercepted: the run driver goes through
inner_f4.py with the runner's own arm folder, the arming proof is the one the row names, and anything else the batch tries to start refuses.
So each game keeps its own lane wait, cut and lost group rules, resume rule and arming proof.

The registry REGISTRY-F4.json is the only place that knows a game. See common_f4.py for the refusals. --check-only runs every check and
starts nothing.

Before each arm wsl.exe and powershell.exe must answer. An arm ended by their silence is played again whole, at most 3 times (infra_f4.py).
Exit codes: 0 done, 1 refused, 5 disk, 6 memory, 7 standing check, 8 the limit of infrastructure retries, else the batch's own.

Per arm (registration 2.2, review P0-2): when an arm passes the limit of infrastructure retries, a confirmatory arm stops the game as before (rc 8,
stop file). A descriptive arm is only dropped (also when its driver ends with rc not 0 for any cause but a refusal; its folder and <arm>.out are moved
OUT of the unit to <root>.dropped/<arm>-<time> and never played again): it is written to <root>/descriptive-removed-f4.json, the batch goes on
with the other arms, and no stop file is written. After the batch, <root>/arms-f4.json holds per arm the runner rc, done (rc 0), whether it was
dropped and the drivers' episode crash retries.

4.5b (review H6): the drop needs this attempt's complete runner_f4.json (attempt, rc, files_after "equal to the pins") with no refusal, else
rc is returned and the batch stops the game (F2); after every drop and once after the batch the arm files, the row and the stop file are
checked here too, and a refusal gives rc 1 (F2); a batch rc of 3 is taken as rc 1, so exit 3 only comes from evaluate_f4.py, which also
writes "complete_confirmatory" into arms-f4.json (F11)."""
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
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_f4 as C
import infra_f4 as I

CONFIRMATORY = ("coach5l_v3", "reflex_v3", "random", "split_v3", "noisesplit_v3")    # = standing_f4.CONFIRMATORY (registration 2.2)


class Drop(BaseException):
    """Leaves the batch when a descriptive arm's driver ended with rc not 0 for a cause that is not a refusal (a refusal is a pin or launch
    question of the whole game). Not an Exception, so no batch can swallow it."""
    def __init__(self, arm, why):
        super().__init__(arm, why)
        self.arm, self.why = arm, why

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


def move_out(root: Path, arm: str) -> Path:
    """4.5b (review F1): moves a dropped descriptive arm's folder and its <arm>.out OUT of the unit, to <unit>.dropped/<arm>-<time>, as
    infra_f4.set_aside does for a retry: no evaluator lists it, so none of its episodes is read. The move must work."""
    ev = root.with_name(root.name + ".dropped") / f"{arm}-{time.strftime('%m%d%H%M%S')}"
    ev.mkdir(parents=True)
    for src in (root / arm, root / f"{arm}.out"):
        for i in range(60):
            if not src.exists():
                break
            try:
                src.rename(ev / src.name)
                break
            except OSError:
                if i == 59:
                    raise
                time.sleep(2)
    return ev


def recheck(reg: dict, game: str, row: dict, stop: bool = True) -> None:
    """4.5b (review F2): the arm files, the row and (unless the runner wrote it itself) the stop file, checked by the outer runner too."""
    C.verify_arms(reg)
    C.verify_row(game, row)
    if stop:
        C.check_stop(game)


def main() -> int:
    a = parse()
    try:
        groups = [int(g) for g in a.groups.split(",")]
    except ValueError:
        C.refuse(f"groups {a.groups!r} are not numbers")
    unit = {"game": a.game, "mode": a.mode, "arms": a.arms.split(","), "groups": groups, "k": a.k, "steps": a.steps, "launch": a.launch_seed,
            "registration": a.registration, "root": str(Path(a.root).resolve())}
    c = C.full_check(unit)
    row, root, reg = c["row"], c["root"], c["reg"]
    if a.check_only:
        print(json.dumps({"check": "PASS", "unit": unit, "seeds": c["seeds"], "build": row["build"]["tag"], "armed": len(row["armed"]),
                          "kept": {k: len(v) for k, v in row["kept"].items()}, "evaluator": C.role(row, "evaluator")}, indent=1))
        return 0
    I.wait_ready()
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
            arm, token = cmd[cmd.index("--arm") + 1], uuid.uuid4().hex
            w = I.wait_ready()
            if w["failed_probes"]:
                with real_open(root / "probe-waits.jsonl", "a", encoding="utf-8") as f:
                    f.write(json.dumps({"arm": arm, "at": time.strftime("%F %T"), **w}) + "\n")
            if C.free_gb() < 5:
                (root / "FAILED").write_text("free commit under 5 GB " + time.strftime("%F %T") + "\n")
                raise SystemExit(6)
            pp = [str(C.VENDOR) if (Path(x) / "mixlab").is_dir() else x for x in env["PYTHONPATH"].split(";")]
            if pp.count(str(C.VENDOR)) != 1:
                C.refuse(f"the batch's PYTHONPATH names {pp.count(str(C.VENDOR))} arm folders")
            env.update(PYTHONPATH=";".join(pp), CORE_GATE_TAG=f"runner-f4-{a.game}", PYTHONDONTWRITEBYTECODE="1", F4_ATTEMPT=token)
            cmd = [C.PY, "-B", str(C.HERE / "inner_f4.py"), *cmd[i + 1:], "--f4-unit", str(inner_unit)]
            rc = real_call(cmd, env=env, **k)
            p = root / arm / "runner_f4.json"
            rr = json.loads(p.read_text(encoding="utf-8")) if rc and p.exists() else {}
            end = rr.get("ended_by")
            if end and end.get("attempt") == token and end["infra"]:
                raise I.InfraStop(arm, end["infra"])
            # 4.5b (review F2): a descriptive arm is dropped only on THIS attempt's complete record (inner_f4 wrote the attempt, the rc and its
            # own check of the pins after play) that no refusal ended. A missing, stale or cut record (a refusal before or after play) returns
            # rc, and the batch stops the game as for a confirmatory arm.
            whole = rr.get("attempt") == token and "rc" in rr and rr.get("files_after") == "equal to the pins"
            # 4.5b (H6 re-read N1, N4): only a driver that RETURNED its rc (for example 2 after three crashed tries) or left by sys.exit with a
            # bare number may be dropped. Any other exception (a refusal SystemExit text, an integrity assert, any error) counts as a refusal.
            refused = bool(end) and not (end.get("type") == "SystemExit" and str(end.get("text", "")).strip().lstrip("-").isdigit())
            if rc and arm not in CONFIRMATORY and whole and not refused:
                raise Drop(arm, {"rc": rc, "ended_by": end})                    # a descriptive arm that failed: dropped, never played again
            return rc
        elif barm and same(cmd[i], barm):
            cmd = [C.PY, "-B", arming, *cmd[i + 1:]]
        else:
            C.refuse(f"the batch tried to start {cmd[i]}")
        return real_call(cmd, env=env, **k)

    def opener(f, mode="r", *x, **k):
        if not isinstance(f, int) and "pool-status" in str(f) and any(m in mode for m in "wax+"):
            f = C.OUT / "batch-status.log"                              # the batch's status lines go to the runner's own log
        return real_open(f, mode, *x, **k)

    if "--resume-missing" in row["batch_args"]:
        C.refuse("the row passes --resume-missing to its batch: a partly played arm must be replayed whole (registration 5.4)")
    argv = sys.argv
    sys.argv = [batch, "--root", str(root), "--mode", a.mode, "--arms", a.arms, "--groups", a.groups, "--k", str(a.k), "--steps", str(a.steps),
                "--launch-seed", str(a.launch_seed), *row["batch_args"]]
    batch_argv = list(sys.argv)
    sys.path.insert(0, str(Path(batch).parent))
    rc, dropped, refusal = 0, [], None
    try:
        while True:                                                    # a finished arm is skipped by the batch's own resume rule
            sys.argv = list(batch_argv)
            subprocess.call, builtins.open = call, opener
            try:
                runpy.run_path(batch, run_name="__main__")
                break
            except Drop as s:                                          # registration 2.2: the arm leaves the descriptive results only
                subprocess.call, builtins.open = real_call, real_open
                ev = move_out(root, s.arm)                             # 4.5b (review F1): OUT of the unit, so no evaluator reads it
                dropped.append({"arm": s.arm, "why": f"driver rc {s.why['rc']}", "ended_by": s.why["ended_by"], "at": time.strftime("%F %T"), "evidence": str(ev)})
                (root / "descriptive-removed-f4.json").write_text(json.dumps(dropped, indent=1, default=str), encoding="utf-8")
                left = [x for x in batch_argv[batch_argv.index("--arms") + 1].split(",") if x != s.arm]
                print(f"DESCRIPTIVE ARM {s.arm} dropped (driver rc {s.why['rc']}), kept in {ev}, the game goes on with {left}", flush=True)
                for m in ("FAILED",):
                    if (root / m).exists():
                        (root / m).rename(root / f"{m}.dropped-{s.arm}-{time.strftime('%H%M%S')}")
                try:
                    recheck(reg, a.game, row, stop=True)               # 4.5b (review F2): a refusal can never be skipped by the arm order
                except C.Refused as e:
                    refusal, rc = str(e), 1
                    print(refusal, flush=True)
                    break
                if not left:
                    break
                batch_argv[batch_argv.index("--arms") + 1] = ",".join(left)
            except I.InfraStop as s:
                subprocess.call, builtins.open = real_call, real_open
                r = I.set_aside(root, s.arm, s.cause)
                print(f"INFRASTRUCTURE: {s.arm} ended by {s.cause['kind']}, failure {r['failure']}, kept in {r['evidence']} {r['at']}", flush=True)
                if not r["replayed"] and s.arm not in CONFIRMATORY and not r["stop"].startswith("the game "):   # a descriptive arm leaves the descriptive results only
                    dropped.append({"arm": s.arm, "why": r["stop"], "at": r["at"], "evidence": r["evidence"]})
                    (root / "descriptive-removed-f4.json").write_text(json.dumps(dropped, indent=1), encoding="utf-8")
                    left = [x for x in batch_argv[batch_argv.index("--arms") + 1].split(",") if x != s.arm]
                    print(f"INFRASTRUCTURE: descriptive arm {s.arm} dropped ({r['stop']}), the game goes on with {left}", flush=True)
                    try:
                        recheck(reg, a.game, row, stop=True)           # 4.5b (review F2), as after the other drop
                    except C.Refused as e:
                        refusal, rc = str(e), 1
                        print(refusal, flush=True)
                        break
                    if not left:
                        break
                    batch_argv[batch_argv.index("--arms") + 1] = ",".join(left)
                    continue
                if not r["replayed"]:
                    (root / "FAILED").write_text(f"{s.arm}: {r['stop']} {r['at']}\n")
                    C.stop_file(a.game).parent.mkdir(parents=True, exist_ok=True)
                    C.stop_file(a.game).write_text(json.dumps({"infra": I.records(root), "root": str(root)}, indent=1), encoding="utf-8")
                    rc = 8
                    break
                w = I.wait_ready()
                I.wrote_back(root, r, replay_started=time.strftime("%F %T"), **w)
                print(f"INFRASTRUCTURE: {s.arm} is played again from its first episode, after {w['waited_s']} s", flush=True)
    except C.Refused:
        raise
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        if not isinstance(e.code, (int, type(None))):
            print(e.code)
    finally:
        subprocess.call, builtins.open, sys.argv = real_call, real_open, argv
    if rc == 3:                                                        # 4.5b (F11): exit 3 is the evaluation's own decision, never the batch's
        print("the batch ended with rc 3: taken as a failure (rc 1), exit 3 is only the runner's own decision", flush=True)
        rc = 1
    try:                                                               # 4.5b (review F2): once after the batch loop as well
        if refusal is None:
            recheck(reg, a.game, row, stop=rc != 8)                    # rc 8 wrote the stop file itself
    except C.Refused as e:
        refusal, rc = str(e), 1
        print(refusal, flush=True)
    if refusal is not None:                                            # a refused unit is never scored later: no DONE, a FAILED with the reason
        if (root / "DONE").exists():
            (root / "DONE").rename(root / f"DONE.refused-{time.strftime('%m%d%H%M%S')}")
        (root / "FAILED").write_text(f"runner refusal {time.strftime('%F %T')}: {refusal}\n")
    if rc == 0 and not (root / "DONE").exists():
        rc = 1
    arms_rec = {}
    for x in unit["arms"]:
        p = root / x / "runner_f4.json"
        rr = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        dr = next((d for d in dropped if d["arm"] == x), None)
        src = root / x if (root / x).is_dir() else Path(dr["evidence"]) / x if dr and (Path(dr["evidence"]) / x).is_dir() else None
        er = C.episode_retries(src) if src else {"retries": [], "count": 0, "check": "no arm folder"}   # a dropped arm: read in its evidence
        arms_rec[x] = {"role": "confirmatory" if x in CONFIRMATORY else "descriptive", "rc": rr.get("rc"), "done": rr.get("rc") == 0,
                       "dropped": next((d for d in dropped if d["arm"] == x), None),
                       "episode_retries": er["retries"], "episode_retry_count": er["count"], "episode_retry_check": er["check"]}     # 4.5b (F5)
    out = {"unit_rc": rc, "at": time.strftime("%F %T"), "refused": refusal, "arms": arms_rec}
    (root / "arms-f4.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"runner F4 {a.game} {a.mode} rc {rc} {time.strftime('%F %T')}", flush=True)
    if rc == 0 and a.evaluate:
        rc = subprocess.call([C.PY, "-B", str(C.HERE / "evaluate_f4.py"), "--game", a.game, "--root", str(root)])
        kf = root / "kept-f4.json"                                     # 4.5b (F11): what a chain reads beside the exit code
        k = json.loads(kf.read_text(encoding="utf-8")) if rc in (0, 3, 4) and kf.exists() else {}
        out.update(evaluate_rc=rc, complete_confirmatory=k.get("complete_confirmatory") is True and rc in (0, 3), done_file=(root / "DONE").exists())
        (root / "arms-f4.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
