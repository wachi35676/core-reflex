"""Summary of a CORE root folder (CORE-OQ-RULE-2026-11-25.md section 6). Writes summary.md and summary.json.

    python -m core_reflex.summarize --root DIR [--arms reflex,coach,...]

The existing measures are loaded and computed by oq_trial.summarize.load (identically to the trial). The human likeness
readings come from the per step logs <root>/<arm>/core/*.jsonl.gz written by core_reflex.run.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import math
import statistics
import re
from pathlib import Path
from typing import Any

from oq_trial.summarize import COLS, LOWER_BETTER, PAIR_KEYS, load
from ufa.contract import STEP_S
from ufa.reflex.measure import exact_perm_one_sided, group_means

ARM_ORDER = ["reflex", "coach", "fix025", "fix050", "fix075", "fixall025", "fixall050", "fixall075", "handover"]
MIXES = ["fix025", "fix050", "fix075", "fixall025", "fixall050", "fixall075", "handover"]


def base_name(a: str) -> str:
    """Arm name without the reflex version suffix: fix050_v2 -> fix050."""
    return a[:-3] if a.endswith(("_v1", "_v2", "_v3")) else a


def is_mix(a: str) -> bool:
    return base_name(a) in MIXES


def reflex_name(arms: list[str]) -> str | None:
    """The reflex the mixes are judged against: reflex_v3, else reflex_v2 if it is in the root, else reflex."""
    for n in ("reflex_v3", "reflex_v2", "reflex"):
        if n in arms:
            return n
    return None
NEVER_WITHIN = 30
MIN_QUIET = 8
MAX_REALISED_YAW = 60.0      # Amendment 2c: more than the layer cap allows in one step, so a teleporter or respawn
MIN_GROUPS = 6
TELEPORT_M = 9.0             # a position change over this in one 0.133 s step is a teleporter or a respawn (see teleport_jumps)
TURN_CAP_DPS = 400.0


# ------------------------------------------------------------------ small stats
def pct(xs: list[float], q: float) -> float:
    if not xs:
        return float("nan")
    s = sorted(xs)
    i = (len(s) - 1) * q
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def mean(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def cv(xs: list[float]) -> float:
    if len(xs) < 2:
        return float("nan")
    m = mean(xs)
    return statistics.pstdev(xs) / m if m else float("nan")


def lag1(seqs: list[list[float]]) -> float:
    allx = [x for s in seqs for x in s]
    if len(allx) < 3:
        return float("nan")
    m = mean(allx)
    den = sum((x - m) ** 2 for x in allx)
    num = sum((s[i] - m) * (s[i + 1] - m) for s in seqs for i in range(len(s) - 1))
    return num / den if den else float("nan")


def fmt(v: Any, nd: int = 3) -> str:
    if v is None or (isinstance(v, float) and v != v):
        return "n/a"
    return f"{v:.{nd}f}" if isinstance(v, float) else str(v)


# ------------------------------------------------------------------ step log readings
def respawn_flags(rows: list[dict]) -> list[bool]:
    """Per step log row, True when the step is a respawn or restart step: the first alive step after any dead step (the game
    sets the view on respawn, so its yaw change is not a turn the agent made), or a flagged restart step (``rs``). Specified
    from the v1 rule on ("turn speed excludes death and respawn steps"); the 9 m and 60 deg rules stay as well."""
    out = []
    prev_alive = True                       # the first row of an episode follows no dead step
    for r in rows:
        alive = r.get("a") == 1
        out.append((alive and not prev_alive) or bool(r.get("rs")))
        prev_alive = alive
    return out


def teleport_jumps(stream_path: Path, n_rows: int) -> list[float] | None:
    """Per step log row i, the largest position change (game units) in step i or step i-1, from the obs stream written
    by core_reflex.run. A teleporter moves the body to a new place and sets the view, and the view change of that move can
    show up in the row of the same step or of the next one (measured on Open Quartz: both happen), so both rows are tagged.
    None when the stream is missing or unreadable (the caller then has only the old 60 deg rule)."""
    if not stream_path.exists():
        return None
    pos: dict[int, Any] = {}
    try:
        with gzip.open(stream_path, "rt", encoding="utf-8") as f:
            for x in f:
                d = json.loads(x) if x.strip() else {}
                o = d.get("obs") if isinstance(d, dict) else None
                if o and isinstance(d.get("i"), int):
                    pos[d["i"]] = (o.get("self") or {}).get("pos")
    except (OSError, ValueError, EOFError):
        return None
    step = []
    for i in range(n_rows):
        a, b = pos.get(i), pos.get(i + 1)
        step.append(math.dist(a, b) if a and b else 0.0)
    return [max(step[i], step[i - 1] if i else 0.0) for i in range(n_rows)]


def read_steps_named(root: Path, arm: str) -> list[tuple[int | None, list[dict]]]:
    eps = []
    for p in sorted(glob.glob(str(root / arm / "core" / "*.jsonl.gz"))):
        m = re.search(r"_g(\d+)_e(\d+)", Path(p).name)
        with gzip.open(p, "rt", encoding="utf-8") as f:
            rows = [json.loads(x) for x in f if x.strip()]
        sp = root / arm / "streams" / (Path(p).name.replace(".jsonl.gz", "") + ".a0.jsonl.gz")
        jumps = teleport_jumps(sp, len(rows))
        if jumps is not None:
            for r, j in zip(rows, jumps):
                r["tpj"] = j                               # largest position change in this or the previous step, game units
        eps.append((int(m.group(1)) if m else None, rows))
    return eps


def read_steps(root: Path, arm: str) -> list[list[dict]]:
    return [rows for _, rows in read_steps_named(root, arm)]


def crosshair_group_means(named: list[tuple[int | None, list[dict]]]) -> list[float]:
    """Amendment 2f: per episode median of the step reading "ce" (error to the enemy nearest the crosshair), then the
    mean over episodes within a group, one value per group."""
    per: dict[int, list[float]] = {}
    for g, rows in named:
        v = [float(r["ce"]) for r in rows if r.get("ce") is not None]
        if g is not None and v:
            per.setdefault(g, []).append(pct(v, 0.5))
    return [mean(per[g]) for g in sorted(per)]


BANDS = (("still", 0.0, 32.0), ("slow", 32.0, 192.0), ("fast", 192.0, 1e9))   # u/s; 32 units = 1 m, so 1 and 6 m/s


def speed_bands(allrows, mode="md", upm=32.0):
    """Fight steps by own horizontal speed at the start of the step (obs vel, units per second): still < 1 m/s,
    slow 1 to 6 m/s, fast > 6 m/s. Hits are attributed to the step they arrive on (the env returns the hit event on the
    step whose fire press produced it, hitscan), hits per shot = hit events / fire presses in the band."""
    if mode == "ce":
        # uniform definition for EVERY arm (coach included): alive steps with a perceived enemy, aim error = the per step
        # "ce" reading (degrees from the view to the perceived enemy nearest the crosshair, the same instrument for all arms)
        fight = [dict(r, er=r.get("ce")) for r in allrows
                 if r.get("a") == 1 and r.get("ce") is not None and r.get("sp") is not None]
    else:
        fight = [r for r in allrows if r.get("a") == 1 and r.get("md") == "fight" and r.get("sp") is not None]
    out = {"n": len(fight)}
    for name, lo, hi in BANDS:
        lo, hi = lo * upm / 32.0, hi * upm / 32.0           # the bands are 1 and 6 m/s: scaled to the game's units per metre (Open Quartz 32: unchanged)
        b = [r for r in fight if lo <= r["sp"] < hi]
        er = [r["er"] for r in b if r.get("er") is not None]
        shots = sum(1 for r in b if r["f"] == 1)
        out[name] = {"share": len(b) / len(fight) if fight else float("nan"), "aim_med": pct(er, 0.5),
                     "le3": sum(1 for e in er if e <= 3.0) / len(er) if er else float("nan"),
                     "fired": shots / len(b) if b else float("nan"),
                     "hps": sum(r.get("h", 0) for r in b) / shots if shots else float("nan")}
    out["moving_share"] = out["slow"]["share"] + out["fast"]["share"]
    return out


def human_readings(eps: list[list[dict]], upm: float = 32.0) -> dict[str, Any]:
    speed_all: list[float] = []
    speed_with: list[float] = []
    speed_without: list[float] = []
    ttfs: list[int] = []
    never = died = ended_ep = 0
    events = 0
    excluded_fast = 0
    excluded_tp = 0
    excluded_resp = 0
    excluded_kick = 0
    over_cap_non_tp = 0
    no_stream_rows = 0
    ho_open: list[int] = []
    strafe_steps = alive_steps = 0
    seg_lens: list[list[float]] = []
    flat_lens: list[float] = []
    switches = 0
    bursts: list[int] = []
    ho_lens: list[int] = []
    for rows in eps:
        quiet = 0
        run_key = None
        run_len = 0
        runs: list[tuple[int, int]] = []
        burst = 0
        resp = respawn_flags(rows)
        for i, r in enumerate(rows):
            alive = r["a"] == 1
            if not alive:
                quiet = 0
            if alive and "dy" in r and r["a1"] == 1:
                if abs(r["dy"]) > MAX_REALISED_YAW:
                    excluded_fast += 1                  # Amendment 2c: not a turn the layer allows
                elif r.get("tpj") is not None and r["tpj"] > TELEPORT_M * upm:
                    excluded_tp += 1                    # a teleporter set the view (position jump in this or the previous step)
                elif resp[i]:
                    excluded_resp += 1                  # respawn or restart step: the game set the view (counted after the two rules above)
                else:
                    if r.get("tpj") is None:
                        no_stream_rows += 1
                    sp = math.hypot(r["dy"], r["dp"]) / STEP_S
                    lk = r.get("lk")
                    if sp > TURN_CAP_DPS + 0.5 and isinstance(lk, (list, tuple)) and math.hypot(lk[0], lk[1]) / STEP_S <= TURN_CAP_DPS + 0.5:
                        excluded_kick += 1                  # the agent's own (applied) turn is within the cap, the rest is a view kick the game added
                        sp = math.hypot(lk[0], lk[1]) / STEP_S     # (weapon recoil): read the agent's turn on this step (games that log lk only)
                    if sp > TURN_CAP_DPS + 0.5:
                        over_cap_non_tp += 1
                    speed_all.append(sp)
                    (speed_with if r["pe"] else speed_without).append(sp)
            if alive:
                alive_steps += 1
                if r["mv"] in (3, 4):
                    strafe_steps += 1
            key = r["mv"] if alive and r["mv"] in (3, 4) else None
            if key is not None and key == run_key:
                run_len += 1
            else:
                if run_key is not None:
                    runs.append((run_key, run_len))
                run_key, run_len = key, (1 if key is not None else 0)
            if alive and r["f"] == 1:
                burst += 1
            else:
                if burst:
                    bursts.append(burst)
                burst = 0
            if alive and r["pe"] == 1:
                if quiet >= MIN_QUIET:
                    events += 1
                    hit = None
                    why = None
                    for j in range(i, min(len(rows), i + NEVER_WITHIN + 1)):
                        if rows[j]["a"] == 1 and rows[j]["f"] == 1:
                            hit = j - i
                            break
                        if rows[j]["a"] != 1:
                            why = "died"                # Amendment 2d: censored, not "never fired"
                            break
                    if hit is not None:
                        ttfs.append(hit)
                    elif why == "died":
                        died += 1
                    elif i + NEVER_WITHIN + 1 > len(rows):
                        ended_ep += 1                   # the episode ended inside the window
                    else:
                        never += 1
                quiet = 0
            elif alive:
                quiet += 1
            if r.get("hl") is not None:
                ho_lens.append(int(r["hl"]))
            if i == len(rows) - 1 and r.get("ho_open"):
                ho_open.append(int(r["ho_open"]))      # Amendment 2e: a handover still open at the last step
        if run_key is not None:
            runs.append((run_key, run_len))
        if burst:
            bursts.append(burst)
        lens = [float(n) for _, n in runs]
        seg_lens.append(lens)
        flat_lens += lens
        switches += sum(1 for x, y in zip(runs, runs[1:]) if x[0] != y[0])
    minutes = alive_steps * STEP_S / 60.0
    return {
        "alive_steps": alive_steps,
        "turn_speed_dps": {k: {"n": len(v), "median": pct(v, 0.5), "p90": pct(v, 0.9), "p99": pct(v, 0.99),
                               "max": max(v) if v else float("nan")}
                           for k, v in (("all", speed_all), ("enemy_perceived", speed_with),
                                        ("no_enemy", speed_without))},
        "turn_excluded_over_60deg": excluded_fast,
        "turn_excluded_teleport": excluded_tp,
        "turn_excluded_respawn": excluded_resp,
        "turn_game_kick_steps": excluded_kick,
        "turn_steps_without_position": no_stream_rows,
        "turn_steps_over_cap_non_teleport": over_cap_non_tp,
        "time_to_first_shot": {"events": events, "median_steps": pct([float(x) for x in ttfs], 0.5),
                               "fired": len(ttfs), "never_fired": never, "died_in_window": died,
                               "episode_ended_in_window": ended_ep,
                               # share among events whose 30 step window was complete and alive: never fired / (fired + never)
                               "never_within_30_share": (never / (len(ttfs) + never)) if (len(ttfs) + never) else float("nan")},
        "strafe": {"share_of_alive_steps": strafe_steps / alive_steps if alive_steps else float("nan"),
                   "segments": len(flat_lens), "mean_len_steps": mean(flat_lens), "cv_len": cv(flat_lens),
                   "switches_per_min": switches / minutes if minutes else float("nan"),
                   "lag1_autocorr": lag1(seg_lens)},
        "burst": {"n": len(bursts), "mean": mean(bursts),
                  "sd": statistics.pstdev(bursts) if len(bursts) > 1 else float("nan")},
        "handover_open_at_end": {"n": len(ho_open), "lengths": ho_open},
        "handover_lengths": {"n": len(ho_lens), "mean": mean(ho_lens),
                             "median": pct([float(x) for x in ho_lens], 0.5) if ho_lens else float("nan")},
    }


HOLD_TOL = 3.0          # the fire tolerance: "on target" means the start of step crosshair error is within this
CLOSE_M = 6.0           # close range for the retreat reading
AWAY_MPS = 1.0          # moving away means own radial speed under -1 m/s along the line of sight
BACK_KEY = 2            # contract move code of the back key (MOVE_BACK)


def _segments(rows: list[dict]) -> list[list[dict]]:
    """Maximal runs of consecutive alive steps with a perceived enemy nearest the crosshair and the SAME actor id (row
    field tid; logs without tid treat any unbroken perceived run as one target). Rows need ce."""
    segs: list[list[dict]] = []
    cur: list[dict] = []
    for r in rows:
        ok = r.get("a") == 1 and r.get("ce") is not None
        if ok and cur and r.get("tid") != cur[-1].get("tid"):
            segs.append(cur)
            cur = []
        if ok:
            cur.append(r)
        elif cur:
            segs.append(cur)
            cur = []
    if cur:
        segs.append(cur)
    return segs


def hold_readings(eps: list[list[dict]]) -> dict[str, Any]:
    """Hold, on target streaks, close range retreat, first swing and bursts, the SAME definition for every arm (all from
    the per step log: ce, ey, tid, dm, rv, mv, f). Definitions are fixed in analysis/V3-ITERATIONS.md.
      hold share     acquired = first step of a same target run with ce <= 3 deg. Share of the steps AFTER it in that run
                     (same target still perceived) with ce <= 3 deg, pooled over runs.
      streaks        maximal runs of consecutive on target steps (ce <= 3) on the same target: median, p90, longest.
      close retreat  steps with a perceived enemy and dm < 6 m: share with own radial speed under -1 m/s (rv), and the
                     share with the back key.
      first swing    median ce at steps 1 to 4 of every same target run (step 1 is the first perceived step), and the
                     overshoot rate: among runs of at least 6 steps, the share where the signed yaw error ey changes
                     sign against step 1 and exceeds 3 deg in absolute value at one of steps 2 to 6.
      bursts         maximal runs of consecutive alive steps with the fire key: mean, median, share of length 1."""
    acq = held = held_den = 0
    streaks: list[float] = []
    close = away = back = 0
    swing: list[list[float]] = [[], [], [], []]
    long_runs = over = 0
    bursts: list[float] = []
    for rows in eps:
        for seg in _segments(rows):
            on = [r["ce"] <= HOLD_TOL for r in seg]
            if True in on:
                i = on.index(True)
                after = on[i + 1:]
                acq += 1
                held += sum(after)
                held_den += len(after)
            run = 0
            for x in on + [False]:
                if x:
                    run += 1
                elif run:
                    streaks.append(float(run))
                    run = 0
            for k in range(min(4, len(seg))):
                swing[k].append(seg[k]["ce"])
            if len(seg) >= 6 and seg[0].get("ey") is not None:
                long_runs += 1
                e0 = seg[0]["ey"]
                if any(seg[k].get("ey") is not None and seg[k]["ey"] * e0 < 0 and abs(seg[k]["ey"]) > HOLD_TOL
                       for k in range(1, 6)):
                    over += 1
            for r in seg:
                if r.get("dm") is not None and r["dm"] < CLOSE_M:
                    close += 1
                    if r.get("rv") is not None and r["rv"] < -AWAY_MPS:
                        away += 1
                    if r.get("mv") == BACK_KEY:
                        back += 1
        burst = 0
        for r in rows:
            if r.get("a") == 1 and r.get("f") == 1:
                burst += 1
            else:
                if burst:
                    bursts.append(float(burst))
                burst = 0
        if burst:
            bursts.append(float(burst))
    return {
        "acquired_runs": acq, "hold_share": held / held_den if held_den else float("nan"), "hold_steps": held_den,
        "streak": {"n": len(streaks), "median": pct(streaks, 0.5), "p90": pct(streaks, 0.9),
                   "longest": max(streaks) if streaks else float("nan")},
        "close_retreat": {"steps_under_6m": close, "away_over_1mps_share": away / close if close else float("nan"),
                          "back_key_share": back / close if close else float("nan")},
        "first_swing": {"median_err_steps_1_to_4": [pct(v, 0.5) for v in swing], "runs": len(swing[0]),
                        "overshoot_rate": over / long_runs if long_runs else float("nan"), "runs_ge_6": long_runs},
        "bursts": {"n": len(bursts), "mean": mean(bursts), "median": pct(bursts, 0.5),
                   "single_share": sum(1 for b in bursts if b == 1.0) / len(bursts) if bursts else float("nan")},
    }


# ------------------------------------------------------------------ coach reproduction (Amendment 2b)
def repro_status(root: Path) -> dict[str, Any]:
    p = Path(root) / "coach_repro.json"
    if not p.exists():
        return {"ok": False, "why": "coach_repro.json is missing (run python -m core_reflex.check_coach_repro)"}
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:                                           # noqa: BLE001
        return {"ok": False, "why": f"coach_repro.json unreadable: {e!r}"}
    if d.get("identical") is True:
        return {"ok": True, "why": f"coach reproduces the earlier trial ({d.get('rows')} rows)"}
    return {"ok": False, "why": f"coach rows differ from the earlier trial ({len(d.get('diffs') or [])} diffs)"}


def provisional_banner(rs: dict[str, Any]) -> list[str]:
    return ["**WARNING: ALL VERDICTS BELOW ARE PROVISIONAL.** " + rs["why"] +
            ". The new path is not proven to be the same path as the earlier trial, so no verdict may be read.", ""]


# ------------------------------------------------------------------ tables
def arm_gain_acq(root: Path, arm: str) -> float | None:
    """Acquisition gain of the arm's own param block: the frozen PARAMS_V2 or PARAMS_V3, with the v2set or v3set override
    recorded in arm.json applied (none in a frozen run). None when the arm is neither v2 nor v3."""
    import dataclasses as dc
    from .config_v2 import PARAMS_V2
    from .config_v3 import PARAMS_V3
    ver = arm.rsplit("_", 1)[-1] if arm.endswith(("_v2", "_v3")) else None
    base = {"v2": PARAMS_V2, "v3": PARAMS_V3}.get(ver)
    if base is None:
        return None
    try:
        rec = json.loads((root / arm / "arm.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        rec = {}
    ov = rec.get("v3set" if ver == "v3" else "v2set") or ""
    if ov:
        base = dc.replace(base, **{k: float(v) for k, v in (x.split("=") for x in ov.split(","))})
    return float(base.gain_acq)


def group_hold_retreat(named: list[tuple[int | None, list[dict]]], groups: list[int]) -> dict[str, list[float]]:
    """Per seed group hold share and close range (<6 m) away share, from the same hold_readings, groups with data only."""
    out: dict[str, list[float]] = {"hold_share": [], "close_retreat_share": []}
    for g in groups:
        h = hold_readings([rows for gg, rows in named if gg == g])
        for key, v in (("hold_share", h["hold_share"]), ("close_retreat_share", h["close_retreat"]["away_over_1mps_share"])):
            if v == v:
                out[key].append(v)
    return out


def gm(rows: list[dict], key: str, groups: list[int]) -> list[float]:
    ok = [r for r in rows if r.get(key) == r.get(key) and r.get(key) is not None]
    gs = [g for g in groups if any(int(r["group"]) == g for r in ok)]
    return group_means(ok, key, gs) if gs else []


def arm_extra(rows: list[dict]) -> dict[str, float]:
    reflex = sum((r.get("owner_steps") or {}).get("reflex", 0) for r in rows)
    coach = sum((r.get("owner_steps") or {}).get("coach", 0) for r in rows)
    tot = reflex + coach
    hov = [((r.get("harness") or {}).get("handovers", 0)) for r in rows]
    return {"reflex_share": reflex / tot if tot else float("nan"), "handovers_per_ep": mean(hov) if rows else float("nan"),
            "handovers_total": sum(hov)}


def count_problems(root: Path, arms: list[str], data: dict, exp_groups: int, exp_k: int, check_logs: bool = True) -> tuple[list[str], list[str]]:
    """Rows per arm must be exp_groups x exp_k, exp_k in each group, and the step logs the same."""
    table, bad = [], []
    for a in arms:
        rows = data[a]
        per: dict[int, int] = {}
        for r in rows:
            per[int(r["group"])] = per.get(int(r["group"]), 0) + 1
        nlogs = len(glob.glob(str(root / a / "core" / "*.jsonl.gz")))
        want = exp_groups * exp_k
        ok = len(rows) == want and len(per) == exp_groups and all(v == exp_k for v in per.values()) and (nlogs == want or not check_logs)
        table.append(f"| {a} | {len(rows)} | {len(per)} | {sorted(per.values())} | {nlogs} | {'ok' if ok else 'FAIL'} |")
        if not ok:
            bad.append(f"{a}: {len(rows)} rows (want {want}), {len(per)} groups (want {exp_groups}), per group "
                       f"{sorted(per.values())} (want {exp_k} each), {nlogs} step logs (want {want})")
    return table, bad


def game_of(root: Path, arms: list[str]) -> tuple[str, str | None]:
    """The game and its disclosure line from the runs' arm.json (Open Quartz runs carry neither key)."""
    for a in arms:
        p = Path(root) / a / "arm.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            return d.get("game", "open_quartz"), d.get("disclosure")
    return "open_quartz", None


