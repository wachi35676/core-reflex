r"""Runner F4 scoring of one played unit: runs the evaluator the registry row names (checked against its pin) on the unit's folder, then
writes <root>/kept-f4.json: per episode, the discoveries of the row's KEPT causes only, by class. A bug that is armed and not kept is never
counted. Nothing is summed or printed as a result here. "kept" is the main reading, the frozen counting rule. "kept_second_reading" also counts an
act of the server that the gate missed for a cause on the published list (listed_f4.py).

  evaluate_f4.py --game G --root DIR      the mode is read from the unit record (unit-f4.json) run_f4.py wrote"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_f4 as C
import standing_f4 as S
import infra_f4 as I


def run_evaluator(game: str, row: dict, root: Path, mode: str) -> Path:
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME", "NZ_SPEC") and not k.startswith("UFA_BUG")}
    env.update(MSYS_NO_PATHCONV="1", PYTHONDONTWRITEBYTECODE="1", **row["eval_env"])
    ev = C.role(row, "evaluator")
    cmd = [C.PY, "-B", str(C.HERE / "spare_eval_f4.py"), game, str(root), mode] if row["eval_kind"] == "spare" \
        else [C.PY, "-B", ev, str(root), *[x.replace("{mode}", mode) for x in row["eval_args"]]]
    with open(root / "evaluator.out", "w", encoding="utf-8") as fo:
        rc = subprocess.call(cmd, cwd=row["eval_cwd"] or str(Path(ev).parent), env=env, stdout=fo, stderr=subprocess.STDOUT, creationflags=C.NOWIN)
    if rc:
        C.refuse(f"{game}: the evaluator ended with rc {rc} (see {root / 'evaluator.out'})")
    out = root / row["eval_output"]
    if not out.is_file():
        C.refuse(f"{game}: the evaluator wrote no {row['eval_output']}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True)
    ap.add_argument("--root", required=True)
    a = ap.parse_args(argv)
    reg, pins = C.load_registry()
    if a.game not in reg["games"]:
        C.refuse(f"{a.game!r} is not a registered game")
    row, root = reg["games"][a.game], Path(a.root)
    C.verify_row(a.game, row)
    C.check_stop(a.game)
    unit = json.loads((root / "unit-f4.json").read_text(encoding="utf-8"))["unit"]
    if unit["game"] != a.game:
        C.refuse(f"{root} holds a unit of {unit['game']}")
    kept = root / "kept-f4.json"
    if kept.exists():
        kept.rename(root / f"kept-f4.json.old-{time.strftime('%m%d%H%M%S')}")
    rows = json.loads(run_evaluator(a.game, row, root, unit["mode"]).read_text(encoding="utf-8"))
    listed = []
    if unit["mode"] == "armed":                                       # the standing check, before any discovery is read
        bad, listed = S.check(a.game, C.role(row, "evaluator"), row, root)
        rec = {"game": a.game, "root": str(root), "row_sha256": pins["rows"][a.game], "at": time.strftime("%F %T"), "pass": not bad, "faults": len(bad), "first": bad[:40],
               "listed": listed, "own_death_steps_reported_only": S.deaths(row, root)}
        (root / "standing-f4.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
        if bad:
            C.stop_file(a.game).parent.mkdir(parents=True, exist_ok=True)
            C.stop_file(a.game).write_text(json.dumps(rec, indent=1), encoding="utf-8")
            print(f"STANDING CHECK: {a.game} stopped, {len(bad)} faults, nothing of this leg is scored. First: {bad[0]}")
            return 7
    per_arm, second = {}, {}
    for x in listed:
        A = per_arm.setdefault(x["arm"], {})
        A[x["order"]] = A.get(x["order"], 0) + 1
        if x["server_acted"]:
            second.setdefault(x["episode"], set()).add(x["bug"])
    cls = {b: k for k, ids in row["kept"].items() for b in ids}
    out, two, err = {}, {}, []
    for key, r in rows.items():
        arm, g, e = key.split("|")
        if "." in arm:
            continue                                                  # a cut folder
        if r.get("errors"):
            err.append(key)
        o = {"R": [], "P": [], "RP": []}
        for b, steps in (r.get("disc") or {}).items():
            if steps and b in cls:
                o[cls[b]].append(b)
        out[key] = {k: sorted(v) for k, v in o.items()}
        two[key] = {k: sorted({*v, *(b for b in second.get(key, ()) if cls.get(b) == k)}) for k, v in o.items()}
    n = {}
    for p in root.iterdir():
        f = p / "episodes.jsonl"
        if f.exists() and "." not in p.name:
            n[p.name] = len([x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()])
    have = {x: sum(k.split("|")[0] == x for k in out) for x in n}
    rec = {"game": a.game, "row_sha256": pins["rows"][a.game], "build": row["build"]["tag"], "episodes_played": n, "episodes_scored": have,
           "complete": n == have and bool(n), "episodes_with_evaluator_errors": err,
           "infra_retries": I.records(root), "infra_retry_counts": I.counts(root), "listed_per_arm": per_arm,
           "second_reading_adds": {k: sorted(b for v in two[k].values() for b in v if not any(b in w for w in out[k].values())) for k in out if two[k] != out[k]},
           "kept": out, "kept_second_reading": two}
    (root / "kept-f4.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(f"scored {a.game}: complete {rec['complete']}, episodes with evaluator errors {len(err)}, infrastructure retries {sum(sum(x.values()) for x in I.counts(root).values())} {I.counts(root) or ''}")
    return 0 if rec["complete"] and not err else 4


if __name__ == "__main__":
    raise SystemExit(main())
