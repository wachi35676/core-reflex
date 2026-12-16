r"""PLAN BUG ROUND COPY (D193o, 2026-12-16) of mix_lq8a_rf2_batch.py: runs lqpb_run.py, arm files from vendor_pb, gate tag planbugs-librequake.
Original docstring follows.

REFILL ROUND 2 COPY (librequake, 2026-12-15/16, ROUND2-NOTES-2026-12-15) of the round 1 copy mix_lq8a_rf_batch.py (sha256 6859f52306c498be4d8130ff66228e4207300d42f943e2ed4ee3f1fc93a3053f).
Changes, nothing else:
  runs this folder's mix_lq8a_rf2_run.py.
Docstring of the source follows.

REFILL COPY (librequake, 2026-12-14/15) of mix_lq8a_rl_batch.py (sha256 b249fc8fad545b638a77a4364fead03f3b968ab384f25c2d9071d2028eda0100). Changes, nothing else:
(1) runs THIS folder's mix_lq8a_rf_run.py; (2) WT (arming_lq8a.py, unchanged) is the ORIGINAL driver worktree
D:\wt\core-reflex-mix-librequake-8arms (absolute). Original docstring follows.

EIGHT ARM check on librequake freeze3 (task MIX-CHECK-8ARMS-2026-12-10): port of the et_legacy eight arm mix_et8_batch.py back to
librequake (the seven arm check's mix_lq8_batch.py lane wait: ironwail or Xvfb :419), with the driver mix_lq8a_run.py, the arming summary
arming_lq8a.py, mixlab from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve on PYTHONPATH IN PLACE OF this worktree,
python -B and PYTHONDONTWRITEBYTECODE=1, gate tag mix-librequake-8arms, and the D87 disk floor for mix checks (stop when D: is under 12 GB
or C: under 8 GB), checked before and after every arm.
Five arm header: et_legacy port of mix_lq_batch.py (librequake) (2026-12-08). Run a list of arms one after another (ONE game process at a time) through drivers/mix_et_run.py. Resumable: an arm whose
episodes.jsonl already has groups x k rows is skipped; a partly played arm folder is renamed <arm>.cut-<HHMMSS> (never deleted) and rerun.
Stops before an arm when D: has under 20 GB free (five arm text; this copy: D: 12 GB, C: 8 GB, D87).
Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero exit.

  mix_et_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\librequake"
WT = r"D:\wt\core-reflex-mix-librequake-8arms"   # REFILL (2): the original worktree (absolute)
ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True); ap.add_argument("--arms", required=True); ap.add_argument("--groups", required=True)
ap.add_argument("--k", type=int, default=3); ap.add_argument("--steps", type=int, default=1000)
ap.add_argument("--launch-seed", required=True); ap.add_argument("--mode", required=True, choices=("armed", "disarmed", "clean"))
ap.add_argument("--resume-missing", action="store_true")   # MORE SEEDS RERUN: keep complete episodes, rename only the partial ones .cut, rerun the missing
a = ap.parse_args()
root = Path(a.root); root.mkdir(parents=True, exist_ok=True)
for m in ("DONE", "FAILED"):
    if (root / m).exists():
        (root / m).rename(root / f"{m}.old-{time.strftime('%H%M%S')}")
env = {k: v for k, v in os.environ.items() if not (k.startswith("UFA_BUG") or k in ("UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE", "CORE_GATE_MODULE", "PYTHONPATH", "PYTHONHOME"))}
env["CORE_GATE_TAG"] = "planbugs-librequake"
env.update(PYTHONPATH=";".join([ARCH, str(Path(__file__).resolve().parent / "vendor_pb"), r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
(root / "batch.json").write_text(json.dumps({**vars(a), "at": time.strftime("%F %T"), "pid": os.getpid()}, indent=1))
for arm in a.arms.split(","):
    if shutil.disk_usage("D:/").free < 12 * 2**30 or shutil.disk_usage("C:/").free < 8 * 2**30:
        (root / "FAILED").write_text(f"disk floor: D: under 12 GB or C: under 8 GB before {arm} {time.strftime('%F %T')}" + chr(10)); sys.exit(5)
    d = root / arm
    ep = d / "episodes.jsonl"
    n = len([x for x in ep.read_text(encoding="utf-8").splitlines() if x.strip()]) if ep.exists() else 0
    if n >= want:
        print(arm, "complete", n, flush=True)
        continue
    if d.exists() and any(d.iterdir()) and a.resume_missing:
        done = {(r["group"], r["episode"]) for r in map(json.loads, [x for x in ep.read_text(encoding="utf-8").splitlines() if x.strip()])} if ep.exists() else set()
        tag = time.strftime("%H%M%S")
        for sub in ("streams", "actions", "core"):
            for f in (d / sub).glob("*") if (d / sub).exists() else []:
                import re
                m = re.search(r"_g(\d+)_e(\d+)", f.name)
                if m and (int(m.group(1)), int(m.group(2))) not in done and ".cut-" not in f.name:
                    f.rename(f.with_name(f.name + f".cut-{tag}"))
        print(arm, "resume missing:", n, "complete episodes kept, partial files renamed .cut-" + tag, flush=True)
    elif d.exists() and any(d.iterdir()):
        d.rename(root / f"{arm}.cut-{time.strftime('%H%M%S')}")
    for _w in range(10 ** 6):          # shared lane (45400..45420, display 419): wait while any ironwail or Xvfb :419 runs; never kill
        fr = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", "pgrep -fa '[i]ronwail'; pgrep -fa '[X]vfb :419'"],
                            capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
        if not fr:
            break
        print(arm, "waiting for a running ironwail or Xvfb :419:", fr.replace(chr(10), " | ")[:300], time.strftime("%T"), flush=True)
        time.sleep(30)
    cmd = [PY, "-B", str(Path(__file__).resolve().parent / "lqpb_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups, "--k", str(a.k),
           "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)] + (["--supplementary"] if arm == "random" else [])
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=ARCH, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        sys.exit(rc)
    rc = subprocess.call([PY, "-B", str(Path(WT) / "drivers" / "arming_lq8a.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        sys.exit(9)
    if shutil.disk_usage("D:/").free < 12 * 2**30 or shutil.disk_usage("C:/").free < 8 * 2**30:
        (root / "FAILED").write_text(f"disk floor: D: under 12 GB or C: under 8 GB after {arm} {time.strftime('%F %T')}" + chr(10)); sys.exit(5)
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
