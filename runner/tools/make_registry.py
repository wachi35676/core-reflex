r"""Writes REGISTRY-F4.json: one row per game of the v3 freezes, read from the files and runs themselves.

  batch, run driver, arming proof   tools/capture_batch.py on the batch file that confirmed the v3 set (dry, nothing starts)
  armed list                        the run driver's own check function (tools/probe_driver.py), compared with nothing typed here
  kept causes, build tag            freeze/<game>-refill-v3-2026-12-14.json
  base group                        the driver's 90000 tier block, and the same number must stand as "B = ..." for the game in the ledger
Every other rule is a statement in the table below, with its reason."""
import hashlib, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "runner_f4"))
import common_f4 as C

H = Path(r"D:\wt\core-reflex\analysis\bugfix-2026-12-13"); RF = H / "refill"; W = Path(r"D:\wt")
R2 = {"claude_of_duty": "rf2_batch.py", "dungeon_of_quake": "mix_dq8_rf2_batch.py", "ironsight": "mix_im8_rf2_batch.py", "librequake": "mix_lq8a_rf2_batch.py",
      "nquake": "rf2_batch.py", "rind": "rf2_rn_batch.py"}                                                    # the second refill round is the newest build
WT = {g: W / f"core-reflex-mix-{g}-8arms/drivers" / f for g, f in {"openarena": "mix_om8_rn_batch.py", "audioquake": "mix_aqx8_rn_batch.py",
      "inexor": "mix_ixm8_rn_batch.py", "world_of_padman": "mix_wpm8_rn_batch.py"}.items()}                   # these find their folder from __file__; the refill folder holds copies
A4 = W / "core-reflex-mix-improve/armv4"
OVER = {"nazi_zombies_portable": {"driver": A4 / "final-2026-12-16/drivers/fin_nz8_run.py",                   # the refill driver admits four lone arms only; this copy was proven in the final mix choice (A2)
                                  "arming": Path(r"D:\wt\core-reflex-runner-f4\runner_f4\arming_nz_f4.py")}}                                   # D156: knows the coach class of the later arms
NZ = W / "core-reflex-mix-nazi_zombies_portable-f4-8arms/drivers"
CLEAN = {"nazi_zombies_portable": {"batch_clean": NZ / "mix_nz8_batch.py", "driver_clean": NZ / "mix_nz8_run.py", "arming_clean": Path(r"D:\wt\core-reflex-runner-f4\runner_f4\arming_nz_f4.py"),
                                   "batch_arming_clean": NZ / "arming_nz8.py"}}                               # the armed driver refuses clean legs
BATCH_ARGS = {"claude_of_duty": ["--lane", "A"], "xo_beta": ["--lane", "B"]}                                  # as the refill chains
EVAL = {"openarena": W / "core-reflex-mix-openarena-8arms/drivers/mix_om8_eval_rn.py"}
EVAL_ENV = {"xo_beta": {"PYTHONPATH": r"D:\wt\core-reflex\_deps"}}
EVAL_ARGS = {"ballpoint_breach": ["{mode}"]}                                                                  # its evaluator asks for the mode
EVAL_OUT = {"librequake": "eval-rows-refill2.json"}                                                           # the round 2 evaluator's own file name
EVAL_CWD = {"rind": r"D:\wt\core-verify-arch\rind"}
LEDGER = Path(r"D:\wt\core-reflex\SEED-LEDGER-CORE.md").read_text(encoding="utf-8")
DRV = json.loads((H / "drivers.json").read_text()); RFD = json.loads((RF / "rf-drivers.json").read_text())["games"]


def cap(batch, mode, extra):
    r = subprocess.run([C.PY, "-B", str(C.ROOT / "tools/capture_batch.py"), str(batch), mode, "coach5l_v3", *extra], capture_output=True, text=True)
    return json.loads(r.stdout.splitlines()[-1])


