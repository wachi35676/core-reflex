r"""Analysis of the full runs, as registered in D:\wt\core-reflex\REGISTRATION-FULL-RUNS-2026-12-17.md (sections 7 to 11).

Three commands.

  analyse_full_runs.py write-plan --runner-tree TREE --out PLAN.json [--primary-reading kept|strict] [--no-fairness]
      Writes the final analysis plan from the runner tree's lists/ and lists-strict/ (checked against lists/LISTS-INDEX.json, the
      registry and the 6.3 list rules), with every list, the index, the registry and the timing tables pinned by sha256, and the final
      unit folders named as paths only (never opened). Committed by name before the first reserved seed (review 2 P1-4).

  analyse_full_runs.py make-manifest --plan PLAN.json --out MANIFEST.json
      Hashes exactly the files the analysis will read (registry, main comparison lists, decision time tables, and the named files of each
      runner unit) and writes them, with the plan, into a manifest. Every reserved group guard runs BEFORE any evaluator row is opened.

  analyse_full_runs.py analyse --manifest MANIFEST.json --out DIR [--apply-leave-rule]
      Refuses if any file of the manifest is missing or hashes differently, and reads no file that is not in the manifest. Writes
      DIR/results.json and DIR/TABLES.md. The analysis never writes or refreshes a manifest.

Modes (field "mode" of the plan): "development" reads only spent development units and refuses every reserved group of the game
(B+70..99, B+30070..99, B+60070..93); every output is stamped DEVELOPMENT DATA. "final" requires exactly the registered groups
(armed B+60070..79, clean B+60070..72, launch seed 10 x (B+60070) + 9) and refuses B+60080..93 always.

Choices the registration leaves open are fixed here and listed in README.md, section "Choices made where the registration is silent".
No em dashes in this file."""
from __future__ import annotations

import argparse
import csv
import datetime as _dt
import gzip
import hashlib
import itertools
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

VERSION = "analyse_full_runs 1.5 2026-12-16"
REGISTRATION = r"D:\wt\core-reflex\REGISTRATION-FULL-RUNS-2026-12-17.md (revision of commit d976c31; second review 695991e)"

# ---------------------------------------------------------------------------------------------------------------------------------
# Registered constants
# ---------------------------------------------------------------------------------------------------------------------------------
# section 2.1: game -> (block, engine family, base group B)
GAMES = {
    "nazi_zombies_portable": ("A", "Quake", 472600), "world_of_padman": ("A", "Quake", 470600),
    "last_line": ("A", "Browser, Babylon.js", 472900), "survive_the_night": ("A", "Browser, three.js", 473000),
    "dungeon_of_quake": ("A", "Own engine", 473700), "openfire": ("A", "Godot", 475700),
    "xo_beta": ("A", "Browser, three.js", 476400), "librequake": ("A", "Quake", 472800),
    "chaosesque_anthology": ("A", "Quake", 475000), "cube_2_sauerbraten": ("A", "Cube", 470300),
    "nquake": ("A", "Quake", 474400), "audioquake": ("A", "Quake", 471600),
    "ashworth_station": ("A", "Browser, three.js", 471300), "warsow": ("A", "Quake", 476300),
    "astra_floor": ("A", "Browser, three.js", 471500), "dead_signal_exclusion_zone": ("A", "Browser, three.js", 472500),
    "inexor": ("A", "Cube", 475300), "ballpoint_breach": ("A", "Browser, three.js", 471700),
    "sandstorm_cla_go": ("A", "Browser, three.js", 472700), "nexuiz": ("A", "Quake", 475500),
    "cube": ("B", "Cube", 470900), "alien_arena": ("B", "Quake", 471000), "xonotic": ("B", "Quake", 470800),
    "openarena": ("B", "Quake", 475600), "rexuiz_nexuiz_classic": ("B", "Quake", 475900), "assaultcube": ("B", "Cube", 471400),
    "red_eclipse": ("B", "Cube", 470700), "blue_nebula": ("B", "Cube", 472200),
    "vortex_arena": ("C", "Godot", 476200), "et_legacy": ("C", "Quake", 475100), "unvanquished": ("C", "Quake", 473600),
    "theasis": ("C", "Browser, Babylon.js", 474500), "irr_chung": ("C", "Irrlicht", 475400),
}
ARMS = ("coach5l_v3", "coach7_v3", "reflex_v3", "random", "split_v3", "noisesplit_v3",
        "handover_v3", "noisehandover_v3", "handover8_v3", "noisehandover8_v3")          # section 3
CONFIRM_ARMS = ("coach5l_v3", "reflex_v3", "random", "split_v3", "noisesplit_v3")          # section 2.2 item 5
KINDS = ("P", "R", "RP")
ALL = "all"                                                                                # "all confirmed bugs" (T1, 9.4 item 14)
K_EPISODES = 3
STEPS = 1000
N_RUNS_FINAL = 10
N_CLEAN_FINAL = 3
MARGIN = 0.10                                                                              # 7.5
ALPHA = 0.05
EXACT_MAX = 20                                                                             # 8.2 item 3
MC_DRAWS = 1_000_000
N_BOOT = 10_000
TOL = 1e-12
STEP_BAR_MS = 133.3                                                                        # 8.3 item 3
FAST_BAR_MS = 16.7
TIME_STEPS = (250, 500, 750, 1000)                                                         # 9.4 item 1
SEED_PERM, SEED_BOOT = 20261217, 20261218                                                  # 8.2 items 3 and 5
SEED_FAM_BOOT = 20261219                                                                   # 9.1
SEED_KEPT_PERM, SEED_KEPT_BOOT = 20261220, 20261221                                        # 9.2 (second repeat, T2 to T10, the second reading)
READINGS = ("kept", "strict")                                                              # plan key primary_reading (D281o; review 2 P1-4)
SEED_DESC = 20261299                                                                       # unregistered descriptive comparisons (README)
MC_CHUNK = 50_000

# section 8.1: (id, question, a, b, kind, shifted)
TESTS = (
    ("T1", "RQ1", "coach5l_v3", "random", ALL, False),
    ("T2", "RQ2", "coach5l_v3", "reflex_v3", "P", False),
    ("T3", "RQ2", "reflex_v3", "coach5l_v3", "R", False),
    ("T4", "RQ3", "split_v3", "coach5l_v3", "RP", False),
    ("T5", "RQ3", "split_v3", "reflex_v3", "RP", False),
    ("T6", "RQ3", "split_v3", "reflex_v3", "P", False),
    ("T7", "RQ3", "split_v3", "coach5l_v3", "P", True),
    ("T8", "RQ3", "split_v3", "coach5l_v3", "R", False),
    ("T9", "RQ3", "split_v3", "reflex_v3", "R", True),
    ("T10", "RQ4", "split_v3", "noisesplit_v3", "RP", False),
)


class Refused(SystemExit):
    pass


def refuse(why: str):
    raise Refused(f"refused, analyse_full_runs: {why}")


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canon(x) -> str:
    """The runner's row hash (runner_f4/common_f4.py canon)."""
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


# ---------------------------------------------------------------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------------------------------------------------------------
def _sign_rows(n: int, start: int, stop: int) -> np.ndarray:
    """Rows start..stop-1 of the full sign table of n units: bit j of the row number is unit j, 0 = plus, 1 = minus."""
    idx = np.arange(start, stop, dtype=np.int64)[:, None]
    bits = (idx >> np.arange(n, dtype=np.int64)[None, :]) & 1
    return 1.0 - 2.0 * bits


def signflip_p(d, exact_max: int = EXACT_MAX, draws: int = MC_DRAWS, seed=None) -> dict:
    """One sided paired permutation test by sign flips (8.2 item 3). H1: mean(d) > 0.
    T and every T* are computed by the same expression, mean over units of (sign x d); T* >= T - 1e-12 counts as at least T.
    n <= exact_max: all 2**n patterns, the observed pattern included, p = count / 2**n.
    n > exact_max: `draws` patterns from numpy.random.default_rng(seed); each pattern is one row of rng.random((rows, n)), sign plus where
    the uniform is below 0.5; rows are drawn in chunks of MC_CHUNK in row order, which gives the same numbers as one draw of shape
    (draws, n) because Generator.random consumes one 64 bit word per value. p = (1 + count) / (1 + draws)."""
    d = np.asarray(d, dtype=float)
    n = d.size
    if n == 0:
        return {"n": 0, "T": None, "p": 1.0, "method": "none", "patterns": 0}
    T = float((np.ones((1, n)) * d[None, :]).mean(axis=1)[0])
    if n <= exact_max:
        total, count, step = 1 << n, 0, 1 << 16
        for s in range(0, total, step):
            e = _sign_rows(n, s, min(total, s + step))
            count += int(np.count_nonzero((e * d[None, :]).mean(axis=1) >= T - TOL))
        return {"n": n, "T": T, "p": count / total, "method": "exact", "patterns": total, "count": count}
    if seed is None:
        refuse("a Monte Carlo permutation test needs its registered seed")
    rng = np.random.default_rng(seed)
    count, done = 0, 0
    while done < draws:
        m = min(MC_CHUNK, draws - done)
        e = np.where(rng.random((m, n)) < 0.5, 1.0, -1.0)
        count += int(np.count_nonzero((e * d[None, :]).mean(axis=1) >= T - TOL))
        done += m
    return {"n": n, "T": T, "p": (1 + count) / (1 + draws), "method": "monte carlo", "patterns": draws, "count": count,
            "seed": list(seed) if isinstance(seed, (list, tuple)) else seed}


