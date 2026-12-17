r"""Analysis of the follow-up run of handover_v3 (PLAN-FOLLOW-UP-HANDOVER-2026-12-17.md, section 7).

Every statistic, the reading of a unit and every completeness check come from the pinned analyse_full_runs.py 1.5, imported and unchanged on
disk. Rebound in memory here: the unit guard (groups B+60080..89, launch seed 10 x (B+60080) + 9, the four arms) and the closed ranges.

  analyse_follow_up.py --out DIR [--manifest state\manifest.json]   the follow-up run
  analyse_follow_up.py --validate --out DIR                         the same code on the first full runs, checked against their results.json"""
from __future__ import annotations

import argparse, importlib.util, json, statistics as st, sys, time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
BASE = Path(r"D:\wt\core-reflex\analysis\full-runs-2026-12-17")
PIN = "0061ebe39c3a463a233971323a73496616aa8ccdd2d0dcc49ade64b2b7b0c2b3"
PLAN33 = Path(r"D:\wt\core-reflex\analysis\full-runs-33-2026-12-17\ANALYSIS-PLAN-33.json")
PLAN33_SHA = "f6446c4a7a2c86d0e3400b33dfbd4764e150336be02b0b948044640dbc8dae87"
STATE = Path(r"D:\wt\core-reflex-runner-f4\follow-up-handover\state\manifest.json")
H, CO, RE, NO = "handover_v3", "coach5l_v3", "reflex_v3", "noisehandover_v3"
ARMS = [CO, RE, H, NO]
PERM, BOOT, PERM_D, BOOT_D = 20261801, 20261802, 20261803, 20261804

_s = importlib.util.spec_from_file_location("analyse_full_runs", BASE / "analyse_full_runs.py")
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)
if A.sha256_file(BASE / "analyse_full_runs.py") != PIN or A.sha256_file(PLAN33) != PLAN33_SHA:
    raise SystemExit("refused: a pinned file differs")
ALL = A.ALL
# id, question, a, b, kind, shift: T1 to T5 are the registered family (Holm over five)
TESTS = [("T1", "F1", H, CO, ALL, False), ("T2", "F2", H, RE, ALL, False), ("T3", "F3", H, CO, "RP", False), ("T4", "F4", H, RE, "RP", False),
         ("T5", "F5", H, NO, "RP", False)]
# reported with intervals, outside the family, no verdict
DESC = [("D1", H, CO, "P"), ("D2", H, CO, "R"), ("D3", H, RE, "P"), ("D4", H, RE, "R"), ("D5", H, NO, ALL), ("D6", H, NO, "P"), ("D7", H, NO, "R"),
        ("D8", CO, RE, ALL), ("D9", CO, RE, "P"), ("D10", CO, RE, "R"), ("D11", CO, RE, "RP")]


def set_first(first: int) -> None:
    def guard_unit(unit, game, base, mode, leg):
        g = sorted(int(x) for x in unit["groups"])
        if unit.get("game") != game or g != list(range(base + first, base + first + 10)) or int(unit["launch"]) != 10 * (base + first) + 9:
            A.refuse(f"{game}: unit record names other groups or another launch seed")
        if int(unit.get("k", -1)) != 3 or int(unit.get("steps", -1)) != 1000 or unit.get("mode") != "armed":
            A.refuse(f"{game}: k, steps or mode differ")
        return g
    A.guard_unit = guard_unit
    A.never_ranges = lambda b: [range(b + 70, b + 100), range(b + 30070, b + 30100), range(b + 60070, b + first), range(b + first + 10, b + 60094)]


def mean_share(G, arm, K):
    s = G.run_shares(arm, G.kind_list(K))
    return float(np.mean(s)) if s else None


