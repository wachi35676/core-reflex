r"""Neutrality test for the D299o evaluator repair (registration 10.5). On recorded ballpoint_breach development DISARMED roots
(the 8arms proof-disarmed, 8 arms, group 531700, and the freeze5 proof-disarmed), each copied to a scratch folder twice:
  A  the original call: frozen evaluate_f4.run_evaluator(game, row, A, "clean")
  B  the copied path:   bb_disarmed_eval.run_evaluator(game, row, B, "disarmed")
and the outputs eval-rows.json, eval-rows-refill.json (and eval-summary.json) must be byte equal. A third reading, the game's own
evaluator output recorded in the development root at the time (eval-rows.json), is compared and printed too.
Writes TEST-BB-DISARMED-NEUTRAL.json beside this file. Exit 0 only if every A/B pair is byte equal. (runner lead, 2026-12-17)"""
import hashlib, json, shutil, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bb_disarmed_eval as B          # imports the frozen evaluate_f4 from the runner tree
E, C = B.E, B.E.C
ROOTS = [Path(r"D:\fps-slr\core-mix-2026-12-06\ballpoint_breach\8arms-2026-12-10\proof-disarmed"),
         Path(r"D:\fps-slr\core-mix-2026-12-06\ballpoint_breach\freeze5\proof-disarmed")]
FILES = ["eval-rows.json", "eval-rows-refill.json", "eval-summary.json"]
reg, _ = C.load_registry()
row = reg["games"][B.GAME]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
res, ok = {"at": time.strftime("%F %T"), "row_eval_args": row["eval_args"], "evaluator": C.role(row, "evaluator"),
           "runner_code_sha": C.code_sha(), "roots": {}}, True
tmp = Path(tempfile.mkdtemp(prefix="bbneutral-", dir=str(HERE)))
try:
    for src in ROOTS:
        a, b = tmp / ("A-" + src.parent.name), tmp / ("B-" + src.parent.name)
        ign = shutil.ignore_patterns(*FILES)
        shutil.copytree(src, a, ignore=ign); shutil.copytree(src, b, ignore=ign)
        B._orig(B.GAME, row, a, "clean")               # original call: the frozen, unpatched evaluate_f4.run_evaluator
        B.run_evaluator(B.GAME, row, b, "disarmed")    # copied path
        r = {}
        for f in FILES:
            ha, hb = sha(a / f), sha(b / f)
            r[f] = {"A_clean": ha, "B_disarmed_copy": hb, "equal": ha == hb and ha is not None, "recorded_in_dev_root": sha(src / f)}
            if f != "eval-summary.json":
                ok &= r[f]["equal"]
        r["recorded_eval_rows_equal_A"] = r["eval-rows.json"]["recorded_in_dev_root"] == r["eval-rows.json"]["A_clean"]
        res["roots"][str(src)] = r
finally:
    shutil.rmtree(tmp, ignore_errors=True)
res["pass"] = bool(ok)
(HERE / "TEST-BB-DISARMED-NEUTRAL.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
raise SystemExit(0 if ok else 1)
