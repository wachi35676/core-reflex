r"""REFILL COPY (irr_chung, 2026-12-15) of mix_icm8_rl_batch.py (sha256 5543f5120ec99b58132dbf583bff085f5268c03319ce7e1fca0435758cf11a65). Changes, nothing else: (1) runs THIS folder's
mix_icm8_rf_run.py and the ORIGINAL arming_icm8.py (unchanged, no id or tree in it); (2) WT (PYTHONPATH vendor_d25) is the ORIGINAL driver
worktree D:\wt\core-reflex-mix-irr_chung-8arms (absolute); (3) status lines go to D:\wt\core-reflex\pool-status\refill-irr_chung.txt.
Original docstring follows.

EIGHT ARM check on irr_chung freeze1 (2026-12-13): port of mix_rpm8_batch.py with the irr_chung archive
D:\wt\core-verify-arch\irr_chung (the runner's archive for this game, its core_reflex hashed by the run driver), the driver
mix_icm8_run.py, the arming summary arming_icm8.py and this game's lane wait (any TCP port of the archive lane 46080..46099 listening on
this machine, any job; never kills; the run uses lane A 46080..46089); PYTHONPATH = the archive, the VENDORED D25 mixlab of this worktree (vendor_d25, 193ff01) IN PLACE OF this
worktree, then core-reflex\_deps, oq-trial, r1c-prep (live_ic10.py's path); PYTHONDONTWRITEBYTECODE=1. Disk floors of D87 for mix checks:
stop before an arm when D: has under 12 GB or C: under 8 GB free. A status line per arm goes to
D:\wt\core-reflex\pool-status\mix-irr_chung-8arms.txt.
LOST EPISODE RULE (fixed before any run): no crash is known for this game in the bug job's IC10 recordings (0 of 980 episodes ended by
game_crash); the adapter turns a game crash inside a step into an episode end (an "error" event, done reason game_crash), which is kept
as a short episode and reported, not retried. If run.py itself gives up an episode, the rule applies. When the frozen run.py gives up an episode after three attempts it stops the arm with rc 2
and logs "g<G> e<K>: gave up after 3 attempts". The batch then writes {"group", "episode", "arm", "mode", "errors", "at"} to
<arm>/lost.jsonl (never replaced) and reruns the arm on the groups not yet complete and not lost (the frozen run.py cannot skip one
episode, so the rest of that group is not played for that arm). An arm is complete when every group that is not lost holds k episodes.
The analysis drops a group with a lost episode from every comparison that involves that arm (stats --drop-lost) and says so.
Run a list of arms one after another (ONE game process at a time) through drivers/mix_icm8_run.py. Resumable: an arm whose
episodes.jsonl already has groups x k rows is skipped; a partly played arm folder is renamed <arm>.cut-<HHMMSS> (never deleted) and rerun.
Writes <root>/DONE when every arm is complete, or <root>/FAILED on the first non zero exit. VOIDED (rc 6, the D82 heights guard of
mix_icm8_run.py failed): the arm folder is renamed <arm>.void-<HHMMSS> (never deleted) and the batch stops with FAILED.

  mix_icm8_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\irr_chung"
STATUS = r"D:\wt\core-reflex\pool-status\refill-irr_chung.txt"   # REFILL
WT = r"D:\wt\core-reflex-mix-irr_chung-8arms"   # REFILL: the original worktree (absolute)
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
env["CORE_GATE_TAG"] = "mix-irr_chung-8arms"
env.update(PYTHONPATH=";".join([ARCH, str(Path(WT) / "vendor_d25"), r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
LANE_LO, LANE_HI = 46080, 46100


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
    for _w in range(10 ** 6):          # this game's lane: wait while any TCP port of the lane listens (any job); never kill
        ns = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, creationflags=0x08000000).stdout
        busy = sorted({ln.split()[1] for ln in ns.splitlines() if len(ln.split()) >= 4 and ln.split()[0] == "TCP"
                       and ln.split()[1].rsplit(":", 1)[-1].isdigit() and LANE_LO <= int(ln.split()[1].rsplit(":", 1)[-1]) < LANE_HI
                       and ln.split()[3] == "LISTENING"})
        if not busy:
            break
        print(arm, "waiting for the lane:", busy[:8], time.strftime("%T"), flush=True)
        time.sleep(30)
    for _try in range(len(groups_all) + 1):
        rows_, lost_, todo_ = state()
        if not todo_:
            break
        cmd = [PY, "-B", str(Path(__file__).resolve().parent / "mix_icm8_rf_run.py"), "--mode", a.mode, "--arm", arm, "--root", str(root),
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
        if rc == 6:
            vd = root / f"{arm}.void-{time.strftime('%H%M%S')}"
            d.rename(vd)
            status(f"VOIDED | {root.name}/{arm} D82 heights guard failed; folder kept as {vd.name}; batch stopped")
            (root / "FAILED").write_text(f"{arm} VOIDED by the D82 heights guard (kept as {vd.name}) {time.strftime('%F %T')}\n")
            sys.exit(6)
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        sys.exit(rc)
    if state()[2]:
        (root / "FAILED").write_text(f"{arm} not complete after retries {time.strftime('%F %T')}\n")
        sys.exit(8)
    rc = subprocess.call([PY, "-B", str(Path(WT) / "drivers" / "arming_icm8.py"), str(d)], env=env)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} arming proof failed (see {arm}/arming.json) {time.strftime('%F %T')}\n")
        sys.exit(9)
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
