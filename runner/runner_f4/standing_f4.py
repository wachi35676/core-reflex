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

deaths() is reported only. It never stops a run: it counts, at the steps where the agent died, the gate passes without an act and the acts
without a pass, because some evaluators leave those steps out of their own totals."""
import gzip, json, re
from collections import Counter
from pathlib import Path

import listed_f4 as L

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
