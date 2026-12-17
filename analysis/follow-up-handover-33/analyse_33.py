r"""Addendum 3, points 5 to 7: the follow-up analysis again with openarena in, from its play on the repaired server. Everything is the unchanged
analyse_follow_up.py; only the folder and the registry row of openarena are those of the repaired server.
  analyse_33.py --out DIR"""
import argparse, json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; BASE = HERE.parent / "follow-up-handover-2026-12-17"
sys.path.insert(0, str(BASE))
import analyse_follow_up as P
A = P.A
assert A.sha256_file(BASE / "analyse_follow_up.py").startswith("8a598ac2"), "analysis script changed"
G = "openarena"
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); OUT = Path(ap.parse_args().out)
import roots33
roots33.use_fixed_row(A)
P.set_first(60080)
roots = roots33.roots(P, A)
left = {}
r33 = P.analyse(roots, OUT, False, left)
if left or len(r33["analysed_games"]) != 33: raise SystemExit(f"refused: {left}")
assert set(r33) == set(json.loads((BASE / "results" / "results.json").read_text(encoding="utf-8"))), "another structure than the 32 game file"
r32 = json.loads((BASE / "results" / "results.json").read_text(encoding="utf-8"))
wc = json.loads((BASE / "results" / "WORST-CASE.json").read_text(encoding="utf-8"))["tests"]
cc = json.loads((HERE / "results" / "CRASH-COUNTED.json").read_text(encoding="utf-8"))["tests"]
f = A.fmt; ci = lambda v: f"[{f(v['ci95']['lo'])}, {f(v['ci95']['hi'])}]"
cell = lambda v: f"{f(v['D'])} {ci(v)}, p {f(v['holm']['p_adjusted'], 6)}, {'shown' if v['shown'] else 'not shown'}"
L = ["# Follow-up run of handover_v3: 32 games (as planned) against 33 games (Addendum 3)", "", f"Made {time.strftime('%F %T')}. The 32 game reading is the planned one. The other columns were added after its results were known. In the 33 game reading one range check in a copy of the openarena server file differs from the shipped game, and all four arms of openarena come from the play on that server.", "",
     "Each cell: difference, 95 percent interval, p after Holm, verdict.", "",
     "| test | 32 games, planned | 33 games, openarena on the repaired server | 33, openarena counted up to the crash | 33, worst case (handover_v3 found nothing in openarena) |", "|---|---|---|---|---|"]
for t, v in r32["main"].items(): L.append(f"| {v['question']}: {v['a']} against {v['b']}, {v['kind']} | {cell(v)} | {cell(r33['main'][t])} | {cell(cc[t])} | {cell(wc[t])} |")
same = all(v["shown"] == r33["main"][t]["shown"] for t, v in r32["main"].items())
L += ["", f"Verdicts of 32 and 33 games are {'the same in all five tests' if same else 'NOT the same'}. Answers: {'the same' if r32['answers'] == r33['answers'] else 'NOT the same'}.", "", "## Other differences (intervals only)", "", "| a | b | bugs | 32 games | 33 games |", "|---|---|---|---|---|"]
for t, v in r32["descriptive"].items():
    w = r33["descriptive"][t]; L.append(f"| {v['a']} | {v['b']} | {v['kind']} | {f(v['D'])} {ci(v)} | {f(w['D'])} {ci(w)} |")
L += ["", "## Checks", "", "| check | test | 32 games | 33 games |", "|---|---|---|---|"]
for n, k in (("engine family as the unit", "family_as_unit"), ("strict kinds", "strict_kinds")):
    for t, v in r32[k].items():
        w = r33[k][t]; s = lambda z: f"{f(z['D'])} {ci(z)}, {'shown' if z['shown'] else 'not shown'}"; L.append(f"| {n} | {v['question']} | {s(v)} | {s(w)} |")
L += ["", "## Mean share of bugs found per run, all confirmed bugs", "", "| arm | 32 games | 33 games | openarena alone |", "|---|---|---|---|"]
for a in P.ARMS: L.append(f"| {a} | {f(r32['mean_shares'][a][A.ALL])} | {f(r33['mean_shares'][a][A.ALL])} | {f(r33['shares'][G][a][A.ALL])} |")
ahead = lambda r, o: [sum(1 for s in r["shares"].values() if (s[P.H][A.ALL] - s[o][A.ALL]) * k > 1e-9) for k in (1, -1)]
L += ["", "## Games where handover_v3 finds more or fewer of all confirmed bugs", "", "| against | 32 games, more / fewer | 33 games, more / fewer |", "|---|---|---|"]
L += [f"| {o} | {' / '.join(map(str, ahead(r32, o)))} | {' / '.join(map(str, ahead(r33, o)))} |" for o in (P.CO, P.RE, P.NO)]
s32 = {g: v for g, v in r32["shares"].items()}; assert all(r33["shares"][g] == v for g, v in s32.items()), "a share of the 32 games changed"
L += ["", "The shares of the 32 games are equal in both readings."]
(OUT / "COMPARE-32-33.md").write_text("\n".join(L) + "\n", encoding="utf-8"); print("\n".join(L[:14]))
