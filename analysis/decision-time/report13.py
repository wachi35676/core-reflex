"""Tables for the addendum of 2026-12-16 evening.   python report13.py
Reads sweep13 (13 new games), control13 (2 of the earlier 20 again, same conditions as sweep13) and sweep2 (the earlier headline sweep).
Writes RESULTS-ADDENDUM-13.json, per-game-addendum-13.csv, TABLES-ADDENDUM-13.md. Same statistics as report.py (report.stats)."""
import csv, gzip, json, statistics
from pathlib import Path
import numpy as np
import jobs as J
import jobs13 as J13
HERE = Path(__file__).resolve().parent
STEP, FRAME = 1000 / 7.5, 1000 / 60
PINS = {k.split("/")[1]: v["lf_sha256"] for k, v in json.load(open(r"D:\wt\core-reflex-mix-improve\armv4\V4-FREEZE.json"))["files"].items()}
PRIO = {"sweep2": 0x20, "sweep13": 0x40, "control13": 0x40}


def rd(p):
    return np.fromfile(p, dtype=np.int64)


def stats(ms):
    return {"n": int(ms.size), "median": float(np.median(ms)), "p95": float(np.percentile(ms, 95)), "p99": float(np.percentile(ms, 99)), "max": float(ms.max()),
            "over_133": int((ms > STEP).sum()), "over_16_7": int((ms > FRAME).sum()), "mean": float(ms.mean()), "step_share": float(ms.mean() / STEP)}


def load(sw, arms):
    S = {}
    for f in sorted((HERE / sw).glob("*--*.json")):
        name = f.name[:-5]
        if name.split("--")[1] not in arms:
            continue
        r = json.loads(f.read_text(encoding="utf-8"))
        n, np_ = r["passes"][0]["decisions"], len(r["passes"])
        assert all(p["decisions"] == n for p in r["passes"]) and r["priority_class"] == PRIO[sw], (name, r["priority_class"])
        bad = {k: v for k, v in PINS.items() if r["arm_files_lf"].get(k) != v}
        assert not bad, bad
        b = str(f)[:-5]
        ns, cyc = (rd(f"{b}.{k}.i64").reshape(np_, n) for k in ("ns", "cyc"))
        st = json.load(gzip.open(f"{b}.steps.json.gz", "rt"))
        x = {"r": r, "n": n, "ms": ns / 1e6, "cyc": cyc, "kinds": np.array(st["kinds"]), "exact": all(p["differing"] == 0 for p in r["passes"]),
             "busy": statistics.mean(p["system_busy_share"] for p in r["passes"][1:]), "rate": max(p["cycles_per_ns"] for p in r["passes"])}
        L = []
        for p in range(1, np_):
            pe, ra = rd(f"{b}.layer-perceive-{p}.i64"), rd(f"{b}.layer-resolve-{p}.i64")
            keep, o = [], 0
            for e in r["passes"][0]["episodes"]:
                keep += range(o, o + e["decisions"])
                o += e["decisions"] + 1
            L.append((pe[keep] + ra) / 1e6)
        x["layer"] = np.array(L)
        x["layer_exact"] = all(y["perceive_differs"] == 0 and y["applied_differs"] == 0 for y in r["layer"])
        S[name] = x
    return S


def wall(g, a):
    j = J.make(g, a)
    rs = [json.loads(x) for x in open(Path(j["dir"]) / "episodes.jsonl", encoding="utf-8")][:6]
    return 1000 * sum(r["wall_s"] for r in rs) / sum(r["steps"] for r in rs)


def line(c):
    return "| " + " | ".join(str(x) for x in c) + " |"


def f(x, d=2):
    return f"{x:.{d}f}"


A = J13.ARMS
S2, S13, C13 = load("sweep2", A), load("sweep13", A), load("control13", A)
assert all(x["exact"] and x["layer_exact"] for S in (S13, C13) for x in S.values())
busy = {k: statistics.mean(v["busy"] for v in S.values()) for k, S in (("sweep2", S2), ("sweep13", S13), ("control13", C13))}
out, T, rows = {"busy": busy}, [], []
H = ["games", "recorded decisions", "decisions timed", "median", "95th", "99th", "longest", "above 133.3 ms", "above 16.7 ms", "game medians"]


def row(label, xs, pick=lambda x: x["ms"][1:].ravel()):
    v = np.concatenate([pick(x) for x in xs])
    t = stats(v)
    t["recorded"] = int(sum(x["n"] for x in xs))
    t["games"] = len(xs)
    gm = [float(np.median(pick(x))) for x in xs]
    t["game_medians"] = [min(gm), max(gm)]
    return t, line([label, len(xs), f"{t['recorded']:,}", f"{t['n']:,}", f(t["median"]), f(t["p95"]), f(t["p99"]), f(t["max"]), t["over_133"], t["over_16_7"],
                    f"{f(min(gm))} to {f(max(gm))}"])


hdr = [line(["agent"] + H), line(["---"] * 11)]
cyc = lambda x: (x["cyc"][1:] / x["rate"] / 1e6).ravel()          # noqa: E731
for title, sets in (("all 33 games: sweep2 for the earlier 20, sweep13 for the 13 new, wall time ms", (S2, S13)),
                    ("the 13 new games (sweep13), wall time ms", (S13,)),
                    ("the earlier 20 games (sweep2, as in REPORT.md), wall time ms", (S2,))):
    T += [f"## {title}", ""] + hdr
    for a in A:
        xs = [S[k] for S in sets for k in sorted(S) if k.endswith("--" + a)]
        if xs:
            t, l = row(a, xs)
            out.setdefault(title, {})[a] = t
            T.append(l)
    T.append("")
