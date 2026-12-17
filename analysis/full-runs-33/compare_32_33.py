"""Side by side of the registered 32 game reading and the 33 game reading of Amendment 2. Reads the two results.json files and the two kd.json files."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
A = json.loads((H.parent / "full-runs-2026-12-17/results/results.json").read_text(encoding="utf-8"))
B = json.loads((H / "results.json").read_text(encoding="utf-8"))
ka, kb = (json.loads(p.read_text(encoding="utf-8")) for p in (H.parent / "full-runs-2026-12-17/descriptive/kd.json", H / "kd.json"))
f = lambda x, n=3: "" if x is None else f"{x:.{n}f}"
ci = lambda r: f"[{f(r['ci95']['lo'])}, {f(r['ci95']['hi'])}]"
v = lambda r: "shown" if r["shown"] else "contradicted" if r["contradicted"] else "not shown"
L = ["# 32 games against 33 games", "", "Amendment 2 (`AMENDMENT-IRR-CHUNG-2026-12-17.md`): irr_chung is in with its one crashed episode played again. The 32 game reading is the registered result under the rules as first written, the 33 game reading stands beside it.", "",
     f"33 games analysed: {len(B['analysed_games'])}, left: {B['games_left'] or 'none'}.", "",
     "| test | a | b | bugs | n 32 | D 32 | 95% CI 32 | verdict 32 | n 33 | D 33 | 95% CI 33 | p 33 | Holm p 33 | verdict 33 | changed |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for t in A["main"]:
    a, b = A["main"][t], B["main"][t]
    L.append(f"| {t} | {a['a']} | {a['b']} | {a['kind']}{' (margin 0.10)' if a['shifted'] else ''} | {a['n']} | {f(a['D'])} | {ci(a)} | {v(a)} | {b['n']} | {f(b['D'])} | {ci(b)} | {f(b['p'], 6)} | {f(b['holm']['p_adjusted'], 6)} | {v(b)} | {'YES' if v(a) != v(b) else 'no'} |")
L += ["", "| question | 32 games | 33 games |", "|---|---|---|"] + [f"| {q} | {A['answers'][q]['answer']} | {B['answers'][q]['answer']} |" for q in A["answers"]]
L += ["", "## irr_chung alone (difference of mean run shares)", ""] + [f"- {t}: {f(B['main'][t]['per_game']['irr_chung']['d'])}" for t in B["main"] if "irr_chung" in B["main"][t]["per_game"]]
def mean(R):
    u = R["descriptive"]["1_over_time"]
    arms = sorted({a for x in u.values() for a in x})
    return {a: {K: (lambda z: sum(z) / len(z))([x[a][K]["1000"] for x in u.values() if a in x and K in x[a]]) for K in ("P", "R", "RP", "all")} for a in arms}
ma, mb = mean(A), mean(B)
L += ["", "## Mean share of bugs found per run, mean over games (32 / 33)", "", "| arm | plan | reflex | combined | all confirmed |", "|---|---|---|---|---|"]
L += [f"| {a} | " + " | ".join(f"{f(ma[a][K])} / {f(mb[a][K])}" for K in ("P", "R", "RP", "all")) + " |" for a in sorted(mb, key=lambda a: -mb[a]["all"])]
L += ["", "## handover mixes (descriptive there, 32 / 33)", "", "| mix | as test | b | bugs | D 32 | 95% CI 32 | D 33 | 95% CI 33 |", "|---|---|---|---|---|---|---|---|"]
for m in ("handover_v3", "handover8_v3"):
    for t, a in A["descriptive"]["8_handover_mixes"][m].items():
        b = B["descriptive"]["8_handover_mixes"][m][t]
        L.append(f"| {m} | {t} | {a['b']} | {a['kind']} | {f(a['D'])} | {ci(a)} | {f(b['D'])} | {ci(b)} |")
L += ["", "## Kills and deaths (kd.py, 32 / 33)", "", f"Games used {ka['games_used']} / {kb['games_used']}.", "", "| arm | kills | deaths | K/D |", "|---|---|---|---|"]
L += [f"| {a} | {x['kills']} / {kb['agents'][a]['kills']} | {x['deaths']} / {kb['agents'][a]['deaths']} | {x['kd']} / {kb['agents'][a]['kd']} |" for a, x in ka["agents"].items()]
L += ["", "## Checks of the readings", "", "| reading | " + " | ".join(A["main"]) + " |", "|---|" + "---|" * len(A["main"])]
for n, k in (("engine family as unit", "repeat_engine_family"), ("strict kinds", "repeat_second_reading")):
    for nm, R in (("32", A), ("33", B)):
        L.append(f"| {n}, {nm} | " + " | ".join((v(R[k][t]) if t in R[k] else "") for t in A["main"]) + " |")
(H / "COMPARISON-32-33.md").write_text("\n".join(L) + "\n", encoding="utf-8")
