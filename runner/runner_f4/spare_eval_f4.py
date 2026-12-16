r"""Evaluator of the five games whose v3 set only added bugs that were already in the frozen build ("spare" games). Their confirmation used
refill/rl2_offline.py: the game's own evaluator loaded as a module and its own gate function run over every wanted bug. This is the same
reading for EVERY arm in the folder (rl2_offline.py reads four lone arms by name) and for exactly the bugs the registry row arms. The output
has the form of the other games' evaluators: eval-rows-refill.json, "arm|group|episode" -> passes, disc, viol.

  spare_eval_f4.py <game> <root> <mode>"""
import glob, json, re, runpy, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_f4 as C

game, root, mode = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
reg, _ = C.load_registry()
row = reg["games"][game]
ev = C.role(row, "evaluator")
rc = subprocess.call([C.PY, "-B", ev, str(root), *[x.replace("{mode}", mode) for x in row["eval_args"]]], cwd=str(Path(ev).parent), creationflags=C.NOWIN)      # the game's own evaluator: eval-rows.json
if rc:
    raise SystemExit(rc)
sys.path[0] = str(Path(ev).parent)
sys.argv = [ev, str(root), "clean"]
ns = runpy.run_path(ev, run_name="f4_spare")
from ufa.bugs.attribution import gate_and_fire
load_stream = ns.get("load_stream")
if load_stream is None:
    from ufa.bugs import load_stream
spec = ns.get("SPEC")
if not isinstance(spec, str):
    spec = str(Path(ns["BWT"]) / ns["SPEC_REL"]) if "BWT" in ns and "SPEC_REL" in ns else None
cat = ns.get("CAT")
aset = next((v for k, v in ns.items() if k in ("ASET", "aset") and hasattr(v, "causes")), None)
if aset is None:
    from ufa.bugs.spec import load_armed_set
    try:
        aset = load_armed_set(spec, catalogue=cat) if cat else load_armed_set(spec)
    except Exception as e:
        print("catalogue refusal, loading with check_catalogue=False:", type(e).__name__)
        aset = load_armed_set(spec, check_catalogue=False)
gf = ns.get("gf") or gate_and_fire
causes = {c.id: c for c in aset.causes if c.id in set(row["armed"])}
if set(causes) != set(row["armed"]):
    raise SystemExit(f"armed bugs unknown to the evaluator: {sorted(set(row['armed']) - set(causes))}")
own_raw = json.load(open(root / "eval-rows.json"))
own = {}
for r in (own_raw.values() if isinstance(own_raw, dict) else own_raw):
    own[(r["arm"], int(r["group"]), int(r.get("episode", r.get("ep", r.get("e", -1)))))] = {b: sorted(v or []) for b, v in (r.get("passes") or {}).items() if isinstance(v, list)}
out, bad, checked = {}, [], 0
for d in sorted(p for p in root.iterdir() if (p / "streams").is_dir() and "." not in p.name):
    for f in sorted(glob.glob(str(d / "streams" / "*.jsonl.gz")) or glob.glob(str(d / "streams" / "*.jsonl"))):
        m = re.search(r"_g(\d+)_e(\d+)", Path(f).name)
        if ".cut-" in f or not m:
            continue
        key = (d.name, int(m.group(1)), int(m.group(2)))
        s = load_stream(f)
        r = {"arm": key[0], "group": key[1], "ep": key[2], "passes": {}, "disc": {}, "viol": {}, "errors": []}
        for b, c in causes.items():
            try:
                x = gf(c, s, aset)
                r["passes"][b], r["disc"][b] = sorted(x["passes"]), sorted({y.step for y in x["discoveries"]})
                r["viol"][b] = len(x["placement_violations"])
            except Exception as e:
                r["errors"].append(f"{b}: {type(e).__name__}")
        for b, v in own.get(key, {}).items():
            if b in r["passes"]:
                checked += 1
                if r["passes"][b] != v:
                    bad.append(["|".join(map(str, key)), b])
        out["|".join(map(str, key))] = r
if bad or not checked or set(own) != {(r["arm"], r["group"], r["ep"]) for r in out.values()}:
    raise SystemExit(f"the gate reading differs from the game's own evaluator: {bad[:5]}, checked {checked}, own {len(own)}, here {len(out)}")
(root / "eval-rows-refill.json").write_text(json.dumps(out))
print(game, "episodes", len(out), "checked", checked, "equal to the game's own evaluator")
