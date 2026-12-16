"""Run the jobs one after another.   python run_all.py exact|timing <output folder> [--workers n, exact only]
exact: one pass, no clock, every action compared.  timing: pass 0 (warm up, kept apart) and 3 measured passes, one process at a time, one core."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import jobs as J
HERE = Path(__file__).resolve().parent
PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
CPU = 10
mode, out = sys.argv[1], Path(sys.argv[2]).resolve()
workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 1
assert mode in ("exact", "timing") and (mode == "exact" or workers == 1)
out.mkdir(parents=True, exist_ok=True)


def todo():
    for n, g in enumerate(J.GAMES):
        k = n % len(J.ARMS)
        for a in J.ARMS[k:] + J.ARMS[:k]:                   # the order of the agents rotates, so a load swing does not always hit the same one
            j = J.make(g, a)
            if j:
                yield f"{g}--{a}", j
        if mode == "timing":                                # split_v3 on the coach's recordings: not its own observations, kept apart, never pooled
            p = J.make(g, "coach5l_v3")
            p.update(arm="split_v3", rec_arm="coach5l_v3", own=False)
            yield f"{g}--proxy-split_v3", p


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
    r = subprocess.run([PY, "-B", str(HERE / "worker.py"), str(f)], env=env, cwd=str(out), capture_output=True, text=True, creationflags=0x20)   # normal priority
    f.unlink()
    line = (r.stdout.strip().splitlines() or ["-"])[-1] if r.returncode == 0 else "FAIL " + r.stderr[-600:]
    with open(out / "run.log", "a", encoding="utf-8") as fo:
        fo.write(f"{time.strftime('%F %T')} {time.time() - t:.0f}s {name}: {line}\n")


with ThreadPoolExecutor(workers) as ex:
    list(ex.map(run, todo()))
(out / "DONE").write_text(time.strftime("%F %T"))
