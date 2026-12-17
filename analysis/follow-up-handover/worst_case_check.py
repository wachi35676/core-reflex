r"""Addendum 1 of PLAN-FOLLOW-UP-HANDOVER-2026-12-17.md: the five tests again with the games whose handover_v3 arm alone did not finish, where
handover_v3 counts as having found no bug there. Run after analyse_follow_up.py and after evaluate_f4.py of those units.
  worst_case_check.py --results DIR --games openarena[,..]"""
import argparse, importlib.util, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse_follow_up as P
A = P.A
ap = argparse.ArgumentParser(); ap.add_argument("--results", required=True); ap.add_argument("--games", required=True); x = ap.parse_args()
R = Path(x.results)
P.set_first(60080)
m = json.loads(P.STATE.read_text(encoding="utf-8"))["games"]
main = json.loads((R / "results.json").read_text(encoding="utf-8"))
plan = json.loads(P.PLAN33.read_text(encoding="utf-8"))
reg = json.loads(Path(plan["registry"]).read_text(encoding="utf-8"))
games, files = [], {}
for g in A.GAMES:
    worst = g in x.games.split(",")
    if not worst and g not in main["analysed_games"]:
        continue
    root = Path(m[g]["root"] if worst else m[g]["final_root"])
    row = reg["games"][g]
    unit = json.loads((root / "unit-f4.json").read_text(encoding="utf-8"))["unit"]
    fl = A.unit_file_list(root, row, unit, False, "armed") + [Path(plan["games"][g]["list"]), Path(plan["games"][g]["strict_list"])]
    f = {str(Path(p).resolve()): A.sha256_file(p) for p in fl}
    files.update(f)
    inp, armed = A.Inputs({"files": f}), list(row["armed"])
    kept = [b for k in ("R", "P", "RP") for b in row["kept"][k]]
    ls = A.check_list(g, inp.json(plan["games"][g]["list"]), armed, kept)
    U = A.read_leg(inp, g, row, str(root), "armed", "final", armed, [])
    need = [a for a in P.ARMS if not (worst and a == P.H)]
    bad = {a: U["complete"].get(a, ["not played"]) for a in need if U["complete"].get(a, ["not played"])}
    if bad or not U["row_ok"]:
        A.refuse(f"{g}: {bad}")
    eps = {k: v for k, v in U["eps"].items() if not (worst and k[0] == P.H)}
    if worst:
        eps.update({(P.H, r, e): {"found": {}, "passes": None, "steps": None} for r in U["groups"] for e in range(3)})
    games.append(A.Game(g, A.GAMES[g][1], ls, kept, armed, U["groups"], eps, P.ARMS))
r = A.run_family(games, P.PERM, P.BOOT, tests=P.TESTS)
out = {"games": [G.name for G in games], "worst_case_games": x.games.split(","), "tests": r}
(R / "WORST-CASE.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
L = ["# Worst case check (Addendum 1)", "", f"{len(games)} games. In {x.games} handover_v3 counts as having found nothing, because its arm did not finish.", "",
     "| test | b | bugs | n games | D | 95% CI | p | Holm adj p | shown |", "|---|---|---|---|---|---|---|---|---|"]
L += [f"| {v['question']} | {v['b']} | {v['kind']} | {v['n']} | {A.fmt(v['D'])} | [{A.fmt(v['ci95']['lo'])}, {A.fmt(v['ci95']['hi'])}] | {A.fmt(v['p'], 6)} | {A.fmt(v['holm']['p_adjusted'], 6)} | {'yes' if v['shown'] else 'no'} |" for v in r.values()]
(R / "WORST-CASE.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
