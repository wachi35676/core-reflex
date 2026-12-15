r"""ROUND 2 COPY (2026-12-16) of mix_dq8_rf_batch.py (sha256 4f7e548a70b910a35803199bdca9ca17e6f4a1a80fccc56ad282f39053e01396). Change, nothing else: runs THIS folder's mix_dq8_rf2_run.py and
arming_dq8_rf2.py. Round 1 docstring follows.

REFILL COPY (dungeon_of_quake, 2026-12-15) of mix_dq8_rl_batch.py (sha256 d70628b33498a817a60a50ab30a163a34580ccba6c738fcad3ffe2cf90c68549). Changes, nothing else:
(1) runs THIS folder's mix_dq8_rf_run.py and arming_dq8_rf.py; (2) BWT (the first PYTHONPATH entry, ufa) is the refill worktree
D:\wt\bugs-dungeon_of_quake-refill, also the working directory of the run. Original docstring follows.

EIGHT ARM check on dungeon_of_quake freeze2 (2026-12-11): copy of mix_xo8_batch.py (xo_beta eight arm check) with the dungeon_of_quake
paths and the D87 disk stop for mix checks (D: under 12 GB or C: under 8 GB, checked before every arm). Run a list of arms one after another (ONE game process per batch) through drivers/mix_dq8_run.py. Resumable: an arm whose
episodes.jsonl rows plus lost.jsonl rows reach groups x k is complete and skipped; a partly played arm folder is renamed
<arm>.cut-<HHMMSS> (never deleted) and rerun. Stops before an arm when D: has under 12 GB or C: under 8 GB free. Appends one line per arm to the pool
status file. After each arm, arming_dq8.py checks the arming rows and the bug channel rows; a failure stops the batch. Writes <root>/DONE
when every arm is complete, or <root>/FAILED on the first non zero exit or arming failure.

  mix_dq8_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\dungeon_of_quake"
BWT = r"D:\wt\bugs-dungeon_of_quake-refill"   # REFILL (2)
WT = str(Path(__file__).resolve().parents[1])
STATUS = Path(r"D:\wt\core-reflex\pool-status\mix-dungeon_of_quake-8arms.txt")
MIX_WT = r"D:\wt\core-reflex-mix-improve"
ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True); ap.add_argument("--arms", required=True); ap.add_argument("--groups", required=True)
ap.add_argument("--k", type=int, default=3); ap.add_argument("--steps", type=int, default=1000)
ap.add_argument("--launch-seed", required=True); ap.add_argument("--mode", required=True, choices=("armed", "disarmed", "clean"))
a = ap.parse_args()
root = Path(a.root); root.mkdir(parents=True, exist_ok=True)
for m in ("DONE", "FAILED"):
    if (root / m).exists():
        (root / m).rename(root / f"{m}.old-{time.strftime('%H%M%S')}")
env = {k: v for k, v in os.environ.items() if not (k.startswith("UFA_BUG") or k in ("UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE", "CORE_GATE_MODULE", "PYTHONPATH", "PYTHONHOME"))}
env["CORE_GATE_TAG"] = "mix-dungeon_of_quake-f2-8arms"
# live_dq8's order (run_dq8.cmd): the bug worktree (ufa), the archive (core_reflex), then the arm improvement tree (mixlab only, read only)
env.update(PYTHONPATH=";".join([BWT, ARCH, MIX_WT, r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
(root / "batch.json").write_text(json.dumps({**vars(a), "at": time.strftime("%F %T"), "pid": os.getpid()}, indent=1))


def rows(p):
    return [x for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def status(msg):
    with open(STATUS, "a", encoding="utf-8") as f:
        f.write(f"mix-dungeon_of_quake f2-8arms | {time.strftime('%F %H:%M')} | {msg}\n")


for arm in a.arms.split(","):
    if shutil.disk_usage("D:/").free < 20 * 2**30:
        (root / "FAILED").write_text(f"disk floor: D: under 20 GB before {arm} {time.strftime('%F %T')}\n")
        status(f"STOPPED: D: under 20 GB before {root.name}/{arm} | nothing running | next: report")
        sys.exit(5)
    d = root / arm
    n = len(rows(d / "episodes.jsonl")) + len(rows(d / "lost.jsonl"))
    if n >= want:
        print(arm, "complete", n, flush=True)
        continue
    if d.exists() and any(d.iterdir()):
        d.rename(root / f"{arm}.cut-{time.strftime('%H%M%S')}")
    status(f"run {root.name} ({a.mode}): {arm} started | running: {arm} | next: rest of {a.arms}")
    cmd = [PY, str(Path(__file__).resolve().parent / "mix_dq8_rf2_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups,
           "--k", str(a.k), "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)]
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=BWT, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        status(f"FAILED {root.name}/{arm} rc {rc} | nothing running | next: diagnose")
        sys.exit(rc)
    rc = subprocess.call([PY, str(Path(__file__).resolve().parent / "arming_dq8_rf2.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming-check.json) {time.strftime('%F %T')}\n")
        status(f"FAILED {root.name}/{arm} arming proof | nothing running | next: diagnose")
        sys.exit(9)
    status(f"run {root.name} ({a.mode}): {arm} done, {len(rows(d / 'episodes.jsonl'))} episodes, {len(rows(d / 'lost.jsonl'))} lost")
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
