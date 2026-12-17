"""Kills, deaths and kill to death ratio per agent over the analysed games (descriptive, not a registered test).

Reads every armed arm's episodes.jsonl of the full runs (fields kills, deaths), keeps the last record of each
(group, episode), averages per game and arm, then averages over games with equal weight.
K/D of an agent = mean kills over games / mean deaths over games. Per game K/D = mean kills / mean deaths of that game.
Games where kills or deaths are zero in every episode of every agent are flagged and left out.
"""
import json, os, statistics as st, sys
ROOT = r"D:\fps-slr\core-mix-2026-12-06\runner-f4-2026-12-16\full"
RES = r"D:\wt\core-reflex\analysis\full-runs-33-2026-12-17\results.json"
ARMS = ["coach5l_v3", "reflex_v3", "random", "split_v3", "noisesplit_v3", "handover_v3", "noisehandover_v3", "handover8_v3", "noisehandover8_v3", "coach7_v3"]
games = json.load(open(RES, encoding="utf8"))["analysed_games"]
per = {}
flags = []
for g in games:
    per[g] = {}
    for a in ARMS:
        p = os.path.join(ROOT, g, "armed-spliced" if g == "irr_chung" else "armed", a, "episodes.jsonl")
        if not os.path.exists(p):
            continue
        recs = {}
        for ln in open(p, encoding="utf8"):
            ln = ln.strip()
            if not ln:
                continue
            r = json.loads(ln)
            if "kills" not in r or "deaths" not in r:
                flags.append(f"{g} {a}: record without kills or deaths")
                continue
            recs[(r.get("group"), r.get("episode"))] = r
        if recs:
            per[g][a] = (st.mean(r["kills"] for r in recs.values()), st.mean(r["deaths"] for r in recs.values()), len(recs))
    allk = sum(v[0] for v in per[g].values()); alld = sum(v[1] for v in per[g].values())
    if allk == 0 or alld == 0:
        flags.append(f"{g}: kills {'always zero' if allk == 0 else 'present'}, deaths {'always zero' if alld == 0 else 'present'}; left out")
use = [g for g in games if not any(f.startswith(g + ":") and "left out" in f for f in flags)]
out = {"games_analysed": len(games), "games_used": len(use), "flags": flags, "agents": {}, "per_game": per}
for a in ARMS:
    gs = [g for g in use if a in per[g]]
    k = st.mean(per[g][a][0] for g in gs); d = st.mean(per[g][a][1] for g in gs)
    out["agents"][a] = {"games": len(gs), "kills": round(k, 2), "deaths": round(d, 2), "kd": round(k / d, 2)}
def kd(g, a):
    k, d, _ = per[g][a]
    return k / d if d else float("inf")
out["coach_kd_above_reflex_games"] = sum(kd(g, "coach5l_v3") > kd(g, "reflex_v3") for g in use)
best = {g: max((a for a in ARMS if a in per[g] and a != "coach7_v3"), key=lambda a: kd(g, a)) for g in use}
out["best_kd_agent_count"] = {a: sum(v == a for v in best.values()) for a in ARMS}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kd.json"), "w"), indent=1)
for a, v in out["agents"].items():
    print(a, v)
print("games used", len(use), "flags", flags)
print("coach K/D above reflex K/D in", out["coach_kd_above_reflex_games"], "of", len(use))
print("best K/D per game", out["best_kd_agent_count"])
