r"""EIGHT ARM check on ballpoint_breach freeze5 (2026-12-10). PORT of drivers/mix_bbf5_batch.py (not edited). Runs a list of arms one after
another (ONE game process of this check at a time) through drivers/mix_bb8_run.py. Differences from mix_bbf5_batch.py, all of them:
  * --mode armed|disarmed|clean in place of --armed / --patched-disarmed;
  * mixlab from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve on PYTHONPATH IN PLACE OF this worktree (this worktree's
    own older mixlab folder must never load; the driver asserts it), PYTHONDONTWRITEBYTECODE=1 and python -B;
  * disk floors of D87 for mix checks: D: at least 12 GB and C: at least 8 GB free before every arm, else FAILED (stop and report);
  * lane wait: before every arm, wait while ANY process listens on TCP 45200..45220 (this game's CORE lane, PORTS-LEDGER-CORE.md); it
    never kills anything; it only waits;
  * this check's profile folder (OUT_BASE\build) is cleaned after every arm; CORE_GATE_TAG mix-ballpoint_breach-8arms.
Unchanged: resumable by the proven cut rule (an arm with groups x k rows is skipped; a partly played arm is RESUMED on the same seeds,
partial files of a missing episode renamed .cut-HHMMSS first, kept and never read); after every arm the arming rows are checked (one ok
row per launch of arm.json, 60 ids seen when armed and 0 otherwise), else FAILED. Writes <root>/DONE when every arm is complete, or
<root>/FAILED on the first non zero exit.

  mix_bb8_batch.py --root <dir> --mode armed|disarmed|clean --arms a,b,c --groups g1,g2 --k 3 --launch-seed N [--steps 1000]
"""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
ARCH = r"D:\wt\core-verify-arch\ballpoint_breach"
MIX_WT = r"D:\wt\core-reflex-mix-improve"
DRIVER = str(Path(__file__).resolve().parent / "mix_bb8_rf_run.py")
BUILD = Path(r"D:\fps-slr\core-mix-2026-12-06\ballpoint_breach\8arms-2026-12-10\build")
LANE = range(45200, 45221)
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
env["CORE_GATE_TAG"] = "mix-ballpoint_breach-8arms"
env.update(PYTHONPATH=";".join([ARCH, MIX_WT, r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"]), PYTHONUNBUFFERED="1",
           MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1")
want = len(a.groups.split(",")) * a.k
(root / "batch.json").write_text(json.dumps({**vars(a), "at": time.strftime("%F %T"), "pid": os.getpid()}, indent=1))


def lane_listeners():
    out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, creationflags=0x08000000).stdout
    hits = []
    for ln in out.splitlines():
        p = ln.split()
        if len(p) >= 5 and p[3] == "LISTENING":
            m = re.search(r":(\d+)$", p[1])
            if m and int(m.group(1)) in LANE:
                hits.append(f"{p[1]} pid {p[4]}")
    return hits


def _ok(x):
    try:
        json.loads(x); return True
    except ValueError:
        return False


for arm in a.arms.split(","):
    d = root / arm
    ep = d / "episodes.jsonl"
    lines = [x for x in ep.read_text(encoding="utf-8").splitlines() if x.strip()] if ep.exists() else []
    n = sum(1 for x in lines if _ok(x))
    if n >= want:
        print(arm, "complete", n, flush=True)
        continue
    if d.exists() and any(d.iterdir()):
        # CUT RULE (unchanged): a partly played arm is RESUMED, never restarted; only missing (group, episode) pairs are played, same seeds.
        done = {(r["group"], r["episode"]) for r in map(json.loads, [x for x in lines if _ok(x)])}
        if len(lines) != n:
            ep.rename(ep.with_name(f"episodes.jsonl.cut-{time.strftime('%H%M%S')}"))
            ep.write_text("".join(x + "\n" for x in lines if _ok(x)), encoding="utf-8")
        tag = time.strftime('%H%M%S')
        for sub in ("streams", "actions", "core"):
            for f in (d / sub).glob("*") if (d / sub).exists() else []:
                m = re.search(r"_g(\d+)_e(\d+)", f.name)
                if m and (int(m.group(1)), int(m.group(2))) not in done and ".cut-" not in f.name:
                    f.rename(f.with_name(f.name + f".cut-{tag}"))
        print(arm, "resume", n, "of", want, flush=True)
    freeD = shutil.disk_usage("D:\\").free / 2**30
    freeC = shutil.disk_usage("C:\\").free / 2**30
    if freeD < 12 or freeC < 8:
        (root / "FAILED").write_text(f"{arm} not started: D: free {freeD:.1f} GB (floor 12), C: free {freeC:.1f} GB (floor 8) {time.strftime('%F %T')}\n")
        sys.exit(9)
    for _w in range(10 ** 6):
        h = lane_listeners()
        if not h:
            break
        print(arm, "waiting: listeners on TCP 45200..45220:", "; ".join(h)[:300], time.strftime("%T"), flush=True)
        time.sleep(30)
    cmd = [PY, "-B", DRIVER, "--mode", a.mode, "--arm", arm, "--root", str(root), "--groups", a.groups, "--k", str(a.k),
           "--steps", str(a.steps), "--launch-seed", str(a.launch_seed)] + (["--supplementary"] if arm == "random" else [])
    print(arm, "start", time.strftime("%T"), f"D: {freeD:.1f} GB C: {freeC:.1f} GB", flush=True)
    with open(root / f"{arm}.out", "ab") as fo:
        rc = subprocess.call(cmd, cwd=ARCH, env=env, stdout=fo, stderr=subprocess.STDOUT)
    print(arm, "rc", rc, time.strftime("%T"), flush=True)
    for prof in BUILD.glob("R52200-edge-profile-*"):
        shutil.rmtree(prof, ignore_errors=True)
        print("profile removed", prof.name, "exists" if prof.exists() else "gone", flush=True)
    if rc != 0:
        (root / "FAILED").write_text(f"{arm} rc {rc} {time.strftime('%F %T')}\n")
        sys.exit(rc)
    rows = [json.loads(x) for x in (d / "arming.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] if (d / "arming.jsonl").exists() else []
    nl = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches") or [])
    wantn = 64 if a.mode == "armed" else 0   # REFILL COPY (D170): 60 frozen + candidates
    ok = bool(rows) and all(r.get("ok") and r.get("n_seen") == wantn and r.get("want_n") == wantn and r.get("mode") == a.mode for r in rows) and len(rows) == nl
    (d / "arming.json").write_text(json.dumps({"arm": arm, "mode": a.mode, "launches": nl, "arming_rows": len(rows), "want_n": wantn, "ok": ok}, indent=1))
    print(arm, "arming", "ok" if ok else "FAILED", len(rows), "rows", nl, "launches", flush=True)
    if not ok:
        (root / "FAILED").write_text(f"{arm} arming proof failed {time.strftime('%F %T')}\n")
        sys.exit(9)
(root / "DONE").write_text(time.strftime("%F %T") + "\n")
