r"""Runner F4, one arm in one process: loads the game's pinned run driver by path, unchanged, and rebinds only these names in memory:

  ALLOWED         the groups of this run (the driver refuses every other group)
  OUT_BASE        the runner's output folder of this game
  DRIVER_VERSION  the driver's own, with the runner version added
  MIX_WT          the runner's own arm folder, vendor/ (13 files)
  ARM_PINS        the driver's 8 arm file hashes plus the 5 later files (the 8 must be equal, so the driver checks all 13 itself)
  arm_pins        the driver's own function; after the driver has imported the arm modules it also imports variants_improve9, 10 and split
  arm whitelist   any module level list that holds handover8_v3 becomes the arms of this run
  armed check     the driver's own check function (check_armed, check_spec, ...); its armed list must equal the registry row's, in order

Game launch, arming proof per launch, memory gate, step loop and records are the driver's and the game archive's own code."""
from __future__ import annotations

import importlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_f4 as C
import infra_f4 as I

ATTEMPT = os.environ.pop("F4_ATTEMPT", None)                          # for run_f4.py only: the driver and the game never see it


def walk(x, path):
    for p in path:
        x = x[p]
    return x


def main() -> int:
    i = sys.argv.index("--f4-unit")
    unit = json.loads(Path(sys.argv[i + 1]).read_text(encoding="utf-8"))
    argv = sys.argv[1:i] + sys.argv[i + 2:]
    c = C.full_check(unit)
    row, reg = c["row"], c["reg"]
    arm = argv[argv.index("--arm") + 1]
    if arm not in unit["arms"] or argv[argv.index("--mode") + 1] != unit["mode"]:
        C.refuse("the inner command does not belong to this unit")
    ran = [int(g) for g in argv[argv.index("--groups") + 1].split(",")]
    if not set(ran) <= set(unit["groups"]) or int(argv[argv.index("--launch-seed") + 1]) != unit["launch"]:
        C.refuse("the inner command's seeds do not belong to this unit")
    if sorted(ran) != sorted(unit["groups"]):                          # registration 5.4 (review P1-9): no batch may replay a part of the groups
        C.refuse(f"the batch asks the driver for groups {ran}, not the unit's whole list {unit['groups']}: only a whole arm may be played or replayed")
    src = Path(C.role(row, "driver", unit["mode"]))
    sys.path[0] = str(src.parent)                                      # as if the driver had been started itself
    spec = importlib.util.spec_from_file_location("f4_game_driver", src)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["f4_game_driver"] = mod
    spec.loader.exec_module(mod)
    if mod.GAME != unit["game"]:
        C.refuse(f"the driver plays {mod.GAME}")
    want = dict(reg["arm_files_lf"])
    if any(want.get(f) != h for f, h in dict(mod.ARM_PINS).items()):
        C.refuse("the driver pins other arm files than the runner")
    mod.ALLOWED = [range(g, g + 1) for g in unit["groups"]]
    mod.OUT_BASE = c["top"]
    mod.DRIVER_VERSION = f"{getattr(mod, 'DRIVER_VERSION', '?')} via {C.VERSION}"
    mod.MIX_WT = C.VENDOR
    mod.ARM_PINS = want
    for name, v in list(vars(mod).items()):
        if isinstance(v, (tuple, list, set, frozenset)) and "handover8_v3" in v:
            setattr(mod, name, type(v)(unit["arms"]))
    own_pins = mod.arm_pins

    def arm_pins(*a, **k):
        r = own_pins(*a, **k)
        if "mixlab.variants_improve8" in sys.modules:
            for m in C.EXTRA_IMPORTS:
                importlib.import_module("mixlab." + m)
        return r
    mod.arm_pins = arm_pins
    fn = row["armed_check"]["function"]
    own_check = getattr(mod, fn)
    seen = {"armed": None}

    def check(*a, **k):
        r = own_check(*a, **k)
        got = list(walk(r, row["armed_check"]["path"]))
        if row["armed_check"]["adds_to_its_argument"]:
            got = list(a[0]) + got
        if unit["mode"] == "clean" and C.role(row, "driver_clean"):
            seen["armed"] = "clean driver, nothing armed"
            return r                                                   # another driver with its own older list; a clean leg arms nothing
        if got != row["armed"]:
            C.refuse(f"the driver would arm {len(got)} bugs that are not the row's armed list ({len(row['armed'])})")
        seen["armed"] = len(got)
        return r
    setattr(mod, fn, check)
    root = Path(argv[argv.index("--root") + 1])
    ep = root / arm / "episodes.jsonl"                                 # 4.5b (review F4, registration 5.4): no resume of a partly played arm
    have = len([x for x in ep.read_text(encoding="utf-8").splitlines() if x.strip()]) if ep.exists() else 0
    if 0 < have < len(unit["groups"]) * unit["k"]:
        C.refuse(f"{arm} already holds {have} of {len(unit['groups']) * unit['k']} episodes: a partly played arm is never resumed, only replayed whole")
    (root / arm).mkdir(parents=True, exist_ok=True)
    rec = {"at": time.strftime("%F %T"), "attempt": ATTEMPT, "runner": C.VERSION, "runner_sha256": C.code_sha(), "game": unit["game"], "arm": arm, "arm_role": C.ARMS[arm],
           "mode": unit["mode"], "build": row["build"], "registry_sha256": c["pins"]["registry_sha256"], "row_sha256": c["pins"]["rows"][unit["game"]],
           "files": row["files"], "armed_n": len(row["armed"]), "seeds": c["seeds"], "arm_files_lf": want, "argv": argv}
    out = root / arm / "runner_f4.json"
    out.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    sys.argv = [str(src), *argv]
    rc = "exception"
    try:
        rc = mod.main(argv)
        if seen["armed"] is None:
            C.refuse("the driver never ran its armed list check")
    except BaseException as e:                                         # what ended this arm; run_f4.py reads it, see infra_f4.py
        rec["ended_by"] = {"type": type(e).__name__, "text": str(e)[:600], "infra": I.cause_of(e, root, arm), "attempt": ATTEMPT}
        raise
    finally:
        rec.update(rc=rc, ended=time.strftime("%F %T"), armed_list_checked=seen["armed"])
        C.verify_arms(reg)
        C.verify_row(unit["game"], row)
        rec["arm_modules"] = sorted(m for m in sys.modules if m.startswith("mixlab"))
        if any(Path(sys.modules[m].__file__).resolve().parent != (C.VENDOR / "mixlab").resolve() for m in rec["arm_modules"]):
            C.refuse("an arm module was loaded from another folder")
        rec["files_after"] = "equal to the pins"
        out.write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