def blob(wt, commit, rel):
    return subprocess.run(["git", "-C", wt, "show", f"{commit}:{rel}"], capture_output=True, check=True).stdout.replace(b"\r\n", b"\n")


def row(p):
    f = json.loads(p.read_text()); g = f["game"]; src = f["sources"][-1]; notes = []
    batch = RF / g / "round2/drivers" / R2[g] if g in R2 else WT.get(g) or (Path(RFD[g]["rf_batch"]) if g in RFD else None)
    if batch is None:
        c = list((RF / g / "drivers").glob("*batch*.py")); assert len(c) == 1, c; batch = c[0]
    c = cap(batch, "armed", BATCH_ARGS.get(g, []))
    run = next(x for x in c["calls"] if "--arm" in x["cmd"])
    drv = next(x for x in run["cmd"] if x.endswith(".py"))
    arm = next((next(x for x in y["cmd"] if x.endswith(".py")) for y in c["calls"] if "--arm" not in y["cmd"]), None)
    env = {k: v for k, v in os.environ.items() if k not in run["env_gone"]}; env.update(run["env_set"])
    o = OVER.get(g, {})
    use = str(o.get("driver", drv))
    r = subprocess.run([C.PY, "-B", str(C.ROOT / "tools/probe_driver.py"), use], capture_output=True, text=True, env=env, cwd=run["cwd"])
    if "@@" not in r.stdout:
        raise SystemExit((g, r.stderr[-500:]))
    d = json.loads(r.stdout.split("@@")[-1]); k = d["const"]
    assert len(d["has"]) == 6, (g, d["has"])
    kept = {b for v in f["kept"].values() for b in v}
    cand = [x for x in d["lists"] if kept <= set(x[1])]
    assert cand, (g, "no armed list holds the kept causes")
    path, armed = next((x for x in cand if x[0][-1] in ("kept", "armed")), cand[0])
    base = (d["base"] - 90000) // 100 * 100
    assert re.search(rf"{g}[^\n]{{0,90}}?B = {base}", LEDGER), (g, base)
    wt, spec, played = k["BUGS_WT"], k["SPEC_REL"], k["TAG"]
    tag = src.get("tag") or played
    if g == "unvanquished":
        wt = wt + "-refill" if Path(wt + "-refill").exists() else wt
        rs = subprocess.run(["git", "-C", wt, "show", "--name-only", "--format=", tag, "--", "ufa"], capture_output=True, text=True).stdout.split()
        spec = next(x for x in subprocess.run(["git", "-C", wt, "ls-tree", "-r", "--name-only", tag, "ufa/adapters/unvanquished/bugs"], capture_output=True, text=True).stdout.split() if "refill" in x and x.endswith(".json"))
        played = k["RF_COMMIT"]
    commit = C.git(wt, "rev-parse", f"{tag}^{{commit}}"); pc = C.git(wt, "rev-parse", f"{played}^{{commit}}")
    if blob(wt, commit, spec) != blob(wt, pc, spec):
        notes.append("the armed set file at the tag differs from the one at the commit the confirmation played")
    diff = [x for x in C.git(wt, "diff", "--name-only", pc, commit, "--", "ufa").splitlines() if x]
    spare = src["kind"] == "spare"
    if g in EVAL: ev = EVAL[g]
    elif spare: ev = Path(DRV[g]["eval"])
    else:
        e = [x for x in batch.parent.glob("*eval*.py") if "links" not in x.name]
        if batch.parent.name == "drivers" and len(e) != 1:
            e = [x for x in e if re.search(r"(rn|rf2)", x.name)]
        assert len(e) == 1, (g, e); ev = e[0]
    files = {"batch": batch, "driver": use, "arming": o.get("arming", arm), "evaluator": ev, "freeze": p}
    if o.get("driver"): files.update(batch_driver=drv, batch_arming=arm)
    files.update(CLEAN.get(g, {}))
    L = [{"role": a, "path": str(Path(b).resolve() if not str(b).startswith("D:") else Path(b)), "sha256": C.sha(b)} for a, b in files.items() if b]
    sup = {x for x in d["support"]} | {str(x.resolve()) for x in Path(ev).parent.glob("defs_*.py")}
    L += [{"role": "support", "path": x, "sha256": C.sha(x)} for x in sorted(sup) if Path(x).name != "probe_driver.py" and x.lower() not in {str(Path(y["path"])).lower() for y in L}]
    return g, {"base": base, "build": {"tag": tag, "commit": commit, "worktree": wt, "spec": spec, "spec_sha256_lf": hashlib.sha256(blob(wt, commit, spec)).hexdigest(),
                                       "played_commit": pc, "ufa_files_changed_between_played_and_tag": diff},
               "armed": armed, "armed_check": {"function": d["fn"], "path": [] if d["fn"] == "_refill_add" else path, "adds_to_its_argument": d["fn"] == "_refill_add"}, "kept": f["kept"], "batch_args": BATCH_ARGS.get(g, []), "eval_kind": "spare" if spare else "refill",
               "eval_args": EVAL_ARGS.get(g, []), "eval_output": EVAL_OUT.get(g, "eval-rows-refill.json"), "standing": STANDING.get(g, {"compare_steps": True, "why": "on the confirmation leg every gate pass step of every armed bug is also a discovery step, and the other way round"}), "eval_env": EVAL_ENV.get(g, {}), "eval_cwd": EVAL_CWD.get(g), "coach7": COACH7.get(g, {"carry": True, "evidence": "not compared on this game; carried"}), "notes": notes, "files": L}


