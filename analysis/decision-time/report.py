"""Tables from one or two sweeps.   python report.py sweep1 [sweep2]   writes RESULTS.json, per-game.csv, TABLES.md"""
import csv, gzip, json, statistics, sys
from array import array
from pathlib import Path
import numpy as np
import jobs as J
HERE = Path(__file__).resolve().parent
STEP, FRAME = 1000 / 7.5, 1000 / 60
PINS = {k.split("/")[1]: v["lf_sha256"] for k, v in json.load(open(r"D:\wt\core-reflex-mix-improve\armv4\V4-FREEZE.json"))["files"].items()}


def rd(p):
    return np.fromfile(p, dtype=np.int64)


def stats(ms):
    return {"n": int(ms.size), "median": float(np.median(ms)), "p95": float(np.percentile(ms, 95)), "p99": float(np.percentile(ms, 99)), "max": float(ms.max()),
            "over_133": int((ms > STEP).sum()), "over_16_7": int((ms > FRAME).sum()), "mean": float(ms.mean()), "step_share": float(ms.mean() / STEP)}


def load(sw):
    S = {}
    for f in sorted((HERE / sw).glob("*--*.json")):
        name = f.name[:-5]
        r = json.loads(f.read_text(encoding="utf-8"))
        n, np_ = r["passes"][0]["decisions"], len(r["passes"])
        assert all(p["decisions"] == n for p in r["passes"]) and r["priority_class"] == 0x20
        bad = {k: v for k, v in PINS.items() if r["arm_files_lf"].get(k) != v}
        assert not bad, bad
        b = str(f)[:-5]
        ns, cyc, gcn = (rd(f"{b}.{k}.i64").reshape(np_, n) for k in ("ns", "cyc", "gc"))
        st = json.load(gzip.open(f"{b}.steps.json.gz", "rt"))
        S[name] = {"r": r, "n": n, "ms": ns / 1e6, "cyc": cyc, "gc": gcn / 1e6, "kinds": np.array(st["kinds"]), "rules": st["rule_intention_owner_mode_actors_perceived"],
                   "exact": all(p["differing"] == 0 for p in r["passes"]), "own": r["job"]["own"], "busy": statistics.mean(p["system_busy_share"] for p in r["passes"][1:]),
                   "rate": max(p["cycles_per_ns"] for p in r["passes"])}
        if r["job"].get("layer"):
            L = []
            for p in range(1, np_):
                pe, ra = rd(f"{b}.layer-perceive-{p}.i64"), rd(f"{b}.layer-resolve-{p}.i64")
                # perceive has one more row per episode (the last observation); pair decision i with the perceive of its own observation
                keep, o = [], 0
                for e in r["passes"][0]["episodes"]:
                    keep += range(o, o + e["decisions"])
                    o += e["decisions"] + 1
                L.append((pe[keep] + ra) / 1e6)
            S[name]["layer"] = np.array(L)
            S[name]["layer_exact"] = all(x["perceive_differs"] == 0 and x["applied_differs"] == 0 for x in r["layer"])
    return S


def wall(g, a):
    j = J.make(g, a)
    rs = [json.loads(x) for x in open(Path(j["dir"]) / "episodes.jsonl", encoding="utf-8")][:6]
    return 1000 * sum(r["wall_s"] for r in rs) / sum(r["steps"] for r in rs)


def line(c):
    return "| " + " | ".join(str(x) for x in c) + " |"


def f(x, d=2):
    return f"{x:.{d}f}"


sweeps = {s: load(s) for s in sys.argv[1:]}
busy = {s: statistics.mean(v["busy"] for v in S.values()) for s, S in sweeps.items()}
head = min(busy, key=busy.get)
out, T, R = {"busy": busy, "headline": head}, [], {}
H = ["decisions", "median", "p95", "p99", "max", "over 133.3 ms", "over 16.7 ms", "mean share of the step"]


def cells(s):
    return [s["n"], f(s["median"]), f(s["p95"]), f(s["p99"]), f(s["max"]), s["over_133"], s["over_16_7"], f(100 * s["step_share"], 2) + "%"]


