r"""PLAN BUG ROUND COPY (2026-12-16) of mix_ds8_rf_batch.py: runs mix_ds8_pb_run.py, PYTHONPATH holds vendor_pb, OUT = planbugs-2026-12-16.
REFILL COPY (dead_signal_exclusion_zone, 2026-12-15) of mix_ds8_rl_batch.py. Changes, nothing else: (1) runs THIS folder's
mix_ds8_rf_run.py; (2) WT (arming_ds8.py) is the ORIGINAL driver worktree D:\wt\core-reflex-mix-dead_signal_exclusion_zone-8arms
(absolute). PYTHONPATH unchanged (the run uses CORE's ufa of r1c-prep; the refill worktree is read by git only). Original docstring follows.

EIGHT ARM check on dead_signal_exclusion_zone freeze1 (2026-12-11): port of mix_as8_batch.py of the ashworth_station eight arm check
(D:\wt\core-reflex-mix-ashworth_station-8arms fe7bcee, itself a port of the sandstorm mix_ss8_batch.py) with the dead_signal_exclusion_zone
archive, the driver mix_ds8_run.py, the arming summary arming_ds8.py and the deletion of this check's own Edge profile folders
(<out>\build\edge-profile-*) after every arm; mixlab from the READ ONLY arm improvement tree
D:\wt\core-reflex-mix-improve on PYTHONPATH (this worktree is not on PYTHONPATH), PYTHONDONTWRITEBYTECODE=1.
Run a list of arms one after another (ONE game process at a time). Resumable: an arm whose episodes.jsonl already has groups x k rows is
skipped; a partly played arm folder is renamed <arm>.cut-<HHMMSS> (never deleted) and rerun. Stops before an arm when D: has under 12 GB
or C: under 8 GB free (D87 mix check floor). Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero exit.

  mix_ds8_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\dead_signal_exclusion_zone"
WT = r"D:\wt\core-reflex-mix-dead_signal_exclusion_zone-8arms"   # REFILL: the original worktree (absolute)
OUT = Path(r"D:\fps-slr\core-mix-2026-12-06\dead_signal_exclusion_zone\planbugs-2026-12-16")
ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True); ap.add_argument("--arms", required=True); ap.add_argument("--groups", required=True)
ap.add_argument("--k", type=int, default=3); ap.add_argument("--steps", type=int, default=1000)
ap.add_argument("--launch-seed", required=True); ap.add_argument("--mode", required=True, choices=("armed", "disarmed", "clean"))
a = ap.parse_args()
if a.mode == "armed":   # PB: the armed set is checked before anything is written or started (never DS8-R10)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import mix_ds8_pb_run as RUN
    RUN.check_armed()
root = Path(a.root); root.mkdir(parents=True, exist_ok=True)
for m in ("DONE", "FAILED"):
    if (root / m).exists():
        (root / m).rename(root / f"{m}.old-{time.strftime('%H%M%S')}")
env = {k: v for k, v in os.environ.items() if not (k.startswith("UFA_BUG") or k in ("UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE", "CORE_GATE_MODULE", "PYTHONPATH", "PYTHONHOME"))}
env["CORE_GATE_TAG"] = "mix-dead_signal_exclusion_zone-8arms"
env.update(PYTHONPATH=";".join([ARCH, str(Path(__file__).resolve().parent / "vendor_pb"), r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
(root / "batch.json").write_text(json.dumps({**vars(a), "at": time.strftime("%F %T"), "pid": os.getpid()}, indent=1))
for arm in a.arms.split(","):
    fd, fc = shutil.disk_usage("D:/").free, shutil.disk_usage("C:/").free
    if fd < 12 * 2**30 or fc < 8 * 2**30:
        (root / "FAILED").write_text(f"disk floor: D: {fd / 2**30:.1f} GB, C: {fc / 2**30:.1f} GB before {arm} {time.strftime('%F %T')}" + chr(10)); sys.exit(5)
    d = root / arm
    ep = d / "episodes.jsonl"
    n = len([x for x in ep.read_text(encoding="utf-8").splitlines() if x.strip()]) if ep.exists() else 0
    if n >= want:
        print(arm, "complete", n, flush=True)
        continue
    if d.exists() and any(d.iterdir()):
        d.rename(root / f"{arm}.cut-{time.strftime('%H%M%S')}")
    cmd = [PY, "-B", str(Path(__file__).resolve().parent / "mix_ds8_pb_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups, "--k", str(a.k),
           "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)] + (["--supplementary"] if arm == "random" else [])
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=ARCH, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    for prof in (OUT / "build").glob("edge-profile-*"):      # this check's own per run Edge profiles
        shutil.rmtree(prof, ignore_errors=True)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        sys.exit(rc)
    rc = subprocess.call([PY, "-B", str(Path(WT) / "drivers" / "arming_ds8.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        sys.exit(9)
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
