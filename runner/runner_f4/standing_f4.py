r"""Standing check of runner F4: one act off gate or one silent gate pass in a scored (armed) leg stops that game. The leg gets no kept file,
the reason goes to <root>/standing-f4.json and to the stop folder, and while the stop file of a game exists no unit of that game starts and no
leg of it is scored. Only a person removes a stop file (rename it and keep it), after the cause is known.

Two independent sources, both must be zero:
1. the evaluator's own totals: every field, at any depth of its summary file or its rows, that names an act off gate, a silent pass, an act by
   another body, a firing before its gate, or an unexplained or unattributed act. The evaluators use different names, so names are matched by
   words (NAMES) and the classes an evaluator itself explains are left out (EXPLAINED).
2. the rows: the steps where an armed bug's gate passed and the steps where it was discovered must be the same steps, or the act one step
   after its pass (the evaluators call that "next" and accept it). Skipped only where the
   registry row says compare_steps false, with its reason (the game shows an act one step later, or the target is out of view).

A disagreement of the published list (LISTED-F4.json) that its detector proves in the recording is taken off before the two sources are read. It
does not stop the game, it is logged per arm (listed_f4.py). Everything else stops it, also a listed bug whose cause is not found.

Leaving is judged per arm (registration 2.2, review P0-2). per_arm() keys every fault to the arm its path names (a path segment that is an
arm, or "arm|group|episode"). A fault that names no arm (a summary total, a per bug total, an error of a detector; no exception since 4.5b) is listed under "_no_arm" and also in the list
of EVERY arm, so it counts against every arm. Only a fault that touches one of the five confirmatory arms, names no arm, or names an arm that is
not in the unit stops the game. A fault confined to descriptive arms removes those arms from the descriptive results only (evaluate_f4.py).

deaths() is reported only. It never stops a run: it counts, at the steps where the agent died, the gate passes without an act and the acts
without a pass, because some evaluators leave those steps out of their own totals."""
import gzip, json, re
from collections import Counter
from pathlib import Path

import common_f4 as C
import listed_f4 as L

CONFIRMATORY = ("coach5l_v3", "reflex_v3", "random", "split_v3", "noisesplit_v3")    # registration 2.2; every other arm is descriptive
NO_ARM = "_no_arm"

NAMES = re.compile(r"(unexplain|off_?gate|off_death$|off_else$|^off$|^raw_off$|silent|other_body|^violations?$|^viol$|^placement$|unattributed|orphan|^late$|^double$|^outside$"
                   r"|fires_other|unarmed_acts|unarmed_fires|^faults$|^n_faults$|^raw_base_bad$|^raw_unarmed_slots$|^unexpl$)", re.I)
EXPLAINED = re.compile(r"(maybe_silent|examples|_by_bug$)", re.I)


def size(v):
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return int(v is True)
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, dict):
        return sum(size(x) for x in v.values())
    return len(v)


def walk(o, path, out):
    if isinstance(o, dict):
        for k, v in o.items():
            k = str(k)
            if EXPLAINED.search(k):
                continue
            if NAMES.search(k):
                n = size(v)
                if n:
                    out.append([path + "/" + k, n])
            else:
                walk(v, path + "/" + k, out)


def read(row: dict, root: Path):
    bad, root = [], Path(root)
    main = root / row["eval_output"]
    for p in sorted({main, *root.glob("decode-refill*.json"), *root.glob("eval-summary-refill*.json")}):
        walk(json.loads(p.read_text(encoding="utf-8")), p.name, bad)
    rows = {k: r for k, r in json.loads(main.read_text(encoding="utf-8")).items() if "." not in k.split("|")[0]}
    steps = []
    for key, r in rows.items() if row["standing"]["compare_steps"] else ():
        for b in row["armed"]:
            P, D = (set((r.get(f) or {}).get(b) or []) for f in ("passes", "disc"))
            steps += [(key, b, t, "act without pass") for t in sorted(D - P) if t - 1 not in P]
            steps += [(key, b, t, "pass without act") for t in sorted(P - D) if t + 1 not in D]
    return bad, steps, rows


def check(game: str, ev: str, row: dict, root: Path):
    """(what stops the game, the proven cases of the published list)"""
    bad, steps, rows = read(row, root)
    if not (bad or steps):
        return [], []
    F = L.find(game, ev, row, rows, root)
    take = dict(F.take)
    left = [[p, n - take.pop(p, 0)] for p, n in bad]
    left = [x for x in left if x[1]] + [[p, -n] for p, n in take.items() if n]      # taken off more than was there: also a fault
    return left + [[f"{k} {b}", {w: t}] for k, b, t, w in steps if (k, b, t) not in F.steps], F.cases


