r"""REFILL COPY (red_eclipse, 2026-12-15) of mix_re8_rl_batch.py. Changes, nothing else: (1) runs THIS folder's mix_re8_rf_run.py;
(2) WT (arming_re8.py, unchanged, which checks the per launch rows the run driver wrote) is the ORIGINAL driver worktree
D:\wt\core-reflex-mix-red_eclipse-8arms (absolute); (3) CORE_GATE_TAG "refill-red_eclipse" (a log label of the shared launch gate).
Original docstring follows.

EIGHT ARM check on red_eclipse freeze7 (2026-12-10): copy of the assaultcube eight arm batch mix_ac8_batch.py with the red_eclipse
archive, the driver mix_re8_run.py, the arming summary arming_re8.py and the red_eclipse lane wait (WSL only: any redeclipse_ufa process
or Xvfb :399; the CORE lane TCP 44980..45000, display 399, is shared with the runner and the bug job of this game); mixlab from the READ
ONLY arm improvement tree D:\wt\core-reflex-mix-improve on PYTHONPATH IN PLACE OF this worktree, PYTHONDONTWRITEBYTECODE=1.
Run a list of arms one after another (ONE game process at a time) through drivers/mix_re8_run.py. Resumable: an arm whose
episodes.jsonl already has groups x k rows is skipped; a partly played arm folder is renamed <arm>.cut-<HHMMSS> (never deleted) and rerun.
Stops before an arm when D: has under 20 GB free.
Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero exit.

  mix_re8_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\red_eclipse"
WT = r"D:\wt\core-reflex-mix-red_eclipse-8arms"   # REFILL: the original worktree (absolute)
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
env["CORE_GATE_TAG"] = "refill-red_eclipse"   # REFILL
env.update(PYTHONPATH=";".join([ARCH, r"D:\wt\core-reflex-mix-improve", r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
(root / "batch.json").write_text(json.dumps({**vars(a), "at": time.strftime("%F %T"), "pid": os.getpid()}, indent=1))
for arm in a.arms.split(","):
    if shutil.disk_usage("D:/").free < 20 * 2**30:
        (root / "FAILED").write_text(f"disk floor: D: under 20 GB before {arm} {time.strftime('%F %T')}" + chr(10)); sys.exit(5)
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
    for _w in range(10 ** 6):          # shared lane (CORE 44980..45000, display 399): wait while any Red Eclipse game or Xvfb :399 runs in WSL; never kill
        fr = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", "pgrep -fa '[r]edeclipse_ufa'; pgrep -fa '[X]vfb :399( |$)'"],
                            capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
        if not fr:
            break
        print(arm, "waiting for a running Red Eclipse game or Xvfb :399:", fr.replace(chr(10), " | ")[:300], time.strftime("%T"), flush=True)
        time.sleep(30)
    cmd = [PY, "-B", str(Path(__file__).resolve().parent / "mix_re8_rf_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups, "--k", str(a.k),
           "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)] + (["--supplementary"] if arm == "random" else [])
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=ARCH, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        sys.exit(rc)
    rc = subprocess.call([PY, "-B", str(Path(WT) / "drivers" / "arming_re8.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        sys.exit(9)
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
