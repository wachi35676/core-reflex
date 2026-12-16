"""Extra facts for REPORT.md from the raw files.   python facts.py sweep1 [sweep2]"""
import csv, json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent
R = json.load(open(H / "RESULTS.json"))
print("busy", R["busy"], "headline", R["headline"], "median above wall", R["median_above_recorded_wall"], "inexact", R["inexact"])
for sw in sys.argv[1:]:
    P = {}
    for r in csv.DictReader(open(H / "per-game.csv")):
        if r["sweep"] != sw or r["own_observations"] != "True":
            continue
        b = str(H / sw / f"{r['game']}--{r['agent']}")
        j = json.loads(Path(b + ".json").read_text())
        d = j["passes"][0]["decisions"]
        ns, cy, gc = (np.fromfile(f"{b}.{k}.i64", np.int64).reshape(4, d)[1:] for k in ("ns", "cyc", "gc"))
        cy = cy / max(p["cycles_per_ns"] for p in j["passes"])
        assert abs(float(np.median(cy)) / 1e6 - float(r["median_cycles_ms"])) < 1e-4
        for p, i in zip(*np.where(ns > 1e9 / 7.5)):
            print(sw, "over 133.3 ms:", r["agent"], r["game"], "decision", i, "pass", p + 1, "wall", (ns[:, i] / 1e6).round(3), "cycles ms", (cy[:, i] / 1e6).round(3), "collector", (gc[:, i] / 1e6).round(3),
                  "neighbours", (ns[p, i - 2:i + 3] / 1e6).round(2))
        a = P.setdefault(r["agent"], {"n": 0, "over": 0, "over_cyc": 0, "over_gc": 0, "cyc": [], "ns": [], "wall": [], "busy": []})
        o = ns > 1e9 / 60
        a["n"] += ns.size; a["over"] += int(o.sum()); a["over_cyc"] += int((cy > 1e9 / 60).sum()); a["over_gc"] += int((o & (gc > ns / 2)).sum())
        a["cyc"].append(cy.ravel()); a["ns"].append(ns.ravel()); a["wall"].append(float(r["recorded_wall_ms_per_step"])); a["busy"] += [p["system_busy_share"] for p in j["passes"][1:]]
    for k, a in P.items():
        c, n = np.concatenate(a["cyc"]) / 1e6, np.concatenate(a["ns"]) / 1e6
        print(sw, k, "n", a["n"], "| wall", *(f"{np.percentile(n, q):.3f}" for q in (50, 95, 99, 100)), "| cycles ms", *(f"{np.percentile(c, q):.3f}" for q in (50, 95, 99, 100)),
              "| >16.7 wall", a["over"], "of which mostly collector", a["over_gc"], "| >16.7 cycles", a["over_cyc"], "| recorded wall per step", min(a["wall"]), np.median(a["wall"]), max(a["wall"]), "| busy", min(a["busy"]), max(a["busy"]))
        print("    decisions per second at the median", round(1000 / np.median(n)), "step / max", round(1000 / 7.5 / n.max(), 1))