def bootstrap_ci(d, seed, n_boot: int = N_BOOT) -> dict:
    """Two sided 95 percent percentile bootstrap interval of mean(d) over units (8.2 item 5): n_boot resamples of the n units with
    replacement, indices rng.integers(0, n, size=(n_boot, n)) from numpy.random.default_rng(seed); percentiles by numpy.percentile with its
    default linear interpolation."""
    d = np.asarray(d, dtype=float)
    n = d.size
    if n == 0:
        return {"lo": None, "hi": None, "n_boot": 0}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = d[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return {"lo": float(lo), "hi": float(hi), "n_boot": n_boot, "seed": list(seed) if isinstance(seed, (list, tuple)) else seed}


def bca_ci(d, seed, n_boot: int = N_BOOT) -> dict:
    """BCa 95 percent interval beside the percentile interval (registration 16 item 10). The same resamples as bootstrap_ci (same seed and
    draw call); bias correction z0 from the share of resample means below the observed mean; acceleration from the jackknife of the mean.
    Undefined (None) when z0 is not finite, for example when every resample mean equals the observed mean."""
    from statistics import NormalDist
    d = np.asarray(d, dtype=float)
    n = d.size
    if n < 2:
        return {"lo": None, "hi": None, "why": "fewer than 2 units"}
    rng = np.random.default_rng(seed)
    means = np.sort(d[rng.integers(0, n, size=(n_boot, n))].mean(axis=1))
    theta = float(d.mean())
    share = float(np.mean(means < theta))
    if share <= 0.0 or share >= 1.0:
        return {"lo": None, "hi": None, "why": f"bias correction undefined (share below the mean {share})"}
    N = NormalDist()
    z0 = N.inv_cdf(share)
    jack = (d.sum() - d) / (n - 1)
    u = jack.mean() - jack
    den = 6.0 * float((u ** 2).sum()) ** 1.5
    acc = float((u ** 3).sum()) / den if den > 0 else 0.0
    out = []
    for q in (0.025, 0.975):
        z = N.inv_cdf(q)
        a2 = N.cdf(z0 + (z0 + z) / (1 - acc * (z0 + z)))
        out.append(float(np.percentile(means, 100 * a2)))
    return {"lo": out[0], "hi": out[1], "z0": z0, "acceleration": acc}


def skewness(d) -> float | None:
    """Sample skewness g1 = m3 / m2**1.5 (biased moments), for registration 8.2 item 9."""
    d = np.asarray(d, dtype=float)
    if d.size < 3:
        return None
    m = d.mean()
    m2 = float(((d - m) ** 2).mean())
    return float(((d - m) ** 3).mean()) / m2 ** 1.5 if m2 > 0 else 0.0


def holm(pvals: dict, alpha: float = ALPHA) -> dict:
    """Holm step down over the family (8.2 item 4). Returns per id: rank, threshold, rejected, adjusted p."""
    order = sorted(pvals, key=lambda k: (pvals[k], k))
    m = len(order)
    out, still, run_max = {}, True, 0.0
    for j, k in enumerate(order, start=1):
        thr = alpha / (m - j + 1)
        rej = still and pvals[k] <= thr
        if not rej:
            still = False
        run_max = max(run_max, min(1.0, (m - j + 1) * pvals[k]))
        out[k] = {"rank": j, "threshold": thr, "rejected": rej, "p_adjusted": run_max}
    return out


def a12(x, y) -> float | None:
    """Vargha and Delaney A12: P(X > Y) + 0.5 P(X = Y), over all pairs (ignores the pairing)."""
    x, y = list(x), list(y)
    if not x or not y:
        return None
    gt = sum(1 for a in x for b in y if a > b)
    eq = sum(1 for a in x for b in y if a == b)
    return (gt + 0.5 * eq) / (len(x) * len(y))


def run_label(diffs) -> dict:
    """9.4 item 9: exact paired sign flip over the runs of one game, one sided both ways, and the label."""
    d = np.asarray(diffs, dtype=float)
    if d.size == 0:
        return {"n_runs": 0, "label": "no runs"}
    up = signflip_p(d, exact_max=64)["p"]
    down = signflip_p(-d, exact_max=64)["p"]
    mean = float(d.mean())
    lab = "more" if up <= ALPHA and mean > 0 else "fewer" if down <= ALPHA and mean < 0 else "no clear difference"
    return {"n_runs": int(d.size), "diffs": [float(v) for v in d], "mean": mean, "sd": float(d.std(ddof=1)) if d.size > 1 else None,
            "p_more": up, "p_fewer": down, "label": lab}


# ---------------------------------------------------------------------------------------------------------------------------------
# Reserved group guards
# ---------------------------------------------------------------------------------------------------------------------------------
def reserved_ranges(base: int) -> list[range]:
    return [range(base + 70, base + 100), range(base + 30070, base + 30100), range(base + 60070, base + 60094)]


def never_ranges(base: int) -> list[range]:
    """Closed under every mode of this registration (5.2, 5.3)."""
    return [range(base + 70, base + 100), range(base + 30070, base + 30100), range(base + 60080, base + 60094)]


def in_ranges(g: int, rs) -> bool:
    return any(g in r for r in rs)


def number_hits(text: str, rs) -> list[int]:
    """Numbers in a path that name a group in rs, as a group (6 digits) or as an episode or launch seed (10 x group + k)."""
    hits = []
    for m in re.finditer(r"\d{6,8}", text):
        v = int(m.group(0))
        for cand in (v, v // 10):
            if in_ranges(cand, rs):
                hits.append(v)
    return hits


def guard_path(path: str, base: int, mode: str) -> None:
    """Before anything below a path is opened: in development mode no part of it may name a reserved group of the game or lie under a
    full run folder; in final mode no part may name a group closed under every mode."""
    p = str(path)
    rs = reserved_ranges(base) if mode == "development" else never_ranges(base)
    hits = number_hits(p, rs)
    if hits:
        refuse(f"path {p} names reserved groups {sorted(set(hits))}; skipped without opening")
    if mode == "development" and re.search(r"(^|[\\/])full([\\/]|$)", p):
        refuse(f"path {p} lies under a full run folder; development mode never reads it")


def guard_unit(unit: dict, game: str, base: int, mode: str, leg: str) -> list[int]:
    """The unit record's groups and launch seed against the registration, before any evaluator row is read."""
    groups = [int(g) for g in unit["groups"]]
    launch = int(unit["launch"])
    if unit.get("game") != game:
        refuse(f"{game} {leg}: unit record is of {unit.get('game')}")
    if mode == "development":
        bad = [g for g in [*groups, launch // 10] if in_ranges(g, reserved_ranges(base))]
        if bad:
            refuse(f"{game} {leg}: development unit names reserved groups {bad}")
        if unit.get("registration") not in (None, ""):
            refuse(f"{game} {leg}: a development unit carries a registration file")
    else:
        n = N_RUNS_FINAL if leg == "armed" else N_CLEAN_FINAL
        want = list(range(base + 60070, base + 60070 + n))
        if sorted(groups) != want:
            refuse(f"{game} {leg}: groups {groups} are not the registered {want[0]}..{want[-1]}")
        if launch != 10 * (base + 60070) + 9:
            refuse(f"{game} {leg}: launch seed {launch} is not the registered {10 * (base + 60070) + 9}")
        bad = [g for g in groups if in_ranges(g, never_ranges(base))]
        if bad:
            refuse(f"{game} {leg}: groups {bad} are closed under this registration")
    if int(unit.get("k", -1)) != K_EPISODES or int(unit.get("steps", -1)) != STEPS:
        refuse(f"{game} {leg}: unit k {unit.get('k')} steps {unit.get('steps')}, registered {K_EPISODES} and {STEPS}")
    return sorted(groups)


# ---------------------------------------------------------------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------------------------------------------------------------
UNIT_FILES = ("unit-f4.json", "DONE", "standing-f4.json", "kept-f4.json")
ARM_FILES = ("runner_f4.json", "episodes.jsonl")


def unit_file_list(root: Path, row: dict, unit: dict, fairness: bool, leg: str, mode: str = "final") -> list[Path]:
    """The files of a unit the analysis reads. A missing standing record refuses in final mode; in development mode the analysis lists the game
    as skipped."""
    out = [root / f for f in UNIT_FILES if (root / f).is_file()]
    if mode == "final" and leg == "armed" and not (root / "standing-f4.json").is_file():
        refuse(f"{root}: armed unit without standing-f4.json")
    ev = root / row["eval_output"]
    if not ev.is_file():
        return []
    out.append(ev)
    for arm in unit["arms"]:
        d = root / arm
        for f in ARM_FILES:
            if (d / f).is_file():
                out.append(d / f)
        if fairness:
            for sub in ("core", "streams"):
                if (d / sub).is_dir():
                    out += sorted(p for p in (d / sub).iterdir() if p.is_file() and ".cut-" not in p.name)
    return out


def make_manifest(plan_path: str, out_path: str) -> dict:
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    mode = plan["mode"]
    if mode not in ("development", "final"):
        refuse(f"mode {mode!r}")
    files: dict[str, str] = {}

    def add(p):
        p = str(Path(p).resolve())
        files[p] = sha256_file(p)
        return p

    reg_path = add(plan["registry"])
    reg = json.loads(Path(reg_path).read_text(encoding="utf-8"))
    for p, h in (plan.get("pins") or {}).items():
        if sha256_file(p) != h:
            refuse(f"pinned input {p} hashes {sha256_file(p)[:16]}, its pin is {h[:16]}")
    for t in plan.get("decision_time") or []:
        add(t["path"])
    if plan.get("whole_gate"):
        add(plan["whole_gate"])
    games = {}
    for g, spec in plan["games"].items():
        if g not in GAMES:
            refuse(f"{g} is not one of the 33 registered games")
        base = GAMES[g][2]
        row = reg["games"][g]
        if row["base"] != base:
            refuse(f"{g}: registry base {row['base']} differs from the registered table {base}")
        add(spec["list"])
        add(spec["strict_list"])
        ent = {"list": str(Path(spec["list"]).resolve()), "strict_list": str(Path(spec["strict_list"]).resolve())}
        for leg in ("armed", "clean"):
            root = spec.get(f"{leg}_root")
            if not root:
                ent[f"{leg}_root"] = None
                continue
            guard_path(root, base, mode)
            root = Path(root).resolve()
            if not (root / "unit-f4.json").is_file():                 # a unit never played (or its folder never made): the leave rule applies
                ent[f"{leg}_root"] = None
                ent[f"{leg}_missing"] = f"no unit record unit-f4.json in {root}"
                continue
            unit = json.loads((root / "unit-f4.json").read_text(encoding="utf-8"))["unit"]
            guard_unit(unit, g, base, mode, leg)
            fl = unit_file_list(root, row, unit, bool(plan.get("fairness")), leg, mode)
            if not fl:
                ent[f"{leg}_root"] = None
                ent[f"{leg}_missing"] = f"no evaluator output {row['eval_output']} in {root}"
                continue
            for p in fl:
                guard_path(str(p), base, mode)
                add(p)
            ent[f"{leg}_root"] = str(root)
        games[g] = ent
    man = {"manifest_of": VERSION, "made": _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "plan": plan, "plan_sha256": sha256_file(plan_path),
           "registry": reg_path, "games": games, "files": files}
    Path(out_path).write_text(json.dumps(man, indent=1), encoding="utf-8")
    return man


FULL_OUT = r"D:\fps-slr\core-mix-2026-12-06\runner-f4-2026-12-16\full"          # runner full_common.root(): OUT\full\<game>\<mode>
TIMING_TABLES = ((r"D:\wt\core-reflex\analysis\decision-time-2026-12-16\per-game.csv", "sweep2"),
                 (r"D:\wt\core-reflex\analysis\decision-time-2026-12-16\per-game-addendum-13.csv", "sweep13"))


def whole_gate_ids(sub: dict) -> dict:
    """9.4 item 16: game -> the combined bugs of the strict reading by the whole gate alone (SUBSET-33 kinds.RP.rp_whole_gate_only)."""
    out = {}
    for g, v in (sub.get("games") or {}).items():
        ids = ((v.get("kinds") or {}).get("RP") or {}).get("rp_whole_gate_only")
        if ids is None:
            refuse(f"{g}: the whole gate file holds no kinds.RP.rp_whole_gate_only")
        out[g] = [x["id"] if isinstance(x, dict) else x for x in ids]
    if not out:
        refuse("the whole gate file names no game")
    return out


def _git(tree: Path, *args) -> str:
    import subprocess
    return subprocess.run(["git", "-C", str(tree), *args], capture_output=True, text=True, check=True).stdout.strip()


def write_plan(tree: str, out_path: str, primary: str = "kept", fairness: bool = True, full_out: str = FULL_OUT,
               timing=TIMING_TABLES, check_git: bool = True, whole_gate: str | None = None) -> dict:
    """The final analysis plan (review 2 P1-4), written BEFORE the first reserved seed from the runner tree's lists. Reads only the
    registry, the list index, the 33 main and 33 strict list files and the timing tables; names the final unit folders as paths and never
    opens, lists or tests them. Deterministic output (no time stamp, LF), so the committed blob and the file hash agree."""
    if primary not in READINGS:
        refuse(f"primary_reading {primary!r}, it must be one of {READINGS}")
    tree = Path(tree).resolve()
    reg_p, pins_p, idx_p = tree / "REGISTRY-F4.json", tree / "REGISTRY-F4.pins.json", tree / "lists" / "LISTS-INDEX.json"
    idx = json.loads(idx_p.read_text(encoding="utf-8"))
    reg = json.loads(reg_p.read_text(encoding="utf-8"))
    if idx.get("registry_sha256") != sha256_file(reg_p):
        refuse(f"the list index names registry {str(idx.get('registry_sha256'))[:16]}, {reg_p} hashes {sha256_file(reg_p)[:16]}")
    if set(idx["games"]) != set(GAMES):
        refuse(f"the list index names {len(idx['games'])} games, not the 33 registered: {sorted(set(idx['games']) ^ set(GAMES))[:6]}")
    git = {}
    if check_git:
        dirty = _git(tree, "status", "--porcelain", "--", "lists", "lists-strict", reg_p.name, pins_p.name)
        if dirty:
            refuse(f"the runner tree has uncommitted list or registry files: {dirty[:300]}")
        git = {"runner_commit": _git(tree, "rev-parse", "HEAD"), "lists_and_registry_clean_in_git": True}
    pins, games, notes = {}, {}, []
    for g, (_, _, base) in GAMES.items():
        e, row = idx["games"][g], reg["games"][g]
        if row["base"] != base:
            refuse(f"{g}: registry base {row['base']} differs from the registered table {base}")
        lp, sp = (tree / "lists" / e["file"]).resolve(), (tree / "lists" / e["strict"]["file"]).resolve()
        for p, h in ((lp, e["sha256"]), (sp, e["strict"]["sha256"])):
            if sha256_file(p) != h:
                refuse(f"{p} hashes {sha256_file(p)[:16]}, the list index says {h[:16]}")
            pins[str(p)] = h
        armed = list(row["armed"])
        kept = [b for k in KINDS for b in row["kept"][k]]
        lst = check_list(g, json.loads(lp.read_text(encoding="utf-8")), armed, kept)
        st = check_list(g, json.loads(sp.read_text(encoding="utf-8")), armed, kept)
        if sorted(lst["confirmed"]) != sorted(st["confirmed"]):
            refuse(f"{g}: the strict list and the main list name different confirmed sets")
        bad = [K for K in KINDS if set(lst[K]) != set(row["kept"][K])]
        if bad:                                                        # 6.3: the kept list only, under either primary reading
            refuse(f"{g}: the kinds {bad} of lists/ differ from the registry row's kept kinds (6.3)")
        roots = {}
        for leg, m in (("armed", "armed"), ("clean", "disarmed")):
            r = str(Path(full_out) / g / m)
            guard_path(r, base, "final")
            roots[f"{leg}_root"] = r
        games[g] = {"list": str(lp), "strict_list": str(sp), **roots}
    seen = {}
    for path, sweep in timing:
        pins[str(Path(path).resolve())] = sha256_file(path)
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("sweep") == sweep and r.get("agent") == "coach5l_v3" and r.get("game") in GAMES:
                    seen.setdefault(r["game"], []).append(f"{Path(path).name} {sweep}")
    two = {g: v for g, v in seen.items() if len(v) > 1}
    if two:
        refuse(f"two coach5l_v3 timing rows for {sorted(two)[:5]}")
    no_time = [g for g in GAMES if g not in seen]
    if no_time:
        notes.append(f"no coach5l_v3 timing row for {no_time}: RQ1 would read inconclusive on these games")
    wg_p = Path(whole_gate or idx["subset"]).resolve()                # SUBSET-33, the file the list index was written from
    if sha256_file(wg_p) != idx.get("subset_sha256"):
        refuse(f"{wg_p} hashes {sha256_file(wg_p)[:16]}, the list index names subset {str(idx.get('subset_sha256'))[:16]}")
    whole_gate_ids(json.loads(wg_p.read_text(encoding="utf-8")))     # the file must parse as SUBSET-33 (9.4 item 16)
    for p in (reg_p, pins_p, idx_p, wg_p):
        pins[str(p)] = sha256_file(p)
    plan = {"mode": "final", "label": "FULL RUNS, reserved groups B+60070..79 (armed) and B+60070..72 (clean leg, mode disarmed)",
            "written_by": VERSION, "writer_sha256_lf": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "runner_tree": str(tree), **git, "list_index_sha256": sha256_file(idx_p), "registry": str(reg_p), "registry_sha256": sha256_file(reg_p),
            "primary_reading": primary, "clean_mode": "disarmed", "fairness": bool(fairness), "whole_gate": str(wg_p),
            "decision_time": [{"path": str(Path(p).resolve()), "sweep": s} for p, s in timing], "notes": notes,
            "pins": dict(sorted(pins.items())), "games": games}
    Path(out_path).write_bytes((json.dumps(plan, indent=1) + "\n").encode("utf-8"))
    return plan


class Inputs:
    """Reads only manifest files, after every hash has been checked."""

    def __init__(self, man: dict):
        self.files = man["files"]
        bad = []
        for p, h in self.files.items():
            if not Path(p).is_file():
                bad.append(f"missing {p}")
            elif sha256_file(p) != h:
                bad.append(f"hash differs {p}")
        if bad:
            refuse(f"{len(bad)} manifest inputs differ: {bad[:5]}")

    def path(self, p) -> str:
        k = str(Path(p).resolve())
        if k not in self.files:
            refuse(f"{k} is not in the manifest")
        return k

    def has(self, p) -> bool:
        return str(Path(p).resolve()) in self.files

    def json(self, p):
        return json.loads(Path(self.path(p)).read_text(encoding="utf-8"))

    def lines(self, p) -> list:
        k = self.path(p)
        op = gzip.open if k.endswith(".gz") else open
        with op(k, "rt", encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]

    def text(self, p) -> str:
        return Path(self.path(p)).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------------------------------------------------------------
# Reading one game
# ---------------------------------------------------------------------------------------------------------------------------------
GAME_END = ("victory", "defeat")      # the game's own end of match (coordinator ruling 2026-12-16 on 2.2 item 2)


def episode_complete(steps_row, steps_episode, done_reason) -> bool:
    """An episode is complete if it reaches 1,000 steps, or if it ends earlier on the game's own end of match (done_reason victory or
    defeat in episodes.jsonl). Any other early end is a technical fault and makes the episode incomplete. Step counts from the evaluator
    row and from episodes.jsonl must agree where both exist."""
    have = [int(x) for x in (steps_row, steps_episode) if x is not None]
    if not have or len(set(have)) > 1:
        return False
    if have[0] == STEPS:
        return True
    return 0 < have[0] < STEPS and done_reason in GAME_END


def check_list(game: str, lst: dict, armed: list[str], kept=()) -> dict:
    """Main comparison list file of 6.3, schema fixed here (README): game, confirmed, P, R, RP. Every kept cause is confirmed (6.1)."""
    if lst.get("game") != game:
        refuse(f"{game}: list file is of {lst.get('game')}")
    conf = list(lst["confirmed"])
    ks = {k: list(lst.get(k) or []) for k in KINDS}
    if len(set(conf)) != len(conf) or any(len(set(v)) != len(v) for v in ks.values()):
        refuse(f"{game}: the list repeats a bug")
    for a, b in itertools.combinations(KINDS, 2):
        if set(ks[a]) & set(ks[b]):
            refuse(f"{game}: {a} and {b} share {sorted(set(ks[a]) & set(ks[b]))}")
    if not set().union(*map(set, ks.values())) <= set(conf):
        refuse(f"{game}: a bug of a kind is not confirmed")
    if not set(conf) <= set(armed):
        refuse(f"{game}: confirmed bugs {sorted(set(conf) - set(armed))[:5]} are not on the armed list")
    if not set(kept) <= set(conf):
        refuse(f"{game}: kept causes {sorted(set(kept) - set(conf))[:5]} are missing from the confirmed list")
    return {"confirmed": conf, **ks, "other": [b for b in conf if not any(b in v for v in ks.values())]}


def ep_of(key: str, r: dict) -> tuple[str, int, int]:
    arm, g, e = key.split("|")
    return arm, int(g), int(e)


def covered(r: dict, armed: list[str]) -> bool:
    """10.2 precondition: the row evaluated the whole armed list (count field or dense per bug field)."""
    for f in ("armed", "armed_n"):
        v = r.get(f)
        if isinstance(v, int) and not isinstance(v, bool):
            return v == len(armed)
        if isinstance(v, list):
            return set(v) >= set(armed)
    return isinstance(r.get("disc"), dict) and set(r["disc"]) >= set(armed)


def read_leg(inp: Inputs, game: str, row: dict, root: str, leg: str, mode: str, armed: list[str], notes: list, clean_mode: str = "disarmed") -> dict:
    base = GAMES[game][2]
    rootp = Path(root)
    unit_rec = inp.json(rootp / "unit-f4.json")
    unit = unit_rec["unit"]
    groups = guard_unit(unit, game, base, mode, leg)
    want_mode = "armed" if leg == "armed" else clean_mode
    if unit.get("mode") != want_mode:
        refuse(f"{game} {leg}: unit mode {unit.get('mode')!r}, the plan names {want_mode!r}")
    row_ok = unit_rec.get("row_sha256") == canon(row)
    rows = inp.json(rootp / row["eval_output"])
    eps, outside, cut, row_errors = {}, set(), 0, {}
    for key, r in rows.items():
        arm, g, e = ep_of(key, r)
        if "." in arm:
            cut += 1
            continue
        if g not in groups:
            refuse(f"{game} {leg}: row {key} names group {g} outside the unit")
        if in_ranges(g, reserved_ranges(base) if mode == "development" else never_ranges(base)):
            refuse(f"{game} {leg}: row of reserved group {g}")
        if arm not in ARMS:
            refuse(f"{game} {leg}: unknown arm {arm}")
        if r.get("errors"):
            row_errors.setdefault(arm, []).append(f"evaluator errors in {key}: {str(r['errors'])[:120]}")
        if leg == "armed" and not covered(r, armed):
            refuse(f"{game}: row {key} does not show that the whole armed list of {len(armed)} was evaluated (10.2)")
        disc = r.get("disc") or {}
        found = {}
        for b, st in disc.items():
            if st:
                if b in armed:
                    found[b] = min(int(s) for s in st) if isinstance(st, list) else None
                else:
                    outside.add(b)
        passes = r.get("passes")
        eps[(arm, g, e)] = {"found": found, "passes": None if not isinstance(passes, dict) else {b for b, v in passes.items() if v},
                            "steps": r.get("steps")}
    # arm level records
    arm_info = {}
    for arm in unit["arms"]:
        d = rootp / arm
        info = {"rc": None, "wall_s": None, "episode_wall_s": None, "steps_ok": None, "episodes": {}}
        if inp.has(d / "runner_f4.json"):
            rr = inp.json(d / "runner_f4.json")
            info["rc"] = rr.get("rc")
            try:
                t0 = _dt.datetime.strptime(rr["at"], "%Y-%m-%d %H:%M:%S")
                t1 = _dt.datetime.strptime(rr["ended"], "%Y-%m-%d %H:%M:%S")
                info["wall_s"] = (t1 - t0).total_seconds()
            except (KeyError, TypeError, ValueError):
                pass
        if inp.has(d / "episodes.jsonl"):
            er = inp.lines(d / "episodes.jsonl")
            info["episodes"] = {(int(x["group"]), int(x["episode"])): x for x in er if "group" in x and "episode" in x}
            info["episode_wall_s"] = sum(float(x.get("wall_s") or 0) for x in er)
        arm_info[arm] = info
    # completeness per arm
    complete = {}
    for arm in unit["arms"]:
        why = []
        for g in groups:
            for e in range(K_EPISODES):
                if (arm, g, e) not in eps:
                    why.append(f"no row {arm}|{g}|{e}")
                    continue
                st = eps[(arm, g, e)]["steps"]
                ep = arm_info[arm]["episodes"].get((g, e))
                st2 = ep.get("steps") if ep else None
                if st is None and st2 is None:
                    why.append(f"no step count for {arm}|{g}|{e}")
                elif not episode_complete(st, st2, ep.get("done_reason") if ep else None):
                    why.append(f"{arm}|{g}|{e} has {st if st is not None else st2} steps, done_reason {(ep or {}).get('done_reason')!r}")
        extra = [k for k in eps if k[0] == arm and k[2] >= K_EPISODES]
        if extra:
            why.append(f"{len(extra)} rows beyond episode {K_EPISODES - 1}")
        if arm_info[arm]["rc"] != 0:
            why.append(f"runner rc {arm_info[arm]['rc']}")
        why += row_errors.get(arm, [])
        complete[arm] = why
    kept_rec = inp.json(rootp / "kept-f4.json") if inp.has(rootp / "kept-f4.json") else None
    if kept_rec is not None:
        played, scored = kept_rec.get("episodes_played") or {}, kept_rec.get("episodes_scored") or {}
        bad_keys = kept_rec.get("episodes_with_evaluator_errors") or []
        for arm in unit["arms"]:
            if played.get(arm) != scored.get(arm):
                complete[arm].append(f"evaluator record: {scored.get(arm)} of {played.get(arm)} episodes scored")
            k = [x for x in bad_keys if str(x).split("|")[0] == arm]
            if k:
                complete[arm].append(f"evaluator record lists errors in {k[:3]}")
    standing = None
    if inp.has(rootp / "standing-f4.json"):
        standing = inp.json(rootp / "standing-f4.json")
    unit_why = []
    if not inp.has(rootp / "DONE"):
        unit_why.append("no DONE file (runner rc not 0)")
    if kept_rec is None:
        unit_why.append("no kept-f4.json (evaluator not completed)")
    elif not kept_rec.get("complete") or kept_rec.get("episodes_with_evaluator_errors"):
        notes.append(f"{game} {leg}: the evaluator record is not complete or lists errors (unit wide, evaluator rc not 0); judged per arm")
    st_faults = standing_faults(standing, unit["arms"]) if leg == "armed" else {}
    for arm, why in st_faults.items():
        complete[arm].append(why)
    second = {}
    if leg == "armed" and standing:
        for x in standing.get("listed") or []:
            if x.get("server_acted") and x.get("bug") in armed:
                arm, g, e = x["episode"].split("|")
                second.setdefault((arm, int(g), int(e)), set()).add(x["bug"])
    if outside:
        notes.append(f"{game} {leg}: discoveries of {len(outside)} ids outside the armed list were ignored: {sorted(outside)[:8]}")
    if cut:
        notes.append(f"{game} {leg}: {cut} rows of cut folders skipped")
    per_arm = {}
    for arm in unit["arms"]:
        per_arm[arm] = {"episodes_played": (kept_rec or {}).get("episodes_played", {}).get(arm),
                        "episodes_scored": sum(1 for k in eps if k[0] == arm),
                        "episodes_with_evaluator_errors": len(row_errors.get(arm, [])),
                        "standing_faults": st_faults.get(arm) if leg == "armed" else None, "complete": not complete[arm],
                        "episode_retry_count_runner_record": (((kept_rec or {}).get("per_arm") or {}).get(arm) or {}).get("episode_retry_count")}   # disclosure 19, copied from kept-f4.json
    return {"groups": groups, "arms": list(unit["arms"]), "eps": eps, "arm_info": arm_info, "complete": complete, "unit_why": unit_why, "per_arm": per_arm,
            "row_ok": row_ok, "standing": standing, "second": second, "root": str(rootp)}


def standing_faults(st: dict | None, arms: list[str]) -> dict:
    """Standing faults per arm (2.2 items 3 and the descriptive arm rule). A per arm table is used when the record has one: runner 4.5b
    writes `faults_per_arm_count` (arm -> count, key "" for faults that name no arm) and `faults_per_arm` (arm -> list, key "_no_arm",
    whose faults are also copied into every arm's list); the count table is preferred, and a no arm key counts against every arm. Otherwise the runner's record is read:
    a fault keyed "arm|group|episode bug" counts against that arm, any other fault (a summary total) against every arm, and faults beyond
    the listed first 40 against every arm."""
    if st is None:
        return {a: "no standing record" for a in arms}
    if st.get("pass"):
        return {}
    per = st.get("faults_per_arm_count")                               # runner 4.5b: arm -> int, "" for faults that name no arm
    if not isinstance(per, dict):
        per = st.get("faults_per_arm")                                 # runner 4.5b: arm -> list of faults, "_no_arm" (also copied into every arm)
    out = {}
    if isinstance(per, dict):
        for k, v in per.items():
            n = len(v) if isinstance(v, (list, tuple)) else v
            if n:
                for a in (arms if k in ("", None, "none", "no arm", "_no_arm") else [k]):
                    if a in arms:
                        out[a] = f"standing faults {n}" + ("" if k in arms else " naming no arm")
        return out
    first = st.get("first") or []
    keyed = {}
    every = len(first) < int(st.get("faults") or 0)
    for f in first:
        head = str(f[0] if isinstance(f, (list, tuple)) and f else f)
        arm = head.split("|")[0] if "|" in head else None
        if arm in arms:
            keyed[arm] = keyed.get(arm, 0) + 1
        else:
            every = True
    for a in arms:
        if every:
            out[a] = "standing fault naming no arm (or beyond the listed first faults)"
        elif a in keyed:
            out[a] = f"standing faults {keyed[a]}"
    return out


def read_fairness(inp: Inputs, root: str, arm: str, groups: list[int]) -> dict | None:
    """9.4 item 12, ported from armv4/tools/v4stats.py: alive steps per weapon (streams obs.self), next_weapon, reload and jump presses
    per episode (streams action), reflex seat share of alive steps and deaths per episode (core rows a, ow)."""
    W, keys, alive, refl, deaths, n_ep = {}, {"next_weapon": 0, "reload": 0, "jump": 0}, 0, 0, 0, 0
    for g in groups:
        for e in range(K_EPISODES):
            cp = Path(root) / arm / "core" / f"{arm}_g{g}_e{e}.jsonl.gz"
            sp = Path(root) / arm / "streams" / f"{arm}_g{g}_e{e}.a0.jsonl.gz"
            if not (inp.has(cp) and inp.has(sp)):
                return None
            n_ep += 1
            for o in inp.lines(sp):
                se = (o.get("obs") or {}).get("self") or {}
                if "i" in o and se.get("alive") is not False:
                    w = str(se.get("weapon"))
                    W[w] = W.get(w, 0) + 1
                    act = o.get("action") or {}
                    for kk in keys:
                        if act.get(kk):
                            keys[kk] += 1
            rows = inp.lines(cp)
            for j, r in enumerate(rows):
                if r.get("a"):
                    alive += 1
                    if r.get("ow") == "reflex":
                        refl += 1
                if j and rows[j - 1].get("a") and not r.get("a"):
                    deaths += 1
    tot = max(sum(W.values()), 1)
    return {"episodes": n_ep, "weapon_share": {w: v / tot for w, v in W.items()}, "keys_ep": {k: v / max(n_ep, 1) for k, v in keys.items()},
            "second_part_share": refl / max(alive, 1), "deaths_ep": deaths / max(n_ep, 1)}


def k8_accept(m: dict, n: dict) -> dict:
    """K8 bounds (FACTS-CH3 K8, BARS-V4 section of 2026-12-13): top weapon share within 0.05, second part share within 0.10, weapon changes,
    reloads and jumps per episode within a ratio of 1.5 or within 2 per episode, deaths per episode within 0.5."""
    wm, wn = m["weapon_share"], n["weapon_share"]
    top = max(wm, key=wm.get) if wm else None
    wgap = abs(wm.get(top, 0.0) - wn.get(top, 0.0)) if top else 0.0
    ogap = abs(m["second_part_share"] - n["second_part_share"])
    kok = {}
    for kk in ("next_weapon", "reload", "jump"):
        a, b = m["keys_ep"][kk], n["keys_ep"][kk]
        kok[kk] = abs(a - b) <= 2 or (min(a, b) > 0 and max(a, b) / min(a, b) <= 1.5)
    dok = abs(m["deaths_ep"] - n["deaths_ep"]) <= 0.5
    return {"top_weapon": top, "weapon_gap": wgap, "second_part_gap": ogap, "keys_ok": kok, "deaths_ok": dok,
            "ok": wgap <= 0.05 and ogap <= 0.10 and all(kok.values()) and dok}


# ---------------------------------------------------------------------------------------------------------------------------------
# The analysis
# ---------------------------------------------------------------------------------------------------------------------------------
class Game:
    def __init__(self, name, family, lists, kept, armed, groups, eps, arms, second=None, strict=None):
        """lists: the PRIMARY reading's kinds (T1 to T10 and every descriptive item); strict: the SECOND reading's kinds (repeat two).
        With primary_reading kept (default) these are lists/ and lists-strict/; with strict they are swapped by analyse()."""
        self.name, self.family = name, family
        self.strict = strict                 # the second reading's kinds (variant "strict" reads them), same schema as lists
        self.lists, self.kept, self.armed = lists, set(kept), list(armed)
        self.groups = list(groups)
        self.eps = eps                       # (arm, group, ep) -> {"found": {bug: first step}, "passes": set or None}
        self.arms = list(arms)               # complete arms
        self.second = second or {}           # (arm, group, ep) -> bugs added by the second reading

    def kind_list(self, K: str, variant: str = "main", drop=()) -> list[str]:
        if variant == "strict" and K != ALL:
            if self.strict is None:
                refuse(f"{self.name}: no strict list")
            base = self.strict[K]
        else:
            base = self.lists["confirmed"] if K == ALL else self.lists[K]
        if variant == "kept":
            base = [b for b in base if b in self.kept]
        return [b for b in base if b not in set(drop)]

    def run_found(self, arm, g, second=False, by_step=None) -> set:
        out = set()
        for e in range(K_EPISODES):
            x = self.eps.get((arm, g, e))
            if x is None:
                continue
            for b, st in x["found"].items():
                if by_step is None or (st is not None and st <= by_step):
                    out.add(b)
            if second:
                out |= self.second.get((arm, g, e), set())
        return out

    def run_shares(self, arm, bugs, second=False, by_step=None) -> list[float] | None:
        if arm not in self.arms or not bugs:
            return None
        bs = set(bugs)
        return [len(self.run_found(arm, g, second, by_step) & bs) / len(bs) for g in self.groups]


def comparison(games, a, b, K, shift, perm_seed, boot_seed, variant="main", drop=None, second=False, unit="game",
               exact_max=EXACT_MAX, draws=MC_DRAWS) -> dict:
    """One comparison of 8.2 (or of a repeat): per game difference of mean run shares, then the test over units."""
    per_game = {}
    for G in games:
        bugs = G.kind_list(K, variant, (drop or {}).get(G.name, ()))
        sa, sb = G.run_shares(a, bugs, second), G.run_shares(b, bugs, second)
        if sa is None or sb is None:
            continue
        per_game[G.name] = {"family": G.family, "n_bugs": len(bugs), "S_a": float(np.mean(sa)), "S_b": float(np.mean(sb)),
                            "d": float(np.mean(np.subtract(sa, sb)))}
    if unit == "family":
        fam = {}
        for gname, v in per_game.items():
            fam.setdefault(v["family"], []).append(v["d"])
        units = {f: float(np.mean(v)) for f, v in sorted(fam.items())}
    else:
        units = {gname: v["d"] for gname, v in per_game.items()}
    d = np.array(list(units.values()), dtype=float)
    margin = (MARGIN if shift is True else float(shift)) if shift else 0.0
    test = signflip_p(d + margin, exact_max=exact_max, draws=draws, seed=perm_seed)
    ci = bootstrap_ci(d, boot_seed)
    nb = sum(v["n_bugs"] for v in per_game.values())
    out = {"a": a, "b": b, "kind": K, "shifted": bool(shift), "margin": margin, "unit": unit, "n": int(d.size), "D": float(d.mean()) if d.size else None,
           "p": test["p"], "test": test, "ci95": ci, "ci95_bca": bca_ci(d, boot_seed),
           "D_weighted_by_bugs": float(sum(v["n_bugs"] * v["d"] for v in per_game.values()) / nb) if nb else None,
           "units": units, "per_game": per_game}
    if shift and d.size:
        worst = min(units, key=units.get)
        out["not_worse_report"] = {"units_below_minus_margin": int(np.sum(d < -margin)), "worst": worst, "worst_d": units[worst], "skew": skewness(d)}
    return out


def family_test(games, spec, i, perm, boot, variant="main", drop=None, second=False, unit="game", exact_max=EXACT_MAX, draws=MC_DRAWS):
    tid, q, a, b, K, shift = spec
    return comparison(games, a, b, K, shift, [perm, i], [boot, i], variant, drop, second, unit, exact_max, draws)


def decide(results: dict, holm_res: dict | None, unadjusted: bool = False) -> None:
    """Shown and contradicted (section 11) for each test of a family."""
    for tid, r in results.items():
        rej = (r["p"] <= ALPHA) if unadjusted else holm_res[tid]["rejected"]
        if r["n"] == 0:
            rej = False
        lo, hi = r["ci95"]["lo"], r["ci95"]["hi"]
        r["rejected"] = bool(rej)
        if holm_res:
            r["holm"] = holm_res[tid]
        if r["shifted"]:
            m = r.get("margin", MARGIN)
            r["shown"] = bool(rej and lo is not None and lo > -m)
            r["contradicted"] = bool(hi is not None and hi < -m)
        else:
            r["shown"] = bool(rej)
            r["contradicted"] = bool(hi is not None and hi <= 0)
        r["few_units_flag"] = r["n"] < 8 if r["unit"] == "game" else r["n"] <= 4


def test_index(tid: str) -> int:
    m = re.fullmatch(r"T(\d+)", tid)
    if not m:
        refuse(f"test id {tid!r}")
    return int(m.group(1))


def run_family(games, perm, boot, variant="main", drop=None, second=False, unit="game", exact_max=EXACT_MAX, draws=MC_DRAWS,
               use_holm=True, tests=TESTS) -> dict:
    res = {}
    for spec in tests:
        i = test_index(spec[0])                                        # 8.2 items 3 and 5: seeds [s, i] for test Ti, also inside a sub family
        r = family_test(games, spec, i, perm, boot, variant, drop, second, unit, exact_max, draws)
        r.update(question=spec[1])
        res[spec[0]] = r
    h = holm({k: v["p"] for k, v in res.items()}) if use_holm else None
    decide(res, h, unadjusted=not use_holm)
    return res


def answers(main: dict, time_part: dict) -> dict:
    """Section 11, mechanically."""
    s = {k: v["shown"] for k, v in main.items()}
    c = {k: v["contradicted"] for k, v in main.items()}
    out = {}
    tp = time_part["status"]
    if tp == "pass" and s["T1"]:
        out["RQ1"] = {"answer": "yes"}
    elif tp == "fail" or c["T1"]:
        out["RQ1"] = {"answer": "no", "time_part_failing_games": time_part.get("failing", []), "T1_contradicted": c["T1"]}
    else:
        out["RQ1"] = {"answer": "inconclusive", "time_part": tp, "T1_shown": s["T1"], "missing_timing": time_part.get("missing", [])}
    if s["T2"] and s["T3"]:
        out["RQ2"] = {"answer": "yes"}
    elif c["T2"] and c["T3"]:
        out["RQ2"] = {"answer": "no"}
    else:
        one = [t for t in ("T2", "T3") if s[t]]
        out["RQ2"] = {"answer": "inconclusive" + (", in one direction only" if len(one) == 1 else ""), "shown": one}
    rq3 = ("T4", "T5", "T6", "T7", "T8", "T9")
    if all(s[t] for t in rq3):
        out["RQ3"] = {"answer": "yes"}
    elif any(c[t] for t in rq3):
        out["RQ3"] = {"answer": "no", "contradicted": [t for t in rq3 if c[t]]}
    else:
        out["RQ3"] = {"answer": "inconclusive", "shown": [t for t in rq3 if s[t]], "not_shown": [t for t in rq3 if not s[t]]}
    hi = main["T10"]["ci95"]["hi"]
    if s["T10"]:
        out["RQ4"] = {"answer": "yes"}
    elif hi is not None and hi < MARGIN:
        out["RQ4"] = {"answer": "no"}
    else:
        out["RQ4"] = {"answer": "inconclusive"}
    return out


def time_part(inp: Inputs, plan: dict, analysed: list[str]) -> dict:
    """8.3: per game timing rows of coach5l_v3 from the decision time tables named in the plan (sweep selected per table)."""
    per = {}
    for t in plan.get("decision_time") or []:
        with open(inp.path(t["path"]), newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("sweep") == t["sweep"] and r.get("agent") == "coach5l_v3" and r.get("game") in analysed:
                    if r["game"] in per:
                        refuse(f"two timing rows for {r['game']}")
                    per[r["game"]] = {k: float(r[k]) for k in ("median", "p95", "p99", "max", "over_133", "over_16_7", "n") if r.get(k) not in (None, "")}
                    per[r["game"]]["source"] = f"{t['path']} sweep {t['sweep']}"
    missing = [g for g in analysed if g not in per]
    failing = [g for g in analysed if g in per and per[g]["p99"] >= STEP_BAR_MS]
    status = "fail" if failing else "missing" if missing else "pass"
    allp99 = [per[g]["p99"] for g in analysed if g in per]
    return {"status": status, "bar_ms": STEP_BAR_MS, "per_game": per, "missing": missing, "failing": failing,
            "over_games": {"median_of_game_medians": float(np.median([per[g]["median"] for g in per])) if per else None,
                           "max_p99": max(allp99) if allp99 else None,
                           "max_decision": max(per[g]["max"] for g in per) if per else None,
                           "over_133": sum(per[g].get("over_133", 0) for g in per), "over_16_7": sum(per[g].get("over_16_7", 0) for g in per)}}


def descriptive(games, all_games, extras) -> dict:
    out = {}
    # 1 and 2: over time and union over runs
    over_time, union = {}, {}
    for G in games:
        for arm in G.arms:
            for K in (*KINDS, ALL):
                bugs = G.kind_list(K)
                if not bugs:
                    continue
                over_time.setdefault(G.name, {}).setdefault(arm, {})[K] = {
                    str(t): float(np.mean(G.run_shares(arm, bugs, by_step=t))) for t in TIME_STEPS}
                u = set().union(*(G.run_found(arm, g) for g in G.groups)) & set(bugs)
                union.setdefault(G.name, {}).setdefault(arm, {})[K] = len(u) / len(bugs)
    out["1_over_time"] = over_time
    out["2_union_over_runs"] = union
    # 3: bugs only one agent finds, and pairs
    only, pairs = {}, {}
    pair_list = (("coach5l_v3", "reflex_v3"), ("split_v3", "coach5l_v3"), ("split_v3", "reflex_v3"))
    for G in games:
        found_by = {arm: set().union(*(G.run_found(arm, g) for g in G.groups)) for arm in G.arms}
        conf = set(G.lists["confirmed"])
        one = {}
        for b in sorted(conf):
            who = [a for a in G.arms if b in found_by[a]]
            if len(who) == 1:
                one[b] = who[0]
        only[G.name] = one
        for x, y in pair_list:
            if x not in found_by or y not in found_by:
                continue
            for K in (*KINDS, ALL):
                bugs = set(G.kind_list(K))
                if not bugs:
                    continue
                fx, fy = found_by[x] & bugs, found_by[y] & bugs
                pairs.setdefault(G.name, {}).setdefault(f"{x} vs {y}", {})[K] = {
                    "only_first": len(fx - fy), "only_second": len(fy - fx), "both": len(fx & fy), "neither": len(bugs - fx - fy)}
    out["3_only_one_agent"] = only
    out["3_pairs"] = pairs
    # 4: runs per bug (every armed bug, with its category)
    rpb = {}
    for G in games:
        cat = {b: K for K in KINDS for b in G.lists[K]}
        for b in G.lists["other"]:
            cat[b] = "other confirmed"
        for arm in G.arms:
            for b in G.armed:
                n = sum(1 for g in G.groups if b in G.run_found(arm, g))
                rpb.setdefault(G.name, {}).setdefault(b, {"category": cat.get(b, "armed, not confirmed")})[arm] = n
    out["4_runs_per_bug"] = rpb
    out["5_machine_time"] = extras["machine_time"]
    # 6: coach7_v3 alone
    c7 = {}
    for G in games:
        if "coach7_v3" not in G.arms:
            continue
        for K in (*KINDS, ALL):
            bugs = G.kind_list(K)
            if not bugs:
                continue
            s7, s5 = G.run_shares("coach7_v3", bugs), G.run_shares("coach5l_v3", bugs)
            c7.setdefault(G.name, {})[K] = {"S_coach7": float(np.mean(s7)), "S_coach5l": float(np.mean(s5)), "d": float(np.mean(np.subtract(s7, s5)))}
    means = {}
    for K in (*KINDS, ALL):
        ds = [v[K]["d"] for v in c7.values() if K in v]
        means[K] = {"n_games": len(ds), "mean_d": float(np.mean(ds)) if ds else None}
    out["6_coach7_alone"] = {"per_game": c7, "over_games": means}
    return out


def per_game_labels(games, tests) -> dict:
    """9.4 items 9 and 10, per game and per engine family."""
    per, fam = {}, {}
    for spec in tests:
        tid, q, a, b, K, shift = spec
        famrows = {}
        for G in games:
            bugs = G.kind_list(K)
            sa, sb = G.run_shares(a, bugs), G.run_shares(b, bugs)
            if sa is None or sb is None:
                continue
            diffs = list(np.subtract(sa, sb))
            lab = run_label(diffs)
            if shift:
                lab["p_shifted_not_worse"] = signflip_p(np.add(diffs, MARGIN), exact_max=64)["p"]
            lab["A12"] = a12(sa, sb)
            per.setdefault(tid, {})[G.name] = lab
            famrows.setdefault(G.family, []).append(diffs)
        for f, rows in famrows.items():
            if len({len(r) for r in rows}) != 1:
                continue
            fam.setdefault(tid, {})[f] = {**run_label(list(np.mean(np.array(rows), axis=0))), "games": len(rows)}
    return {"per_game": per, "per_family": fam}


def pooled_lone_pair(games) -> dict:
    """9.4 item 11: groups paired (B+60070+2i, B+60071+2i); mix union over the pair against the mean of the two crossed lone unions."""
    out = {}
    for G in games:
        if len(G.groups) < 2 or len(G.groups) % 2 or not all(a in G.arms for a in ("split_v3", "coach5l_v3", "reflex_v3")):
            out[G.name] = {"note": f"needs an even number of groups, has {len(G.groups)}"}
            continue
        for K in (*KINDS, ALL):
            bugs = set(G.kind_list(K))
            if not bugs:
                continue
            vals = []
            for i in range(len(G.groups) // 2):
                g1, g2 = G.groups[2 * i], G.groups[2 * i + 1]
                mix = len((G.run_found("split_v3", g1) | G.run_found("split_v3", g2)) & bugs) / len(bugs)
                p1 = len((G.run_found("coach5l_v3", g1) | G.run_found("reflex_v3", g2)) & bugs) / len(bugs)
                p2 = len((G.run_found("coach5l_v3", g2) | G.run_found("reflex_v3", g1)) & bugs) / len(bugs)
                vals.append((mix, (p1 + p2) / 2))
            out.setdefault(G.name, {})[K] = {"mix": float(np.mean([v[0] for v in vals])), "pooled": float(np.mean([v[1] for v in vals])),
                                             "d": float(np.mean([v[0] - v[1] for v in vals])), "pairs": len(vals)}
    over = {}
    for K in (*KINDS, ALL):
        ds = [v[K]["d"] for v in out.values() if K in v]
        over[K] = {"n_games": len(ds), "mean_d": float(np.mean(ds)) if ds else None}
    return {"per_game": out, "over_games": over}


def kind_rule_on_full(games) -> dict:
    """9.4 item 13: lone bodies' shares of armed leg episodes per main list bug, by the gate passes of the evaluator rows where present
    (else by discoveries), and whether each bug still meets the bounds of 6.2 (no `coach` body plays in the full runs; coach5l_v3 is the
    coach, coach7_v3 is shown for P and required low for R and RP where it plays)."""
    out, tally = {}, {K: [0, 0] for K in KINDS}
    for G in games:
        for K in KINDS:
            for b in G.lists[K]:
                sh, src = {}, set()
                for arm in ("coach5l_v3", "coach7_v3", "reflex_v3", "random"):
                    if arm not in G.arms:
                        continue
                    n = hit = 0
                    for g in G.groups:
                        for e in range(K_EPISODES):
                            x = G.eps.get((arm, g, e))
                            if x is None:
                                continue
                            n += 1
                            if x["passes"] is not None:
                                hit += b in x["passes"]
                                src.add("gate passes")
                            else:
                                hit += b in x["found"]
                                src.add("discoveries")
                    sh[arm] = hit / n if n else None
                c5, c7, rf, rd = sh.get("coach5l_v3"), sh.get("coach7_v3"), sh.get("reflex_v3"), sh.get("random")
                lowc7 = c7 is None or c7 < 0.25
                if K == "P":
                    meets = c5 is not None and c5 >= 0.50 and rf < 0.25 and rd < 0.25
                elif K == "R":
                    meets = rf is not None and rf >= 0.50 and c5 < 0.25 and lowc7 and rd < 0.25
                else:
                    meets = all(v is None or v < 0.25 for v in (c5, c7, rf, rd))
                out.setdefault(G.name, {})[b] = {"kind": K, "shares": sh, "still_meets": bool(meets), "source": sorted(src)}
                tally[K][0] += 1
                tally[K][1] += bool(meets)
    return {"per_bug": out, "still_meet": {K: {"bugs": v[0], "still_meet": v[1]} for K, v in tally.items()}}


def fmt(x, nd=3):
    if x is None:
        return "n/a"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def analyse(man_path: str, out_dir: str, apply_leave_rule: bool = False, exact_max: int = EXACT_MAX, draws: int = MC_DRAWS) -> dict:
    man = json.loads(Path(man_path).read_text(encoding="utf-8"))
    inp = Inputs(man)
    plan = man["plan"]
    mode = plan["mode"]
    reg = inp.json(man["registry"])
    clean_mode = plan.get("clean_mode")
    if clean_mode not in ("disarmed", "clean"):
        refuse(f"the plan names no clean leg mode (C2): {clean_mode!r}")
    primary = plan.get("primary_reading", "kept")
    if primary not in READINGS:
        refuse(f"primary_reading {primary!r}, it must be one of {READINGS}")
    second_name = "strict" if primary == "kept" else "kept"
    same_kind, steps17 = {}, {}
    wg = whole_gate_ids(inp.json(plan["whole_gate"])) if plan.get("whole_gate") else None
    notes, left, skipped = [], {}, {}
    games, machine, clean, fair, per_arm_rec = [], {}, {}, {}, {}
    for gname, ent in man["games"].items():
        if gname not in GAMES:
            refuse(f"{gname} is not a registered game")
        block, family, base = GAMES[gname]
        row = reg["games"][gname]
        if row["base"] != base:
            refuse(f"{gname}: registry base differs from the registered table")
        armed = list(row["armed"])
        kept = [b for k in ("R", "P", "RP") for b in row["kept"][k]]
        lists = check_list(gname, inp.json(ent["list"]), armed, kept)
        strict = check_list(gname, inp.json(ent["strict_list"]), armed, kept)
        if sorted(strict["confirmed"]) != sorted(lists["confirmed"]):
            refuse(f"{gname}: the strict list and the main list name different confirmed sets")
        diff = {K: {"list_only": sorted(set(lists[K]) - set(row["kept"][K])), "registry_only": sorted(set(row["kept"][K]) - set(lists[K]))}
                for K in KINDS if set(lists[K]) != set(row["kept"][K])}
        if diff:                       # 6.3 (registration 43dc2ba): lists/ (the kept list) equals the row's kept kinds, under either primary reading
            refuse(f"{gname}: the kinds of lists/ differ from the registry row's kept kinds (6.3): {json.dumps(diff)[:400]}")
        same_kind[gname] = {K: {"kept_bugs": len(lists[K]), "same_kind_by_strict_reading": len(set(lists[K]) & set(strict[K]))} for K in KINDS}
        prim_l, sec_l = (lists, strict) if primary == "kept" else (strict, lists)
        if not ent.get("armed_root"):
            why = ent.get("armed_missing", "no armed unit named in the plan")
            if mode == "final" and not apply_leave_rule:
                refuse(f"{gname}: {why}. Rerun with --apply-leave-rule to apply 2.2 item 5")
            (left if mode == "final" else skipped)[gname] = f"2.2 item 5: {why}" if mode == "final" else why
            continue
        guard_path(ent["armed_root"], base, mode)
        A = read_leg(inp, gname, row, ent["armed_root"], "armed", mode, armed, notes, clean_mode)
        why = list(A["unit_why"])
        if not A["row_ok"]:
            why.append("the unit was played under another registry row than the one supplied")
        bad_conf = {a: A["complete"].get(a, ["arm not played"]) for a in CONFIRM_ARMS if A["complete"].get(a, ["arm not played"])}
        if bad_conf:
            why.append(f"incomplete confirmatory arms {bad_conf}")
        if mode == "final" and why:
            if not apply_leave_rule:
                refuse(f"{gname} does not meet 2.2 item 5 or the row check: {why}. Rerun with --apply-leave-rule to apply 2.2 item 5")
            left[gname] = f"2.2 item 5: {why}"
            continue
        if mode == "development" and why:
            skipped[gname] = why
            continue
        arms = [a for a in A["arms"] if not A["complete"][a]]
        gaps = {a: w for a, w in A["complete"].items() if w}
        if gaps:
            notes.append(f"{gname}: arms left out of its descriptive results: {gaps}")
        if row["coach7"]["carry"] is False and "coach7_v3" in arms:
            refuse(f"{gname}: coach7_v3 played although not carried")
        G = Game(gname, family, prim_l, kept, armed, A["groups"], A["eps"], arms, A["second"], sec_l)
        if gname == "sandstorm_cla_go":                                # 9.4 item 17: the match can end early
            for arm in A["arms"]:
                st = [x["steps"] if x["steps"] is not None else (A["arm_info"][arm]["episodes"].get((g, e)) or {}).get("steps")
                      for (a_, g, e), x in A["eps"].items() if a_ == arm]
                st = [int(v) for v in st if v is not None]
                if st:
                    steps17[arm] = {"episodes": len(st), "mean_steps": float(np.mean(st)), "below_1000": sum(v < STEPS for v in st),
                                    "arm_complete": arm in arms}
        games.append(G)
        per_arm_rec[gname] = {"armed": A["per_arm"]}
        machine[gname] = {"armed": {a: {"wall_s": i["wall_s"], "episode_wall_s": i["episode_wall_s"]} for a, i in A["arm_info"].items()}}
        if plan.get("fairness"):
            fair[gname] = {}
            for mix in ("split_v3", "handover_v3", "handover8_v3"):
                ctl = "noise" + mix
                if mix in arms and ctl in arms:
                    m, n = read_fairness(inp, A["root"], mix, A["groups"]), read_fairness(inp, A["root"], ctl, A["groups"])
                    fair[gname][mix] = {"mix": m, "control": n, "accept": k8_accept(m, n)} if m and n else {"note": "core or stream files not in the manifest"}
        if ent.get("clean_root"):
            guard_path(ent["clean_root"], base, mode)
            C = read_leg(inp, gname, row, ent["clean_root"], "clean", mode, armed, notes, clean_mode)
            cnt = {}
            for (arm, g, e), x in C["eps"].items():
                for b in x["found"]:
                    cnt.setdefault(arm, {}).setdefault(b, 0)
                    cnt[arm][b] += 1
            per_arm_rec[gname]["clean"] = C["per_arm"]
            clean[gname] = {"episodes": len(C["eps"]), "nonzero": cnt, "incomplete": {a: w for a, w in C["complete"].items() if w},
                            "unit_problems": C["unit_why"]}
            machine[gname]["clean"] = {a: {"wall_s": i["wall_s"], "episode_wall_s": i["episode_wall_s"]} for a, i in C["arm_info"].items()}
        else:
            clean[gname] = {"missing": True, "why": ent.get("clean_missing", "no clean unit named in the plan")}
    if not games:
        refuse("no game can be analysed")
    analysed = [G.name for G in games]
    # main reading
    main = run_family(games, SEED_PERM, SEED_BOOT, exact_max=exact_max, draws=draws)
    tp = time_part(inp, plan, analysed)
    ans = answers(main, tp)
    # repeats
    rep1 = run_family(games, None, SEED_FAM_BOOT, unit="family", exact_max=10 ** 6, draws=draws, use_holm=False)
    for tid, r in rep1.items():
        r["agrees"] = r["rejected"] == main[tid]["rejected"]
    rep2 = run_family(games, SEED_KEPT_PERM, SEED_KEPT_BOOT, variant="strict", exact_max=exact_max, draws=draws, tests=TESTS[1:])   # 9.2: T2 to T10, own Holm
    for tid, r in rep2.items():
        r["agrees"] = r["rejected"] == main[tid]["rejected"]
    disagree = {tid: [n for n, rep in (("engine family", rep1), (f"second reading ({second_name} kinds)", rep2)) if tid in rep and not rep[tid]["agrees"]]
                for tid in main}
    # descriptive
    mt_total = sum(v["wall_s"] or 0 for g in machine.values() for leg in g.values() for v in leg.values())
    desc = descriptive(games, analysed, {"machine_time": {"per_game": machine, "total_wall_s": mt_total,
                                                           "note": "wall_s = runner_f4.json ended minus at, per arm; episode_wall_s = sum of episodes.jsonl wall_s; replays (.infra, .cut-) are not read"}})
    drop = {g: sorted({b for arm in v.get("nonzero", {}).values() for b in arm}) for g, v in clean.items() if v.get("nonzero")}
    desc["7_clean_leg"] = {"per_game": clean, "bugs_taken_out": drop,
                           "main_without_those_bugs": run_family(games, SEED_PERM, SEED_BOOT, drop=drop, exact_max=exact_max, draws=draws) if drop else "no nonzero count"}
    hand = {}
    for mix in ("handover_v3", "handover8_v3"):
        specs = tuple((t[0], t[1], mix if t[2] == "split_v3" else t[2], ("noise" + mix) if t[3] == "noisesplit_v3" else t[3], t[4], t[5])
                      for t in TESTS if t[0] in ("T4", "T5", "T6", "T7", "T8", "T9", "T10"))
        hand[mix] = run_family(games, SEED_DESC, SEED_DESC + 1, exact_max=exact_max, draws=draws, use_holm=False, tests=specs)
    desc["8_handover_mixes"] = hand
    desc["9_10_per_game_and_family"] = per_game_labels(games, TESTS)
    desc["11_pooled_lone_pair"] = pooled_lone_pair(games)
    if plan.get("fairness"):
        acc = [g for g, v in fair.items() if v.get("split_v3", {}).get("accept", {}).get("ok")]
        sub = [G for G in games if G.name in acc]
        desc["12_noise_control_fairness"] = {"per_game": fair, "split_v3_control_accepted": acc,
                                             "T10_on_accepted_games": comparison(sub, "split_v3", "noisesplit_v3", "RP", False, [SEED_PERM, 10], [SEED_BOOT, 10],
                                                                                 exact_max=exact_max, draws=draws) if sub else "no game accepted"}
    else:
        desc["12_noise_control_fairness"] = "not computed: the plan did not name core and stream files (fairness false)"
    desc["13_kind_rule_on_full_runs"] = kind_rule_on_full(games)
    never = {}
    for G in games:
        lone = [a for a in ("coach5l_v3", "coach7_v3", "reflex_v3", "random") if a in G.arms]
        rp = G.lists["RP"]
        if not rp:
            continue
        by_found = [b for b in rp if not any(b in x["found"] for (a, g, e), x in G.eps.items() if a in lone)]
        by_gate = [b for b in rp if not any(x["passes"] is not None and b in x["passes"] for (a, g, e), x in G.eps.items() if a in lone)]
        gate_read = any(x["passes"] is not None for (a, g, e), x in G.eps.items() if a in lone)
        never[G.name] = {"combined_bugs": len(rp), "never_found_by_a_lone_body": len(by_found),
                         "never_gate_passed_by_a_lone_body": len(by_gate) if gate_read else None}
    desc["16_11_combined_never_reached_on_the_armed_leg"] = never
    if wg is None:
        desc["9_4_16_combined_by_whole_gate_alone"] = "not computed: the plan names no whole gate file (SUBSET-33)"
    else:
        per16 = {}
        for G in games:
            ids = [b for b in wg.get(G.name, []) if b in set(G.armed)]
            per16[G.name] = {"bugs": len(ids), "not_on_armed_list": len([b for b in wg.get(G.name, []) if b not in set(G.armed)]),
                             "not_confirmed": len([b for b in ids if b not in set(G.lists["confirmed"])]),
                             "shares": {arm: float(np.mean(G.run_shares(arm, ids))) for arm in G.arms} if ids else {}}
        desc["9_4_16_combined_by_whole_gate_alone"] = {"source": plan["whole_gate"], "bugs_on_all_33_games": sum(len(v) for v in wg.values()),
                                                       "per_game": per16, "note": "description only: mean run share per arm and game over these bugs"}
    desc["9_4_17_sandstorm_cla_go_steps_per_episode"] = steps17 if steps17 else "sandstorm_cla_go not analysed"
    marg = {}
    for m in (0.05, 0.15):
        for tid in ("T7", "T9"):
            i = [t[0] for t in TESTS].index(tid) + 1
            spec = TESTS[i - 1]
            r = comparison(games, spec[2], spec[3], spec[4], m, [SEED_PERM, i], [SEED_BOOT, i], exact_max=exact_max, draws=draws)
            lo, hi = r["ci95"]["lo"], r["ci95"]["hi"]
            marg[f"{tid} margin {m}"] = {"n": r["n"], "D": r["D"], "p_unadjusted": r["p"], "ci95": r["ci95"],
                                         "not_worse_at_0.05_unadjusted_and_interval": bool(r["n"] and r["p"] <= ALPHA and lo is not None and lo > -m),
                                         "contradicted": bool(hi is not None and hi < -m), "report": r.get("not_worse_report")}
        hi = main["T10"]["ci95"]["hi"]
        marg[f"RQ4 rule margin {m}"] = "yes" if main["T10"]["shown"] else "no" if hi is not None and hi < m else "inconclusive"
    desc["16_2_margins_0.05_and_0.15"] = marg
    every = {}
    for i, t in enumerate(TESTS, start=1):
        spec = (t[0], t[1], t[2], t[3], ALL, t[5])
        every[t[0]] = comparison(games, spec[2], spec[3], ALL, spec[5], [SEED_DESC + 2, i], [SEED_DESC + 3, i], exact_max=exact_max, draws=draws)
    desc["14_all_confirmed_every_comparison"] = every
    sec_sh = {}
    for G in games:
        for arm in G.arms:
            for K in (*KINDS, ALL):
                bugs = G.kind_list(K)
                if bugs:
                    sec_sh.setdefault(G.name, {}).setdefault(arm, {})[K] = float(np.mean(G.run_shares(arm, bugs, second=True)))
    desc["15_second_reading"] = {"games_with_listed_adds": sorted(G.name for G in games if G.second), "shares": sec_sh,
                                 "tests": run_family(games, SEED_PERM, SEED_BOOT, second=True, exact_max=exact_max, draws=draws)}
    # reported separately: bugs that meet no kind, and armed bugs that are not confirmed
    sep = {}
    for G in games:
        nc = [b for b in G.armed if b not in set(G.lists["confirmed"])]
        for arm in G.arms:
            sep.setdefault(G.name, {})[arm] = {
                "other_confirmed_share": float(np.mean(G.run_shares(arm, G.lists["other"]))) if G.lists["other"] else None,
                "not_confirmed_found_per_run": float(np.mean([len(G.run_found(arm, g) & set(nc)) for g in G.groups]))}
    kinds_n = {K: sum(1 for G in games if G.kind_list(K)) for K in (*KINDS, ALL)}
    res = {
        "DATA": "DEVELOPMENT DATA, NOT A RESULT OF THE FULL RUNS" if mode == "development" else "FULL RUNS (reserved groups B+60070..79)",
        "mode": mode, "label": plan.get("label"), "primary_reading": primary, "second_reading": second_name, "plan_sha256": man.get("plan_sha256"),
        "script": VERSION, "script_sha256": sha256_file(__file__),
        "script_sha256_lf": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "registration": REGISTRATION, "manifest": str(Path(man_path).resolve()), "manifest_sha256": sha256_file(man_path),
        "inputs_sha256": man["files"], "made": _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "settings": {"exact_max": exact_max, "mc_draws": draws, "n_boot": N_BOOT, "margin": MARGIN},
        "analysed_games": analysed, "games_left": left, "games_skipped_development": skipped, "games_per_kind": kinds_n,
        "kinds_with_fewer_than_8_games": [K for K, n in kinds_n.items() if n < 8],
        "notes": notes, "main": main, "answers": ans, "repeat_disagreements": {k: v for k, v in disagree.items() if v},
        "per_arm_records": per_arm_rec, "time_part": tp, "repeat_engine_family": rep1, "repeat_second_reading": rep2,
        "second_reading_games_per_kind": {K: sum(1 for G in games if G.kind_list(K, "strict")) for K in KINDS},
        "kept_bugs_meeting_the_same_strict_kind": {"per_game": {g: v for g, v in same_kind.items() if g in analysed},
                                                   "total": {K: {x: sum(same_kind[g][K][x] for g in analysed) for x in ("kept_bugs", "same_kind_by_strict_reading")} for K in KINDS}}, "descriptive": desc, "reported_separately": sep,
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(res, indent=1, default=lambda o: sorted(o) if isinstance(o, set) else str(o)), encoding="utf-8")
    (out / "TABLES.md").write_text(tables(res), encoding="utf-8")
    return res


def tables(res: dict) -> str:
    L = [f"# Full runs analysis tables", "", f"**{res['DATA']}**", "",
         f"Script {res['script']}, sha256 {res['script_sha256']} (line ends normalised to LF: {res['script_sha256_lf']}). Manifest sha256 {res['manifest_sha256']}. Made {res['made']}.", "",
         f"Primary reading: {res['primary_reading']} kinds (T1 to T10); second reading: {res['second_reading']} kinds (repeat two, T2 to T10). Plan sha256 {res['plan_sha256']}.", "",
         f"Analysed games ({len(res['analysed_games'])}): {', '.join(res['analysed_games'])}.", ""]
    if res["games_left"]:
        L += ["Games that left: " + "; ".join(f"{g}: {w}" for g, w in res["games_left"].items()), ""]
    if res["games_skipped_development"]:
        L += ["Development games skipped: " + "; ".join(f"{g}: {w}" for g, w in res["games_skipped_development"].items()), ""]
    L += ["Games per kind: " + ", ".join(f"{k} {v}" for k, v in res["games_per_kind"].items()), ""]
    L += ["## Main reading, T1 to T10 (Holm over the family)", "",
          "| test | question | a | b | kind | n games | D | 95% CI | p | Holm adj p | rejected | shown | contradicted | few games |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for tid, r in res["main"].items():
        L.append(f"| {tid} | {r['question']} | {r['a']} | {r['b']} | {r['kind']}{' (shift 0.10)' if r['shifted'] else ''} | {r['n']} | {fmt(r['D'])} | "
                 f"[{fmt(r['ci95']['lo'])}, {fmt(r['ci95']['hi'])}] | {fmt(r['p'], 6)} | {fmt(r['holm']['p_adjusted'], 6)} | {r['rejected']} | "
                 f"{r['shown']} | {r['contradicted']} | {'yes' if r['few_units_flag'] else ''} |")
    L += ["", "| test | BCa 95% CI | D weighted by bugs | not worse report (games below minus 0.10, worst, skew) |", "|---|---|---|---|"]
    for tid, r in res["main"].items():
        nw = r.get("not_worse_report")
        L.append(f"| {tid} | [{fmt(r['ci95_bca']['lo'])}, {fmt(r['ci95_bca']['hi'])}] | {fmt(r['D_weighted_by_bugs'])} | "
                 + (f"{nw['units_below_minus_margin']}, {nw['worst']} {fmt(nw['worst_d'])}, {fmt(nw['skew'])}" if nw else "") + " |")
    L += ["", "## Answers (section 11)", ""]
    for q, a in res["answers"].items():
        L.append(f"- {q}: **{a['answer']}** {json.dumps({k: v for k, v in a.items() if k != 'answer'})}")
    if res["repeat_disagreements"]:
        L.append(f"- repeats that disagree: {json.dumps(res['repeat_disagreements'])}")
    tp = res["time_part"]
    L += ["", f"Time part: {tp['status']} (bar {tp['bar_ms']} ms); missing {tp['missing']}; failing {tp['failing']}.", ""]
    for name, key in (("Repeat one, engine family as unit (unadjusted 0.05)", "repeat_engine_family"), (f"Repeat two, T2 to T10 on the {res['second_reading']} kinds (own Holm family of nine)", "repeat_second_reading")):
        L += [f"## {name}", "", "| test | n units | D | 95% CI | p | rejected | agrees | flag |", "|---|---|---|---|---|---|---|---|"]
        for tid, r in res[key].items():
            L.append(f"| {tid} | {r['n']} | {fmt(r['D'])} | [{fmt(r['ci95']['lo'])}, {fmt(r['ci95']['hi'])}] | {fmt(r['p'], 6)} | {r['rejected']} | {r['agrees']} | "
                     f"{'few units' if r['few_units_flag'] else ''} |")
        L.append("")
    L += ["## Scores per game (mean share over runs)", "", "| game | arm | P | R | RP | all |", "|---|---|---|---|---|---|"]
    u = res["descriptive"]["1_over_time"]
    for g, arms in u.items():
        for arm, ks in arms.items():
            L.append(f"| {g} | {arm} | " + " | ".join(fmt(ks.get(K, {}).get('1000')) for K in ("P", "R", "RP", "all")) + " |")
    L += ["", "## Per game labels (9.4 item 9)", "", "| test | game | mean d | sd | p more | p fewer | label | A12 |", "|---|---|---|---|---|---|---|---|"]
    for tid, games in res["descriptive"]["9_10_per_game_and_family"]["per_game"].items():
        for g, v in games.items():
            L.append(f"| {tid} | {g} | {fmt(v.get('mean'))} | {fmt(v.get('sd'))} | {fmt(v.get('p_more'), 4)} | {fmt(v.get('p_fewer'), 4)} | {v['label']} | {fmt(v.get('A12'))} |")
    sk = res["kept_bugs_meeting_the_same_strict_kind"]["total"]
    L += ["", "## Kept bugs meeting the same kind by the strict reading (9.2)", ""] + [f"- {K}: {v['same_kind_by_strict_reading']} of {v['kept_bugs']}" for K, v in sk.items()]
    km = res["descriptive"]["13_kind_rule_on_full_runs"]["still_meet"]
    L += ["", "## Kind rule on the armed leg (report only)", ""] + [f"- {K}: {v['still_meet']} of {v['bugs']} still meet their bounds" for K, v in km.items()]
    w16 = res["descriptive"]["9_4_16_combined_by_whole_gate_alone"]
    L += ["", "## Combined bugs by the whole gate alone (9.4 item 16, description)", ""]
    if isinstance(w16, str):
        L.append(w16)
    else:
        L += ["| game | bugs | arm | mean share |", "|---|---|---|---|"]
        for g, v in w16["per_game"].items():
            for arm, x in v["shares"].items():
                L.append(f"| {g} | {v['bugs']} | {arm} | {fmt(x)} |")
    s17 = res["descriptive"]["9_4_17_sandstorm_cla_go_steps_per_episode"]
    L += ["", "## sandstorm_cla_go, mean steps per episode per arm (9.4 item 17)", ""]
    L += [s17] if isinstance(s17, str) else [f"- {arm}: {fmt(v['mean_steps'], 1)} over {v['episodes']} episodes, {v['below_1000']} below 1000" for arm, v in s17.items()]
    cl = res["descriptive"]["7_clean_leg"]["bugs_taken_out"]
    L += ["", f"Clean leg, bugs with a watcher discovery: {json.dumps(cl) if cl else 'none'}", "",
          f"Machine time, total wall seconds over arms: {fmt(res['descriptive']['5_machine_time']['total_wall_s'], 0)}", ""]
    if res["notes"]:
        L += ["## Notes", ""] + [f"- {n}" for n in res["notes"]]
    L += ["", f"**{res['DATA']}**", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("make-manifest")
    m.add_argument("--plan", required=True)
    m.add_argument("--out", required=True)
    a = sp.add_parser("analyse")
    a.add_argument("--manifest", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--apply-leave-rule", action="store_true", help="final mode: apply 2.2 item 5 to an incomplete game instead of refusing")
    w = sp.add_parser("write-plan")
    w.add_argument("--runner-tree", required=True)
    w.add_argument("--out", required=True)
    w.add_argument("--primary-reading", default="kept", choices=READINGS)
    w.add_argument("--no-fairness", action="store_true")
    x = ap.parse_args(argv)
    if x.cmd == "write-plan":
        plan = write_plan(x.runner_tree, x.out, x.primary_reading, not x.no_fairness)
        print(f"plan {x.out}: {len(plan['games'])} games, primary reading {plan['primary_reading']}, {len(plan['pins'])} pins, sha256 {sha256_file(x.out)}")
        for n in plan["notes"]:
            print("note:", n)
        return 0
    if x.cmd == "make-manifest":
        man = make_manifest(x.plan, x.out)
        print(f"manifest {x.out}: {len(man['files'])} files, mode {man['plan']['mode']}")
        return 0
    res = analyse(x.manifest, x.out, x.apply_leave_rule)
    print(res["DATA"])
    for tid, r in res["main"].items():
        print(f"{tid} n {r['n']} D {fmt(r['D'])} p {fmt(r['p'], 6)} shown {r['shown']}")
    print({q: v["answer"] for q, v in res["answers"].items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
