r"""Runner 4.5 and 4.5b: test_retry.py unchanged (every old case must behave as before), plus the per arm cases of registration 2.2 (review P0-2)
with a descriptive arm (handover_v3) in the unit, plus the 4.5b cases of review H6 (F1, F2, F4, F11). The old file is read and run as it stands,
with these cases added before its probe cases and its result written to tests/retry-result-4.5b.json (the old result files stay).

4.5b, offline (brief of H7): the scratch copy never starts wsl.exe or powershell.exe. The probes of infra_f4.answer answer at once, free_gb reads
100 GB, the rind batch's own `wsl.exe pgrep` lane wait gets an empty answer, and any other start of wsl.exe or powershell.exe raises and is
written down; the case "offline" fails if one was tried. Only the scratch copy is changed, never a pinned file.

One expected result of the old file changes in 4.5b, on purpose (F11): "driver return code" (a confirmatory arm whose driver returns 3, so the
batch exits 3) now ends with rc 1, not 3, because exit 3 is only the runner's own decision.

  test_retry45.py"""
from pathlib import Path
src = Path(__file__).with_name("test_retry.py").read_text(encoding="utf-8")
anchor = "seq = iter([1, 1, 1, 1, 1, None, None,"
assert src.count(anchor) == 1 and src.count('"retry-result.json"') == 1

SHIM = r'''

# ---- TEST SHIM (test_retry45, scratch copy only): no wsl.exe or powershell.exe may start ----
import re as _re, subprocess as _sp
def _blocked(args):
    a0 = args[0] if isinstance(args, (list, tuple)) and args else str(args).strip().split(" ")[0]
    return _re.split(r"[\\/]", str(a0).strip("'\""))[-1].lower().removesuffix(".exe") in ("wsl", "powershell")
def _note(w, args):
    with open(os.environ.get("F4_TEST_HELPER_LOG", "helper-calls.log"), "a", encoding="utf-8") as f:
        f.write(w + " " + str(args)[:200] + "\n")
_real_init = _sp.Popen.__init__
def _init(self, args, *a, **k):
    if _blocked(args):
        _note("BLOCKED", args)
        raise OSError("TEST SHIM: wsl.exe and powershell.exe may not start")
    _real_init(self, args, *a, **k)
_sp.Popen.__init__ = _init
_real_run = _sp.run
def _run(args, *a, **k):
    if _blocked(args):
        _note("FAKED", args)
        e = "" if (k.get("text") or k.get("encoding") or k.get("universal_newlines")) else b""
        return _sp.CompletedProcess(args, 0, e, e)
    return _real_run(args, *a, **k)
_sp.run = _run
'''

