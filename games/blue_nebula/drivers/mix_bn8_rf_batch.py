r"""REFILL COPY (blue_nebula, 2026-12-15) of mix_bn8_rl_batch.py. Changes, nothing else: (1) runs THIS folder's mix_bn8_rf_run.py;
(2) WT (arming_bn.py) is the ORIGINAL driver worktree D:\wt\core-reflex-mix-blue_nebula-8arms (absolute); (3) status lines go to
D:\wt\core-reflex\pool-status\refill-blue_nebula.txt. Original docstring follows.

EIGHT ARM check on blue_nebula freeze2 (2026-12-10): copy of mix_bn_batch.py with the run driver mix_bn8_run.py, the arm improvement
tree D:\wt\core-reflex-mix-improve on PYTHONPATH IN PLACE OF this worktree (whose own old mixlab folder must never load), no bytecode
written, one status line per arm in pool-status\mix-blue_nebula-8arms.txt, and the D87 disk stop for mix checks (stop before an arm when
D: has under 12 GB or C: under 8 GB free). Original header: blue_nebula port of mix_rind_batch.py (rind) (2026-12-08). Run a list of arms one after another (ONE game process at a time) through drivers/mix_bn_run.py. Resumable: an arm whose
episodes.jsonl already has groups x k rows is skipped; a partly played arm folder is renamed <arm>.cut-<HHMMSS> (never deleted) and rerun.
Stops before an arm when D: has under 12 GB or C: under 8 GB free (D87; was 20 GB on D:).
Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero exit.

  mix_et_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\blue_nebula"
WT = r"D:\wt\core-reflex-mix-blue_nebula-8arms"   # REFILL: the original worktree (absolute)
MIX_WT = r"D:\wt\core-reflex-mix-improve"
STATUS = Path(r"D:\wt\core-reflex\pool-status\refill-blue_nebula.txt")   # REFILL


def status(msg):
    with open(STATUS, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%F %T')} | batch | {msg}\n")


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
env["CORE_GATE_TAG"] = "mix-blue_nebula-8arms"
env.update(PYTHONPATH=";".join([ARCH, MIX_WT, r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1", MSYS_NO_PATHCONV="1",
           PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
(root / "batch.json").write_text(json.dumps({**vars(a), "at": time.strftime("%F %T"), "pid": os.getpid()}, indent=1))
for arm in a.arms.split(","):
    fd, fc = shutil.disk_usage("D:/").free, shutil.disk_usage("C:/").free
    if fd < 12 * 2**30 or fc < 8 * 2**30:
        (root / "FAILED").write_text(f"disk floor (D87): D: {fd / 2**30:.1f} GB, C: {fc / 2**30:.1f} GB free before {arm} {time.strftime('%F %T')}" + chr(10))
        status(f"STOPPED: disk floor D: {fd / 2**30:.1f} GB C: {fc / 2**30:.1f} GB before {root.name}/{arm} | nothing running | next: report"); sys.exit(5)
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
    for _w in range(10 ** 6):          # shared lane (CORE blue_nebula lane TCP 45280..45299, display 413; the blue_nebula bug worker's harness lanes A and B use 45292..45299, displays 4135 and 4136): wait while any blue nebula binary (read from /proc/*/exe, not command lines) or Xvfb :413, :4135, :4136 runs; never kill
        fr = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", "for p in /proc/[0-9]*; do e=$(readlink $p/exe 2>/dev/null); case \"$e\" in *blue-nebula*) echo \"${p#/proc/} $e\";; esac; done; pgrep -fa '[X]vfb :413( |$)'; pgrep -fa '[X]vfb :413[56]( |$)'"],
                            capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
        if not fr:
            break
        print(arm, "waiting for a running blue nebula or Xvfb :413/:4135/:4136:", fr.replace(chr(10), " | ")[:300], time.strftime("%T"), flush=True)
        time.sleep(30)
    status(f"{root.name} ({a.mode}): {arm} started (D: {fd / 2**30:.1f} GB, C: {fc / 2**30:.1f} GB free) | running: {arm} | next: rest of {a.arms}")
    cmd = [PY, "-B", str(Path(__file__).resolve().parent / "mix_bn8_rf_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups, "--k", str(a.k),
           "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)] + (["--supplementary"] if arm == "random" else [])
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=ARCH, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        status(f"FAILED {root.name}/{arm} rc {rc} | nothing running | next: diagnose"); sys.exit(rc)
    rc = subprocess.call([PY, "-B", str(Path(WT) / "drivers" / "arming_bn.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        status(f"FAILED {root.name}/{arm} arming proof | nothing running | next: diagnose"); sys.exit(9)
    status(f"{root.name} ({a.mode}): {arm} done, {len([x for x in ep.read_text(encoding='utf-8').splitlines() if x.strip()])} episodes")
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