def summarize(root: Path, arms: list[str], exp_groups: int = 6, exp_k: int = 6, check_logs: bool = True) -> tuple[str, dict]:
    data = {a: load(root, a) for a in arms}
    groups = sorted({int(r["group"]) for a in arms for r in data[a]})
    J: dict[str, Any] = {"root": str(root), "arms": arms, "groups": groups, "table": {}, "human": {}, "pairs": [],
                         "verdicts": {}, "checks": {}}
    rs = repro_status(root)
    J["coach_repro"] = rs
    game, disclosure = game_of(root, arms)
    upm = 32.0
    if game != "open_quartz":
        from .config_games import ALL_CONFIGS_V3
        upm = ALL_CONFIGS_V3[game].units_per_m
    out = [f"# CORE on {'Open Quartz' if game == 'open_quartz' else game}: summary (exploration, not registered)", ""]
    if disclosure:
        out += [f"**Disclosure:** {disclosure}", ""]
        J["disclosure"] = disclosure
    J["game"] = game
    ctab, cbad = count_problems(root, arms, data, exp_groups, exp_k, check_logs)
    out += [f"Row counts (expected {exp_groups} groups x {exp_k} episodes = {exp_groups * exp_k} rows and step logs per arm)", "",
            "| arm | rows | groups | rows per group | step logs | status |", "|---|---|---|---|---|---|"] + ctab + [""]
    J["count_check"] = {"ok": not cbad, "problems": cbad, "expected": [exp_groups, exp_k]}
    if cbad:
        J["verdicts"], J["pairs"], J["checks"] = {}, [], {}
        return "\n".join(out + ["**FAIL: the row counts above do not match the registered design. NO verdict, pair test, "
                                "best arm or check is given.**", ""] + [f"- {b}" for b in cbad]) + "\n", J
    if not rs["ok"]:
        out += provisional_banner(rs)
    else:
        out += [f"Coach reproduction check: {rs['why']}.", ""]
    out += [f"Root {root}. Seed groups {groups}. Means over the group means (hits per shot from totals). "
           "Aim error is the mean of group means of episode medians.", ""]
    cols = [c for c in COLS if c[0] not in ("net_share", "coach_aim_overridden")]
    out += ["| arm | episodes | " + " | ".join(c[1] for c in cols) + " | reflex share | handovers/ep |",
            "|" + "---|" * (len(cols) + 4)]
    for a in arms:
        rows = data[a]
        cells, rec = [], {}
        for key, _ in cols:
            if key == "hits_per_shot":
                sh = sum(r["shots"] for r in rows)
                v = sum(r["hits"] for r in rows) / sh if sh else float("nan")
            else:
                v = mean(gm(rows, key, groups))
            rec[key] = v
            cells.append(fmt(v, 3 if key in ("hits_per_shot", "fire_with_share", "fire_without_share") else 2))
        ex = arm_extra(rows)
        rec.update(ex)
        rec["episodes"] = len(rows)
        J["table"][a] = rec
        out.append(f"| {a} | {len(rows)} | " + " | ".join(cells) + f" | {fmt(ex['reflex_share'])} | "
                   f"{fmt(ex['handovers_per_ep'], 2)} |")
    # best arm
    def keyf(a):
        t = J["table"][a]
        return (t["visible_hits"], t["kills"], -t["deaths"])
    best = max(arms, key=keyf) if arms else None
    J["best_arm"] = best
    out += ["", f"Best arm (highest visible hits, ties by kills then fewer deaths): **{best}**" + ("" if rs["ok"] else " (PROVISIONAL)"), ""]

    # restarts (one life games with in-episode restart on): printed only when some episode record carries the key
    if any("restarts" in r for a in arms for r in data[a]):
        out += ["## Restarts (one life game, in-episode restart)", "",
                "Restart steps are flagged rs=1 in the step logs, are dead steps (a=0), and sit in no alive step measure. They count "
                "toward the step budget as dead steps do. Each restart is one death.", "",
                "| arm | episodes | restarts | restart steps | mean restarts per episode | episodes with a restart | forced dead |",
                "|---|---|---|---|---|---|---|"]
        J["restarts"] = {}
        for a in arms:
            rr = data[a]
            nr = sum(int(r.get("restarts", 0)) for r in rr)
            ns = sum(int(r.get("restart_steps", 0)) for r in rr)
            ne = sum(1 for r in rr if int(r.get("restarts", 0)) > 0)
            nf = sum(int(r.get("restart_forced_dead", 0)) for r in rr)
            J["restarts"][a] = {"restarts": nr, "restart_steps": ns, "episodes_with_restart": ne, "forced_dead": nf, "episodes": len(rr)}
            out.append(f"| {a} | {len(rr)} | {nr} | {ns} | {fmt(nr / len(rr) if rr else float('nan'), 2)} | {ne} | {nf} |")
        out.append("")

    # pairs
    if len(groups) >= 2:
        RF = reflex_name(arms)
        ref = [x for x in ("coach", RF) if x and x in data]
        pairs = []
        for A in arms:
            for B in ref:
                if A != B:
                    pairs.append((A, B))
        if RF and RF != "reflex_v1" and "reflex_v1" in data and (RF, "reflex_v1") not in pairs:
            pairs.append((RF, "reflex_v1"))
        if RF == "reflex_v3" and "reflex_v2" in data and (RF, "reflex_v2") not in pairs:
            pairs.append((RF, "reflex_v2"))              # reflex_v3 better than reflex_v2 (the direction rule section 4 asks)
        if "random" in data:       # supplementary arm added after the rule (2026-11-26): reflex and coach better than random
            for A in (RF, "coach"):
                if A and A in data and (A, "random") not in pairs:
                    pairs.append((A, "random"))
        out += ["## Pairs (A better than B, exact one sided permutation over group means, no correction)", "",
                "| A vs B | measure | mean A | mean B | p | better at p<=0.05 | n groups A/B |", "|---|---|---|---|---|---|---|"]
        for A, B in pairs:
            for key in PAIR_KEYS:
                xa, xb = gm(data[A], key, groups), gm(data[B], key, groups)
                if len(xa) < 2 or len(xb) < 2:
                    continue
                if key in LOWER_BETTER:
                    t = exact_perm_one_sided([-x for x in xa], [-x for x in xb])
                    ma, mb = -t["mean_a"], -t["mean_b"]
                else:
                    t = exact_perm_one_sided(xa, xb)
                    ma, mb = t["mean_a"], t["mean_b"]
                few = len(xa) < MIN_GROUPS or len(xb) < MIN_GROUPS
                J["pairs"].append({"a": A, "b": B, "key": key, "mean_a": ma, "mean_b": mb, "p": t["p"],
                                   "n_a": len(xa), "n_b": len(xb), "fewer_than_six": few})
                out.append(f"| {A} vs {B} | {key} | {ma:.3f} | {mb:.3f} | {t['p']:.4f} | "
                           f"{'yes' if t['p'] <= 0.05 else 'no'} | {len(xa)}/{len(xb)}{' FEWER THAN 6' if few else ''} |")
        if "coach" in data and RF in data:
            out += ["", f"## Verdicts on visible hits (a mix adds something only if better than BOTH coach and {RF}, p <= 0.05)",
                    "", f"| mix | mean | vs coach (better p / worse p) | vs {RF} (better p / worse p) | verdict | n groups mix/coach/reflex |",
                    "|---|---|---|---|---|---|"]
            xc, xr = gm(data["coach"], "visible_hits", groups), gm(data[RF], "visible_hits", groups)
            for m in [a for a in arms if is_mix(a)]:
                xm = gm(data[m], "visible_hits", groups)
                if len(xm) < 2:
                    continue
                bc, wc = exact_perm_one_sided(xm, xc)["p"], exact_perm_one_sided(xc, xm)["p"]
                br, wr = exact_perm_one_sided(xm, xr)["p"], exact_perm_one_sided(xr, xm)["p"]
                if bc <= 0.05 and br <= 0.05:
                    v = "ADDS SOMETHING"
                elif br <= 0.05 and wc <= 0.05:
                    v = "in between (better than reflex, worse than coach)"
                elif bc <= 0.05:
                    v = "better than coach only (in between)"
                elif br <= 0.05:
                    v = "better than reflex only (in between)"
                elif wc <= 0.05 and wr <= 0.05:
                    v = "worse than both"
                elif wc <= 0.05:
                    v = "worse than coach, not separable from reflex"
                else:
                    v = "no separation from either"
                few = min(len(xm), len(xc), len(xr)) < MIN_GROUPS
                if not rs["ok"]:
                    v = "PROVISIONAL (coach repro not proven): " + v
                if few:
                    v += " (FEWER THAN 6 GROUPS)"
                J["verdicts"][m] = {"mean": mean(xm), "p_better_coach": bc, "p_worse_coach": wc,
                                    "p_better_reflex": br, "p_worse_reflex": wr, "verdict": v,
                                    "n_groups": [len(xm), len(xc), len(xr)], "provisional": not rs["ok"]}
                out.append(f"| {m} | {mean(xm):.2f} | {bc:.4f} / {wc:.4f} | {br:.4f} / {wr:.4f} | {v} | "
                           f"{len(xm)}/{len(xc)}/{len(xr)} |")
    else:
        out += ["Fewer than two seed groups: permutation tests and verdicts skipped.", ""]

    # human likeness
    out += ["", "## Human-likeness readings (descriptive, from the realised view and move keys, pooled over episodes)", ""]
    named = {a: read_steps_named(root, a) for a in arms}
    hum = {a: human_readings([rows for _, rows in named[a]], upm) for a in arms}
    J["human"] = hum
    J["crosshair_aim_err"] = {a: crosshair_group_means(named[a]) for a in arms}
    out += ["Turn speed excludes steps whose realised yaw change exceeds 60 deg, teleport steps and respawn or restart steps (first alive step after a dead step, or a restart step); counts below. "
            "Time to first shot: events where the agent died or the episode ended inside the 30 step window are censored "
            "and counted apart from never fired; the never share is never / (fired + never).", ""]
    out += ["| arm | turn deg/s p50 | p90 | p99 | max | p99 no enemy | p99 with enemy | ttfs median (steps) | events | never within 30 | "
            "strafe share | strafe seg mean | seg CV | switches/min | lag1 | burst mean | burst sd |", "|" + "---|" * 17]
    for a in arms:
        h = hum[a]
        ts = h["turn_speed_dps"]
        out.append(f"| {a} | {fmt(ts['all']['median'], 1)} | {fmt(ts['all']['p90'], 1)} | {fmt(ts['all']['p99'], 1)} | "
                   f"{fmt(ts['all']['max'], 1)} | {fmt(ts['no_enemy']['p99'], 1)} | {fmt(ts['enemy_perceived']['p99'], 1)} | "
                   f"{fmt(h['time_to_first_shot']['median_steps'], 1)} | {h['time_to_first_shot']['events']} | "
                   f"{fmt(h['time_to_first_shot']['never_within_30_share'])} | {fmt(h['strafe']['share_of_alive_steps'])} | "
                   f"{fmt(h['strafe']['mean_len_steps'], 2)} | {fmt(h['strafe']['cv_len'])} | "
                   f"{fmt(h['strafe']['switches_per_min'], 1)} | {fmt(h['strafe']['lag1_autocorr'])} | "
                   f"{fmt(h['burst']['mean'], 2)} | {fmt(h['burst']['sd'], 2)} |")
    out += ["", "Own speed bands over alive steps with a perceived enemy, the SAME definition for every arm (aim error = ce, "
            "the perceived enemy nearest the crosshair, from the per step log of that arm, so the coach has its own rows) (own horizontal speed at the start of the step from obs vel; still < 1 m/s, "
            "slow 1 to 6 m/s, fast > 6 m/s at 32 units per m). Hits are attributed to the step they arrive on, hits per shot "
            "= hit events / fire presses in the band.", "",
            "| arm | fight steps | moving share | band | share | aim err med | share <=3 deg | fired | hits/shot |", "|" + "---|" * 9]
    for a in arms:
        sb = speed_bands([r for _, rows in named[a] for r in rows], mode="ce", upm=upm)
        for n in ("still", "slow", "fast"):
            x = sb[n]
            out.append(f"| {a} | {sb['n']} | {fmt(sb['moving_share'], 2)} | {n} | {fmt(x['share'], 2)} | {fmt(x['aim_med'], 2)} | "
                       f"{fmt(x['le3'], 2)} | {fmt(x['fired'], 2)} | {fmt(x['hps'], 3)} |")
    out += ["", "Turn cap check, EVERY arm (rule: the realised turn, yaw and pitch together, must be at most 400 deg/s on every step "
            f"that is not a teleport; a teleport is a position change over {TELEPORT_M:g} m in this or the previous step, "
            "counted below; the 60 deg yaw rule above is kept as well).", "",
            "| arm | max deg/s (non teleport) | steps over 400 | teleport steps excluded | over 60 deg excluded | respawn steps excluded | steps without position data | check |",
            "|---|---|---|---|---|---|---|---|"]
    J["turn_cap_check"] = {}
    for a in arms:
        h = hum[a]
        mx = h["turn_speed_dps"]["all"]["max"]
        ok = (mx <= TURN_CAP_DPS + 0.5) if mx == mx else None
        J["turn_cap_check"][a] = {"max": mx, "over_cap_steps": h["turn_steps_over_cap_non_teleport"],
                                  "teleport_excluded": h["turn_excluded_teleport"],
                                  "respawn_excluded": h["turn_excluded_respawn"], "game_kick_steps": h.get("turn_game_kick_steps", 0), "ok": ok}
        out.append(f"| {a} | {fmt(mx, 1)} | {h['turn_steps_over_cap_non_teleport']} | {h['turn_excluded_teleport']} | "
                   f"{h['turn_excluded_over_60deg']} | {h['turn_excluded_respawn']} | {h['turn_steps_without_position']} | "
                   f"{'PASS' if ok else ('**FAIL**' if ok is False else 'n/a')} |")
    out += ["", "| arm | turn steps over 60 deg excluded | ttfs fired | never fired | died in window | episode ended in window | "
            "aim err to crosshair-nearest (mean of group means) | n groups |", "|---|---|---|---|---|---|---|---|"]
    for a in arms:
        t = hum[a]["time_to_first_shot"]
        cg = J["crosshair_aim_err"][a]
        out.append(f"| {a} | {hum[a]['turn_excluded_over_60deg']} | {t['fired']} | {t['never_fired']} | {t['died_in_window']} | "
                   f"{t['episode_ended_in_window']} | {fmt(mean(cg), 2)} | {len(cg)}{' FEWER THAN 6' if len(cg) < MIN_GROUPS else ''} |")
    out += ["", "The main table's aim err med is the old measure (nearest enemy by distance) and stays the comparison "
                "measure. The crosshair column above is extra."]
    hold = {a: hold_readings([rows for _, rows in named[a]]) for a in arms}
    J["hold"] = hold
    out += ["", "## Hold, streaks, close range retreat, first swing and bursts (same definition for every arm, see hold_readings)", "",
            "| arm | hold share | streak median | p90 | longest | close (<6 m) away >1 m/s | close back key | first swing err steps 1-4 | overshoot | burst mean | burst median | single shots |",
            "|" + "---|" * 12]
    for a in arms:
        x = hold[a]
        fs = x["first_swing"]["median_err_steps_1_to_4"]
        out.append(f"| {a} | {fmt(x['hold_share'])} | {fmt(x['streak']['median'], 1)} | {fmt(x['streak']['p90'], 1)} | "
                   f"{fmt(x['streak']['longest'], 0)} | {fmt(x['close_retreat']['away_over_1mps_share'])} | "
                   f"{fmt(x['close_retreat']['back_key_share'])} | {' / '.join(fmt(v, 1) for v in fs)} | "
                   f"{fmt(x['first_swing']['overshoot_rate'])} | {fmt(x['bursts']['mean'], 2)} | {fmt(x['bursts']['median'], 1)} | "
                   f"{fmt(x['bursts']['single_share'])} |")
    HO = next((a for a in arms if base_name(a) == "handover"), None)
    if HO:
        hl = hum[HO]["handover_lengths"]
        out += ["", f"Handover ({HO}): {J['table'][HO]['handovers_total']} handovers over {J['table'][HO]['episodes']} "
                    f"episodes; segment lengths (steps) n {hl['n']}, mean {fmt(hl['mean'], 2)}, median {fmt(hl['median'], 1)}."]
        oa = hum[HO]["handover_open_at_end"]
        out += [f"Handovers still open at the last step: {oa['n']} (open lengths in steps {oa['lengths']}); these are not in the lengths above."]
    # checks on the reflex alone
    RFC = reflex_name(arms)
    if RFC:
        h, t = hum[RFC], J["table"][RFC]
        sbm = speed_bands([r for _, rows in named[RFC] for r in rows], mode="ce", upm=upm)
        chk = {
            "p99_turn_at_most_400": h["turn_speed_dps"]["all"]["p99"] <= 400.0,
            "median_ttfs_at_least_1_step": (h["time_to_first_shot"]["median_steps"] >= 1.0
                                             if h["time_to_first_shot"]["median_steps"] == h["time_to_first_shot"]["median_steps"] else None),
            "fire_share_without_enemy_zero": t["fire_without_share"] == 0.0,
            "strafe_cv_above_0.2": (h["strafe"]["cv_len"] > 0.2 if h["strafe"]["cv_len"] == h["strafe"]["cv_len"] else None),
            "moving_share_at_least_0.6_velocity_based": (sbm["moving_share"] >= 0.6 if sbm["moving_share"] == sbm["moving_share"] else None),
        }
        if RFC == "reflex_v3" and "reflex_v2" in hold:
            # rule section 4: reflex_v3 better than reflex_v2 on hold share (higher) and close range retreat share (lower),
            # exact one sided permutation over group means, same definition as the readings above
            gh3, gh2 = group_hold_retreat(named[RFC], groups), group_hold_retreat(named["reflex_v2"], groups)
            out += ["", "## reflex_v3 better than reflex_v2 on hold and close range retreat (group means, exact one sided permutation)", "",
                    "| measure | mean v3 | mean v2 | p (v3 better) | n groups v3/v2 |", "|---|---|---|---|---|"]
            for key, lower in (("hold_share", False), ("close_retreat_share", True)):
                x3, x2 = gh3[key], gh2[key]
                if len(x3) < 2 or len(x2) < 2:
                    continue
                t = exact_perm_one_sided([-x for x in x3], [-x for x in x2]) if lower else exact_perm_one_sided(x3, x2)
                m3, m2 = (-t["mean_a"], -t["mean_b"]) if lower else (t["mean_a"], t["mean_b"])
                J["pairs"].append({"a": RFC, "b": "reflex_v2", "key": key, "mean_a": m3, "mean_b": m2, "p": t["p"],
                                   "n_a": len(x3), "n_b": len(x2), "fewer_than_six": min(len(x3), len(x2)) < MIN_GROUPS})
                out.append(f"| {key} | {m3:.3f} | {m2:.3f} | {t['p']:.4f} | {len(x3)}/{len(x2)} |")
        ga = arm_gain_acq(root, RFC)
        chk["acquisition_gain_at_most_0.7"] = (ga <= 0.7) if ga is not None else None
        if RFC == "reflex_v3" and "reflex_v2" in hold:
            h2 = hold["reflex_v2"]
            chk["hold_share_above_reflex_v2_pooled"] = (hold[RFC]["hold_share"] > h2["hold_share"]
                                                        if hold[RFC]["hold_share"] == hold[RFC]["hold_share"] and h2["hold_share"] == h2["hold_share"] else None)
            a3, a2 = hold[RFC]["close_retreat"]["away_over_1mps_share"], h2["close_retreat"]["away_over_1mps_share"]
            chk["close_retreat_below_reflex_v2_pooled"] = (a3 < a2) if a3 == a3 and a2 == a2 else None
        J["checks"] = chk
        out += ["", f"## Human-likeness checks for the reflex alone ({RFC}; stated in advance, not used to tune)" +
                ("" if rs["ok"] else " (PROVISIONAL, coach repro not proven)"), ""]
        out += [f"- {k}: {'PASS' if v else ('FAIL' if v is False else 'n/a (no data)')}" for k, v in chk.items()]
    return "\n".join(out) + "\n", J


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--arms", default=None)
    ap.add_argument("--expect", default="6x6", help="expected groups x episodes per arm, e.g. 6x6 (smokes: 1x2)")
    a = ap.parse_args(argv)
    root = Path(a.root)
    if a.arms:
        arms = a.arms.split(",")
    else:
        found = [x.name for x in root.iterdir() if (x / "episodes.jsonl").exists()]
        arms = [x for x in ARM_ORDER if x in found] + sorted(x for x in found if x not in ARM_ORDER)
    eg, ek = (int(x) for x in a.expect.split("x"))
    text, J = summarize(root, arms, eg, ek)
    from .games import GAMES, is_blind_root
    is_blind = bool(GAMES.get(J.get("game"), {}).get("blind"))
    if is_blind:
        if not is_blind_root(root):
            raise SystemExit(f"{J.get('game')} results are behind the blind wall: the root must be under the blind folders")
    (root / "summary.md").write_text(text, encoding="utf-8")
    (root / "summary.json").write_text(json.dumps(J, indent=1, default=str), encoding="utf-8")
    if is_blind:       # blind wall: the summary stays in the blind folder, nothing is printed
        print(f"blind wall: summary written to {root / 'summary.md'}, not printed")
    else:
        print(text)


if __name__ == "__main__":
    main()
