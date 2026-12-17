"""Not planned, like pairs_check.py: the same comparison at equal play time on the 33 follow-up games, openarena from the repaired server (Addendum 3).
load, pairs and report are the unchanged functions of follow-up-handover-2026-12-17/pairs/pairs_check.py. Writes results/pairs-follow-up.json."""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; OLD = H.parent / "follow-up-handover-2026-12-17" / "pairs"
src = (OLD / "pairs_check.py").read_text(encoding="utf-8")
ns = {"__file__": str(OLD / "pairs_check.py"), "__name__": "pairs_check"}
exec(compile(src[:src.index("which = sys.argv[1]")], "pairs_check.py", "exec"), ns)          # everything but its own main part, which writes the old file
F, A = ns["F"], ns["A"]
import roots33
roots33.use_fixed_row(A)
m = roots33.roots(F, A)
if "--test32" in sys.argv:                                                                    # without openarena it must give the old file
    r = ns["report"](ns["load"](60080, {g: p for g, p in m.items() if g != "openarena"}, False), "test32", F.H)
    o = json.loads((OLD / "pairs-follow-up.json").read_text(encoding="utf-8")); o.pop("note")
    print("EQUAL TO THE OLD FILE", json.loads(json.dumps(r)) == o); raise SystemExit
gs = ns["load"](60080, m, False)
assert len(gs) == 33
(H / "results" / "pairs-follow-up.json").write_text(json.dumps({"note": "not planned, two sided p, no correction", **ns["report"](gs, "follow-up", F.H)}, indent=1), encoding="utf-8")