for s, S in sweeps.items():
    T += [f"# {s}: mean busy share of the PC {100 * busy[s]:.0f}%" + (" (headline)" if s == head else ""), ""]
    ex = {a: [g for g in J.GAMES if f"{g}--{a}" in S and S[f"{g}--{a}"]["exact"]] for a in J.ARMS}
    R[s] = {}
    for title, pick in (("all decisions of each agent over its games, ms", lambda x: x["ms"][1:].ravel()),
                        ("thread cycles turned into ms (time another program held the core left out)", lambda x: (x["cyc"][1:] / x["rate"] / 1e6).ravel()),
                        ("median of the three passes of each decision, ms", lambda x: np.median(x["ms"][1:], axis=0)),
                        ("agent plus human like limits, ms", lambda x: (x["ms"][1:] + x["layer"]).ravel()),
                        ("human like limits alone, ms", lambda x: x["layer"].ravel()),
                        ("alive steps only, ms", lambda x: x["ms"][1:][:, (x["kinds"] & 1) == 0].ravel())):
        T += [f"## {title}", "", line(["agent", "games"] + H + ["game medians, lowest to highest"]), line(["---"] * 11)]
        for a in J.ARMS:
            xs = [pick(S[f"{g}--{a}"]) for g in ex[a]]
            if not xs:
                continue
            t = stats(np.concatenate(xs))
            t["game_medians"] = [float(np.median(x)) for x in xs]
            R[s].setdefault(title, {})[a] = t
            T.append(line([a, len(xs)] + cells(t) + [f"{f(min(t['game_medians']))} to {f(max(t['game_medians']))}"]))
        T.append("")
    four = ex["split_v3"]
    T += [f"## all six agents on the same games only ({', '.join(four)}), ms", "", line(["agent"] + H), line(["---"] * 9)]
    for a in J.ARMS:
        t = stats(np.concatenate([S[f"{g}--{a}"]["ms"][1:].ravel() for g in four]))
        R[s].setdefault("four", {})[a] = t
        T.append(line([a] + cells(t)))
    T += ["", "## warm up pass (pass 0), ms", "", line(["agent", "first decision of a process, median", "highest", "maximum of the pass"]), line(["---"] * 4)]
    for a in J.ARMS:
        z = [S[f"{g}--{a}"]["ms"][0] for g in ex[a]]
        T.append(line([a, f(np.median([x[0] for x in z])), f(max(x[0] for x in z)), f(max(x.max() for x in z))]))
    T += ["", "## proxy: split_v3 on the coach's observations, NOT its own, not exact, ms", "", line(["games"] + H), line(["---"] * 9)]
    for nm, gs in (("all 20", J.GAMES), ("the 4 with own recordings", four)):
        t = stats(np.concatenate([S[f"{g}--proxy-split_v3"]["ms"][1:].ravel() for g in gs]))
        R[s]["proxy " + nm] = t
        T.append(line([nm] + cells(t)))
    T += ["", "## slowest decisions", "", line(["agent", "game", "kind", "pass times ms", "cycles ms", "collector ms", "rule", "intention", "actors", "decision"]), line(["---"] * 10)]
    for a in J.ARMS:
        for kind in ("raw maximum", "highest median of three"):
            best = None
            for g in ex[a]:
                x = S[f"{g}--{a}"]
                v = x["ms"][1:].max(axis=0) if kind == "raw maximum" else np.median(x["ms"][1:], axis=0)
                i = int(v.argmax())
                if best is None or v[i] > best[0]:
                    best = (v[i], g, i, x)
            _, g, i, x = best
            ru = x["rules"][i]
            T.append(line([a, g, kind, " / ".join(f(v) for v in x["ms"][1:, i]), " / ".join(f(v) for v in x["cyc"][1:, i] / x["rate"] / 1e6),
                           " / ".join(f(v) for v in x["gc"][1:, i]), ru[0], ru[1], ru[4], i]))
    T.append("")
rows = []
for s, S in sweeps.items():
    for g in J.GAMES:
        for a in J.ARMS + ["proxy-split_v3"]:
            x = S.get(f"{g}--{a}")
            if x is None:
                continue
            t = stats(x["ms"][1:].ravel())
            w = wall(g, a) if x["own"] else None
            rows.append({"sweep": s, "game": g, "agent": a, "own_observations": x["own"], "exact": x["exact"] if x["own"] else "not exact", "limits_exact": x.get("layer_exact"),
                         "decisions_per_pass": x["n"], "dead_share": round(float((x["kinds"] & 1).mean()), 4), **{k: (round(v, 5) if isinstance(v, float) else v) for k, v in t.items()},
                         "median_of_each_pass": " ".join(f(np.median(p), 3) for p in x["ms"][1:]), "max_of_median_of_three": round(float(np.median(x["ms"][1:], axis=0).max()), 4),
                         "median_cycles_ms": round(float(np.median(x["cyc"][1:])) / x["rate"] / 1e6, 4),
                         "limits_median_ms": round(float(np.median(x["layer"])), 4) if "layer" in x else None, "busy_share": round(x["busy"], 3),
                         "recorded_wall_ms_per_step": None if w is None else round(w, 2)})
        if not any(r["sweep"] == s and r["game"] == g for r in rows):
            print("missing", s, g)
with open(HERE / "per-game.csv", "w", newline="", encoding="utf-8") as fo:
    wr = csv.DictWriter(fo, list(rows[0]))
    wr.writeheader()
    wr.writerows(rows)
chk = [r for r in rows if r["recorded_wall_ms_per_step"] and r["median"] >= r["recorded_wall_ms_per_step"]]
out.update(results=R, median_above_recorded_wall=[(r["sweep"], r["game"], r["agent"]) for r in chk], inexact=[r["game"] + " " + r["agent"] for r in rows if r["exact"] is False])
(HERE / "RESULTS.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
T += [f"# per game, {head}, ms", "", line(["game", "agent", "median", "p95", "p99", "max", "over 133.3", "over 16.7", "share of step", "recorded wall per step"]), line(["---"] * 10)]
for r in rows:
    if r["sweep"] == head and r["own_observations"]:
        T.append(line([r["game"], r["agent"], f(r["median"]), f(r["p95"]), f(r["p99"]), f(r["max"]), r["over_133"], r["over_16_7"], f(100 * r["step_share"], 2) + "%", f(r["recorded_wall_ms_per_step"], 1)]))
(HERE / "TABLES.md").write_text("\n".join(T) + "\n", encoding="utf-8")
print("headline", head, busy, "checks", out["median_above_recorded_wall"], out["inexact"])
