r"""Offline test of per arm leaving (registration 2.2, review P0-2), runner 4.5 against 4.4. No game starts, no evaluator runs.

Each recorded development armed unit under OUT/dev/<game>/armed that has its evaluator output is copied to OUT/tests45/<game>/live. Then
evaluate_f4.main() runs on the copy with the game's recorded evaluator output (run_evaluator is replaced by "read the file that is there"):
  1. live: the unedited copy, once with runner 4.4 (HEAD standing_f4.py and evaluate_f4.py, the 4.4 listed_f4.py) and once with 4.5. The verdict
     (exit code, stop file, standing pass, kept readings) must be the same.
  2. injected, on a sample of games: a fault in a descriptive arm only (the game goes on, exit 3, no stop file, a descriptive record),
     a fault in a confirmatory arm (stop, exit 7), a fault that names no arm (stop, exit 7), an evaluator error in a descriptive arm (exit 3,
     the arm marked removed) and in a confirmatory arm (exit 4), and on a game that compares steps, a gate pass without an act in a descriptive
     arm (exit 3).
The stop folder, the descriptive folder and OUT are scratch folders of this test. LISTED-F4.json may differ from its pin while the lead has not
re-pinned it; the test then reads the registry as if the pin held (stated in the result).

  test_per_arm.py [game ...]       writes tests/per-arm-result-4.5.json"""
import json, shutil, subprocess, sys, time
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "runner_f4"))
import common_f4 as C
import importlib.util as _iu
_sp = _iu.spec_from_file_location("analyse_full_runs", r"D:\wt\core-reflex\analysis\full-runs-2026-12-17\analyse_full_runs.py")
AN = _iu.module_from_spec(_sp); _sp.loader.exec_module(AN)                      # the frozen analysis script, read only: its standing_faults()

TOP = C.OUT / "tests45"
OUTF = Path(__file__).with_name("per-arm-result-4.5b.json")
INJECT = ("openfire", "cube", "nazi_zombies_portable", "red_eclipse", "dungeon_of_quake", "audioquake")

# runs inside a child process: one runner version, one unit
CHILD = r'''
import json, sys
from pathlib import Path
code, root, game, scratch = sys.argv[1:5]
sys.path.insert(0, code)
import common_f4 as C
REPO = Path(sys.argv[5])
C.ROOT, C.REGISTRY, C.PINS, C.DEV_SEEDS, C.LISTED = REPO, REPO / "REGISTRY-F4.json", REPO / "REGISTRY-F4.pins.json", REPO / "DEV-SEEDS-F4.json", REPO / "LISTED-F4.json"
pins = json.loads(C.PINS.read_text(encoding="utf-8"))
real_sha = C.sha
C.sha = lambda p: pins["listed_sha256"] if Path(p).resolve() == C.LISTED.resolve() else real_sha(p)
C.OUT = Path(scratch)
C.stop_file = lambda g: Path(scratch) / "standing-stop" / f"{g}.json"
import evaluate_f4 as EV
import listed_f4 as L
L.LIST = C.LISTED
EV.C.OUT = C.OUT
EV.run_evaluator = lambda g, row, root, mode: Path(root) / row["eval_output"]
try:
    rc = EV.main(["--game", game, "--root", root])
except SystemExit as e:
    rc = str(e)
print("RC=" + json.dumps(rc))
'''


def v44(dst: Path):
    """runner 4.4: HEAD files plus the working tree listed_f4.py as it was before H5 (the uncommitted 4.4 work), from git and a saved copy"""
    dst.mkdir(parents=True, exist_ok=True)
    for f in C.CODE:
        b = subprocess.run(["git", "-C", str(R), "show", f"HEAD:runner_f4/{f}"], capture_output=True, creationflags=C.NOWIN).stdout
        (dst / f).write_bytes(b)
    (dst / "listed_f4.py").write_bytes((R / "tests" / "listed_f4-4.4.py").read_bytes())
    shutil.copytree(R / "runner_f4" / "vendor", dst / "vendor", dirs_exist_ok=True)
    return dst