extra = r'''
ARMS_OLD = ARMS; ARMS[:] = ["coach5l_v3", "handover_v3", "split_v3"]
def plan_for(arm_plan):
    global case_env
_keep_case = case
def dcase(name, plan, want_rc, want_calls, want_retries, more=None, mode="disarmed"):
    # same harness, the plan goes to the descriptive arm handover_v3
    global ARMS
    src_plan = plan
    import builtins
    old = json.dumps
    def dumps(o, *a, **k):
        if isinstance(o, dict) and set(o) == {"reflex_v3"}:
            o = {"handover_v3": o["reflex_v3"]}
        return old(o, *a, **k)
    json.dumps = dumps
    globals()["TARGET"] = "handover_v3"
    try:
        _keep_case(name, plan, want_rc, want_calls, want_retries, mode, more)
    finally:
        json.dumps = old
        globals()["TARGET"] = "reflex_v3"
def live_only(root):
    # 4.5b (F1): after a drop, no folder that holds episodes.jsonl is left in the unit root except the live arms
    return sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists())
def dropped(root, cmd, env):
    f = root / "descriptive-removed-f4.json"; a = root / "arms-f4.json"
    rec = json.loads(f.read_text())[0] if f.exists() else {}
    ev = Path(rec.get("evidence", "")) if rec else None
    return {"no stop file": not (OUT / "standing-stop/rind.json").exists(), "dropped record": rec.get("arm") == "handover_v3",
            "arms record": a.exists() and json.loads(a.read_text())["arms"]["handover_v3"]["dropped"] is not None,
            "other arms done": all((root / x / "episodes.jsonl").exists() for x in ("coach5l_v3", "split_v3")), "DONE": (root / "DONE").exists(),
            "4.5b F1: no episodes folder in the root but the live arms": set(live_only(root)) <= {"coach5l_v3", "split_v3"},
            "4.5b F1: evidence kept outside the unit root": bool(ev) and ev.exists() and not ev.resolve().is_relative_to(root.resolve()),
            "4.5b F1: nothing of handover_v3 left in the root": not any(p.name.startswith("handover_v3") for p in root.iterdir())}
dcase("4.5: descriptive arm, helper timeout every time: dropped after 3 retries, the game goes on", ["wsl"], 0, [1, 4, 1], 4, more=dropped)
dcase("4.5: descriptive arm, driver return code: dropped, the game goes on", ["rc3"], 0, [1, 1, 1], 0, more=dropped)
dcase("4.5b N1: descriptive arm, validity failure text (a SystemExit with text, not a returned rc): the whole game stops", ["off gate"], 1, [1, 1, 0], 0)
dcase("4.5b N1: descriptive arm last, an exception that is not a refusal text (RuntimeError, as an integrity assert): the whole game stops", ["error", "ok"], 1, [1, 1, 0], 0)
dcase("4.5: descriptive arm, pin refusal: the whole game stops as before", ["pin"], 1, [1, 1, 0], 0)
for n_, w_ in (("process runs other bugs", "other bugs"), ("bug list in the driver's own environment", "own bugs"), ("arm file changed during a timeout", "tamper")):
    keep_ = (d / "runner_f4/vendor/mixlab/variants_split.py").read_bytes()
    dcase(f"4.5: descriptive arm, {n_}: an integrity failure stops the whole game", [w_, "ok"], 1, [1, 1, 0], 0)
    (d / "runner_f4/vendor/mixlab/variants_split.py").write_bytes(keep_)
dcase("4.5: descriptive arm, launch death twice in that arm: dropped, the game goes on", ["death"], 0, [1, 2, 1], 2, more=dropped)

# ---- 4.5b, review F2: the descriptive arm LAST (the registered order), an integrity failure must still stop the game ----
sp_ = d / "runner_f4/sim_play.py"; t_ = sp_.read_text()
a_ = '    if what in ("ok", "rc3"):'
assert t_.count(a_) == 1
sp_.write_text(t_.replace(a_, '    if what == "rc3 tamper late":\n'
                              '        import atexit; p_ = Path(mod.MIX_WT) / "mixlab/variants_split.py"\n'
                              '        atexit.register(lambda: p_.write_bytes(p_.read_bytes() + b"\\n# late\\n"))   # after inner_f4 checked the pins itself\n'
                              '        write(len(eps)); seen["armed"] = "simulated"; return 3\n'
                              '    if what == "ok tamper late":\n'
                              '        import atexit; p_ = Path(mod.MIX_WT) / "mixlab/variants_split.py"\n'
                              '        atexit.register(lambda: p_.write_bytes(p_.read_bytes() + b"\\n# late\\n"))\n'
                              '        write(len(eps)); seen["armed"] = "simulated"; return 0\n'
                              '    if what == "gave up":\n'
                              '        (d / "run.log").write_text("".join(f"12:00:0{i} g{eps[0][0]} e0 attempt {i} crashed: EpisodeCrashed(kind=bridge)\\n" for i in range(3)) + f"12:00:09 g{eps[0][0]} e0: gave up after 3 attempts\\n")\n'
                              '        (d / "arm.json").write_text(json.dumps({"relaunches": 3})); seen["armed"] = "simulated"; return 2\n' + a_))
def not_dropped_stopped(root):
    a = root / "arms-f4.json"; ar = json.loads(a.read_text()) if a.exists() else {}
    return {"no DONE": not (root / "DONE").exists(), "unit rc 1 in arms-f4.json": ar.get("unit_rc") == 1,
            "a refusal is recorded": "differs from its pin" in str(ar.get("refused")), "evaluate not run": "evaluate_rc" not in ar}
ARMS[:] = ["coach5l_v3", "split_v3", "handover_v3"]
keep_ = (d / "runner_f4/vendor/mixlab/variants_split.py").read_bytes()
dcase("4.5b F2: descriptive arm last, arm file changed during a timeout: not dropped, the game stops", ["tamper"], 1, [1, 1, 1], 0,
      more=lambda root, *_: {**not_dropped_stopped(root), "no drop record": not (root / "descriptive-removed-f4.json").exists(),
                             "FAILED written by the batch": (root / "FAILED").exists()})
(d / "runner_f4/vendor/mixlab/variants_split.py").write_bytes(keep_)
dcase("4.5b F2: descriptive arm last, rc 3 and the arm file changed after the driver's own check: dropped, then run_f4's own check stops the game",
      ["rc3 tamper late"], 1, [1, 1, 1], 0, more=lambda root, *_: {**not_dropped_stopped(root), "drop recorded": (root / "descriptive-removed-f4.json").exists(),
                                                                  "F1 holds": set(live_only(root)) <= {"coach5l_v3", "split_v3"}})
(d / "runner_f4/vendor/mixlab/variants_split.py").write_bytes(keep_)
dcase("4.5b F2: descriptive arm last, plays to the end and the arm file changes after its own check: run_f4's check after the batch refuses, DONE set aside",
      ["ok tamper late"], 1, [1, 1, 1], 0, more=lambda root, *_: {**not_dropped_stopped(root), "FAILED names the refusal": (root / "FAILED").exists() and "refusal" in (root / "FAILED").read_text(),
                                                                 "DONE set aside": any(p.name.startswith("DONE.refused-") for p in root.iterdir())})
(d / "runner_f4/vendor/mixlab/variants_split.py").write_bytes(keep_)
def gaveup(root, cmd, env):
    ar = json.loads((root / "arms-f4.json").read_text())["arms"]["handover_v3"]
    return {**dropped(root, cmd, env), "4.5b F5: the dropped arm's retries read from its evidence": ar["episode_retry_count"] == 3 and ar["episode_retry_check"] == "agrees"
            and ar["episode_retries"][-1]["cause"] == "gave up after 3 attempts"}
dcase("4.5b F5: descriptive arm last gives up after 3 crashes (rc 2): dropped, its retries kept in arms-f4.json", ["gave up"], 0, [1, 1, 1], 0, more=gaveup)

# ---- 4.5b, review F11: exit 3 only by the runner's own decision, "complete_confirmatory" for the chain ----
ev_ = d / "runner_f4/evaluate_f4.py"; t_ = ev_.read_text()
a_ = 'if __name__ == "__main__":'
assert t_.count(a_) == 1
ev_.write_text(t_.replace(a_, 'if os.environ.get("F4_SIM_EVAL") == "clean":          # TEST STUB: a clean standing check, one empty row per played episode\n'
                              '    S.check = lambda game, ev, row, root: ([], [])\n'
                              '    def run_evaluator(g, row, root, m):\n'
                              '        rows = {}\n'
                              '        for p_ in root.iterdir():\n'
                              '            if (p_ / "episodes.jsonl").exists() and "." not in p_.name:\n'
                              '                for x_ in map(json.loads, (p_ / "episodes.jsonl").read_text().splitlines()):\n'
                              '                    rows["%s|%s|%s" % (p_.name, x_["group"], x_["episode"])] = {}\n'
                              '        (root / "rows.json").write_text(json.dumps(rows)); return root / "rows.json"\n' + a_))
os.environ["F4_SIM_EVAL"] = "clean"
def exit3(root, cmd, env):
    a = root / "arms-f4.json"; ar = json.loads(a.read_text()) if a.exists() else {}
    k = json.loads((root / "kept-f4.json").read_text()) if (root / "kept-f4.json").exists() else {}
    if (root / "DONE").exists():
        (root / "DONE").rename(root / "DONE.moved-by-test")
    r = subprocess.run([C.PY, "-B", str(d / "runner_f4/evaluate_f4.py"), "--game", "rind", "--root", str(root)], env=env, capture_output=True, text=True, creationflags=C.NOWIN)
    return {"arms-f4.json complete_confirmatory true": ar.get("complete_confirmatory") is True, "arms-f4.json evaluate_rc 3": ar.get("evaluate_rc") == 3,
            "kept-f4.json complete_confirmatory true": k.get("complete_confirmatory") is True,
            "handover_v3 removed": k.get("per_arm", {}).get("handover_v3", {}).get("removed_from_descriptive_results") is True,
            "per arm episode retries recorded": bool(ar.get("arms")) and all("episode_retries" in v for v in ar["arms"].values()),
            "without DONE the same unit gives 4, not 3": r.returncode == 4}
dcase("4.5b F11: descriptive arm dropped, armed leg scored: exit 3 from the evaluation, complete_confirmatory true", ["rc3"], 3, [1, 1, 1], 0, more=exit3, mode="armed")
ARMS[:] = ["coach5l_v3", "reflex_v3", "split_v3"]
_keep_case("4.5b F11: a confirmatory driver returns 3 in an armed leg: rc 1, never 3, and nothing scored", ["rc3"], 1, [1, 1, 0], 0, "armed",
           lambda root, *_: {"no kept-f4.json": not (root / "kept-f4.json").exists(), "arms-f4.json unit rc 1": json.loads((root / "arms-f4.json").read_text())["unit_rc"] == 1})
del os.environ["F4_SIM_EVAL"]

# ---- 4.5b, review F4: inner_f4 refuses a partly played arm (the rind batch renames such a folder itself, so the driver call is made here directly) ----
g_, l_ = S_["proof"]
def inner(name, rows_before, want_rc, want_play):
    global bad
    root = OUT / "dev/rind" / f"inner{len(res)}"; (root / "reflex_v3").mkdir(parents=True)
    if rows_before:
        (root / "reflex_v3/episodes.jsonl").write_text("".join(json.dumps({"group": g_, "episode": e, "try": 0}) + "\n" for e in range(rows_before)))
    unit = {"game": "rind", "mode": "disarmed", "arms": ["coach5l_v3", "reflex_v3", "split_v3"], "groups": [g_], "k": 3, "steps": 1000, "launch": l_,
            "registration": None, "root": str(root.resolve())}
    uf = root / "unit-f4-inner.json"; uf.write_text(json.dumps(unit)); log = T / f"ilog{len(res)}"
    env = {**os.environ, "F4_SIM": json.dumps({"reflex_v3": ["ok"]}), "F4_SIM_LOG": str(log), "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONPATH": ";".join([r"D:\wt\core-verify-arch\rind", str(d / "runner_f4/vendor"), r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial", r"D:\wt\r1c-prep"])}
    cmd = [C.PY, "-B", str(d / "runner_f4/inner_f4.py"), "--mode", "disarmed", "--arm", "reflex_v3", "--root", str(root), "--groups", str(g_), "--k", "3",
           "--steps", "1000", "--launch-seed", str(l_), "--f4-unit", str(uf)]
    r = subprocess.run(cmd, env=env, cwd=r"D:\wt\core-verify-arch\rind", capture_output=True, text=True, errors="replace", creationflags=C.NOWIN)
    o = r.stdout + r.stderr; played = log.exists() and len(log.read_text().splitlines())
    f = {"rc": r.returncode == want_rc, "driver played": bool(played) == want_play}
    if not want_play:
        f["refusal names a partly played arm"] = "partly played arm is never resumed" in o
    ok = all(f.values()); bad += not ok; res[name] = {"ok": ok, "rc": r.returncode, "checks": f}
    print("OK  " if ok else "BAD ", name, "rc", r.returncode, "" if ok else o[-1500:], flush=True)
    shutil.rmtree(root, ignore_errors=True)
inner("4.5b F4: inner, arm folder with 1 of 3 episodes: refused, the driver never runs", 1, 1, False)
inner("4.5b F4: inner, arm folder with 2 of 3 episodes: refused, the driver never runs", 2, 1, False)
inner("4.5b F4: inner, empty arm folder: the driver runs", 0, 0, True)
inner("4.5b F4: inner, arm folder with all 3 episodes: not refused by this rule", 3, 0, True)
ARMS[:] = ARMS_SAVED

# ---- offline: no wsl.exe or powershell.exe was started by any process of this test ----
hl_ = Path(os.environ["F4_TEST_HELPER_LOG"]); ln_ = hl_.read_text().splitlines() if hl_.exists() else []
_off = "4.5b offline: no wsl.exe or powershell.exe started"
res[_off] = {"ok": not any(x.startswith("BLOCKED") for x in ln_), "faked_answers": sum(x.startswith("FAKED") for x in ln_),
             "blocked_starts": [x for x in ln_ if x.startswith("BLOCKED")][:5]}
print("OK  " if res[_off]["ok"] else "BAD ", _off, res[_off]["faked_answers"], "faked answers", flush=True)
bad += not res[_off]["ok"]
'''
src = src.replace(anchor, extra + anchor).replace('"retry-result.json"', '"retry-result-4.5b.json"')
src = src.replace('ARMS = ["coach5l_v3", "reflex_v3", "split_v3"]; res = {}', 'ARMS = ["coach5l_v3", "reflex_v3", "split_v3"]; ARMS_SAVED = list(ARMS); res = {}')
assert "ARMS_SAVED = list(ARMS)" in src
for a_, b_ in (('if rs and want_rc == 0 and rs[0]["cause"]["kind"] == I.DEATH:', 'if rs and want_rc == 0 and TARGET == "reflex_v3" and rs[0]["cause"]["kind"] == I.DEATH:'),
               ('elif rs and want_rc == 0:', 'elif rs and want_rc == 0 and TARGET == "reflex_v3":')):
    assert src.count(a_) == 1; src = src.replace(a_, b_)
