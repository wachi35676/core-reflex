"""Not planned, made 2026-12-18 after the results: the fight handover mix against its two parts played in separate runs, with the same number of
episodes. Same method as pooled_lone_pair of analyse_full_runs.py: runs in pairs, the mix over both runs of a pair against one run of the coach
joined with one run of the reflex policy (mean of both crossings). On the follow-up runs and on the first runs (33 games)."""
import importlib.util, json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parents[1]
s = importlib.util.spec_from_file_location("fu", H / "analyse_follow_up.py"); F = importlib.util.module_from_spec(s); sys.modules["fu"] = F; s.loader.exec_module(F)
A = F.A

import tempfile
def load(first, roots, validate):
    got = []; init = A.Game.__init__
    def keep(self, *a, **k): init(self, *a, **k); got.append(self)
    A.Game.__init__ = keep; F.set_first(first)
    try:
        with tempfile.TemporaryDirectory() as t: F.analyse(roots, Path(t), validate, {})
    finally: A.Game.__init__ = init
    return got
def pairs(G, K, mix):
    bugs, gs, v = set(G.kind_list(K)), G.groups, []
    if not bugs: return None
    f = lambda arm, *g: len(set().union(*(G.run_found(a, x) for a, x in zip(arm, g))) & bugs) / len(bugs)
    for i in range(len(gs) // 2):
        x, y = gs[2 * i], gs[2 * i + 1]
        v.append((f((mix, mix), x, y), (f((F.CO, F.RE), x, y) + f((F.CO, F.RE), y, x)) / 2, f((F.CO, F.CO), x, y), f((F.RE, F.RE), x, y)))
    return np.mean(v, axis=0)
def report(games, name, mix):
    r = {}; rng = np.random.default_rng(20261805)
    for K in (*A.KINDS, A.ALL):
        m = {G.name: pairs(G, K, mix) for G in games}; m = {g: x for g, x in m.items() if x is not None}
        M = np.array(list(m.values())); d = M[:, 0] - M[:, 1]; n = len(d)
        b = d[rng.integers(0, n, (10000, n))].mean(1); s = np.abs((rng.choice([-1, 1], (200000, n)) * d).mean(1))
        r[K] = {"games": n, "mix": M[:, 0].mean(), "two_parts": M[:, 1].mean(), "coach_twice": M[:, 2].mean(), "reflex_twice": M[:, 3].mean(), "D": d.mean(),
                "ci95": [float(np.quantile(b, .025)), float(np.quantile(b, .975))], "p_two_sided": float((1 + (s >= abs(d.mean()) - 1e-12).sum()) / 200001),
                "more": int((d > 1e-9).sum()), "fewer": int((d < -1e-9).sum()), "units": {g: float(x[0] - x[1]) for g, x in m.items()}}
        print(name, mix, K, {k: (round(float(v), 3) if isinstance(v, float) else v) for k, v in r[K].items() if k != "units"})
    return r
which = sys.argv[1]
if which == "follow-up":
    m = json.loads(Path(F.STATE).read_text(encoding="utf-8"))["games"]
    gs = load(60080, {g: Path(m[g]["final_root"]) for g in A.GAMES if m[g]["status"] == "DONE"}, False)
else:
    plan = json.loads(F.PLAN33.read_text(encoding="utf-8"))
    gs = load(60070, {g: Path(v["armed_root"]) for g, v in plan["games"].items()}, True)
Path(__file__).with_name(f"pairs-{which}.json").write_text(json.dumps({"note": "not planned, two sided p, no correction", **report(gs, which, F.H)}, indent=1), encoding="utf-8")
