r"""Runner F4 scoring of one played unit: runs the evaluator the registry row names (checked against its pin) on the unit's folder, then
writes <root>/kept-f4.json: per episode, the discoveries of the row's KEPT causes only, by class. A bug that is armed and not kept is never
counted. Nothing is summed or printed as a result here. "kept" is the main reading, the frozen counting rule. "kept_second_reading" also counts an
act of the server that the gate missed for a cause on the published list (listed_f4.py).

  evaluate_f4.py --game G --root DIR      the mode is read from the unit record (unit-f4.json) run_f4.py wrote

Leaving is judged per arm (registration 2.2, review P0-2). Only the five confirmatory arms (standing_f4.CONFIRMATORY) can stop a game. A
standing fault that touches a confirmatory arm or names no arm writes the stop file, as before. A fault confined to descriptive arms writes
<root>/standing-descriptive-f4.json and OUT/standing-descriptive/<game>.json (never read by check_stop), and the leg is scored; those arms
are marked removed in kept-f4.json "per_arm". Exit codes: 0 every arm complete and clean; 3 scored, every confirmatory arm complete and clean,
at least one descriptive arm removed; 4 a confirmatory arm incomplete or with evaluator errors, or exit 3 without a DONE file; 7 the standing check stopped the game.
4.5b: an arm is also incomplete when its runner rc is not 0 (F6) or when the crash retries in its run.log disagree with arm.json "relaunches"
(F5, per_arm[arm]["episode_retries"]); with no arms in unit-f4.json the five confirmatory arms are always judged (F7); "faults_per_arm_count"
(arm -> int, "" for faults that name no arm, which are also counted in every arm) sits beside "faults_per_arm" (F8); exit 3 needs the DONE file
(F11), and kept-f4.json "complete_confirmatory" and "done_file" are what a chain reads."""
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
    listed, removed = [], {}
    folders = sorted(p.name for p in root.iterdir() if (p / "episodes.jsonl").exists() and "." not in p.name)
    arms = unit.get("arms") or [*S.CONFIRMATORY, *(x for x in folders if x not in S.CONFIRMATORY)]     # 4.5b (F7): a confirmatory arm is never absent
    if unit["mode"] == "armed":                                       # the standing check, before any discovery is read
        bad, listed = S.check(a.game, C.role(row, "evaluator"), row, root)
        stop, desc = S.stops(bad, arms)
        rec = {"game": a.game, "root": str(root), "row_sha256": pins["rows"][a.game], "at": time.strftime("%F %T"), "pass": not bad, "faults": len(bad), "first": bad[:40],
               "pass_confirmatory": not stop, "faults_stopping": len(stop), "descriptive_arms_removed": desc,
               "faults_per_arm": (fpa := S.per_arm(bad, arms)), "faults_per_arm_count": {("" if x == S.NO_ARM else x): len(v) for x, v in fpa.items()},
               "confirmatory_arms": list(S.CONFIRMATORY),
               "listed": listed, "own_death_steps_reported_only": S.deaths(row, root)}
        (root / "standing-f4.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
        if stop:
            C.stop_file(a.game).parent.mkdir(parents=True, exist_ok=True)
            C.stop_file(a.game).write_text(json.dumps(rec, indent=1), encoding="utf-8")
            print(f"STANDING CHECK: {a.game} stopped, {len(stop)} faults touch a confirmatory arm or name no arm, nothing of this leg is scored. First: {stop[0]}")
            return 7
        if desc:                                                      # descriptive arms only: recorded, the game and its clean leg go on
            removed = {x: "standing fault" for x in desc}
            d = {**rec, "rule": "faults confined to descriptive arms: these arms leave the descriptive results of this game, nothing stops (registration 2.2)"}
            (root / "standing-descriptive-f4.json").write_text(json.dumps(d, indent=1), encoding="utf-8")
            q = C.OUT / "standing-descriptive" / f"{a.game}.json"
            q.parent.mkdir(parents=True, exist_ok=True)
            old = json.loads(q.read_text(encoding="utf-8")) if q.exists() else []
            q.write_text(json.dumps(old + [d], indent=1), encoding="utf-8")
            print(f"STANDING CHECK: {a.game} descriptive arms {desc} removed from the descriptive results ({len(bad)} faults), the game goes on")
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
    per, st_rec = {}, _standing(root) if unit["mode"] == "armed" else None
    for x in arms:                                                    # per arm record (registration 2.2): the rules read these, not the exit code
        rf = root / x / "runner_f4.json"
        rr = json.loads(rf.read_text(encoding="utf-8")) if rf.exists() else {}
        ek = [k for k in err if k.split("|")[0] == x]
        lf = root / x / "lost.jsonl"                                    # a lost group is a dropped group (registration 5.4): never complete
        lost = len([y for y in lf.read_text(encoding="utf-8").splitlines() if y.strip()]) if lf.exists() else 0
        want = len(unit["groups"]) * unit["k"] if "groups" in unit and "k" in unit else None
        er = C.episode_retries(root / x)                                # 4.5b (F5): the drivers' own crash retries, per episode, with cause
        why = [w for w, bad_ in (("no episodes played", not n.get(x)), ("episodes played and scored differ", n.get(x) != have.get(x)),
                                 ("evaluator errors", bool(ek)), (f"{lost} lost rows", lost > 0),
                                 (f"{n.get(x, 0)} episodes played, the unit asks {want}", want is not None and n.get(x, 0) != want),
                                 (f"runner rc {rr.get('rc')}", rr.get("rc") != 0),                       # 4.5b (F6)
                                 (f"episode retries: {er['check']}", er["check"].startswith("disagrees"))) if bad_]
        if x in removed:
            why.append(removed[x])
        per[x] = {"role": "confirmatory" if x in S.CONFIRMATORY else "descriptive", "episodes_played": n.get(x, 0), "episodes_scored": have.get(x, 0),
                  "episodes_with_evaluator_errors": len(ek), "evaluator_error_keys": ek, "lost_rows": lost, "rc": rr.get("rc"), "done": rr.get("rc") == 0,
                  "episode_retries": er["retries"], "episode_retry_count": er["count"], "episode_retry_check": er["check"],
                  "standing_faults": len((st_rec.get("faults_per_arm") or {}).get(x, [])) if st_rec else None,
                  "complete": not why, "why": why}
        if x not in S.CONFIRMATORY and why:
            per[x]["removed_from_descriptive_results"] = True
    conf_ok = all(per[x]["complete"] for x in per if x in S.CONFIRMATORY)
    done = (root / "DONE").exists()                                    # 4.5b (F11): exit 3 only by the runner's own decision, with the batch's DONE
    rec = {"game": a.game, "row_sha256": pins["rows"][a.game], "build": row["build"]["tag"], "episodes_played": n, "episodes_scored": have,
           "complete": n == have and bool(n), "complete_confirmatory": conf_ok, "done_file": done, "per_arm": per, "episodes_with_evaluator_errors": err,
           "infra_retries": I.records(root), "infra_retry_counts": I.counts(root), "listed_per_arm": per_arm,
           "second_reading_adds": {k: sorted(b for v in two[k].values() for b in v if not any(b in w for w in out[k].values())) for k in out if two[k] != out[k]},
           "kept": out, "kept_second_reading": two}
    (root / "kept-f4.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    gone = sorted(x for x, v in per.items() if v.get("removed_from_descriptive_results"))
    print(f"scored {a.game}: complete {rec['complete']}, confirmatory arms complete {conf_ok}, descriptive arms removed {gone}, episodes with evaluator errors {len(err)}, "
          f"infrastructure retries {sum(sum(x.values()) for x in I.counts(root).values())} {I.counts(root) or ''}")
    if not conf_ok:
        return 4
    if rec["complete"] and not err and not gone:
        return 0
    if gone and done:                                                  # 4.5b (F11): 3 only for a removed descriptive arm, with DONE
        return 3
    print(f"scored {a.game}: not every arm is complete and clean, but exit 3 needs a removed descriptive arm and the DONE file "
          f"(removed {gone}, DONE {done}): exit 4")
    return 4


def _standing(root: Path) -> dict | None:
    p = root / "standing-f4.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


if __name__ == "__main__":
    raise SystemExit(main())
