r"""Development dry run inputs for analyse_full_runs.py. DEVELOPMENT DATA ONLY.

Writes, below dev-dryrun/:
  lists/<game>.DEVSTANDIN.json   stand ins for the main comparison lists of registration 6.3 (which do not exist yet): confirmed = the bugs of
                                 analysis/plan-bugs-2026-12-16/gates.json on the armed list of the registry row; P, R, RP = subset.json
                                 every_block plus spares_every_block, on the armed list. Not the registered lists.
  plan.json                      the plan: mode development, the runner's recorded development units dev/<game>/armed and dev/<game>/disarmed.

Only games whose armed development unit holds its evaluator output are named. No folder under full/ is read; every unit is checked against
the reserved groups by analyse_full_runs.py before any evaluator row is opened.

  make_dev_plan.py [--fairness]"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyse_full_runs as A  # noqa: E402

REGISTRY = Path(r"D:\wt\core-reflex-runner-f41\REGISTRY-F4.json")
DEV = Path(r"D:\fps-slr\core-mix-2026-12-06\runner-f4-2026-12-16\dev")
SUBSET = Path(r"D:\wt\core-reflex\analysis\class-meaning-2026-12-16\subset.json")
GATES = Path(r"D:\wt\core-reflex\analysis\plan-bugs-2026-12-16\gates.json")
TIMING = Path(r"D:\wt\core-reflex\analysis\decision-time-2026-12-16\per-game.csv")
TIMING13 = Path(r"D:\wt\core-reflex\analysis\decision-time-2026-12-16\per-game-addendum-13.csv")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fairness", action="store_true")
    a = ap.parse_args()
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))["games"]
    sub = json.loads(SUBSET.read_text(encoding="utf-8"))
    gates = json.loads(GATES.read_text(encoding="utf-8"))
    out = HERE / "dev-dryrun"
    (out / "lists").mkdir(parents=True, exist_ok=True)
    games = {}
    for g, (_, _, base) in A.GAMES.items():
        row = reg[g]
        root = DEV / g / "armed"
        A.guard_path(str(root), base, "development")
        if not (root / row["eval_output"]).is_file() or not (root / "unit-f4.json").is_file():
            continue
        armed = set(row["armed"])
        conf = sorted(b for b in gates.get(g, {}) if b in armed)
        lst = {"game": g, "DEVELOPMENT_STAND_IN": "not the registered main comparison list of 6.3", "confirmed": conf}
        for K in ("P", "R", "RP"):
            ids = list(sub["every_block"].get(g, {}).get(K, [])) + list(sub["spares_every_block"].get(g, {}).get(K, []))
            lst[K] = sorted(b for b in dict.fromkeys(ids) if b in conf)
        p = out / "lists" / f"{g}.DEVSTANDIN.json"
        p.write_text(json.dumps(lst, indent=1), encoding="utf-8")
        clean = DEV / g / "disarmed"
        games[g] = {"list": str(p), "armed_root": str(root),
                    "clean_root": str(clean) if (clean / row["eval_output"]).is_file() and (clean / "unit-f4.json").is_file() else None}
    plan = {"mode": "development", "label": "DRY RUN ON SPENT DEVELOPMENT UNITS (one group per game), NOT A RESULT", "registry": str(REGISTRY),
            "clean_mode": "disarmed", "fairness": a.fairness, "decision_time": [{"path": str(TIMING), "sweep": "sweep2"}, {"path": str(TIMING13), "sweep": "sweep13"}], "games": games}
    (out / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    print(f"plan with {len(games)} games: {', '.join(games)}")


if __name__ == "__main__":
    main()
