r"""What does a run driver receive at the moment it starts to play, under each code state of the runner? Offline, no game starts.
Each code state is taken from git into a temporary folder. The unit's real arguments go through its run_f4.py, the game's batch and its inner_f4.py; only the
call mod.main(argv) is replaced by writing down everything handed over: environment, arguments, search path, working folder, the driver file and its hash,
every setting the runner changes in it, and the arm modules on disk. Compared after replacing the temporary folder names.
  test_boundary.py <commit> <commit> ... -- <game> ...        the last commit is the reference; "." is this folder. Writes tests/boundary-result.json"""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "runner_f4")); import common_f4 as C
i = sys.argv.index("--"); VER, GAMES = sys.argv[1:i], sys.argv[i + 1:]; GIT = r"D:\wt\core-reflex-runner-f4"; T = Path(tempfile.mkdtemp(prefix="f4bound_")); MODES = ("clean", "disarmed", "armed")
DUMP = r"""
import hashlib, json, os, sys
from pathlib import Path
def dump(mod, argv, root, arm):
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    own = {k: repr(v) for k, v in sorted(vars(mod).items()) if not k.startswith("__") and isinstance(v, (str, int, float, bool, tuple, list, dict, set, frozenset, Path, type(None)))}
    (root / f"GIVEN-{arm}.json").write_text(json.dumps({"env": dict(sorted(os.environ.items())), "argv": argv, "sys_argv": sys.argv, "path": sys.path, "cwd": os.getcwd(), "driver": mod.__file__, "driver_sha": sha(mod.__file__),
        "settings": own, "arm_files": {p.name: hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in sorted((Path(mod.MIX_WT) / "mixlab").glob("*.py"))}, "modules": sorted(m for m in sys.modules if not m.startswith("_"))}))
    os._exit(77)
"""


def ed(f, a, b): t = f.read_text(encoding="utf-8"); assert t.count(a) == 1, (f, a); f.write_text(t.replace(a, b), encoding="utf-8")


dirs = {}
for n, v in enumerate(VER):
    d = T / f"v{n}"; dirs[v] = d
    if v == ".": shutil.copytree(R, d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    else:
        d.mkdir(); z = T / f"v{n}.zip"; subprocess.run(["git", "-C", GIT, "-c", "core.autocrlf=false", "archive", "-o", str(z), v], check=True); shutil.unpack_archive(z, d)
    ed(d / "runner_f4/common_f4.py", f'OUT = Path(r"{C.OUT}")', f'OUT = Path(r"{d / "out"}")'); (d / "runner_f4/given.py").write_text(DUMP)
    ed(d / "runner_f4/inner_f4.py", "rc = mod.main(argv)", "rc = __import__('given').dump(mod, argv, root, arm)")


def norm(x, d):
    s = json.dumps(x, sort_keys=True)
    for p in (str(d), str(d).replace("\\", "/")):
        for q in (json.dumps(p)[1:-1], json.dumps(json.dumps(p)[1:-1])[1:-1], p): s = re.sub(re.escape(q), "<RUNNER>", s, flags=re.I)
    return json.loads(s)


res = {}; bad = 0
for g in GAMES:
    S = json.loads((R / "DEV-SEEDS-F4.json").read_text())[g]; carry = json.loads(C.REGISTRY.read_text())["games"][g]["coach7"]["carry"]
    for m in MODES:
        grp, l = S["armed" if m == "armed" else "proof"]; given = {}
        for v in VER:
            d = dirs[v]; root = d / "out/dev" / g / m; arms = [a for a in C.ARMS if a != "coach7_v3" or carry]
            for arm in ("split_v3", "reflex_v3"):
                r = subprocess.run([C.PY, "-B", str(d / "runner_f4/run_f4.py"), "--game", g, "--mode", m, "--arms", ",".join([arm, *[a for a in arms if a != arm]]), "--groups", str(grp), "--k", "3", "--launch-seed", str(l), "--root", str(root)],
                                   capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, creationflags=C.NOWIN); f = root / f"GIVEN-{arm}.json"
                given[v, arm] = norm(json.loads(f.read_text()), d) if f.exists() else {"missing": (r.stdout + r.stderr)[-600:]}
                shutil.rmtree(root, ignore_errors=True)
        for v in VER[:-1]:
            for arm in ("split_v3", "reflex_v3"):
                a, b = given[v, arm], given[VER[-1], arm]; diff = []
                if "missing" in a or "missing" in b:
                    bad += 1; res[f"{g}|{m}|{arm}|{v}"] = ["no capture"]; print("NONE", g, m, arm, v, (a.get("missing") or b.get("missing"))[-500:], flush=True); continue
                for k in sorted(set(a) | set(b)):
                    if isinstance(a.get(k), dict) and isinstance(b.get(k), dict): diff += [[f"{k}.{q}", str(a[k].get(q))[:120], str(b[k].get(q))[:120]] for q in sorted(set(a[k]) | set(b[k])) if a[k].get(q) != b[k].get(q)]
                    elif a.get(k) != b.get(k): diff.append([k, str(a.get(k))[:200] if k != "modules" else sorted(set(a[k]) - set(b[k])), str(b.get(k))[:200] if k != "modules" else sorted(set(b[k]) - set(a[k]))])
                res[f"{g}|{m}|{arm}|{v}"] = diff; real = [x for x in diff if x[0] != "settings.DRIVER_VERSION" and not (x[0] == "modules" and set(x[1]) | set(x[2]) <= {"infra_f4", "uuid", "ast"})]; bad += bool(real)
                print("SAME" if not real else "DIFF", g, m, arm, v, "to", VER[-1], [x[0] for x in diff], real[:3] if real else "", flush=True)
shutil.rmtree(T, ignore_errors=True); Path(__file__).with_name("boundary-result.json").write_text(json.dumps({"at": time.strftime("%F %T"), "states": VER, "differences": res}, indent=0)); print(f"{len(res) - bad} of {len(res)} comparisons show no difference that reaches the play"); sys.exit(bool(bad))
