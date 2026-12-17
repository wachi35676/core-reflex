"""Summary table of the Open Quartz exploration trial.

    python -m oq_trial.summarize reflex_s1 reflex_s2 coach [--pairs reflex_s1:coach,coach:reflex_s1] [--root DIR]

Per arm: means over the six group means. Pairs "A:B" test A better than B (exact one sided permutation over the
six against six group means) on visible hits, kills, damage, hits per shot, visible hits per 100 perceived steps,
and on deaths and median aim error with the direction reversed (smaller is better).
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from ufa.reflex.measure import exact_perm_one_sided, group_means

ROOT = Path(r"D:\fps-slr\oq-trial-2026-11-25")
GROUPS = list(range(388130, 388136))


def load(root: Path, arm: str) -> list[dict]:
    rows = [json.loads(x) for x in (root / arm / "episodes.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    for r in rows:
        r["perceived_vis_rate"] = 100.0 * r["visible_hits"] / r["perceived_steps"] if r["perceived_steps"] else 0.0
        r["hits_per_shot_ep"] = r["hits"] / r["shots"] if r["shots"] else 0.0
        r["fire_with_share"] = r["fire_with_enemy"] / r["steps_with_enemy"] if r["steps_with_enemy"] else 0.0
        r["fire_without_share"] = r["fire_without_enemy"] / r["steps_without_enemy"] if r["steps_without_enemy"] else 0.0
        h = r.get("harness") or {}
        for k in ("net_owned", "coach_owned", "coach_aim_overridden", "coach_fire_overridden"):
            r[k] = h.get(k, 0)
        tot = r["net_owned"] + r["coach_owned"]
        r["net_share"] = r["net_owned"] / tot if tot else (1.0 if str(r.get("arm", "")).startswith("reflex") else 0.0)
        if r.get("aim_err_median") is None:
            r["aim_err_median"] = float("nan")
    return rows


def gm(rows: list[dict], key: str) -> list[float]:
    ok = [r for r in rows if r[key] == r[key]]
    gs = [g for g in GROUPS if any(int(r["group"]) == g for r in ok)]
    return group_means(ok, key, gs) if gs else []


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else float("nan")


COLS = [("visible_hits", "visible hits"), ("hits", "hits"), ("kills", "kills"), ("deaths", "deaths"),
        ("damage", "damage"), ("shots", "shots"), ("hits_per_shot", "hits/shot"), ("aim_err_median", "aim err med"),
        ("fire_with_share", "fire share with enemy"), ("fire_without_share", "fire share without"),
        ("perceived_steps", "perceived steps"), ("perceived_vis_rate", "vis hits /100 perceived"),
        ("distance", "distance"), ("cells", "cells"),
        ("net_share", "net share of alive steps"), ("coach_aim_overridden", "coach_aim_overridden (per ep)")]
LOWER_BETTER = {"deaths", "aim_err_median"}
PAIR_KEYS = ["visible_hits", "kills", "deaths", "damage", "hits_per_shot", "aim_err_median", "perceived_vis_rate"]


def summarize(arms: list[str], pairs: list[tuple[str, str]], root: Path) -> str:
    data = {a: load(root, a) for a in arms}
    out = ["# Open Quartz first complete test: summary (exploration, not registered)", "",
           "Means over the six group means (six episodes each). Hits per shot is from totals. "
           "Aim error is the mean of per-group means of episode medians.", ""]
    head = "| arm | episodes | " + " | ".join(c[1] for c in COLS) + " |"
    out += [head, "|" + "---|" * (len(COLS) + 2)]
    for a in arms:
        rows = data[a]
        cells = []
        for key, _ in COLS:
            if key == "hits_per_shot":
                sh = sum(r["shots"] for r in rows)
                v = sum(r["hits"] for r in rows) / sh if sh else float("nan")
            else:
                v = mean(gm(rows, key))
            cells.append(f"{v:.3f}" if key in ("hits_per_shot", "fire_with_share", "fire_without_share", "net_share") else f"{v:.2f}")
        out.append(f"| {a} | {len(rows)} | " + " | ".join(cells) + " |")
    owners = {a: {} for a in arms}
    for a in arms:
        for r in data[a]:
            for k, v in (r.get("owner_steps") or {}).items():
                owners[a][k] = owners[a].get(k, 0) + v
    out += ["", "coach_aim_overridden total per arm: " + "; ".join(
        f"{a} {sum(r['coach_aim_overridden'] for r in data[a])}" for a in arms), ""]
    out += ["", "Alive steps by owner (all episodes): " + "; ".join(f"{a}: {owners[a]}" for a in arms), ""]
    if pairs:
        out += ["## Pairs (A better than B, exact one sided permutation, 6 against 6 group means)", "",
                "| A vs B | measure | mean A | mean B | p | better at p<=0.05 |", "|---|---|---|---|---|---|"]
        for A, B in pairs:
            for key in PAIR_KEYS:
                xa, xb = gm(data[A], key), gm(data[B], key)
                if len(xa) < 2 or len(xb) < 2:
                    continue
                if key in LOWER_BETTER:
                    t = exact_perm_one_sided([-x for x in xa], [-x for x in xb])
                    ma, mb = -t["mean_a"], -t["mean_b"]
                else:
                    t = exact_perm_one_sided(xa, xb)
                    ma, mb = t["mean_a"], t["mean_b"]
                out.append(f"| {A} vs {B} | {key} | {ma:.3f} | {mb:.3f} | {t['p']:.4f} | "
                           f"{'yes' if t['p'] <= 0.05 else 'no'} |")
    mixes = [a for a in arms if a.startswith(("mix", "split"))]
    if mixes and "coach" in data:
        out += ["", "## Verdicts on visible hits (rule: adds something only if better than BOTH coach and same seed reflex, p <= 0.05)", "",
                "| mix | mean | vs coach (better p / worse p) | vs same seed reflex (better p / worse p) | verdict |", "|---|---|---|---|---|"]
        for m in mixes:
            ref = f"reflex_s{m[-1]}"
            if ref not in data:
                continue
            xm, xc, xr = gm(data[m], "visible_hits"), gm(data["coach"], "visible_hits"), gm(data[ref], "visible_hits")
            bc, wc = exact_perm_one_sided(xm, xc)["p"], exact_perm_one_sided(xc, xm)["p"]
            br, wr = exact_perm_one_sided(xm, xr)["p"], exact_perm_one_sided(xr, xm)["p"]
            if bc <= 0.05 and br <= 0.05:
                v = "ADDS SOMETHING"
            elif br <= 0.05 and wc <= 0.05:
                v = "in between (better than reflex, worse than coach)"
            elif bc <= 0.05:
                v = "better than coach only"
            elif wc <= 0.05 and wr <= 0.05:
                v = "worse than both"
            elif wc <= 0.05:
                v = "worse than coach, not separable from reflex"
            elif br <= 0.05:
                v = "better than reflex, not separable from coach"
            else:
                v = "no separation from either"
            out.append(f"| {m} | {mean(xm):.2f} | {bc:.4f} / {wc:.4f} | {br:.4f} / {wr:.4f} | {v} |")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("arms", nargs="+")
    ap.add_argument("--pairs", default="")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    pairs = [tuple(p.split(":")) for p in a.pairs.split(",") if p]
    root = Path(a.root)
    text = summarize(a.arms, pairs, root)
    (Path(a.out) if a.out else root / "summary.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
