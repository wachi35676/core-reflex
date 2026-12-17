"""Extra description of the first runs and the follow-up runs. The list is in ITEMS.txt, written before this program was run.
Reads the saved records only, plays no game, changes no planned result. Usage: python checks.py [--games33]
--games33 adds the replayed OpenArena (Addendum 3 of the follow-up plan) and writes checks-33.json."""
import argparse, gzip, importlib.util, json, statistics as st, sys
from collections import Counter
from pathlib import Path
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
AN = HERE.parent
FU = AN / "follow-up-handover-2026-12-17"


def module(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


F = module("fu", FU / "analyse_follow_up.py")
A = F.A
KINDS = (*A.KINDS, A.ALL)
DRAWS = 100_000                 # the planned tests use 1,000,000, these checks are lighter
PLAN = json.loads(F.PLAN33.read_text(encoding="utf-8"))
REG = json.loads(Path(PLAN["registry"]).read_text(encoding="utf-8"))
NAMES = {"coach5l_v3": "coach", "reflex_v3": "reflex policy", "random": "random player", "split_v3": "division of labour", "noisesplit_v3": "noise control, division",
         "handover_v3": "fight handover", "noisehandover_v3": "noise control, fight", "handover8_v3": "guarded handover", "noisehandover8_v3": "noise control, guarded"}


def load(first, roots):
    """The same reader and the same completeness checks as the pinned analysis, without the fairness pass over the large stream files."""
    F.set_first(first)
    games = []
    for g, root in roots.items():
        row = REG["games"][g]
        unit = json.loads((root / "unit-f4.json").read_text(encoding="utf-8"))["unit"]
        files = A.unit_file_list(root, row, unit, False, "armed") + [Path(PLAN["games"][g][k]) for k in ("list", "strict_list")]
        inp = A.Inputs({"files": {str(p.resolve()): A.sha256_file(p) for p in files}})
        kept = [b for k in ("R", "P", "RP") for b in row["kept"][k]]
        ls = A.check_list(g, inp.json(PLAN["games"][g]["list"]), list(row["armed"]), kept)
        U = A.read_leg(inp, g, row, str(root), "armed", "final", list(row["armed"]), [])
        arms = [a for a in U["arms"] if not U["complete"][a]]
        G = A.Game(g, A.GAMES[g][1], ls, kept, row["armed"], U["groups"], U["eps"], arms, U["second"])
        G.root = root
        games.append(G)
    return games


def per_game(games, a, b, K):
    return np.array([np.mean(np.subtract(G.run_shares(a, G.kind_list(K)), G.run_shares(b, G.kind_list(K)))) for G in games])


def size(x):
    d = abs(x - 0.5) + 1e-9      # the limits belong to the larger size, also after rounding
    return "negligible" if d < 0.06 else "small" if d < 0.14 else "medium" if d < 0.21 else "large"


def effect(d, a12):
    d = np.asarray(d)
    ahead = Counter(size(x) + (" for" if x > 0.5 else " against") if size(x) != "negligible" else "negligible" for x in a12)
    return {"n": len(d), "mean": float(d.mean()), "sd": float(d.std(ddof=1)), "mean_over_sd": float(d.mean() / d.std(ddof=1)),
            "ahead": int((d > 1e-12).sum()), "behind": int((d < -1e-12).sum()), "equal": int((abs(d) <= 1e-12).sum()),
            "A12_median": float(np.median(a12)), "A12_mean": float(np.mean(a12)), "A12_sizes": dict(ahead)}


def holm_of(diffs, seed):
    p = {t: A.signflip_p(d, draws=DRAWS, seed=[seed, i])["p"] for i, (t, d) in enumerate(diffs.items())}
    h = A.holm(p)
    return {t: {"D": float(np.mean(diffs[t])), "p": p[t], "holm_p": h[t]["p_adjusted"], "shown": h[t]["rejected"]} for t in diffs}


def own(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(x).get("ow") for x in f if x.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--games33", action="store_true")
    w = ap.parse_args().games33
    if w:
        sys.path.insert(0, str(AN / "follow-up-handover-33-2026-12-18"))
        import roots33
        roots33.use_fixed_row(A)
        roots = roots33.roots(F, A)
    else:
        m = json.loads(Path(F.STATE).read_text(encoding="utf-8"))["games"]
        roots = {g: Path(m[g]["final_root"]) for g in A.GAMES if m[g]["status"] == "DONE"}
    fo = load(60080, roots)
    fi = load(60070, {g: Path(v["armed_root"]) for g, v in PLAN["games"].items()})
    R1 = json.loads((AN / "full-runs-33-2026-12-17" / "results.json").read_text(encoding="utf-8"))
    R2 = json.loads((FU / "results" / "results.json").read_text(encoding="utf-8"))
    Fd = {q: per_game(fo, a, b, K) for _, q, a, b, K, _s in F.TESTS}
    # guards: the planned numbers must come out again before anything else is printed
    for i, q in enumerate(Fd, 1):
        u = R2["main"][f"T{i}"]["units"]
        for G, d in zip(fo, Fd[q]):
            assert G.name not in u or abs(u[G.name] - d) < 1e-12, (q, G.name)
        assert w or (len(u) == len(fo) and abs(R2["main"][f"T{i}"]["D"] - Fd[q].mean()) < 1e-12)
    for t, x in R1["main"].items():
        assert abs(x["D"] - per_game(fi, x["a"], x["b"], x["kind"]).mean()) < 1e-12, t
    out = {"label": "not planned, made after the results were known, description only", "follow_up_games": len(fo), "first_run_games": len(fi), "guards": "passed"}

    # 1 effect size
    e = {}
    for t, x in R1["main"].items():
        pg = R1["descriptive"]["9_10_per_game_and_family"]["per_game"][t]
        e[t] = {"a": NAMES[x["a"]], "b": NAMES[x["b"]], "kind": x["kind"], **effect(list(x["units"].values()), [pg[g]["A12"] for g in x["units"]])}
    for _, q, a, b, K, _s in F.TESTS:
        a12 = [A.a12(G.run_shares(a, G.kind_list(K)), G.run_shares(b, G.kind_list(K))) for G in fo]
        e[q] = {"a": NAMES[a], "b": NAMES[b], "kind": K, **effect(Fd[q], a12)}
    out["1_effect_size"] = e

    # 2 variation between runs
    v = {}
    for stage, games in (("first", fi), ("follow_up", fo)):
        v[stage] = {}
        for a in NAMES:
            if any(a not in G.arms for G in games):
                continue
            v[stage][NAMES[a]] = {}
            for K in KINDS:
                s = np.array([G.run_shares(a, G.kind_list(K)) for G in games])
                r = s.mean(axis=0)
                v[stage][NAMES[a]][K] = {"mean": float(s.mean()), "sd_between_runs_in_a_game": float(s.std(axis=1, ddof=1).mean()), "run_mean_min": float(r.min()), "run_mean_max": float(r.max()),
                                         "sd_of_run_means": float(r.std(ddof=1))}
    v["follow_up_mean_difference_per_run"] = {}
    for _, q, a, b, K, _s in F.TESTS:
        r = np.mean([np.subtract(G.run_shares(a, G.kind_list(K)), G.run_shares(b, G.kind_list(K))) for G in fo], axis=0)
        v["follow_up_mean_difference_per_run"][q] = {"runs_above_zero": int((r > 0).sum()), "of": len(r), "min": float(r.min()), "max": float(r.max())}
    out["2_variation_between_runs"] = v

    # 3 time to find
    def first_find(G, a, g):
        t, done = {}, 0
        for k in range(3):
            x = G.eps[(a, g, k)]
            for b, s in x["found"].items():
                if s is not None:
                    t.setdefault(b, done + s)
            done += 1000
        return t
    tt = {}
    for a in F.ARMS:
        tt[NAMES[a]] = {}
        for K in KINDS:
            c = {s: float(np.mean([np.mean(G.run_shares(a, G.kind_list(K), by_step=s)) for G in fo])) for s in (250, 500, 750, 1000)}
            m3 = float(np.mean([np.mean([min(first_find(G, a, g).get(b, 3000), 3000) for g in G.groups for b in G.kind_list(K)]) for G in fo]))
            tt[NAMES[a]][K] = {"share_by_step": c, "mean_steps_to_find_missing_is_3000": m3, "seconds": m3 / 7.5}
    tt["differences"] = {q: {s: float(np.mean([np.mean(np.subtract(G.run_shares(F.H, G.kind_list(A.ALL), by_step=s), G.run_shares(b, G.kind_list(A.ALL), by_step=s))) for G in fo]))
                             for s in (250, 500, 750, 1000)} for q, b in (("F1", F.CO), ("F2", F.RE))}
    tt["finds_without_a_step"] = sum(s is None for G in fo for x in G.eps.values() for s in x["found"].values())
    out["3_time_to_find"] = tt

    # 4 leaving games out
    lo = {"one_game": {}, "one_family": {}}
    for G in fo:
        k = np.array([H is not G for H in fo])
        lo["one_game"][G.name] = holm_of({q: d[k] for q, d in Fd.items()}, 20261870)
    for fam in sorted({G.family for G in fo}):
        k = np.array([H.family != fam for H in fo])
        lo["one_family"][fam] = {"games_left": int(k.sum()), **holm_of({q: d[k] for q, d in Fd.items()}, 20261871)}
    s = {}
    for part, x in lo.items():
        s[part] = {q: {"D_min": min(r[q]["D"] for r in x.values()), "without": min(x, key=lambda n: x[n][q]["D"]), "D_max": max(r[q]["D"] for r in x.values()),
                       "largest_holm_p": max(r[q]["holm_p"] for r in x.values()), "shown_in": sum(r[q]["shown"] for r in x.values()), "of": len(x),
                       "not_shown_without": [n for n, r in x.items() if not r[q]["shown"]]} for q in Fd}
    first = {}
    for t, x in R1["main"].items():
        d = np.array(list(x["units"].values()))
        j = (d.sum() - d) / (len(d) - 1)
        first[t] = {"D": x["D"], "D_min": float(j.min()), "without_min": list(x["units"])[int(j.argmin())], "D_max": float(j.max()), "without_max": list(x["units"])[int(j.argmax())]}
    out["4_leaving_out"] = {"follow_up": s, "first_runs_one_game": first}

    # 5 number of runs
    hf = {}
    for name, ix in (("first_five", slice(0, 5)), ("last_five", slice(5, 10))):
        hf[name] = holm_of({q: np.array([np.mean(np.subtract(G.run_shares(a, G.kind_list(K))[ix], G.run_shares(b, G.kind_list(K))[ix])) for G in fo]) for _, q, a, b, K, _s in F.TESTS}, 20261872)
    out["5_number_of_runs"] = hf

    # 6 part in control at the first find of a bug in a run
    pc = {}
    for a in (F.H, F.NO):
        per = {K: [] for K in KINDS}
        raw, near, steps, bad, early = {K: Counter() for K in KINDS}, Counter(), [], 0, {K: Counter() for K in KINDS}
        for G in fo:
            rec = {(g, k): own(G.root / a / "core" / f"{a}_g{g}_e{k}.jsonl.gz") for g in G.groups for k in range(3)}
            alive = [o for r in rec.values() for o in r if o in ("coach", "reflex")]
            steps.append(sum(o == "reflex" for o in alive) / len(alive))
            kind = {b: K for K in A.KINDS for b in G.kind_list(K)}
            conf, loc = set(G.kind_list(A.ALL)), {K: Counter() for K in KINDS}
            for g in G.groups:
                seen = set()
                for k in range(3):
                    for b, s in G.eps[(a, g, k)]["found"].items():
                        if b not in conf or b in seen or s is None:
                            continue
                        seen.add(b)
                        r = rec[(g, k)]
                        if not 1 <= s <= len(r):
                            bad += 1
                            continue
                        o = "reflex" if r[s - 1] == "reflex" else "coach"
                        o2 = "reflex" if r[max(0, s - 2)] == "reflex" else "coach"     # one step earlier, for watchers that report a step late
                        near["same part over the 8 steps before"] += len({x == "reflex" for x in r[max(0, s - 8):s]}) == 1
                        near["finds"] += 1
                        for K in {kind.get(b), A.ALL} - {None}:
                            loc[K][o] += 1
                            raw[K][o] += 1
                            early[K][o2] += 1
            for K in KINDS:
                if sum(loc[K].values()):
                    per[K].append(loc[K]["reflex"] / sum(loc[K].values()))
        pc[NAMES[a]] = {"share_of_living_steps_reflex_side": float(np.mean(steps)), "finds_outside_the_record": bad, **near,
                        "finds": {K: dict(raw[K]) for K in KINDS}, "finds_one_step_earlier": {K: dict(early[K]) for K in KINDS}, "share_of_finds_reflex_side_mean_over_games": {K: float(np.mean(x)) for K, x in per.items()}, "games": {K: len(x) for K, x in per.items()}}
    pc["note"] = "core row s-1 is control step s. In the noise control the reflex side is the random actions. The part in control at the find is not proof that it alone met the trigger."
    out["6_part_in_control"] = pc

    # 7 one rule for both mixes
    r7 = {"division_of_labour_by_the_follow_up_rule": {}, "fight_handover_by_the_six_test_rule": {}}
    for q, b in (("more than the coach", F.CO), ("more than the reflex policy", F.RE)):
        for stage, K in (("all", A.ALL), ("RP", "RP")):
            d = per_game(fi, "split_v3", b, K)
            ci = A.bootstrap_ci(d, [20261873, 1])
            r7["division_of_labour_by_the_follow_up_rule"][f"{q}, {stage}"] = {"D": float(d.mean()), "ci95": [ci["lo"], ci["hi"]], "p": A.signflip_p(d, draws=DRAWS, seed=[20261873, 2])["p"]}
    six = (("T4", F.CO, "RP", 0), ("T5", F.RE, "RP", 0), ("T6", F.RE, "P", 0), ("T7", F.CO, "P", .1), ("T8", F.CO, "R", 0), ("T9", F.RE, "R", .1))
    for stage, games in (("first_runs", fi), ("follow_up", fo)):
        z = {}
        for t, b, K, mar in six:
            d = per_game(games, F.H, b, K)
            ci = A.bootstrap_ci(d, [20261874, 1])
            z[t] = {"against": NAMES[b], "kind": K, "margin": mar, "D": float(d.mean()), "ci95": [ci["lo"], ci["hi"]], "p": A.signflip_p(d + mar, draws=DRAWS, seed=[20261874, 2])["p"]}
        h = A.holm({t: x["p"] for t, x in z.items()})
        for t, x in z.items():
            x["holm_p"] = h[t]["p_adjusted"]
            x["shown"] = bool(h[t]["rejected"] and (x["margin"] == 0 or x["ci95"][0] > -x["margin"]))
            x["contradicted"] = bool(x["ci95"][1] < -x["margin"])
        r7["fight_handover_by_the_six_test_rule"][stage] = z
    out["7_one_rule_for_both"] = r7
    name = HERE / ("checks-33.json" if w else "checks.json")
    name.write_text(json.dumps(out, indent=1), encoding="utf-8")
    say = {"P": "Plan", "R": "Reflex", "RP": "Combined", A.ALL: "All bugs"}
    num = lambda x, p: (f"{x:.{p}f}" if x >= 0 else f"$-${-x:.{p}f}")
    rows = [f"{t} & {say[x['kind']]} & {x['a'][0].upper() + x['a'][1:]} & {x['b'][0].upper() + x['b'][1:]} & {num(100 * x['mean'], 1)} & {num(x['mean_over_sd'], 2)} & {x['A12_median']:.2f} & "
            f"{x['A12_sizes'].get('large for', 0)} & {x['A12_sizes'].get('large against', 0)} \\\\" for t, x in e.items()]
    (HERE / name.name.replace(".json", "-effect-table.tex")).write_text("\n".join(rows[:10] + ["\\hline"] + rows[10:]) + "\n", encoding="utf-8")
    print("written", name)


if __name__ == "__main__":
    main()