def run(code: Path, root: Path, game: str, scratch: Path) -> dict:
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True)
    for p in (root / "standing-f4.json", root / "kept-f4.json", root / "standing-descriptive-f4.json"):
        p.unlink(missing_ok=True)
    for p in root.glob("kept-f4.json.old-*"):
        p.unlink()
    r = subprocess.run([C.PY, "-B", "-c", CHILD, str(code), str(root), game, str(scratch), str(R)], capture_output=True, text=True, errors="replace", creationflags=C.NOWIN)
    line = next((x for x in r.stdout.splitlines()[::-1] if x.startswith("RC=")), None)
    st = json.loads((root / "standing-f4.json").read_text()) if (root / "standing-f4.json").exists() else {}
    kf = json.loads((root / "kept-f4.json").read_text()) if (root / "kept-f4.json").exists() else None
    return {"rc": json.loads(line[3:]) if line else ("crash: " + (r.stdout + r.stderr)[-600:]), "stop_file": (scratch / "standing-stop" / f"{game}.json").exists(),
            "descriptive_file": (scratch / "standing-descriptive" / f"{game}.json").exists(), "standing_pass": st.get("pass"),
            "pass_confirmatory": st.get("pass_confirmatory"), "faults": st.get("faults"), "descriptive_removed": st.get("descriptive_arms_removed"),
            "faults_per_arm_n": {a: len(v) for a, v in (st.get("faults_per_arm") or {}).items()},
            "faults_per_arm_count": st.get("faults_per_arm_count"),
            "kept": kf and kf.get("kept"), "kept2": kf and kf.get("kept_second_reading"), "complete": kf and kf.get("complete"),
            "standing": st or None, "per_arm": kf and {a: {k: v[k] for k in ("complete", "why", "episodes_with_evaluator_errors")} for a, v in kf.get("per_arm", {}).items()}}


def unit_arms(root: Path) -> list:
    return json.loads((root / "unit-f4.json").read_text())["unit"]["arms"]


def edit_rows(root: Path, row: dict, fn):
    p = root / row["eval_output"]
    d = json.loads(p.read_text(encoding="utf-8"))
    fn(d)
    p.write_text(json.dumps(d), encoding="utf-8")


def units(res) -> int:
    """4.5b (review F3): the review's counterexamples, run on standing_f4.stops directly, arms = the five confirmatory arms plus handover_v3.
    Under 4.5 cases A, B and C hid a confirmatory fault (0 stopping faults). Each must now stop the game."""
    sys.path.insert(0, str(R / "runner_f4"))
    import standing_f4 as S
    arms = [*S.CONFIRMATORY, "handover_v3"]
    f = "decode-refill.json"
    cases = {"A: per_arm handover_v3 placement 1, per_bug AQ8-R01 placement 1 (the coach's fault, its per arm entry absent)":
                 [[f"{f}/per_arm/handover_v3/placement", 1], [f"{f}/per_bug/AQ8-R01/placement", 1]],
             "B: per_arm handover_v3 placement 1, per_bug AQ8-R01 placement -1 (an over take of the detector)":
                 [[f"{f}/per_arm/handover_v3/placement", 1], [f"{f}/per_bug/AQ8-R01/placement", -1]],
             "C: handover_v3|total unexplained 1, summary orphans unexplained 1":
                 [[f"{f}/handover_v3|total/unexplained", 1], [f"{f}/summary/orphans/unexplained", 1]],
             "D (control): per_bug AQ8-R01 placement 1 alone": [[f"{f}/per_bug/AQ8-R01/placement", 1]]}
    out, nbad = {}, 0
    for name, bad_ in cases.items():
        stop, desc = S.stops(bad_, arms)
        pa = S.per_arm(bad_, arms)
        ok = bool(stop) and all(any(x in pa[a] for x in stop) for a in arms)              # it stops, and the no arm fault is counted against every arm
        out[f"must stop, {name}"] = {"pass": ok, "stopping_faults": len(stop), "descriptive_only": desc}
        nbad += not ok
        print("PASS" if ok else "FAIL", "unit", name, "stopping", len(stop), "descriptive", desc, flush=True)
    res["units"] = out
    return nbad


