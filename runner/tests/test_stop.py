r"""Offline test of what a standing fault does. The withdrawn blue_nebula leg of 2026-12-16 (3 acts off gate) goes through evaluate_f4.main with its
recorded rows in place of a new evaluator run. Expected: rc 7, no kept file, a stop file, then every later unit and every later scoring of the game
refuses; another game does not. The good leg of the same game (its confirmation) must score. The stop folder is a temporary one."""
import json, shutil, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "runner_f4"))
import common_f4 as C, evaluate_f4 as E
T = Path(tempfile.mkdtemp(prefix="f4stop_")); C.stop_file = lambda g: T / "standing-stop" / f"{g}.json"; res = []
BAD = Path(r"D:\fps-slr\core-mix-2026-12-06\arm-reading3-2026-12-16\blue_nebula\dev-armed\eval-rows-refill.json")
REG = json.loads(C.REGISTRY.read_text())["games"]; GOOD = Path(json.loads(Path(C.role(REG["blue_nebula"], "freeze")).read_text())["sources"][-1]["armed"])
row = REG["blue_nebula"]


def leg(name, src, mode="armed"):
    d = T / name; rows = json.loads(src.read_text()); d.mkdir(); shutil.copy2(src, d / row["eval_output"])
    arms = sorted({k.split("|")[0] for k in rows})
    # 4.5b (F6, F7, F11): the unit names its arms, each arm has the runner record of a finished arm, and the unit holds DONE
    (d / "unit-f4.json").write_text(json.dumps({"unit": {"game": "blue_nebula", "mode": mode}, "arms": arms}))
    for a in arms:
        (d / a).mkdir(); (d / a / "episodes.jsonl").write_text("{}\n" * sum(k.split("|")[0] == a for k in rows))
        (d / a / "runner_f4.json").write_text(json.dumps({"rc": 0, "note": "test fixture"}))
    (d / "DONE").write_text("test fixture\n")
    return d


def ok(name, x): res.append(bool(x)); print("OK  " if x else "BAD ", name)
def refuses(f):
    try: f(); return False
    except C.Refused as e: return "stopped by the standing check" in str(e)


E.run_evaluator = lambda g, r, root, m: root / r["eval_output"]
run = lambda d: E.main(["--game", "blue_nebula", "--root", str(d)])
g = leg("good", GOOD); ok("a clean leg is scored (4.5b: exit 4, its recording has only the lone bodies, so split_v3 and noisesplit_v3 are missing and the confirmatory arms are incomplete)", run(g) == 4 and (g / "kept-f4.json").exists() and json.loads((g / "standing-f4.json").read_text())["pass"])
b = leg("bad", BAD); (b / "kept-f4.json").write_text("{}")
ok("the leg with acts off gate returns 7", run(b) == 7); ok("it has no kept file, an older one is set aside", not (b / "kept-f4.json").exists() and len(list(b.glob("kept-f4.json.old-*"))) == 1)
s = json.loads(C.stop_file("blue_nebula").read_text()); ok(f"the stop file names the faults ({s['faults']})", s["faults"] > 0 and s["root"] == str(b)); print("     ", s["first"][:3])
ok("another good leg of the stopped game is not scored", refuses(lambda: run(leg("good2", GOOD)))); D = json.loads(C.DEV_SEEDS.read_text())
unit = lambda g, a="split_v3": dict(game=g, mode="armed", arms=[a], groups=[D[g]["armed"][0]], k=3, steps=1000, launch=D[g]["armed"][1], registration=None, root=str(C.OUT / "dev" / g / "stop-test"))
C.stop_file("assaultcube").write_text("{}"); ok("no unit of a stopped game starts", refuses(lambda: C.full_check(unit("assaultcube")))); ok("a game without a stop file still starts", C.full_check(unit("rind"))["row"])
shutil.rmtree(T, ignore_errors=True); print(f"{sum(res)} of {len(res)} cases behave"); sys.exit(not all(res))
