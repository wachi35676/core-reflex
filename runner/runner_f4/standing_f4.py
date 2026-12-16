r"""Standing check of runner F4: one act off gate or one silent gate pass in a scored (armed) leg stops that game. The leg gets no kept file,
the reason goes to <root>/standing-f4.json and to the stop folder, and while the stop file of a game exists no unit of that game starts and no
leg of it is scored. Only a person removes a stop file (rename it and keep it), after the cause is known.

Two independent sources, both must be zero:
1. the evaluator's own totals: every field, at any depth of its summary file or its rows, that names an act off gate, a silent pass, an act by
   another body, a firing before its gate, or an unexplained or unattributed act. The evaluators use different names, so names are matched by
   words (NAMES) and the classes an evaluator itself explains are left out (EXPLAINED).
2. the rows: the steps where an armed bug's gate passed and the steps where it was discovered must be the same steps, or the act one step
   after its pass (the evaluators call that "next" and accept it). Skipped only where the
   registry row says compare_steps false, with its reason (the game shows an act one step later, or the target is out of view)."""
import json, re
from pathlib import Path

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


def check(row: dict, root: Path) -> list:
    bad, root = [], Path(root)
    main = root / row["eval_output"]
    for p in sorted({main, *root.glob("decode-refill*.json"), *root.glob("eval-summary-refill*.json")}):
        walk(json.loads(p.read_text(encoding="utf-8")), p.name, bad)
    for key, r in json.loads(main.read_text(encoding="utf-8")).items():
        if "." in key.split("|")[0]:
            continue
        for b in row["armed"]:
            P, D = (set((r.get(f) or {}).get(b) or []) for f in ("passes", "disc"))
            off, sil = [t for t in D - P if t - 1 not in P], [t for t in P - D if t + 1 not in D]
            if row["standing"]["compare_steps"] and (off or sil):
                bad.append([f"{key} {b}", {"pass without act": sorted(sil)[:5], "act without pass": sorted(off)[:5]}])
    return bad
