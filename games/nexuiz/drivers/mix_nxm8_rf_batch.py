r"""REFILL COPY (nexuiz, 2026-12-15) of mix_nxm8_rl_batch.py. Changes, nothing else: (1) runs THIS folder's mix_nxm8_rf_run.py and
THIS folder's arming_rf.py (the arming summary copy reading the refill mask); (2) WT (PYTHONPATH vendor_d25) is the ORIGINAL driver
worktree D:\wt\core-reflex-mix-nexuiz-8arms (absolute); (3) status lines go to D:\wt\core-reflex\pool-status\refill-nexuiz.txt.
The lane wait is unchanged (it covers /root/bugs-nexuiz/, where the refill engine lives). Original docstring follows.

EIGHT ARM check on nexuiz freeze1 (2026-12-13): copy of the rexuiz eight arm batch mix_rz8_batch.py with the nexuiz archive,
the driver mix_nxm8_run.py, the arming summary arming_nxm8.py and the nexuiz lane wait (WSL only: any process running either nexuiz
engine, /root/bugs-nexuiz/ (patched) or /root/ufa-N0409-run/ (clean, frozen), or Xvfb :455; the archive's CORE lane TCP 46100..46117,
UDP 46119, display 455, which the bug job's lane A shares the display of); mixlab
from the VENDORED D25 files of this worktree (vendor_d25, 193ff01) on PYTHONPATH IN PLACE OF this worktree, PYTHONDONTWRITEBYTECODE=1.
Disk floors of D87 for mix checks: stop before an arm when D: has under 12 GB or C: under 8 GB free. A status line per arm goes to
D:\wt\core-reflex\pool-status\mix-nexuiz-8arms.txt.
Run a list of arms one after another (ONE game process at a time) through drivers/mix_nxm8_run.py. Resumable: an arm whose
episodes.jsonl already has groups x k rows is skipped; a partly played arm folder is renamed <arm>.cut-<HHMMSS> (never deleted) and rerun.
Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero exit.

  mix_nxm8_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\nexuiz"
STATUS = r"D:\wt\core-reflex\pool-status\refill-nexuiz.txt"   # REFILL
WT = r"D:\wt\core-reflex-mix-nexuiz-8arms"   # REFILL: the original worktree (absolute)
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
env["CORE_GATE_TAG"] = "mix-nexuiz-8arms"
env.update(PYTHONPATH=";".join([ARCH, str(Path(WT) / "vendor_d25"), r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k


def status(msg):
    with open(STATUS, "a", encoding="utf-8") as f:
        f.write(f"status | {time.strftime('%F %T')} | {msg}\n")


(root / "batch.json").write_text(json.dumps({**vars(a), "at": time.strftime("%F %T"), "pid": os.getpid()}, indent=1))
for arm in a.arms.split(","):
    fd, fc = shutil.disk_usage("D:/").free / 2**30, shutil.disk_usage("C:/").free / 2**30
    if fd < 12 or fc < 8:
        (root / "FAILED").write_text(f"disk floor: D: {fd:.1f} GB, C: {fc:.1f} GB (floors 12 and 8) before {arm} {time.strftime('%F %T')}\n")
        status(f"STOPPED | disk floor before {arm} in {root.name}: D: {fd:.1f} GB, C: {fc:.1f} GB")
        sys.exit(5)
    d = root / arm
    ep = d / "episodes.jsonl"
    n = len([x for x in ep.read_text(encoding="utf-8").splitlines() if x.strip()]) if ep.exists() else 0
    if n >= want:
        print(arm, "complete", n, flush=True)
        continue
    if d.exists() and any(d.iterdir()):
        d.rename(root / f"{arm}.cut-{time.strftime('%H%M%S')}")
    for _w in range(10 ** 6):          # CORE lane (46100..46117, display 455): wait while any Nexuiz engine or Xvfb :455 runs in WSL; never kill
        fr = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c",
                             "pgrep -fa '[/]root/bugs-nexuiz/'; pgrep -fa '[/]root/ufa-N0409-run/'; pgrep -fa '[n]exuiz-ufa-glx'; pgrep -fa '[X]vfb :455( |$)'"],
                            capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
        if not fr:
            break
        print(arm, "waiting for a running Nexuiz engine or Xvfb :455:", fr.replace(chr(10), " | ")[:300], time.strftime("%T"), flush=True)
        time.sleep(30)
    cmd = [PY, "-B", str(Path(__file__).resolve().parent / "mix_nxm8_rf_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups, "--k", str(a.k),
           "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)] + (["--supplementary"] if arm == "random" else [])
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=ARCH, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    status(f"run | {root.name}/{arm} rc {rc} | D: {shutil.disk_usage('D:/').free / 2**30:.1f} GB | queue continues")
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        sys.exit(rc)
    rc = subprocess.call([PY, "-B", str(Path(__file__).resolve().parent / "arming_rf.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        sys.exit(9)
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
