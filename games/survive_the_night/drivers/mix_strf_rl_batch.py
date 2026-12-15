r"""REFILL COPY (survive_the_night, 2026-12-15) of mix_st8_rl_batch.py. Changes, nothing else: (1) runs THIS folder's
mix_strf_rl_run.py; (2) WT (arming_st8.py) is the ORIGINAL driver worktree D:\wt\core-reflex-mix-survive_the_night-8arms (absolute).
Original docstring follows.

EIGHT ARM check on survive_the_night freeze7 (2026-12-10): copy of the red_eclipse eight arm batch mix_re8_batch.py with the
survive_the_night archive, the driver mix_st8_run.py, the arming summary arming_st8.py, the D87 disk floors for mix checks (stop before
an arm when D: has under 12 GB or C: under 8 GB free) and the survive_the_night lane wait (Windows: any node.exe running stn_hook.mjs on
a port of the CORE lane 45440..45449; never kills); mixlab from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve on
PYTHONPATH IN PLACE OF this worktree, PYTHONDONTWRITEBYTECODE=1.
Run a list of arms one after another (ONE game process at a time) through drivers/mix_st8_run.py. Resumable: an arm whose
episodes.jsonl already has groups x k rows is skipped; a partly played arm folder is renamed <arm>.cut-<HHMMSS> (never deleted) and rerun.
Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero exit.

  mix_st8_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\survive_the_night"
WT = r"D:\wt\core-reflex-mix-survive_the_night-8arms"   # REFILL: the original worktree (absolute)
LANE_PS = 'Get-CimInstance Win32_Process -Filter "Name=\'node.exe\'" | Where-Object { $_.CommandLine -match \'stn_hook\\.mjs\' -and $_.CommandLine -match \'--port 4544[0-9]\' } | ForEach-Object { "$($_.ProcessId) $($_.CommandLine)" }'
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
env["CORE_GATE_TAG"] = "mix-survive_the_night-8arms"
env.update(PYTHONPATH=";".join([ARCH, r"D:\wt\core-reflex-mix-improve", r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
(root / "batch.json").write_text(json.dumps({**vars(a), "at": time.strftime("%F %T"), "pid": os.getpid()}, indent=1))
for arm in a.arms.split(","):
    if shutil.disk_usage("D:/").free < 12 * 2**30 or shutil.disk_usage("C:/").free < 8 * 2**30:
        (root / "FAILED").write_text(f"disk floor (D87): D: under 12 GB or C: under 8 GB before {arm} {time.strftime('%F %T')}" + chr(10)); sys.exit(5)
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
    for _w in range(10 ** 6):          # CORE lane of this game (TCP 45440..45449): wait while any survive_the_night node server runs on it; never kill
        fr = subprocess.run(["powershell.exe", "-NoProfile", "-Command", LANE_PS], capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
        if not fr:
            break
        print(arm, "waiting for a running survive_the_night server on the CORE lane:", fr.replace(chr(10), " | ")[:300], time.strftime("%T"), flush=True)
        time.sleep(30)
    cmd = [PY, "-B", str(Path(__file__).resolve().parent / "mix_strf_rl_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups, "--k", str(a.k),
           "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)] + (["--supplementary"] if arm == "random" else [])
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=ARCH, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        sys.exit(rc)
    rc = subprocess.call([PY, "-B", str(Path(WT) / "drivers" / "arming_st8.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        sys.exit(9)
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
