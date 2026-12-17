r"""Runner F4 registry tool: run ONE existing batch file dry, with every process start replaced, and record what it would have started.

  capture_batch.py <batch.py> <mode> <arm> [extra batch arguments]      prints one JSON line

No game, WSL or PowerShell process starts: subprocess.run/call/Popen/check_output are replaced, time.sleep returns at once, and every write
outside a temporary folder is dropped. The result is the batch's own command line, working folder, environment (only what differs from this
process), busy checks (the question it asks before a launch) and arming proof command. The registry is filled from this, so nothing is
retyped by hand."""
import builtins, json, os, runpy, subprocess, sys, tempfile, time
from pathlib import Path

batch, mode, arm, extra = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
tmp = tempfile.mkdtemp(prefix="f4cap_")
base = dict(os.environ)
calls, runs, dropped = [], [], []


def s(c):
    return [str(x) for x in c] if isinstance(c, (list, tuple)) else str(c)


def call(cmd, **k):
    e = k.get("env")
    calls.append({"cmd": s(cmd), "cwd": str(k.get("cwd")) if k.get("cwd") else None,
                  "env_set": {a: b for a, b in (e or {}).items() if base.get(a) != b}, "env_gone": sorted(set(base) - set(e)) if e is not None else []})
    if "--arm" in calls[-1]["cmd"]:                                  # make the batch believe the arm was played, so it goes on to its arming proof
        d = Path(tmp) / arm
        d.mkdir(exist_ok=True)
        (d / "episodes.jsonl").write_text("".join(json.dumps({"group": 111111, "episode": i, "arm": arm}) + "\n" for i in range(3)))
        (d / "arm.json").write_text(json.dumps({"episodes": 3, "mode": mode, "arm": arm, "launches": [{"ok": True}]}))
    return 0


def run(cmd, **k):
    runs.append({"cmd": s(cmd), "timeout": k.get("timeout")})
    return subprocess.CompletedProcess(cmd, 1, "" if (k.get("text") or k.get("encoding")) else b"", "" if k.get("text") else b"")


subprocess.call, subprocess.run, subprocess.check_output = call, run, (lambda c, **k: run(c, **k).stdout)
subprocess.Popen = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("Popen refused in the capture"))
time.sleep = lambda x: None
_open = builtins.open
import io


def inside(p):
    try:
        return str(Path(str(p)).resolve()).lower().startswith(str(Path(tmp).resolve()).lower())
    except Exception:
        return False


def safe_open(f, m="r", *a, **k):
    if any(c in m for c in "wax+") and not isinstance(f, int) and not inside(f):
        dropped.append(str(f))
        return io.BytesIO() if "b" in m else io.StringIO()
    return _open(f, m, *a, **k)


builtins.open = safe_open
io_open = io.open
io.open = safe_open
_pout = builtins.print
builtins.print = lambda *a, **k: None
sys.argv = [batch, "--root", tmp, "--mode", mode, "--arms", arm, "--groups", "111111", "--k", "3", "--launch-seed", "999999", *extra]
sys.path.insert(0, str(Path(batch).parent))
err = None
try:
    runpy.run_path(batch, run_name="__main__")
except SystemExit as e:
    err = None if e.code in (0, None) else f"exit {e.code}"
except BaseException as e:
    err = f"{type(e).__name__}: {e}"
builtins.print = _pout
import shutil
shutil.rmtree(tmp, ignore_errors=True)
txt = json.dumps({"batch": batch, "mode": mode, "arm": arm, "tmp": tmp, "calls": calls, "runs": runs, "dropped": sorted(set(dropped)), "error": err})
_pout(txt)
