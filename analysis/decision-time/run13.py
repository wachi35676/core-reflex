"""Addendum runner, same as run_all.py except: games and agents from jobs13.py, no proxy rows, and LOW priority (IDLE_PRIORITY_CLASS, 0x40)
as asked on 2026-12-16 because up to 8 games play on this PC.
    python run13.py exact|timing <output folder> [--control] [--workers n, exact only]
--control: the two control games of the earlier 20 (jobs13.CONTROL) instead of the 13 new ones."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import jobs as J
import jobs13 as J13
HERE = Path(__file__).resolve().parent
PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
CPU = 10
LOW = 0x40
mode, out = sys.argv[1], Path(sys.argv[2]).resolve()
workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 1
games = J13.CONTROL if "--control" in sys.argv else J13.GAMES
assert mode in ("exact", "timing") and (mode == "exact" or workers == 1)
out.mkdir(parents=True, exist_ok=True)


def todo():
    for n, g in enumerate(games):
        k = n % len(J13.ARMS)
        for a in J13.ARMS[k:] + J13.ARMS[:k]:               # the order of the agents rotates, as in run_all.py
            j = J.make(g, a)
            if j:
                yield f"{g}--{a}", j


def run(x):
    name, j = x
    if (out / f"{name}.json").exists():
        return
    j.update(passes=4 if mode == "timing" else 1, timing=mode == "timing", layer=j["own"], cpu=CPU if mode == "timing" else None, out=str(out / name))
    f = out / f"{name}.job"
    f.write_text(json.dumps(j), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("UFA_") and k not in ("PYTHONHOME", "CORE_TEST_RUN")}
    env.update(PYTHONPATH=J.pythonpath(j["game"]), PYTHONDONTWRITEBYTECODE="1")
    t = time.time()
    r = subprocess.run([PY, "-B", str(HERE / "worker.py"), str(f)], env=env, cwd=str(out), capture_output=True, text=True, creationflags=LOW)
    f.unlink()
    line = (r.stdout.strip().splitlines() or ["-"])[-1] if r.returncode == 0 else "FAIL " + r.stderr[-600:]
    with open(out / "run.log", "a", encoding="utf-8") as fo:
        fo.write(f"{time.strftime('%F %T')} {time.time() - t:.0f}s {name}: {line}\n")


with ThreadPoolExecutor(workers) as ex:
    list(ex.map(run, todo()))
(out / "DONE").write_text(time.strftime("%F %T"))
