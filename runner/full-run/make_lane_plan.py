r"""make_lane_plan.py: writes lane_plan.json and LANE-PLAN.md from the live unit durations in pool-status\arm-final.txt.

One live unit is 1 group with all arms the row carries (k 3, 1000 steps). A full armed leg is 10 groups, a clean leg 3, so a game is estimated
at 13 x its unit time (armed then disarmed in one lane). The unit time is the latest "rc 0, X min" of an armed live unit of runner F4 on that
game (the r45b replays where they exist); the slowest recorded unit is kept beside it as a pessimistic figure. Those units ran with several
other games on the PC, so they already carry the load of a busy machine. The lane schedule is a list schedule in the order of play: a game
takes the first lane that frees. The one instance engines (ironwail, mvdsv, zquake, etlded) each belong to one game, so one job per game
already keeps them single; they only wait on OTHER chains, which this plan cannot see.

  make_lane_plan.py [--lanes 8]"""
import argparse
import heapq
import json
import re
import time
from pathlib import Path

import full_common as F

LINE = re.compile(r"^(\S+ \S+) runnerF4(?:-r2)? ([a-z0-9_]+): ([A-Za-z0-9_\-]+): (START armed group (\d+) launch \d+, (\d+) arms|rc (\d+), ([\d.]+) min)")