src = src.replace("ARMS_SAVED = list(ARMS); res = {}", "ARMS_SAVED = list(ARMS); TARGET = 'reflex_v3'; res = {}")
a_ = 'S.check = lambda game, ev, row, root: ["simulated act off gate"]'
assert src.count(a_) == 1                                     # the stub predates the 4.4 return of (faults, listed cases): fixed in this copy only
src = src.replace(a_, 'S.check = lambda game, ev, row, root: ([["simulated act off gate", 1]], [])')
a_ = 'OUT = T / "out"; '
assert src.count(a_) == 1                                     # in the scratch copy only: the pin of LISTED-F4.json is set to the file as it is now
src = src.replace(a_, '_pp = d / "REGISTRY-F4.pins.json"; _pj = json.loads(_pp.read_text()); _pj["listed_sha256"] = C.sha(d / "LISTED-F4.json"); _pp.write_text(json.dumps(_pj, indent=1)); ' + a_)
a_ = 'creationflags=C.NOWIN); o = r.stdout + r.stderr\n'
assert src.count(a_) == 1                                     # the output of a case that does not behave is kept beside the result
src = src.replace(a_, a_ + '    (Path(__file__).with_name("retry-4.5b-last-output.txt")).open("a", encoding="utf-8").write(f"=== {name} rc {r.returncode}\\n{o[-4000:]}\\n") if r.returncode != want_rc else None\n')
# 4.5b offline shims, in the scratch copy only, before the first case
a_ = 'S_ = json.loads(C.DEV_SEEDS.read_text())["rind"];'
assert src.count(a_) == 1
src = src.replace(a_, 'os.environ["F4_TEST_HELPER_LOG"] = str(T / "helper-calls.log"); '
                      'ed("runner_f4/infra_f4.py", (\'    """Seconds until the helper answered, or None."""\\n\', \'    """Seconds until the helper answered, or None."""\\n    if helper(cmd):\\n        return 0.01                # TEST SHIM: offline\\n\')); '
                      'ed("runner_f4/common_f4.py", ("def free_gb() -> float:\\n", "def free_gb() -> float:\\n    return 100.0                       # TEST SHIM: offline\\n")); '
                      f'(d / "runner_f4/common_f4.py").write_text((d / "runner_f4/common_f4.py").read_text(encoding="utf-8") + {SHIM!r}, encoding="utf-8")\n' + a_)
# 4.5b, F11: the one old expectation that changes on purpose (a batch rc of 3 is a failure, rc 1)
a_ = 'case("driver return code", ["rc3", "ok"], 3, [1, 1, 0], 0)'
b_ = 'case("driver return code (4.5b F11: a batch rc 3 becomes rc 1)", ["rc3", "ok"], 1, [1, 1, 0], 0)'   # test_retry.py itself now carries it
assert src.count(a_) + src.count(b_) == 1
src = src.replace(a_, 'case("driver return code (4.5b F11: rc 1, was 3)", ["rc3", "ok"], 1, [1, 1, 0], 0)')
__file__ = str(Path(__file__).with_name("test_retry.py"))
exec(compile(src, __file__, "exec"))
