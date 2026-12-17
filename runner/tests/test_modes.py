r"""Every row, every mode, every arm it carries, through the real batch and the real run driver, up to the launch gate and not one step further.
A temporary copy of the runner gets a stop shim in front of inner_f4.py: the shared launch gate's acquire(), launch_f.make_env() and every
process start that is not git or a read only question to WSL end the process and write REACHED. So a driver that refuses a mode, an arm, a
group or the armed list is found here, without a game. Nothing is launched; the output folder is deleted.

  test_modes.py [game ...] [--arms a,b]      writes tests/modes-result.json"""
import json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "runner_f4"))
import common_f4 as C
SHIM = r'''
import importlib.machinery, json, os, re, runpy, subprocess, sys
from pathlib import Path
A = sys.argv; ROOT = Path(A[A.index("--root") + 1]); ARM = A[A.index("--arm") + 1]
def stop(why):
    (ROOT / f"REACHED-{ARM}").write_text(str(why)[:400]); os._exit(77)
_x = importlib.machinery.SourceFileLoader.exec_module
def ex(self, m):
    _x(self, m); n = Path(self.path).name
    if n.startswith("launch_gate") and hasattr(m, "acquire"): m.acquire = lambda *a, **k: stop("launch gate")
    if n == "launch_f.py" and hasattr(m, "make_env"): m.make_env = lambda *a, **k: stop("launch_f.make_env")
importlib.machinery.SourceFileLoader.exec_module = ex
_p = subprocess.Popen.__init__
def po(self, args, *a, **k):
    c = [str(x) for x in args] if isinstance(args, (list, tuple)) else [str(args)]; n = Path(c[0]).name.lower(); t = " ".join(c[1:])
    ok = n in ("git", "git.exe", "tasklist", "tasklist.exe") or (n in ("wsl", "wsl.exe") and re.search(r"sha256sum|\bps\b|pgrep|readlink|\bstat\b|\bcat\b|\bls\b|\btest\b|\bfind\b|\bss\b|md5sum|python3 .*hash|free", t) and not re.search(r"Xvfb|nohup|setsid|\bkill|\brm\b", t))
    if not ok: stop("process start " + " ".join(c)[:300])
    return _p(self, args, *a, **k)
subprocess.Popen.__init__ = po
H = str(Path(__file__).with_name("inner_real.py")); sys.argv[0] = H; sys.path.insert(0, str(Path(H).parent))
runpy.run_path(H, run_name="__main__")
'''
G = json.loads(C.REGISTRY.read_text())["games"]; args = sys.argv[1:]
only = args[args.index("--arms") + 1].split(",") if "--arms" in args else None
if only: del args[args.index("--arms"):args.index("--arms") + 2]
d = Path(tempfile.mkdtemp(prefix="f4modes_")) / "r"; shutil.copytree(R, d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
(d / "runner_f4/inner_f4.py").rename(d / "runner_f4/inner_real.py"); (d / "runner_f4/inner_f4.py").write_text(SHIM)
(d / "DEV-SEEDS-F4.json").write_text(json.dumps({g: {"groups": [[v["base"] + 90037] * 2], "ledger": "mode test, nothing is played"} for g, v in G.items()}))
subprocess.run([C.PY, "-B", str(d / "tools/pin_registry.py"), "--reason", "test"], check=True, capture_output=True)


def one(x):
    g, m, a = x; s = G[g]["base"] + 90037; root = C.OUT / "dev" / g / f"mode-test-{m}-{a}"; shutil.rmtree(root, ignore_errors=True)
    try:
        r = subprocess.run([C.PY, "-B", str(d / "runner_f4/run_f4.py"), "--game", g, "--mode", m, "--arms", a, "--groups", str(s), "--k", "3", "--launch-seed", str(s * 10 + 9), "--root", str(root)],
                           capture_output=True, text=True, stdin=subprocess.DEVNULL, creationflags=C.NOWIN, timeout=400)
        tail = (r.stdout + r.stderr).strip()[-300:]
    except subprocess.TimeoutExpired:
        tail = "timeout"
    f = root / f"REACHED-{a}"; ok = f.exists(); why = f.read_text() if ok else tail + " || " + "".join(p.read_text(errors="replace")[-700:] for p in root.glob("*.out"))
    shutil.rmtree(root, ignore_errors=True)
    if not ok: print("BAD", g, m, a, why[-600:], flush=True)
    return f"{g}|{m}|{a}", {"ok": ok, "stopped_at": why}


todo = [(g, m, a) for g in (args or G) for m in ("clean", "disarmed", "armed") for a in C.ARMS if (a != "coach7_v3" or G[g]["coach7"]["carry"]) and (not only or a in only)]
with ThreadPoolExecutor(int(os.environ.get("F4_WORKERS", "2"))) as ex: res = dict(ex.map(one, todo))
shutil.rmtree(d.parent, ignore_errors=True); good = sum(x["ok"] for x in res.values())
Path(__file__).with_name("modes-result.json").write_text(json.dumps({"at": time.strftime("%F %T"), "reached_the_launch": good, "of": len(res), "games": len({k.split('|')[0] for k in res}), "cases": res}, indent=0))
print(f"{good} of {len(res)} mode and arm combinations reach the launch"); sys.exit(good != len(res))