def main():
    only = sys.argv[1:]
    reg = json.loads(C.REGISTRY.read_text(encoding="utf-8"))["games"]
    old = v44(TOP / "_runner44")
    res, bad = {"live": {}, "injected": {}}, 0
    for g in sorted(reg):
        if only and g not in only:
            continue
        src, row = C.OUT / "dev" / g / "armed", reg[g]
        if not (src / row["eval_output"]).is_file() or not (src / "kept-f4.json").is_file():
            continue
        live = TOP / g / "live"
        shutil.rmtree(TOP / g, ignore_errors=True)
        shutil.copytree(src, live, ignore=shutil.ignore_patterns("*.out", "__pycache__"))
        a = run(old, live, g, TOP / g / "s44")
        b = run(R / "runner_f4", live, g, TOP / g / "s45")
        same = all(a[k] == b[k] for k in ("rc", "stop_file", "standing_pass", "faults", "kept", "kept2", "complete"))
        res["live"][g] = {"pass": same, "4.4": {k: a[k] for k in ("rc", "stop_file", "standing_pass", "faults", "complete")},
                          "4.5": {k: b[k] for k in ("rc", "stop_file", "standing_pass", "faults", "complete", "pass_confirmatory", "descriptive_file")},
                          "kept readings equal": a["kept"] == b["kept"] and a["kept2"] == b["kept2"]}
        bad += not same
        print("PASS" if same else "FAIL", g, "live: 4.4 rc", a["rc"], "4.5 rc", b["rc"], flush=True)
        if g not in INJECT:
            continue
        arms = unit_arms(live)
        desc = next(x for x in arms if x not in ("coach5l_v3", "reflex_v3", "random", "split_v3", "noisesplit_v3"))
        conf = "split_v3"
        rows = json.loads((live / row["eval_output"]).read_text())
        kd = next(k for k in rows if k.startswith(desc + "|"))
        kc = next(k for k in rows if k.startswith(conf + "|"))

        def fault(key):
            return lambda d: d[key].__setitem__("unexplained", [["injected by test_per_arm", 1]])

        def error(key):
            return lambda d: d[key].__setitem__("errors", {"INJECTED": "test_per_arm"})

        def noarm(root):
            (root / "decode-refill-injected.json").write_text(json.dumps({"summary": {"unexplained": 1}}))
        cases = [("a fault in a descriptive arm only: the game goes on", fault(kd), None, 3, False, [desc]),
                 ("a fault in a confirmatory arm: the game stops", fault(kc), None, 7, True, None),
                 ("a fault that names no arm: the game stops", None, noarm, 7, True, None),
                 ("an evaluator error in a descriptive arm: scored, the arm removed", error(kd), None, 3, False, None),
                 ("an evaluator error in a confirmatory arm: exit 4, no stop file", error(kc), None, 4, False, None)]
        if (live / "decode-refill.json").exists() and "per_bug" in json.loads((live / "decode-refill.json").read_text()):
            def mirror(root, both=True, arm=desc):
                p = root / "decode-refill.json"; d = json.loads(p.read_text()); b = next(iter(d["per_bug"]))
                d["per_bug"][b]["UNEXPLAINED"] = d["per_bug"][b].get("UNEXPLAINED", 0) + 1
                if both:
                    d["per_arm"][arm]["UNEXPLAINED"] = d["per_arm"][arm].get("UNEXPLAINED", 0) + 1
                p.write_text(json.dumps(d))
            # 4.5b (review F3): the exact split exception is removed, so the per bug mirror names no arm and stops the game (was: exit 3, goes on)
            cases.append(("a fault in a descriptive arm counted in per_arm and per_bug totals (no split exception since 4.5b): the game stops", fault(kd), mirror, 7, True, None))
            cases.append(("a per bug total with no matching per arm total: the game stops", None, lambda root: mirror(root, both=False), 7, True, None))
        if row["standing"]["compare_steps"]:
            b0 = row["armed"][0]
            st = max(int(t) for r in rows.values() for v in (r.get("passes") or {}).values() if isinstance(v, list) for t in v) + 500 if any(
                isinstance(v, list) for r in rows.values() for v in (r.get("passes") or {}).values()) else 900

            def lone_pass(d, key=kd, b=b0, t=st):
                d[key].setdefault("passes", {}).setdefault(b, [])
                d[key]["passes"][b] = sorted(set(d[key]["passes"][b]) | {t})
            cases.append(("a gate pass without an act in a descriptive arm (step check): the game goes on", lone_pass, None, 3, False, [desc]))
        for name, fn, extra, want_rc, want_stop, want_removed in cases:
            root = TOP / g / "inj"
            shutil.rmtree(root, ignore_errors=True)
            shutil.copytree(live, root)
            if fn:
                edit_rows(root, row, fn)
            if extra:                                                              # exact split: a row fault, its per arm total and its per bug total
                extra(root)
            r_ = run(R / "runner_f4", root, g, TOP / g / "sinj")
            ok = r_["rc"] == want_rc and r_["stop_file"] == want_stop and (want_removed is None or r_["descriptive_removed"] == want_removed)
            if want_rc == 3:
                ok &= r_["kept"] is not None and r_["per_arm"][desc]["complete"] is False and all(r_["per_arm"][x]["complete"] for x in arms if x != desc)
            if "names no arm" in name:
                ok &= all(n >= 1 for a_, n in r_["faults_per_arm_n"].items())
            if want_rc == 7:
                ok &= r_["kept"] is None
            if r_["standing"]:                                                     # 4.5b (F8): counts beside the lists, "" for no arm
                fc, fn = r_["faults_per_arm_count"] or {}, r_["faults_per_arm_n"]
                ok &= fc == {("" if k_ == "_no_arm" else k_): v_ for k_, v_ in fn.items()}
            ana = AN.standing_faults(r_["standing"], arms) if r_["standing"] else None
            want_ana = set(arms) if want_rc == 7 and "confirmatory" not in name else {conf} if want_rc == 7 else set(want_removed or [])
            if want_rc in (3, 7) and "evaluator error" not in name:
                ok &= ana is not None and set(ana) == want_ana
            res["injected"][f"{g}: {name}"] = {"analysis_standing_faults": sorted(ana) if ana else ana, "pass": ok, "rc": r_["rc"], "stop_file": r_["stop_file"], "descriptive_file": r_["descriptive_file"],
                                               "descriptive_removed": r_["descriptive_removed"], "faults_per_arm_n": r_["faults_per_arm_n"]}
            bad += not ok
            print("PASS" if ok else "FAIL", g, name, "rc", r_["rc"], "stop", r_["stop_file"], flush=True)
            shutil.rmtree(root, ignore_errors=True)
    if not only or "units" in only:
        bad += units(res)
    pins_ok = C.sha(C.LISTED) == json.loads(C.PINS.read_text())["listed_sha256"]
    out = {"at": time.strftime("%F %T"), "runner": C.VERSION, "listed_pin_holds": pins_ok,
           "note": "" if pins_ok else "LISTED-F4.json differs from its pin (H5 integrated new orders); the child processes read the registry as if the pin held",
           "bad": bad, **res}
    OUTF.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{sum(x['pass'] for v in res.values() for x in v.values())} of {sum(len(v) for v in res.values())} pass")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
