r"""REFILL COPY (last_line, 2026-12-14, BRIEF-NEWCAUSES-2026-12-14) of mix_ll8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-last_line-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the refill
      commit 66c3a33e95842f93942c3de7f01a2b888afb7cf5 (TAG names that commit; the spec file must equal its copy there);
  (2) PATCHED = the refill build D:\fps-slr\bugs-2026-12\last_line\refill-2026-12-14\patched\harness.mjs (sha256 ae568bd8...); the clean build is unchanged;
  (3) check_spec: the armed list is the refill spec's kept_armed = the 45 kept_armed ids of tag bugs-last_line-freeze3 (asserted
      equal, and the 47 frozen cause entries asserted equal to the tag's) followed by the 8 new LL-RF-P ids; counts R 15, P 23, RP 15;
  (4) DRIVER_VERSION; ALLOWED narrowed to RL2 562906..562911 and RLP 562912..562917.
Original docstring follows.

EIGHT ARM check on last_line freeze3 (2026-12-10, D25 and D27 of DECISIONS-LOG-2026-12-08.md): copy of mix_ll_run.py (the five arm
check of 2026-12-08, the driver the arm improvement work also played last_line through, via its tools/ai_run.py) with the D25 arm modules
loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve under LF normalized sha256 pins (ARM-IMPROVE-RESULTS-2026-12-08.md
section 7.2), checked before the import, after it and after the run, and recorded in arm.json. Import set: mixlab.arms_ext.install(),
then variants_improve5, 6, 7, 8 (the order of that tree's tools/ai_run.py). This is a SUBSET of what the arm improvement work's last_line
runs loaded: there ai_run.py called the old mix_ll_run.py, whose own extra imports (variants, controls2, variants_bb, variants_re,
controls_is, controls_is2, variants_improve) also ran from the arm improvement tree. They are dropped here as in the nazi_zombies_portable
eight arm driver (a read of their code finds no registration or rebinding of any of the eight names); proof-clean against the recorded
runs is what shows the arms play the same, and a difference there is diagnosed, never waived. mixlab must resolve into the arm
improvement tree (asserted). Allowed groups, the output root and the lane are this
check's. Everything else is unchanged.

Original header follows. Run ONE arm on last_line for the mix check of 2026-12-08 on the freeze3 bug set (tag bugs-last_line-freeze3 on fe58362b4 of
D:\wt\bugs-last_line, spec ufa/adapters/last_line/bugs/armed_set-2026-12-08-frozen3.json, 47 causes in the file, ONLY the 45 of key
"kept_armed" are ever armed: R 15, P 15, RP 15). Modes: armed (the 45 on the patched bundle build_r3b), disarmed (the patched bundle,
nothing armed; proofs only) or clean (the exact CORE launch config, the clean hook-only bundle b94421db).

New file, a port of the bug worker's repair live driver (bugs-work/more/live/live_set_ll.py via bugs-work/repair/live_r3b.py), because
the archive's run.py stops a whole arm when one episode fails three times (rc 2 and break), and this game's shipped map generator
sometimes fails an episode ("cannot fit an internal stairwell"). The play path is the archive's (D:\wt\core-verify-arch\last_line):
core_reflex.arms.make_arm, coach_versions.select(GAME, None), PassHarness, play_episode, RestartEnv with the game's restart config,
CoreMeter (run._build_meter) and RecordingEnv, 1000 steps, one launch per arm, episodes in order group then k, a crash relaunches.
Differences from run.py, all in this process only, nothing frozen edited:
  * mixlab.arms_ext.install() and the mixlab variant modules add the mix arm names (handoverwr_v3, noisehandover_v3, and the exploratory
    handover4_v3 of mixlab/variants_improve.py, the same git blob 8d220256 as on branch mix-improve-2026-12-07).
  * armed and disarmed: the plan config gets "bundle" = the patched harness.mjs of build_r3b (sha256 9505ea21...); armed also gets
    "ufa_bugs" = the 45 kept_armed ids in spec order. ufa.r1f.launch_f.check_launch_config refuses both keys; it is NARROWED: called with
    the two keys taken out of the config and the plan config after asserting their values, so every other lock applies. Clean mode
    passes the plan's own launch_config and the check is not touched. bug_obs is never set (asserted).
  * one episode that fails three attempts is written to <arm>/lost.jsonl (with the crash messages) and the arm goes on; never replaced.
  * ARMING PROOF per launch (crash relaunches included), one row in <arm>/arming.jsonl: before the launch the bundle to be served is
    hashed and must equal the patched (armed, disarmed) or the clean pin (clean), and no node process may run a harness.mjs on this
    lane's ports; ufa.base.ProcessGroup.start is wrapped to record the argv, cwd and extra env actually handed to Popen; after the launch
    the node pid's command line (Win32_Process) must name that bundle, the recorded env must carry UFA_BUGS equal to the 45 (armed) or
    no UFA_BUGS (disarmed, clean), and this process's own environment must hold no UFA_BUGS. A failing row stops the arm.
Only groups named for this work in SEED-LEDGER-CORE.md are allowed.

  mix_ll8_run.py --mode armed|disarmed|clean --arm A --root DIR --groups g1,.. --k 3 --launch-seed N [--steps 1000] [--lane lo,hi]
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

GAME = "last_line"
ARCH = Path(r"D:\wt\core-verify-arch\last_line")
BUGS_WT = Path(r"D:\wt\bugs-last_line-refill")
TAG = "66c3a33e95842f93942c3de7f01a2b888afb7cf5"   # REFILL: the refill commit
TAG_COMMIT = "66c3a33e95842f93942c3de7f01a2b888afb7cf5"
SPEC_REL = "ufa/adapters/last_line/bugs/armed_set-refill-2026-12-14.json"
FROZEN_WT = Path(r"D:\wt\bugs-last_line")
FROZEN_TAG = "bugs-last_line-freeze3"
FROZEN_SPEC_REL = "ufa/adapters/last_line/bugs/armed_set-2026-12-08-frozen3.json"
PATCHED = r"D:\fps-slr\bugs-2026-12\last_line\refill-2026-12-14\patched\harness.mjs"   # REFILL build
PATCHED_SHA = "ae568bd829cb0742d024734f5188e25fb3ed152326eb9b8a9032e075ea4f7920"
CLEAN = r"D:\fps-slr\adapters\work\R49685\harness.mjs"
CLEAN_SHA = "b94421dbfb71bfb6cd11135e15001f091848a1efb4d01eba2dfe4b529c272b9c"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\last_line\freeze3-8arms")
# named in SEED-LEDGER-CORE.md 2026-12-10 before any run: NEW DEV block L8 = 532928..532933 (launch 5329289) in the free development tier
# B+60000..B+60069 (B = 472900); proofs replay the SPENT unit 532922 e0 only (launch 5329229, block N of the five arm check, recorded
# there in clean-N and dev-armed and by the arm improvement work in proof-final and r4)
ALLOWED = [range(562906, 562918)]   # REFILL: RL2 562906..562911 and RLP 562912..562917 only; before:   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(532928, 532934), range(532922, 532923)]
DRIVER_VERSION = "REFILL COPY of mix_ll8_rl_run (2026-12-14, last_line freeze3 + LL-RF refill build ae568bd8)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-improve")
# ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2, column "sha256 LF normalized" (read from that section on 2026-12-10)
ARM_PINS = {
    "variants_improve8.py": "c02e551744daac509f61409c1b86b0561749356aa4c2a3f55ca18f50d647b35e",
    "variants_improve7.py": "81f233d1408d6e372f12248829061662efb3a3a16db07653c9e8a603516832d3",
    "variants_improve6.py": "13875f4eefa27db299b84ad1695bd547891a392b3fb93de5f0a04a7e022283d9",
    "variants_improve5.py": "dc924de9f1df4cc03d51dd29766a377b1607c5a8b491cfb95c13d6e53d0e140a",
    "coach_v5.py": "7556baeeb1b06405a6b1c400910321c01b1dc62432635c5d36eb23c999c9be87",
    "coach_v4.py": "244ad8d48102cd115225c3d34dabb530b5b547b61b02f41a7007df0c9b011e63",
    "arms_ext.py": "4e992f291a9ae43d1d03590981078c81183fdb76ae426ebbd54ea9203f03f419",
    "__init__.py": "46bc0c8051ece4fe0ca2d4b4cc4f696e0813b17cd6e130a23cc76094a8de65df",
}


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got
NOWIN = 0x08000000


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git_show(rel: str) -> bytes:
    return subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{rel}"], capture_output=True, check=True).stdout


def check_spec() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    t = git_show(SPEC_REL)
    if (BUGS_WT / SPEC_REL).read_bytes().replace(b"\r\n", b"\n") != t.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {SPEC_REL} differs from its copy at the freeze tag")
    spec = json.loads(t)
    kept = list(spec["kept_armed"])
    C = {c["id"]: c for c in spec["causes"]}
    # REFILL: the 45 frozen kept ids (equal to the frozen tag's) followed by the 8 new LL-RF-P ids; frozen cause entries unchanged
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert kept[:45] == list(fz["kept_armed"]) and kept[45:] == ['LL-RF-P01', 'LL-RF-P02', 'LL-RF-P03', 'LL-RF-P04', 'LL-RF-P05', 'LL-RF-P06', 'LL-RF-P07', 'LL-RF-P08'], kept
    assert spec["causes"][:47] == fz["causes"], "frozen causes changed"
    assert len(kept) == 53 and len(set(kept)) == 53 and set(kept) <= set(C)
    from collections import Counter
    assert Counter(C[b]["class"] for b in kept) == Counter({"R": 15, "P": 23, "RP": 15})
    assert set(C) - set(kept) == {"LL-RP8-11", "LL-RP8-12"}
    assert spec["builds"]["patched"] == PATCHED_SHA and spec["launch"]["bugs_key"] == "ufa_bugs"
    assert Path(spec["launch"]["builds"]["patched"]["bundle"]) == Path(PATCHED)
    return {"armed": kept, "spec_sha256": hashlib.sha256(t).hexdigest()}


def ps_json(cmd: str):
    r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=60, creationflags=NOWIN)
    s = (r.stdout or "").strip()
    if not s:
        return []
    d = json.loads(s)
    return d if isinstance(d, list) else [d]


def node_procs():
    return ps_json("@(Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Select-Object ProcessId,"
                   "@{n='Created';e={$_.CreationDate.ToString('o')}},CommandLine) | ConvertTo-Json -Compress")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=("armed", "disarmed", "clean"))
    ap.add_argument("--arm", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--groups", required=True)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--launch-seed", type=int, required=True)
    ap.add_argument("--lane", default="45420,45425")
    a = ap.parse_args(argv)
    gs = [int(x) for x in a.groups.split(",") if x]
    if not gs or not all(any(g in r for r in ALLOWED) for g in gs):
        raise SystemExit("refused: only groups named for this work in the seed ledger")
    root = Path(a.root)
    if OUT_BASE.resolve() not in root.resolve().parents:
        raise SystemExit(f"refused: --root must be under {OUT_BASE}")
    lane = tuple(int(x) for x in a.lane.split(","))
    assert len(lane) == 2 and 45420 <= lane[0] < lane[1] <= 45430, lane       # this check's sub block, clear of the bug lanes 45430..45440
    for k in [k for k in os.environ if k.startswith("UFA_BUG") or k in ("UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE")]:
        os.environ.pop(k)

    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__     # the frozen archive
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == Path(r"D:\wt\r1c-prep").resolve(), ufa.__file__  # CORE's ufa
    pins0 = arm_pins()                                                     # before the import
    import mixlab
    assert Path(mixlab.__file__).resolve().parent.parent == MIX_WT.resolve(), mixlab.__file__   # the arm improvement tree, read only
    from mixlab import arms_ext
    arms_ext.install()
    from mixlab import variants_improve5  # noqa: F401
    from mixlab import variants_improve6  # noqa: F401
    from mixlab import variants_improve7  # noqa: F401
    from mixlab import variants_improve8  # noqa: F401
    pins1 = arm_pins()                                                     # after the import
    assert pins0 == pins1
    from core_reflex import games as G
    from core_reflex import arms as core_arms
    from core_reflex import coach_versions
    from core_reflex.restart import RestartEnv, config_from_spec
    from core_reflex.run import _build_meter
    from core_reflex.config_games import ALL_CONFIGS_V3
    from oq_trial.arms_base import PassHarness
    from oq_trial import isolation
    from ufa.r1f import plan_f as P
    from ufa.r1f import launch_f as L
    from ufa.r1f.actionlog import RecordingEnv
    from ufa.r1f.episode_f import EpisodeCrashed, play_episode
    from ufa.registry import load_adapter_class
    import ufa.base as UB

    G.register_plan(GAME)
    spec = G.GAMES[GAME]
    rcfg = config_from_spec(spec)
    info = check_spec()
    base = P.GAMES[GAME]
    assert "bundle" not in base["launch_config"] and "ufa_bugs" not in base["launch_config"] and "bug_obs" not in base["launch_config"]
    want_bundle, want_sha = (PATCHED, PATCHED_SHA) if a.mode in ("armed", "disarmed") else (CLEAN, CLEAN_SHA)
    bugs = list(info["armed"]) if a.mode == "armed" else []
    pc = dict(base["launch_config"])
    if a.mode in ("armed", "disarmed"):
        pc["bundle"] = PATCHED
        if bugs:
            pc["ufa_bugs"] = bugs
        orig_check = L.check_launch_config

        def narrow(game, config, plan_config, *aa, **kk):
            assert config.get("bundle") == PATCHED and plan_config.get("bundle") == PATCHED, config.get("bundle")
            assert list(config.get("ufa_bugs") or []) == bugs and list(plan_config.get("ufa_bugs") or []) == bugs
            assert not config.get("bug_obs") and not plan_config.get("bug_obs")
            drop = ("bundle", "ufa_bugs")
            return orig_check(game, {k_: v for k_, v in config.items() if k_ not in drop},
                              {k_: v for k_, v in plan_config.items() if k_ not in drop}, *aa, **kk)
        L.check_launch_config = narrow
    assert "bug_obs" not in pc and "claim_items" not in pc

    started = {}
    orig_start = UB.ProcessGroup.start

    def start_rec(self, argv_, *aa, **kk):
        pop = orig_start(self, argv_, *aa, **kk)
        started.clear()
        started.update(argv=[str(x) for x in argv_], env=dict(kk.get("env") or {}), cwd=str(kk.get("cwd")), pid=pop.pid)
        return pop
    UB.ProcessGroup.start = start_rec

    _gate = {}

    def gate():
        if "m" not in _gate:
            gs_ = importlib.util.spec_from_file_location("core_launch_gate", r"D:\wt\core-reflex\core_reflex\launch_gate.py")
            _gate["m"] = importlib.util.module_from_spec(gs_)
            gs_.loader.exec_module(_gate["m"])
        return _gate["m"].acquire(print, game=GAME, tag=f"mix-last_line-8arms {a.arm} {os.getpid()}", limit_s=7 * 86400.0)

    CoreMeter = _build_meter(ALL_CONFIGS_V3[GAME].units_per_m, float(getattr(ALL_CONFIGS_V3[GAME], "vel_scale", 1.0)),
                             log_look=hasattr(ALL_CONFIGS_V3[GAME], "own_ff_gain_yaw"))
    out = root / a.arm
    out.mkdir(parents=True, exist_ok=True)
    logf = open(out / "run.log", "a", encoding="utf-8")

    def log(m):
        s = time.strftime("%H:%M:%S ") + m
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()

    jl = out / "episodes.jsonl"
    lostf = out / "lost.jsonl"
    done = set()
    for f in (jl, lostf):
        if f.exists():
            for ln in f.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    r = json.loads(ln)
                    done.add((r["group"], r["episode"]))
    todo = [(g, k) for g in gs for k in range(a.k) if (g, k) not in done]
    cv = coach_versions.select(GAME, None)
    arm = core_arms.make_arm(a.arm, a.launch_seed, GAME)
    arm.launch_seed = a.launch_seed
    recf = out / "arm.json"
    rec = json.loads(recf.read_text(encoding="utf-8")) if recf.exists() else {"launches": [], "relaunches": 0}
    rec.update(driver=DRIVER_VERSION, driver_sha256=sha(__file__), arm=a.arm, mode=a.mode, armed=bugs, bundle=want_bundle,
               bundle_sha256=want_sha, spec_sha256=info["spec_sha256"], freeze_tag=TAG, launch_seed=a.launch_seed, steps=a.steps,
               groups=gs, k=a.k, lane=list(lane), restart=str(rcfg), coach_version=cv, arm_class=type(arm).__name__,
               aim_version=arm.aim_version, core_reflex=core_reflex.__file__, ufa=ufa.__file__, started=rec.get("started") or time.strftime("%F %T"),
               mixlab=mixlab.__file__, arm_module_sha256_lf=pins1, arm_module_files={f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
               arm_modules_loaded=sorted(m for m in sys.modules if m.startswith("mixlab")),
               coach_class=(lambda c: f"{type(c).__module__}.{type(c).__name__}" if c is not None else None)(getattr(arm, "coach", None)),
               arm_module=type(arm).__module__)
    log(f"{DRIVER_VERSION} arm {a.arm} ({type(arm).__name__}) mode {a.mode} coach {cv} launch seed {a.launch_seed} lane {lane}: "
        f"{len(done)} done or lost, {len(todo)} to do")
    st = {"env": None, "lrec": None, "meter": None}

    def save():
        recf.write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")

    def close():
        if st["env"] is not None:
            try:
                L.close_launch(st["env"], st["lrec"])
            except Exception as e:  # noqa: BLE001
                log(f"close error {e!r}")
            st["env"] = None

    def ours_running():
        return [p for p in node_procs() if "harness.mjs" in str(p.get("CommandLine") or "")
                and any(f" {port}" in str(p.get("CommandLine")) for port in range(lane[0], lane[1]))]

    def fresh():
        close()
        hs = sha(want_bundle)
        if hs != want_sha:
            raise SystemExit(f"refused: bundle {want_bundle} hashes {hs}, not {want_sha}")
        busy = ours_running()
        if busy:
            raise SystemExit(f"refused: a node harness already runs on this lane (one game process at a time): {busy}")
        assert not any(k.startswith("UFA_BUG") for k in os.environ)
        mem = gate()
        adapter = load_adapter_class(P.GAMES[GAME]["adapter_module"])()
        isolation.VALUES[(GAME, "core")] = {"PORT_BLOCK": lane}
        res = isolation.apply(GAME, "core", adapter)
        t0 = time.time()
        started.clear()
        env, lrec = L.make_env(GAME, arm.aim_version, a.launch_seed, out, adapter=adapter, plan_config=pc)
        st.update(env=env, lrec=lrec)
        pid = started.get("pid")
        pr = [p for p in node_procs() if p.get("ProcessId") == pid]
        cl = str(pr[0].get("CommandLine")) if pr else ""
        argv_ = started.get("argv") or []
        env_bugs = (started.get("env") or {}).get("UFA_BUGS")
        row = {"at": time.strftime("%F %T"), "mode": a.mode, "launch_seed": a.launch_seed, "node_pid": pid,
               "node_created": pr[0].get("Created") if pr else None, "commandline": cl, "argv": argv_, "cwd": started.get("cwd"),
               "bundle_sha256": hs, "ufa_bugs_env": env_bugs, "want_bugs": bugs, "own_env_ufa_bugs": os.environ.get("UFA_BUGS"),
               "server_log": str(lrec.get("server_log")), "contract": lrec.get("contract")}
        row["ok"] = bool(pid and pr and len(argv_) >= 2 and Path(argv_[1]) == Path(want_bundle) and want_bundle.lower() in cl.lower()
                         and hs == want_sha and (env_bugs == ",".join(bugs) if bugs else env_bugs is None)
                         and row["own_env_ufa_bugs"] is None)
        with open(out / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if not row["ok"]:
            close()
            raise SystemExit(f"refused: the game does not run what was asked: {row}")
        arm.bind(env, env.capabilities())
        rec["launches"].append({"n": lrec.get("n"), "at": time.strftime("%F %T"), "launch_s": round(time.time() - t0, 1),
                                "gate": {k: mem.get(k) for k in ("free_virtual_gib", "free_physical_gib")}, "adapter_resources": res,
                                "node_pid": pid, "node_created": row["node_created"], "contract": lrec.get("contract"),
                                "server_log": str(lrec.get("server_log"))})
        save()
        m = CoreMeter(RecordingEnv(RestartEnv(env, rcfg) if rcfg is not None else env))
        m.arm = arm
        st["meter"] = m

    rc = 0
    try:
        for g, k in todo:
            seed = P.episode_seed(g, k)
            errs = []
            for attempt in range(3):
                if st["env"] is None:
                    fresh()
                sp = out / "streams" / f"{a.arm}_g{g}_e{k}.a{attempt}.jsonl.gz"
                apth = out / "actions" / f"{a.arm}_g{g}_e{k}.a{attempt}.jsonl"
                try:
                    r = play_episode(st["meter"], arm, PassHarness(arm), GAME, f"mixll:{a.arm}", g, k, seed, a.steps, sp, apth,
                                     "exploration", kill_own_game=lambda: None,
                                     meta_extra={"launch_seed": a.launch_seed, "attempt": attempt, "ufa_bugs": bugs, "mode": a.mode,
                                                 "driver": DRIVER_VERSION})
                except EpisodeCrashed as e:
                    log(f"g{g} e{k} attempt {attempt} crashed: {e}")
                    errs.append(str(e)[:600])
                    close()
                    rec["relaunches"] += 1
                    save()
                    continue
                r.update(st["meter"].extra())
                r.update(arm=a.arm, mode=a.mode, armed=bugs, attempt=attempt, coach_version=cv, game=GAME, stream_file=str(sp))
                st["meter"].flush(out / "core" / f"{a.arm}_g{g}_e{k}.jsonl.gz")
                with open(jl, "a", encoding="utf-8") as f:
                    f.write(json.dumps(r, default=str) + "\n")
                log(f"g{g} e{k}: steps {r.get('steps')} hits {r.get('hits')} kills {r.get('kills')} deaths {r.get('deaths')} wall {r.get('wall_s')}s")
                break
            else:
                with open(lostf, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"group": g, "episode": k, "arm": a.arm, "mode": a.mode, "attempts": 3, "errors": errs,
                                        "at": time.strftime("%F %T")}) + "\n")
                log(f"g{g} e{k}: LOST after 3 attempts (recorded in lost.jsonl, not replaced)")
    finally:
        close()
        rec["ended"] = time.strftime("%F %T")
        rec["arm_module_sha256_lf_after"] = arm_pins()
        save()
    if rec["arm_module_sha256_lf_after"] != pins1:
        raise SystemExit("refused: arm module hashes changed during the run")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