def path_of(fault) -> str:
    return str(fault[0] if isinstance(fault, (list, tuple)) else fault)


def arm_of(fault) -> str | None:
    """the arm a fault names: a segment of its path (split at / and at spaces) that is an arm, or arm|group|episode. None: it names no arm.
    An error of a detector names an arm only when it was raised on that arm's recordings (listed_f4.find writes "<arm>/error in ...")."""
    p = path_of(fault)
    if p.startswith("error in the detector"):
        return None
    for tok in re.split(r"[/ ]", p):
        if tok.split("|")[0] in C.ARMS:
            return tok.split("|")[0]
    return None


def attribute(bad: list) -> list:
    """[(fault, arms or None)]. A fault that names an arm belongs to that arm. Any fault that names no arm (a summary total, a per bug total, an
    error of a detector) counts against every arm (None). Runner 4.5b (review F3): the exact split exception of 4.5 is removed. It matched only
    sums per (file, last field), so it could hide a confirmatory fault (review cases A, B and C), and the coordinator accepts it only if it
    provably cannot. So a descriptive arm fault that an evaluator also writes into a per bug total (audioquake, librequake) stops the game."""
    return [(f, [a] if (a := arm_of(f)) is not None else None) for f in bad]


def per_arm(bad: list, arms: list) -> dict:
    """arm -> every fault counted against that arm (no first 40 cut). "_no_arm": the faults that name no arm; they are also in the list of
    every arm, so a reader that knows only arm keys still counts them against every arm."""
    tab = {a: [] for a in arms}
    tab[NO_ARM] = []
    for f, who in attribute(bad):
        if who is None:
            tab[NO_ARM].append(f)
        else:
            for a in who:
                tab.setdefault(a, []).append(f)
    for a in tab:
        if a != NO_ARM:
            tab[a] = tab[a] + tab[NO_ARM]
    return tab


def stops(bad: list, arms: list) -> tuple[list, list]:
    """(the faults that stop the game, the descriptive arms that only lose their descriptive results). A fault stops the game when it names
    no arm, or one of its arms is confirmatory or not an arm of the unit."""
    stop, desc = [], set()
    for f, who in attribute(bad):
        if who is None or any(a in CONFIRMATORY or a not in arms for a in who):
            stop.append(f)
        else:
            desc |= set(who)
    return stop, sorted(desc)


ACTS = ("raw_acts", "fires_all", "fire", "agent", "disc")                           # the widest list of acts that the evaluator writes


def own_deaths(p: Path) -> set:
    out, alive = set(), None
    with gzip.open(p, "rt", encoding="utf-8") as f:
        for ln in f:
            o = json.loads(ln)
            if "obs" not in o:
                continue
            t, now = o["i"], (o["obs"].get("self") or {}).get("alive")
            if alive and now is False or any(e.get("type") == "death" and "self" in (e.get("source"), e.get("target")) for e in o["obs"].get("events") or ()):
                out.add(t)
            alive = now
    return out


def deaths(row: dict, root: Path) -> dict:
    _, _, rows = read({**row, "standing": {"compare_steps": False}}, root)
    res, field = {}, next((f for f in ACTS if any(isinstance((r.get(f) or {}).get(b), list) for r in rows.values() for b in row["armed"])), None)
    for key, r in rows.items():
        arm, g, e = key.split("|")
        A = res.setdefault(arm, Counter())
        st = sorted((Path(root) / arm / "streams").glob(f"*_g{g}_e{e}.a*.jsonl.gz"))
        if not st:
            A["episodes without a recording"] += 1
            continue
        D = own_deaths(st[-1])
        A["own death steps"] += len(D)
        for b in row["armed"]:
            P = set((r.get("passes") or {}).get(b) or ())
            X = {x[0] if isinstance(x, list) else x for x in (r.get(field) or {}).get(b) or ()}
            A["gate passes at a death step"] += len(P & D)
            A["acts at a death step"] += len(X & D)
            A["pass without act"] += sum(t not in X and t + 1 not in X for t in P & D)
            A["act without pass"] += sum(t not in P and t - 1 not in P for t in X & D)
    return {"acts read from": field, "per_arm": {a: dict(v) for a, v in res.items()}}
