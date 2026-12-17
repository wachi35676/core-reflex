r"""Disclosed copy of the evaluation step for ONE row (ruling D299o, registration 10.5): ballpoint_breach's registry row passes the leg
mode literally to its own evaluator (eval_args ['{mode}']), and that evaluator (mix_bb8_eval.py line 54) accepts only "armed" or "clean",
so the C2 mode "disarmed" raised AssertionError. Its own docstring judges a disarmed root like a clean one. This copy runs the frozen
evaluate_f4.main unchanged, with one mapping at the attachment point: for ballpoint_breach, mode "disarmed" is handed to the evaluator
as "clean". Nothing else changes; no frozen runner file, registry row or pin is edited; all arms of the root are evaluated at once.

  bb_disarmed_eval.py --game ballpoint_breach --root <disarmed root>     (runner lead, 2026-12-17)"""
import os, sys
from pathlib import Path
TREE = Path(os.environ.get("RUNNER_TREE", str(Path(__file__).resolve().parents[2])))
sys.path.insert(0, str(TREE / "runner_f4"))
import evaluate_f4 as E

GAME = "ballpoint_breach"
_orig = E.run_evaluator


def run_evaluator(game, row, root, mode):
    return _orig(game, row, root, "clean" if (game == GAME and mode == "disarmed") else mode)


E.run_evaluator = run_evaluator

if __name__ == "__main__":
    args = sys.argv[1:]
    if args[args.index("--game") + 1] != GAME:
        raise SystemExit(f"this copy is for {GAME} only")
    raise SystemExit(E.main(args))