def analyse(roots: dict, out: Path, validate: bool, left: dict) -> dict:
    plan = json.loads(PLAN33.read_text(encoding="utf-8"))
    reg = json.loads(Path(plan["registry"]).read_text(encoding="utf-8"))
    for p, h in (plan.get("pins") or {}).items():
        if A.sha256_file(p) != h:
            A.refuse(f"pinned input {p} differs")
    files = {}
    for g, root in roots.items():
        row = reg["games"][g]
        unit = json.loads((root / "unit-f4.json").read_text(encoding="utf-8"))["unit"]
        fl = A.unit_file_list(root, row, unit, True, "armed") + [Path(plan["games"][g][k]) for k in ("list", "strict_list")]
        for p in fl:
            files[str(Path(p).resolve())] = A.sha256_file(p)
    out.mkdir(parents=True, exist_ok=True)
    (out / "MANIFEST.json").write_text(json.dumps({"made": time.strftime("%F %T"), "roots": {g: str(r) for g, r in roots.items()}, "files": files}, indent=1), encoding="utf-8")
    inp, notes, games, fair, kd, steps = A.Inputs({"files": files}), [], [], {}, {}, {}
    for g, root in roots.items():
        block, family, base = A.GAMES[g]
        row = reg["games"][g]
        armed = list(row["armed"])
        kept = [b for k in ("R", "P", "RP") for b in row["kept"][k]]
        ls = A.check_list(g, inp.json(plan["games"][g]["list"]), armed, kept)
        strict = A.check_list(g, inp.json(plan["games"][g]["strict_list"]), armed, kept)
        U = A.read_leg(inp, g, row, str(root), "armed", "final", armed, notes)
        why = list(U["unit_why"]) + ([] if U["row_ok"] else ["another registry row"])
        bad = {a: U["complete"].get(a, ["arm not played"]) for a in ARMS if U["complete"].get(a, ["arm not played"])}
        if why or bad:
            left[g] = f"{why} {bad}"
            continue
        games.append(A.Game(g, family, ls, kept, armed, U["groups"], U["eps"], ARMS, U["second"], strict))
        m, n = (A.read_fairness(inp, str(root), x, U["groups"]) for x in (H, NO))
        fair[g] = {"mix": m, "control": n, "accept": A.k8_accept(m, n)} if m and n else None
        kd[g] = {}
        for a in ARMS:
            ep = U["arm_info"][a]["episodes"].values()
            kd[g][a] = [st.mean(x["kills"] for x in ep), st.mean(x["deaths"] for x in ep)] if all("kills" in x and "deaths" in x for x in ep) else None
            steps.setdefault(g, {})[a] = st.mean(x["steps"] for x in ep)
    main = A.run_family(games, PERM, BOOT, tests=TESTS)
    desc = {t: A.comparison(games, a, b, K, False, [PERM_D, i], [BOOT_D, i]) for i, (t, a, b, K) in enumerate(DESC, 1)}
    fam = A.run_family(games, PERM, BOOT, unit="family", use_holm=False, tests=TESTS)
    sec = A.run_family(games, PERM, BOOT, variant="strict", tests=TESTS)
    shares = {G.name: {a: {K: mean_share(G, a, K) for K in (*A.KINDS, ALL)} for a in ARMS} for G in games}
    avg = {a: {K: float(np.mean([s[a][K] for s in shares.values() if s[a][K] is not None])) for K in (*A.KINDS, ALL)} for a in ARMS}
    only = {}
    for G in games:
        conf = set(G.lists["confirmed"])
        f = {a: set().union(*(G.run_found(a, r) for r in G.groups)) & conf for a in ARMS}
        rp = set(G.lists["RP"])
        only[G.name] = {"confirmed": len(conf), "found_in_any_run": {a: len(v) for a, v in f.items()}, "handover_only_vs_both_parts": len(f[H] - f[CO] - f[RE]),
                        "of_these_combined": len((f[H] - f[CO] - f[RE]) & rp), "parts_only_vs_handover": len((f[CO] | f[RE]) - f[H])}
    s = {k: v["shown"] for k, v in main.items()}
    ans = {"handover_v3 finds more of all confirmed bugs than each part alone (F1 and F2)": "yes" if s["T1"] and s["T2"] else "no",
           "handover_v3 finds more combined bugs than each part alone (F3 and F4)": "yes" if s["T3"] and s["T4"] else "no",
           "handover_v3 finds more combined bugs than its noise control (F5)": "yes" if s["T5"] else "no"}
    res = {"DATA": "VALIDATION ON THE FIRST FULL RUNS, NOT A RESULT" if validate else "FOLLOW-UP RUN (groups B+60080..89)", "made": time.strftime("%F %T"),
           "script_sha256": A.sha256_file(__file__), "analysed_games": [G.name for G in games], "games_left": left, "main": main, "answers": ans,
           "descriptive": desc, "family_as_unit": fam, "strict_kinds": sec, "mean_shares": avg, "shares": shares, "found_only": only, "fairness": fair,
           "kills_deaths": kd, "mean_steps": steps, "notes": notes}
    (out / "results.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    (out / "TABLES.md").write_text(tables(res), encoding="utf-8")
    return res


def tables(r: dict) -> str:
    f = A.fmt
    ci = lambda x: f"[{f(x['ci95']['lo'])}, {f(x['ci95']['hi'])}]"
    L = ["# Follow-up run of handover_v3, tables", "", f"**{r['DATA']}**", "", f"Made {r['made']}, script sha256 {r['script_sha256']}.", "",
         f"Analysed games ({len(r['analysed_games'])}): {', '.join(r['analysed_games'])}.", "", f"Games that left: {json.dumps(r['games_left']) if r['games_left'] else 'none'}.", "",
         "## Registered tests (one sided, Holm over the five)", "", "| test | a | b | bugs | n games | D | 95% CI | p | Holm adj p | shown |", "|---|---|---|---|---|---|---|---|---|---|"]
    for t, x in r["main"].items():
        L.append(f"| {x['question']} | {x['a']} | {x['b']} | {x['kind']} | {x['n']} | {f(x['D'])} | {ci(x)} | {f(x['p'], 6)} | {f(x['holm']['p_adjusted'], 6)} | {'yes' if x['shown'] else 'no'} |")
    L += ["", "## Answers", ""] + [f"- {k}: **{v}**" for k, v in r["answers"].items()]
    L += ["", "## Other differences (intervals only, no test verdict)", "", "| a | b | bugs | n games | D | 95% CI |", "|---|---|---|---|---|---|"]
    L += [f"| {x['a']} | {x['b']} | {x['kind']} | {x['n']} | {f(x['D'])} | {ci(x)} |" for x in r["descriptive"].values()]
    for name, k in (("Engine family as the unit (unadjusted)", "family_as_unit"), ("Strict kinds (own Holm family)", "strict_kinds")):
        L += ["", f"## Check: {name}", "", "| test | n | D | 95% CI | p | shown |", "|---|---|---|---|---|---|"]
        L += [f"| {x['question']} | {x['n']} | {f(x['D'])} | {ci(x)} | {f(x['p'], 6)} | {'yes' if x['shown'] else 'no'} |" for x in r[k].values()]
    L += ["", "## Mean share of bugs found per run, mean over games", "", "| arm | plan | reflex | combined | all confirmed |", "|---|---|---|---|---|"]
    L += [f"| {a} | {f(v['P'])} | {f(v['R'])} | {f(v['RP'])} | {f(v[ALL])} |" for a, v in r["mean_shares"].items()]
    L += ["", "## Per game, share of all confirmed bugs", "", "| game | " + " | ".join(ARMS) + " |", "|---|---|---|---|---|"]
    L += [f"| {g} | " + " | ".join(f(v[a][ALL]) for a in ARMS) + " |" for g, v in r["shares"].items()]
    o = r["found_only"].values()
    L += ["", "## Found in any of the ten runs", "", f"- bugs handover_v3 found and neither part found: {sum(x['handover_only_vs_both_parts'] for x in o)} (combined: {sum(x['of_these_combined'] for x in o)})",
          f"- bugs a part found and handover_v3 did not: {sum(x['parts_only_vs_handover'] for x in o)}", f"- of confirmed bugs: {sum(x['confirmed'] for x in o)}"]
    ok = [g for g, x in r["fairness"].items() if x and x["accept"]["ok"]]
    L += ["", f"Noise control inside the likeness bounds in {len(ok)} of {len(r['fairness'])} games (description only).", "", f"**{r['DATA']}**", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--manifest", default=str(STATE))
    ap.add_argument("--validate", action="store_true")
    x = ap.parse_args(argv)
    out, left = Path(x.out), {}
    if x.validate:
        set_first(60070)
        plan = json.loads(PLAN33.read_text(encoding="utf-8"))
        roots = {g: Path(v["armed_root"]) for g, v in plan["games"].items() if g != "irr_chung"}
    else:
        set_first(60080)
        m = json.loads(Path(x.manifest).read_text(encoding="utf-8"))["games"]
        open_ = [g for g in A.GAMES if m.get(g, {}).get("status") not in ("DONE", "FAILED")]
        if open_:
            A.refuse(f"not finished: {open_}")
        left = {g: f"run failed: {m[g].get('why')}" for g in A.GAMES if m[g]["status"] == "FAILED"}
        roots = {g: Path(m[g]["final_root"]) for g in A.GAMES if m[g]["status"] == "DONE"}
    r = analyse(roots, out, x.validate, left)
    for t in ("main", "descriptive"):
        for k, v in r[t].items():
            print(k, v["a"], v["b"], v["kind"], "n", v["n"], "D", A.fmt(v["D"]), "p", A.fmt(v["p"], 6), "shown" if v.get("shown") else "")
    if x.validate:
        first = json.loads((BASE / "results" / "results.json").read_text(encoding="utf-8"))["descriptive"]["8_handover_mixes"][H]
        u = json.loads((BASE / "results" / "results.json").read_text(encoding="utf-8"))["descriptive"]["1_over_time"]
        pairs = {"T4": r["main"]["T3"], "T5": r["main"]["T4"], "T10": r["main"]["T5"], "T6": r["descriptive"]["D3"], "T7": r["descriptive"]["D1"],
                 "T8": r["descriptive"]["D2"], "T9": r["descriptive"]["D4"]}
        ok = [abs(first[k]["D"] - v["D"]) < 1e-12 for k, v in pairs.items()]
        ok += [abs(r["main"][t]["D"] - st.mean(v[H]["all"]["1000"] - v[b]["all"]["1000"] for v in u.values())) < 1e-9 for t, b in (("T1", CO), ("T2", RE))]
        print("VALIDATION", "PASS" if all(ok) and len(r["analysed_games"]) == 32 else "FAIL", len(ok), "differences equal,", len(r["analysed_games"]), "games")
        return 0 if all(ok) else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
