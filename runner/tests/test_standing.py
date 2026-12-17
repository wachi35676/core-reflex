r"""Offline test of the standing check on every registry row. A unit folder is copied from the game's recorded confirmation leg (as in
test_evaluators.py). 1 the real evaluator: the check must be silent. 2 and 3 the same evaluator with falsified gates (mutate_eval.py): the check
must fire for an act without a pass and for a pass without an act. Writes tests/standing-result.json.  test_standing.py [game ...]"""
import json, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.argv, todo = sys.argv[:1] + ["--none"], sys.argv[1:]
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "runner_f4"), str(R / "tests")]
import common_f4 as C, standing_f4 as S
REG = json.loads(C.REGISTRY.read_text())["games"]; OUTF = Path(__file__).with_name("standing-result.json")
src = (R / "tests/test_evaluators.py").read_text(encoding="utf-8").split("\ntodo = ")[0].replace('C.OUT / "eval-test"', 'C.OUT / "standing-test"')
src = src.split("    r = subprocess.run([C.PY")[0] + "    return root\n"
NS = {"__file__": str(R / "tests/test_evaluators.py"), "__name__": "x"}; exec(compile(src, "copy", "exec"), NS)


def run(g, root, how):
    row = REG[g]; ev = C.role(row, "evaluator")
    for p in [*root.glob("eval-rows*"), *root.glob("decode*"), *root.glob("eval-summary*"), *root.glob("refill-rows*")]: p.unlink()
    import os
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME", "NZ_SPEC") and not k.startswith("UFA_BUG")}; env.update(MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1", **row["eval_env"])
    if row["eval_kind"] == "spare": ev, args = str(C.HERE / "spare_eval_f4.py"), [g, str(root), "armed"]
    else: args = [str(root), *[x.replace("{mode}", "armed") for x in row["eval_args"]]]
    pre = [C.PY, "-B"] + ([str(R / "tests/mutate_eval.py"), how] if how else [])
    r = subprocess.run(pre + [ev, *args], capture_output=True, text=True, errors="replace", env=env, cwd=row["eval_cwd"] or str(Path(C.role(row, "evaluator")).parent), creationflags=C.NOWIN)
    m = re.findall(r"MUTATED (\d+)", r.stdout); out = {"rc": r.returncode, "mutated": int(m[-1]) if m else None}
    if not (root / row["eval_output"]).exists(): return {**out, "faults": None, "tail": (r.stdout + r.stderr)[-400:]}
    p = subprocess.run([C.PY, "-B", str(R / "tests/standing_one.py"), g, str(root)], capture_output=True, text=True, creationflags=C.NOWIN)
    if p.returncode: return {**out, "faults": None, "tail": p.stderr[-400:]}
    b = json.loads(p.stdout.splitlines()[-1]); return {**out, "faults": len(b[0]), "listed": len(b[1]), "first": b[0][:3]}


def one(g):
    try:
        root = NS["one"](g); x = {h or "real": run(g, root, h) for h in (None, "off", "silent")}
        x["pass"] = x["real"]["faults"] == 0 and x["real"]["listed"] == 0 and all(x[h]["faults"] for h in ("off", "silent"))
        shutil.rmtree(root, ignore_errors=True)
    except Exception as e: x = {"pass": False, "error": repr(e)[:300]}
    print("PASS" if x["pass"] else "FAIL", g, {k: (v.get("rc"), v.get("mutated"), v.get("faults")) if isinstance(v, dict) else v for k, v in x.items() if k != "pass"}, "" if x["pass"] else json.dumps(x)[:900], flush=True); return g, x


old = json.loads(OUTF.read_text()) if OUTF.exists() else {}
with ThreadPoolExecutor(5) as ex: old.update(dict(ex.map(one, todo or list(REG))))
OUTF.write_text(json.dumps(old, indent=1)); print(sum(v["pass"] for v in old.values()), "of", len(old), "pass")