def durations() -> dict:
    start, out = {}, {}
    for ln in (F.POOL / "arm-final.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        m = LINE.match(ln)
        if not m:
            continue
        at, g, name = m[1], m[2], m[3]
        if m[5]:
            start[(g, name)] = {"group": int(m[5]), "arms": int(m[6]), "started": at}
        elif m[7] == "0":                                                 # a START line can be lost in the shared log (alien_arena r45b)
            s = start.pop((g, name), {"group": None, "arms": None, "started": None})
            out.setdefault(g, []).append({"unit": name, "minutes": float(m[8]), "ended": at, "chain": "r45b" if name.startswith("r45b") else "first", **s})
    return out


def dev_size_gb(g: str) -> float | None:
    d = F.C.OUT / "dev" / g
    best = None
    for name in ("r45b", "armed"):
        p = d / name
        if p.is_dir():
            best = sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 2 ** 30
            break
    return best


def schedule(order, minutes, lanes):
    free = [(0.0, i) for i in range(lanes)]
    heapq.heapify(free)
    rows = []
    for g in order:
        t, i = heapq.heappop(free)
        rows.append({"game": g, "lane": i + 1, "start_h": round(t / 60, 2), "end_h": round((t + minutes[g]) / 60, 2)})
        heapq.heappush(free, (t + minutes[g], i))
    return rows, max(r["end_h"] for r in rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lanes", type=int, default=8)
    a = ap.parse_args()
    reg, pins, _ = F.load()
    du = durations()
    games, latest, worst, first_only = [], {}, {}, {}
    for g in F.ORDER:
        u = du.get(g)
        if not u:
            F.stop(f"no live unit duration for {g} in arm-final.txt")
        last = u[-1]
        latest[g] = 13 * last["minutes"]
        firsts = [x for x in u if x["chain"] == "first"]
        first_only[g] = 13 * (firsts[-1]["minutes"] if firsts else last["minutes"])
        worst[g] = 13 * max(x["minutes"] for x in u)
        size = dev_size_gb(g)
        games.append({"game": g, "block": F.BLOCK[g], "engine": F.ENGINE.get(g), "arms": len(F.arms(reg["games"][g])),
                      "unit_minutes_latest": last["minutes"], "unit_latest": f"{last['unit']} ({last['chain']} chain) group {last['group']} ended {last['ended']}",
                      "unit_minutes_first_chain": round(first_only[g] / 13, 1),
                      "unit_minutes_max": max(x["minutes"] for x in u), "units_recorded": len(u),
                      "armed_leg_h": round(10 * last["minutes"] / 60, 2), "clean_leg_h": round(3 * last["minutes"] / 60, 2),
                      "game_h": round(latest[g] / 60, 2), "game_h_pessimistic": round(worst[g] / 60, 2),
                      "dev_unit_gb": round(size, 3) if size is not None else None,
                      "full_gb_estimate": round(13 * size, 2) if size is not None else None})
    sched, span = schedule(F.ORDER, latest, a.lanes)
    sched_w, span_w = schedule(F.ORDER, worst, a.lanes)
    _, span_first = schedule(F.ORDER, first_only, a.lanes)
    armed_only = {g: latest[g] * 10 / 13 for g in F.ORDER}
    _, span_armed = schedule(F.ORDER, armed_only, a.lanes)
    total_h = sum(latest.values()) / 60
    gb = sum(x["full_gb_estimate"] or 0 for x in games)
    plan = {"what": "lane plan of the full runs (helper H11); an estimate, nothing is played by it", "at": time.strftime("%F %T"),
            "lanes": a.lanes, "rule": "one job per game, armed leg then disarmed leg in the same lane, order of play of registration 2.1",
            "source": str(F.POOL / "arm-final.txt"), "machine_hours_total": round(total_h, 1),
            "wall_clock_h": span, "wall_clock_h_first_chain_times": span_first, "wall_clock_h_pessimistic": span_w,
            "time_sources": "latest = the r45b replay chain of runner 4.5b (2026-12-16 21:16 on, up to 8 games) where it ended, else the first live check chain (16:00 to 20:15); the two chains differ 2 to 3 times for some games (cube 27.1 then 14.6 min)", "wall_clock_h_armed_legs_only": round(span_armed, 2),
            "disk_gb_estimate": round(gb, 1), "games": games, "schedule": sched, "schedule_pessimistic": sched_w}
    (F.HERE / "lane_plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    L = ["# Lane plan of the full runs", "",
         f"Written by `make_lane_plan.py` at {plan['at']} (helper H11). An estimate only; `launch_full.py` takes lanes as they free, in this order.", "",
         "## Rules", "",
         f"- {a.lanes} lanes, at most {a.lanes} games at once. Before every leg starts: free commit above 8 GB and free physical memory above 4 GB "
         "(the runner itself refuses under 8 GB commit and stops an arm under 5 GB).",
         "- One job per game: the armed leg (10 groups) then the disarmed leg (3 groups), same lane (registration 2.1, D217o). "
         "With `--clean-last` every armed leg goes first and the clean legs follow.",
         "- One instance engines: librequake (ironwail), nquake (mvdsv), audioquake (zquake), et_legacy (etlded). Each belongs to one game, so one "
         "job per game keeps them single inside this chain; before a start the driver also waits while any other process on the PC runs that engine.",
         "- ballpoint_breach never runs beside phantom_overload; phantom_overload is not a study game and is never scheduled.",
         "- A lane is a folder `lane<n>` in `D:\\wt\\core-reflex\\pool-status\\lanes`, as the live chain uses, so other chains count it.", "",
         "## Estimate", "",
         f"- Unit time per game: the latest armed live unit of runner F4 (1 group, all arms, k 3) from `arm-final.txt`, x 13 for a game.",
         f"- Machine time for all 33 games: {plan['machine_hours_total']} h.",
         f"- **Wall clock at {a.lanes} lanes: about {span} h** with the latest unit times (mostly the r45b chain); {span_first} h with the "
         f"first live check chain's times; {span_w} h with each game's slowest recorded unit. The two chains differ 2 to 3 times for some games. "
         f"Armed legs alone: about {plan['wall_clock_h_armed_legs_only']} h.",
         f"- Disk: about {plan['disk_gb_estimate']} GB on D: (13 x the size of each game's development unit).",
         "- The live units ran beside other games, so the times carry a busy PC. A full PC of 8 games may be slower than the quieter units.", "",
         "## Order, estimate and lane", "",
         "| no. | block | game | arms | unit min (latest) | unit min (first chain) | unit min (max) | armed leg h | clean leg h | game h | lane | start h | end h |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    by = {r["game"]: r for r in sched}
    for i, x in enumerate(games, 1):
        s = by[x["game"]]
        L.append(f"| {i} | {x['block']} | {x['game']}{' (' + x['engine'] + ')' if x['engine'] else ''} | {x['arms']} | {x['unit_minutes_latest']} | {x['unit_minutes_first_chain']} | "
                 f"{x['unit_minutes_max']} | {x['armed_leg_h']} | {x['clean_leg_h']} | {x['game_h']} | {s['lane']} | {s['start_h']} | {s['end_h']} |")
    (F.HERE / "LANE-PLAN.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"lane plan: {a.lanes} lanes, wall clock about {span} h (pessimistic {span_w} h), machine {plan['machine_hours_total']} h, "
          f"disk about {plan['disk_gb_estimate']} GB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