def safe(p):
    try:
        return row(p)
    except (Exception, SystemExit) as e:
        return p.name.split("-refill")[0], f"{type(e).__name__}: {e}"


NOSTEP = "steps not compared, the evaluator's own zero totals are: "
STANDING = {g: {"compare_steps": False, "why": NOSTEP + w} for g, w in {
    "audioquake": "the act is recorded one or more steps after its gate pass (queue in the game)",
    "librequake": "the act can show one step after its gate pass",
    "nazi_zombies_portable": "the act shows one step after its gate pass",
    "red_eclipse": "the act can show one step after its gate pass or stay unseen on a death step",
    "rind": "a pass whose target has left the view cannot show its mark"}.items()}
COACH7 = json.loads((C.ROOT / "COACH7-EVIDENCE.json").read_text()) if (C.ROOT / "COACH7-EVIDENCE.json").exists() else {}
if __name__ == "__main__":
    ps = [p for p in sorted((H / "freeze").glob("*-refill-v3-2026-12-14.json")) if not p.name.startswith("INDEX")]
    idx = json.loads((H / "freeze/INDEX-refill-v3-2026-12-14.json").read_text())
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(safe, ps))
    games = {g: r for g, r in res if isinstance(r, dict)}
    for g, r in res:
        if not isinstance(r, dict):
            print("NO ROW", g, r)
    reg = {"registry": "runner F4, v3 freezes of 2026-12-14", "armed_list_rule": "The full armed list of the refill build is armed (D182m a). Only the kept causes of the v3 freeze are scored.",
           "arm_files_lf": {p.name: C.lf_sha(p) for p in sorted((C.VENDOR / "mixlab").glob("*.py"))}, "games": dict(sorted(games.items()))}
    C.REGISTRY.write_text(json.dumps(reg, indent=1), encoding="utf-8")
    print(len(games), "rows", len(ps), "freezes")
    for g, r in sorted(games.items()):
        b = r["build"]; print(g, b["tag"], "armed", len(r["armed"]), "kept", sum(map(len, r["kept"].values())), r["armed_check"], "ufa changed", b["ufa_files_changed_between_played_and_tag"], r["notes"], Path(C.role(r, "evaluator")).name)
