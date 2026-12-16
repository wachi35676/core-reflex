"""Writes REPORT.md. Every figure in the tables and in the answer is taken from RESULTS.json and per-game.csv.   python write_report.py"""
import csv, json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent
J = json.load(open(H / "RESULTS.json"))
h, sweeps = J["headline"], list(J["busy"])
o = next((s for s in sweeps if s != h), None)
ALL, CYC, MED, LIM, SUM = ("all decisions of each agent over its games, ms", "thread cycles turned into ms (time another program held the core left out)",
                           "median of the three passes of each decision, ms", "human like limits alone, ms", "agent plus human like limits, ms")
rows = [r for r in csv.DictReader(open(H / "per-game.csv")) if r["own_observations"] == "True"]
NAME = {"coach5l_v3": "the coach (coach5l_v3)", "reflex_v3": "the reflex (reflex_v3)", "coach7_v3": "coach7_v3", "split_v3": "split_v3, the mixed agent chosen", "handover_v3": "handover_v3", "handover8_v3": "handover8_v3"}
MAIN, REST = ["coach5l_v3", "reflex_v3"], ["coach7_v3", "split_v3", "handover_v3", "handover8_v3"]


def n(x):
    return f"{x:,}"


def tab(s, kind, arms):
    t = ["| agent | games | decisions timed | median | 95th | 99th | longest | above 133.3 ms | above 16.7 ms | mean share of the step | medians of the single games |", "|" + " --- |" * 11]
    for a in arms:
        r = J["results"][s][kind][a]
        g = r["game_medians"]
        t.append(f"| {NAME[a]} | {len(g)} | {n(r['n'])} | {r['median']:.2f} | {r['p95']:.2f} | {r['p99']:.2f} | {r['max']:.2f} | {r['over_133']} | {r['over_16_7']} | {100 * r['step_share']:.2f}% | {min(g):.2f} to {max(g):.2f} |")
    return "\n".join(t)


def four(s):
    t = ["| agent | decisions timed | median | 95th | 99th | longest | above 133.3 ms | above 16.7 ms |", "|" + " --- |" * 8]
    for a in MAIN + REST:
        r = J["results"][s]["four"][a]
        t.append(f"| {NAME[a]} | {n(r['n'])} | {r['median']:.2f} | {r['p95']:.2f} | {r['p99']:.2f} | {r['max']:.2f} | {r['over_133']} | {r['over_16_7']} |")
    return "\n".join(t)


def games(s, arms):
    t = ["| game | agent | median | 95th | 99th | longest | above 133.3 | above 16.7 | median from cycles | recorded wall time per step |", "|" + " --- |" * 10]
    for r in rows:
        if r["sweep"] == s and r["agent"] in arms:
            t.append(f"| {r['game']} | {r['agent']} | {float(r['median']):.2f} | {float(r['p95']):.2f} | {float(r['p99']):.2f} | {float(r['max']):.2f} | {r['over_133']} | {r['over_16_7']} | {float(r['median_cycles_ms']):.2f} | {float(r['recorded_wall_ms_per_step']):.1f} |")
    return "\n".join(t)


def compare():
    t = [f"| agent | median {h} | median {o} | change | 99th {h} | 99th {o} | longest {h} | longest {o} | above 133.3 ms {h} | above 133.3 ms {o} |", "|" + " --- |" * 10]
    for a in MAIN + REST:
        x, y = J["results"][h][ALL][a], J["results"][o][ALL][a]
        t.append(f"| {a} | {x['median']:.3f} | {y['median']:.3f} | {100 * (y['median'] / x['median'] - 1):+.0f}% | {x['p99']:.2f} | {y['p99']:.2f} | {x['max']:.2f} | {y['max']:.2f} | {x['over_133']} | {y['over_133']} |")
    return "\n".join(t)


v = {"MAIN": tab(h, ALL, MAIN), "REST": tab(h, ALL, REST), "CYC": tab(h, CYC, MAIN + REST), "MED3": tab(h, MED, MAIN + REST), "LIM": tab(h, LIM, MAIN + REST), "SUM": tab(h, SUM, MAIN + REST),
     "FOUR": four(h), "GAMES": games(h, MAIN), "GAMESREST": games(h, REST), "COMPARE": compare() if o else "The second sweep has not been made yet.", "HEAD": h, "OTHER": o or "none", "BUSYH": f"{100 * J['busy'][h]:.0f}",
     "BUSYO": f"{100 * J['busy'][o]:.0f}" if o else "-"}
w = {a: [float(r["recorded_wall_ms_per_step"]) for r in rows if r["sweep"] == h and r["agent"] == a] for a in MAIN}
for a, k in (("coach5l_v3", "C"), ("reflex_v3", "R")):
    r, c = J["results"][h][ALL][a], J["results"][h][CYC][a]
    v.update({k + "N": n(r["n"]), k + "D": n(r["n"] // 3), k + "MED": f"{r['median']:.2f}", k + "P99": f"{r['p99']:.2f}", k + "MAX": f"{r['max']:.1f}", k + "O16": str(r["over_16_7"]), k + "O133": str(r["over_133"]), k + "CMED": f"{c['median']:.2f}",
              k + "CMAX": f"{c['max']:.1f}", k + "CO16": str(c["over_16_7"]), k + "SHARE": f"{100 * r['step_share']:.2f}", k + "GLO": f"{min(r['game_medians']):.2f}", k + "GHI": f"{max(r['game_medians']):.2f}",
              k + "WLO": f"{min(w[a]):.1f}", k + "WMED": f"{np.median(w[a]):.1f}", k + "WHI": f"{max(w[a]):.1f}", k + "MAXSHARE": f"{100 * r['max'] / (1000 / 7.5):.0f}"})
t = (H / "REPORT.template.md").read_text(encoding="utf-8")
for k, x in v.items():
    t = t.replace("{{" + k + "}}", x)
assert "{{" not in t, t[t.index("{{"):][:40]
(H / "REPORT.md").write_text(t, encoding="utf-8", newline="\n")
print(compare() if o else "one sweep only")
