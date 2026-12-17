r"""EIGHT ARM check on alien_arena freeze2 (2026-12-13): port of mix_g2m8_batch.py (itself a port of mix_cum8_batch.py) with the
alien_arena archive, the driver mix_aam8_run.py, the arming summary arming_aam8.py and this game's lane wait (WSL only: any
alienarena-ded process of any job, since every alien_arena server rewrites /root/ufa-R16166/rt/arena/ufa_env.cfg; never kills);
PYTHONPATH = the archive, the VENDORED D25 mixlab of this worktree (vendor_d25, 193ff01) IN PLACE OF this worktree, then _deps, oq-trial,
r1c-prep (the registry entry has no ufa_root: ufa comes from r1c-prep, as run_f3 does); PYTHONDONTWRITEBYTECODE=1. Disk floors of D87
for mix checks: stop before an arm when D: has under 12 GB or C: under 8 GB free. A status line per arm goes to
D:\wt\core-reflex\pool-status\mix-alien_arena-8arms.txt.
LOST EPISODE RULE (fixed before any run): no crash is known for this game in the bug job's recordings; if one occurs and repeats on every attempt, the rule
applies. When the frozen run.py gives up an episode after three attempts it stops the arm with rc 2 and
logs "g<G> e<K>: gave up after 3 attempts". The batch then writes {"group", "episode", "arm", "mode", "errors", "at"} to <arm>/lost.jsonl
(never replaced) and reruns the arm on the groups not yet complete and not lost (the frozen run.py cannot skip one episode, so the rest
of that group is not played for that arm). An arm is complete when every group that is not lost holds k episodes. The analysis drops a
group with a lost episode from every comparison that involves that arm (stats --drop-lost) and says so.
Run a list of arms one after another (ONE game process at a time) through drivers/mix_aam8_run.py. Resumable: an arm whose
episodes.jsonl already has groups x k rows is skipped; a partly played arm folder is renamed <arm>.cut-<HHMMSS> (never deleted) and rerun.
Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero exit.

  mix_aam8_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\alien_arena"
STATUS = r"D:\wt\core-reflex\pool-status\mix-alien_arena-8arms.txt"
WT = str(Path(__file__).resolve().parents[1])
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
env["CORE_GATE_TAG"] = "mix-alien_arena-8arms"
env.update(PYTHONPATH=";".join([ARCH, str(Path(WT) / "vendor_d25"), r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
LANE_Q = "pgrep -a alienarena-ded || true"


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
    groups_all = [int(x) for x in a.groups.split(",")]

    def state():
        ep = d / "episodes.jsonl"
        rows = [json.loads(x) for x in ep.read_text(encoding="utf-8").splitlines() if x.strip()] if ep.exists() else []
        lf = d / "lost.jsonl"
        lost = {int(json.loads(x)["group"]) for x in lf.read_text(encoding="utf-8").splitlines() if x.strip()} if lf.exists() else set()
        per = {g: sum(1 for r in rows if int(r["group"]) == g) for g in groups_all}
        todo_g = [g for g in groups_all if g not in lost and per[g] < a.k]
        return rows, lost, todo_g
    rows0, lost0, todo0 = state()
    if not todo0:
        print(arm, "complete", len(rows0), "lost groups", sorted(lost0), flush=True)
        continue
    if not lost0 and d.exists() and any(d.iterdir()):
        d.rename(root / f"{arm}.cut-{time.strftime('%H%M%S')}")
    for _w in range(10 ** 6):          # this game's lane: wait while any copy of this game runs in WSL (any job); never kill
        fr = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", LANE_Q],
                            capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
        if not fr:
            break
        print(arm, "waiting for a running copy of this game:", fr.replace(chr(10), " | ")[:300], time.strftime("%T"), flush=True)
        time.sleep(30)
    for _try in range(len(groups_all) + 1):
        rows_, lost_, todo_ = state()
        if not todo_:
            break
        cmd = [PY, "-B", str(Path(WT) / "drivers" / "mix_aam8_rf_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root),
               "--groups", ",".join(map(str, todo_)), "--k", str(a.k), "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)] + (
               ["--supplementary"] if arm == "random" else [])
        with open(root / f"{arm}.out", "ab") as fo:
            rc = subprocess.call(cmd, cwd=ARCH, env=env, stdout=fo, stderr=subprocess.STDOUT)
        print(arm, "rc", rc, "groups", todo_, time.strftime("%T"), flush=True)
        status(f"run | {root.name}/{arm} rc {rc} | D: {shutil.disk_usage('D:/').free / 2**30:.1f} GB | C: {shutil.disk_usage('C:/').free / 2**30:.1f} GB | queue continues")
        if rc == 0:
            continue
        gave = []
        lines = (d / "run.log").read_text(encoding="utf-8", errors="replace").splitlines() if (d / "run.log").exists() else []
        for i_, ln in enumerate(lines):
            m = re.search(r" g(\d+) e(\d+): gave up after 3 attempts", ln)
            if m:
                g_, k_ = int(m.group(1)), int(m.group(2))
                errs = [x for x in lines[max(0, i_ - 12):i_] if f"g{g_} e{k_} attempt" in x]
                gave.append((g_, k_, errs))
        new = [(g_, k_, e_) for g_, k_, e_ in gave if g_ not in lost_ and g_ in todo_]
        if rc == 2 and new:
            g_, k_, e_ = new[-1]
            with open(d / "lost.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps({"group": g_, "episode": k_, "arm": arm, "mode": a.mode, "attempts": 3, "errors": e_,
                                    "at": time.strftime("%F %T")}) + "\n")
            status(f"lost | {root.name}/{arm} g{g_} e{k_} gave up after 3 attempts (lost.jsonl); arm goes on with the other groups")
            continue
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        sys.exit(rc)
    if state()[2]:
        (root / "FAILED").write_text(f"{arm} not complete after retries {time.strftime('%F %T')}\n")
        sys.exit(8)
    rc = subprocess.call([PY, "-B", str(Path(WT) / "drivers" / "arming_aam8.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        sys.exit(9)
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