T += ["## all 33 games, thread cycles turned into ms (time another program held the core left out)", ""] + hdr
for a in A:
    xs = [S[k] for S in (S2, S13) for k in sorted(S) if k.endswith("--" + a)]
    t, l = row(a, xs, cyc)
    out.setdefault("all 33 cycles", {})[a] = t
    T.append(l)
T += ["", "## all 33 games, agent plus human like limits, wall time ms", ""] + hdr
for a in A:
    xs = [S[k] for S in (S2, S13) for k in sorted(S) if k.endswith("--" + a)]
    t, l = row(a, xs, lambda x: (x["ms"][1:] + x["layer"]).ravel())
    out.setdefault("all 33 with limits", {})[a] = t
    T.append(l)
T += ["", "## control: the same two games of the earlier 20 under the addendum's conditions (control13) and in sweep2", "",
      line(["game", "agent", "median sweep2", "median control13", "change", "99th sweep2", "99th control13", "longest sweep2", "longest control13",
            "above 133.3 sweep2", "above 133.3 control13", "cycles median sweep2", "cycles median control13"]), line(["---"] * 13)]
ctrl = {}
for k in sorted(C13):
    a, b = stats(S2[k]["ms"][1:].ravel()), stats(C13[k]["ms"][1:].ravel())
    ca, cb = float(np.median(cyc(S2[k]))), float(np.median(cyc(C13[k])))
    ctrl[k] = {"sweep2": a, "control13": b, "cycles_median_sweep2": ca, "cycles_median_control13": cb}
    g, ag = k.split("--")
    T.append(line([g, ag, f(a["median"], 3), f(b["median"], 3), f"{100 * (b['median'] / a['median'] - 1):+.0f}%", f(a["p99"]), f(b["p99"]), f(a["max"]), f(b["max"]),
                   a["over_133"], b["over_133"], f(ca, 3), f(cb, 3)]))
out["control"] = ctrl
for k in sorted(S13):
    g, a = k.split("--")
    x = S13[k]
    t = stats(x["ms"][1:].ravel())
    rows.append({"sweep": "sweep13", "game": g, "agent": a, "exact": x["exact"], "limits_exact": x["layer_exact"], "decisions_per_pass": x["n"],
                 "dead_share": round(float((x["kinds"] & 1).mean()), 4), **{kk: (round(v, 5) if isinstance(v, float) else v) for kk, v in t.items()},
                 "median_of_each_pass": " ".join(f(np.median(p), 3) for p in x["ms"][1:]), "max_of_median_of_three": round(float(np.median(x["ms"][1:], axis=0).max()), 4),
                 "median_cycles_ms": round(float(np.median(cyc(x))), 4), "limits_median_ms": round(float(np.median(x["layer"])), 4),
                 "busy_share": round(x["busy"], 3), "recorded_wall_ms_per_step": round(wall(g, a), 2)})
with open(HERE / "per-game-addendum-13.csv", "w", newline="", encoding="utf-8") as fo:
    wr = csv.DictWriter(fo, list(rows[0]))
    wr.writeheader()
    wr.writerows(rows)
T += ["", "## per game, the 13 new games (sweep13), ms", "",
      line(["game", "agent", "recorded decisions", "median", "99th", "longest", "above 133.3", "above 16.7", "longest of the median of three", "median from cycles", "recorded wall per step"]),
      line(["---"] * 11)]
for r in rows:
    T.append(line([r["game"], r["agent"], r["decisions_per_pass"], f(r["median"]), f(r["p99"]), f(r["max"]), r["over_133"], r["over_16_7"], f(r["max_of_median_of_three"]),
                   f(r["median_cycles_ms"]), f(r["recorded_wall_ms_per_step"], 1)]))
out["median_above_recorded_wall"] = [(r["game"], r["agent"]) for r in rows if r["median"] >= r["recorded_wall_ms_per_step"]]
over = []
for k, x in S13.items():
    ms = x["ms"][1:]
    for p, i in zip(*np.where(ms > STEP)):
        over.append({"case": k, "decision": int(i), "pass": int(p) + 1, "pass_ms": [round(float(v), 3) for v in ms[:, i]],
                     "cycles_ms": [round(float(v), 3) for v in x["cyc"][1:, i] / x["rate"] / 1e6]})
out["over_133_sweep13"] = over
slow = []
for a in A:
    best = max(((float(x["ms"][1:].max()), k) for k, x in S13.items() if k.endswith("--" + a)), default=None)
    if best:
        x = S13[best[1]]
        i = int(x["ms"][1:].max(axis=0).argmax())
        slow.append({"agent": a, "case": best[1], "decision": i, "pass_ms": [round(float(v), 3) for v in x["ms"][1:, i]],
                     "cycles_ms": [round(float(v), 3) for v in x["cyc"][1:, i] / x["rate"] / 1e6], "gc": "see sweep13 raw"})
out["slowest_sweep13"] = slow
warm = {a: [float(S13[k]["ms"][0][0]) for k in S13 if k.endswith("--" + a)] for a in A}
out["first_decision_warmup_ms_max"] = {a: max(v) for a, v in warm.items()}
(HERE / "RESULTS-ADDENDUM-13.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
(HERE / "TABLES-ADDENDUM-13.md").write_text("\n".join(T) + "\n", encoding="utf-8")
print(json.dumps({"busy": busy, "over": over, "slow": slow, "warm": out["first_decision_warmup_ms_max"], "wallcheck": out["median_above_recorded_wall"]}, indent=0))
