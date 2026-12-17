r"""Reading for the record, asked for after the follow-up results were known: the five tests with openarena in, where handover_v3 is counted as it
stands at the crash. What it found counts (24 full episodes and the crashed one up to step 743), everything after the crash counts as not found
(the rest of 535688 e0, then 535688 e1, e2 and 535689, which were never played). Nothing in the run folders is changed: the arm is copied,
the crashed stream gets its plain name and one episodes.jsonl row in the copy, and the pinned evaluator scores the copy.

  crash_counted.py --work DIR --out DIR"""
import argparse, gzip, importlib.util, json, shutil, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "follow-up-handover-2026-12-17"))
import analyse_follow_up as P
A = P.A
G0, CRASH = "openarena", (535688, 0)
ap = argparse.ArgumentParser(); ap.add_argument("--work", required=True); ap.add_argument("--out", required=True); x = ap.parse_args()
W, OUT = Path(x.work), Path(x.out); OUT.mkdir(parents=True, exist_ok=True)
P.set_first(60080)
m = json.loads(P.STATE.read_text(encoding="utf-8"))["games"]
plan = json.loads(P.PLAN33.read_text(encoding="utf-8"))
reg = json.loads(Path(plan["registry"]).read_text(encoding="utf-8"))
main = json.loads((HERE.parent / "follow-up-handover-2026-12-17" / "results" / "results.json").read_text(encoding="utf-8"))
row0 = reg["games"][G0]
EV = Path(r"D:\wt\core-reflex-mix-openarena-8arms\drivers\mix_om8_eval_rn.py")
drop = next(Path(m[G0]["root"] + ".dropped").glob("handover_v3-*/handover_v3"))
src = W / "handover_v3"
if not src.exists():
    shutil.copytree(drop, src)
    c = next((src / "streams").glob(f"handover_v3_g{CRASH[0]}_e{CRASH[1]}.a0.jsonl.gz.crashed-1"))
    lines, data = [], gzip.open(c, "rt", encoding="utf-8")
    try:
        for ln in data: lines.append(json.loads(ln) and ln)
    except (EOFError, OSError, ValueError): pass
    name = c.name.replace(".crashed-1", "")
    with gzip.open(src / "streams" / name, "wt", encoding="utf-8") as f: f.writelines(lines)
    with open(src / "episodes.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"group": CRASH[0], "episode": CRASH[1], "stream": name, "steps": len(lines) - 2, "done_reason": "server crash", "copy_only": True}) + "\n")
r = subprocess.run([sys.executable, "-B", str(EV), str(W), "handover_v3"], cwd=EV.parent, capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-800:])
rows = json.loads((W / row0["eval_output"]).read_text(encoding="utf-8"))
heps, errs = {}, {}
for k, v in rows.items():
    arm, g, e = A.ep_of(k, v)
    if v.get("errors"): errs[k] = v["errors"]
    assert A.covered(v, row0["armed"]), k
    heps[(P.H, g, e)] = {"found": {b: min(s) for b, s in (v.get("disc") or {}).items() if s and b in row0["armed"]}, "passes": None, "steps": v.get("steps")}
if len(heps) != 25 or errs: A.refuse(f"{len(heps)} scored episodes, errors {errs}")
games = []
for g in A.GAMES:
    mine = g == G0
    if not mine and g not in main["analysed_games"]: continue
    root, row = Path(m[g]["root"] if mine else m[g]["final_root"]), reg["games"][g]
    unit = json.loads((root / "unit-f4.json").read_text(encoding="utf-8"))["unit"]
    fl = A.unit_file_list(root, row, unit, False, "armed") + [Path(plan["games"][g]["list"]), Path(plan["games"][g]["strict_list"])]
    inp, armed = A.Inputs({"files": {str(Path(p).resolve()): A.sha256_file(p) for p in fl}}), list(row["armed"])
    kept = [b for k in ("R", "P", "RP") for b in row["kept"][k]]
    ls = A.check_list(g, inp.json(plan["games"][g]["list"]), armed, kept)
    U = A.read_leg(inp, g, row, str(root), "armed", "final", armed, [])
    bad = {a: U["complete"].get(a, ["not played"]) for a in P.ARMS if not (mine and a == P.H) and U["complete"].get(a, ["not played"])}
    if bad or not U["row_ok"]: A.refuse(f"{g}: {bad}")
    eps = {k: v for k, v in U["eps"].items() if not (mine and k[0] == P.H)}
    if mine: eps.update(heps)
    games.append(A.Game(g, A.GAMES[g][1], ls, kept, armed, U["groups"], eps, P.ARMS))
res = A.run_family(games, P.PERM, P.BOOT, tests=P.TESTS)
oa = next(G for G in games if G.name == G0)
sh = {a: {K: P.mean_share(oa, a, K) for K in (*A.KINDS, A.ALL)} for a in P.ARMS}
cr = sorted(heps[(P.H, *CRASH)]["found"].items(), key=lambda z: z[1])
json.dump({"games": [G.name for G in games], "tests": res, "openarena_shares": sh, "crashed_episode": {"steps": heps[(P.H, *CRASH)]["steps"], "found": cr}},
          open(OUT / "CRASH-COUNTED.json", "w", encoding="utf-8"), indent=1, default=str)
f = A.fmt
L = ["# Follow-up with openarena counted up to the crash (for the record)", "",
     f"Computed after the follow-up results were known. {len(games)} games. In openarena handover_v3 has 24 full episodes and the crashed one up to step {heps[(P.H, *CRASH)]['steps']}. The rest of that episode and the five episodes that were never played count as nothing found.", "",
     "| test | b | bugs | n games | D | 95% CI | p | Holm adj p | shown |", "|---|---|---|---|---|---|---|---|---|"]
L += [f"| {v['question']} | {v['b']} | {v['kind']} | {v['n']} | {f(v['D'])} | [{f(v['ci95']['lo'])}, {f(v['ci95']['hi'])}] | {f(v['p'], 6)} | {f(v['holm']['p_adjusted'], 6)} | {'yes' if v['shown'] else 'no'} |" for v in res.values()]
L += ["", "openarena, mean share of bugs found per run", "", "| arm | plan | reflex | combined | all confirmed |", "|---|---|---|---|---|"]
L += [f"| {a} | {f(v['P'])} | {f(v['R'])} | {f(v['RP'])} | {f(v[A.ALL])} |" for a, v in sh.items()]
L += ["", f"Found in the crashed episode before the crash: {', '.join(f'{b} (step {s})' for b, s in cr) or 'none'}."]
(OUT / "CRASH-COUNTED.md").write_text("\n".join(L) + "\n", encoding="utf-8"); print("\n".join(L))
