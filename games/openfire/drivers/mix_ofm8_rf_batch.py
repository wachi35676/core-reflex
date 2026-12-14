r"""REFILL COPY (openfire, 2026-12-14) of mix_ofm8_rl_batch.py. Changes, nothing else: (1) runs THIS folder's mix_ofm8_rf_run.py;
(2) WT (PYTHONPATH vendor_d25, arming_ofm8.py) is the ORIGINAL driver worktree D:\wt\core-reflex-mix-openfire-8arms (absolute);
(3) status lines go to D:\wt\core-reflex\pool-status\refill-openfire.txt. Original docstring follows.

EIGHT ARM check on openfire freeze2 (2026-12-11): port of mix_om8_batch.py / mix_am8_batch.py with the openfire archive,
the driver mix_ofm8_run.py, the arming summary arming_ofm8.py, and the openfire lane wait (Windows: any running Godot process whose
command line names openfire, never kills; CORE lane PORT_BLOCK 46140..46159 / UDP 36140..36159); mixlab from the VENDORED D25 files of
this worktree (vendor_d25, 193ff01) on PYTHONPATH IN PLACE OF this worktree, PYTHONDONTWRITEBYTECODE=1. Disk floors of D87 for mix checks:
stop before an arm when D: has under 12 GB or C: under 8 GB free. A status line per arm goes to
D:\wt\core-reflex\pool-status\mix-openfire-8arms.txt.
Run a list of arms one after another (ONE game process at a time) through drivers/mix_ofm8_run.py. Resumable: an arm whose
episodes.jsonl already has groups x k rows (and arming.json ok) is skipped; a partly played arm folder is renamed <arm>.cut-<HHMMSS>
(never deleted) and rerun whole (OpenFire's first episode of a launch differs from a later one).
Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero exit.

  mix_ofm8_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\openfire"
STATUS = r"D:\wt\core-reflex\pool-status\refill-openfire.txt"   # REFILL
WT = r"D:\wt\core-reflex-mix-openfire-8arms"   # REFILL: the original worktree (absolute)
ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True); ap.add_argument("--arms", required=True); ap.add_argument("--groups", required=True)
ap.add_argument("--k", type=int, default=3); ap.add_argument("--steps", type=int, default=1000)
ap.add_argument("--launch-seed", required=True); ap.add_argument("--mode", required=True, choices=("armed", "disarmed", "clean"))
a = ap.parse_args()
root = Path(a.root); root.mkdir(parents=True, exist_ok=True)
for m in ("DONE", "FAILED"):
    if (root / m).exists():
        (root / m).rename(root / f"{m}.old-{time.strftime('%H%M%S')}")
env = {k: v for k, v in os.environ.items() if not (k.startswith("UFA_BUG") or k in ("OPENFIRE_BUGS", "UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE", "CORE_GATE_MODULE", "PYTHONPATH", "PYTHONHOME"))}
env["CORE_GATE_TAG"] = "mix-openfire-8arms"
env.update(PYTHONPATH=";".join([ARCH, str(Path(WT) / "vendor_d25"), r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k


def status(msg):
    with open(STATUS, "a", encoding="utf-8") as f:
        f.write(f"status | {time.strftime('%F %T')} | {msg}\n")


def openfire_running():
    ps = "Get-CimInstance Win32_Process -Filter \"Name LIKE 'Godot%'\" | Where-Object { $_.CommandLine -match 'openfire' } | ForEach-Object { \"$($_.ProcessId):$($_.CommandLine)\" }"
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, creationflags=0x08000000)
    return r.stdout.strip()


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
    arm_ok = (d / "arming.json").exists() and json.loads((d / "arming.json").read_text(encoding="utf-8")).get("ok") is True
    if n >= want and arm_ok:
        print(arm, "complete", n, flush=True)
        continue
    if d.exists() and any(d.iterdir()):
        d.rename(root / f"{arm}.cut-{time.strftime('%H%M%S')}")
    for _w in range(10 ** 6):
        fr = openfire_running()
        if not fr:
            break
        print(arm, "waiting for a running OpenFire Godot process:", fr.replace("\n", " | ")[:300], time.strftime("%T"), flush=True)
        time.sleep(20)
    cmd = [PY, "-B", str(Path(__file__).resolve().parent / "mix_ofm8_rf_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups, "--k", str(a.k),
           "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)] + (["--supplementary"] if arm == "random" else [])
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=ARCH, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    status(f"run | {root.name}/{arm} rc {rc} | D: {shutil.disk_usage('D:/').free / 2**30:.1f} GB | C: {shutil.disk_usage('C:/').free / 2**30:.1f} GB | queue continues")
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        sys.exit(rc)
    rc = subprocess.call([PY, "-B", str(Path(WT) / "drivers" / "arming_ofm8.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        sys.exit(9)
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
