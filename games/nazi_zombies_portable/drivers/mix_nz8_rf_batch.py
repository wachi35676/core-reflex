r"""REFILL COPY (2026-12-15) of mix_nz8_rl_batch.py. Changes: runs drivers\mix_nz8_rf_run.py of this refill folder; BWT (cwd and PYTHONPATH head) is the refill worktree D:\wt\bugs-nazi_zombies_portable-refill; the status file is the refill folder's chain-status.txt. The arming proof is the ORIGINAL arming_nz8.py (read only, called at its own path). Original docstring follows.
EIGHT ARM check (2026-12-10): copy of mix_nz4_batch.py; changes: mix_nz8_run.py and arming_nz8.py, mixlab from the read only
D:\wt\core-reflex-mix-improve on PYTHONPATH in place of this worktree, PYTHONDONTWRITEBYTECODE=1, status file mix-nazi_zombies_portable-8arms.txt,
gate tag mix-nazi-f4-8arms. Original: nazi_zombies_portable freeze4 port of mix_ll_batch.py (2026-12-08). Run a list of arms one after another (ONE game process per batch)
through drivers/mix_nz4_run.py. Resumable: an arm whose episodes.jsonl rows plus lost.jsonl rows reach groups x k is complete and skipped;
a partly played arm folder is renamed <arm>.cut-<HHMMSS> (never deleted) and rerun. Stops before an arm when D: has under 20 GB free.
Appends one line per arm to the pool status file. Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero
exit or arming failure.

  mix_nz4_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000] [--lane lo,hi,disp]
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\nazi_zombies_portable"
BWT = r"D:\wt\bugs-nazi_zombies_portable-refill"   # REFILL COPY
WT = str(Path(__file__).resolve().parents[1])
STATUS = Path(r"D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\nazi_zombies_portable\chain-status.txt")   # REFILL COPY
MIX_WT = r"D:\wt\core-reflex-mix-improve"
ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True); ap.add_argument("--arms", required=True); ap.add_argument("--groups", required=True)
ap.add_argument("--k", type=int, default=3); ap.add_argument("--steps", type=int, default=1000)
ap.add_argument("--launch-seed", required=True); ap.add_argument("--mode", required=True, choices=("armed", "disarmed", "clean"))
ap.add_argument("--lane", default="45360,45370,417")
a = ap.parse_args()
root = Path(a.root); root.mkdir(parents=True, exist_ok=True)
for m in ("DONE", "FAILED"):
    if (root / m).exists():
        (root / m).rename(root / f"{m}.old-{time.strftime('%H%M%S')}")
env = {k: v for k, v in os.environ.items() if not (k.startswith("UFA_BUG") or k in ("UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE", "CORE_GATE_MODULE", "PYTHONPATH", "PYTHONHOME", "NZ_SPEC"))}
env["CORE_GATE_TAG"] = "refill-nazi-rf1214"   # REFILL COPY
# the live driver's order: the bug worktree (ufa), the archive (core_reflex), then the arm improvement tree (mixlab only, read only)
env.update(PYTHONPATH=";".join([BWT, ARCH, MIX_WT, r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
(root / "batch.json").write_text(json.dumps({**vars(a), "at": time.strftime("%F %T"), "pid": os.getpid()}, indent=1))


def rows(p):
    return [x for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def status(msg):
    with open(STATUS, "a", encoding="utf-8") as f:
        f.write(f"mix-nazi f4-8arms | {time.strftime('%F %H:%M')} | {msg}\n")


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
    cmd = [PY, r"D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\nazi_zombies_portable\drivers\mix_nz8_rf_run.py", "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups,
           "--k", str(a.k), "--steps", str(a.steps), "--launch-seed", str(a.launch_seed), "--lane", a.lane]
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=BWT, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        status(f"FAILED {root.name}/{arm} rc {rc} | nothing running | next: diagnose")
        sys.exit(rc)
    rc = subprocess.call([PY, r"D:\wt\core-reflex-mix-nazi_zombies_portable-f4-8arms\drivers\arming_nz8.py", str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        status(f"FAILED {root.name}/{arm} arming proof | nothing running | next: diagnose")
        sys.exit(9)
    status(f"run {root.name} ({a.mode}): {arm} done, {len(rows(d / 'episodes.jsonl'))} episodes, {len(rows(d / 'lost.jsonl'))} lost")
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
