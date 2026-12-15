r"""REFILL COPY (xo_beta, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_xo8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-xo_beta-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the
      refill commit 1a46c47cf70045370982359d47c5dfc6555ae887 (TAG and TAG_COMMIT name that commit); the worktree checks (ufa and live_xo equal to it, no
      untracked file) apply there; live_xo.py is read from the refill worktree (equal to the frozen one at the tag);
  (2) the patched build is the refill build D:/fps-slr/bugs-2026-12/xo_beta/refill-2026-12-14/patched (tree edbe1d0f, 8370 files, the refill spec's builds.patched,
      asserted); the clean build is unchanged (hook_only 17829ef4);
  (3) check_tree: the armed list is the refill spec's 58 ids = the frozen 30 of tag bugs-xo_beta-freeze1 in order (R, P, RP;
      the frozen spec's 50 causes, 4 support blocks and spares asserted unchanged in the refill spec) followed by the 28
      XO2-RF ids (R 15, P 13); class counts R 25, P 23, RP 10. These replace the original 30 / 10-10-10 asserts;
  (4) DRIVER_VERSION; ALLOWED narrowed to RL2 566406..566411 and RLP 566412..566417.
Original docstring follows.

EIGHT ARM mix check on xo_beta, freeze1 (set XO2, 30 bugs), 2026-12-10 (D25, D27 of DECISIONS-LOG-2026-12-08.md). New file.

Run ONE arm on xo_beta in one of three modes:
  armed     the patched build (D:/fps-slr/bugs-2026-12/xo_beta/more/build/patched, tree sha256 8e8a48d8..., 8370 files) with the 30
            frozen ids of tag bugs-xo_beta-freeze1 armed (key "armed" of ufa/adapters/xo_beta/bugs/armed_set-2026-12-08-more.json)
  disarmed  the same patched build, nothing armed (proofs only)
  clean     the hook only build (D:/fps-slr/bugs-2026-12/xo_beta/build/hook_only, tree sha256 17829ef4..., 8370 files), nothing armed;
            the clean build of the bug job's fresh block F and of the runner's check_f3 entry for this game

PLAY PATH: the bug worker's live driver bugs-work/more/live_xo.py of D:\wt\bugs-xo_beta (equal to the tag, checked at start), loaded
as a module and used UNCHANGED for the env (make_env_bugs: launch_f.make_env minus check_launch_config, game_root and ufa_bugs in the
launch config, never bug_obs) and for its shared launch lock (D:\fps-slr\bugs-2026-12\xo_beta\tmp\launch.lock, the one the runner F3
registry also hooks: every xo_beta launch rebuilds the adapter's shared working copy). The rest is live_xo's main loop, copied: the
archive D:\wt\core-verify-arch\xo_beta (core_reflex.arms.make_arm, PassHarness, play_episode, RestartEnv with the game's restart
config, CoreMeter, RecordingEnv, 1000 steps), one launch per arm, episodes in order group then k, a crash relaunches.
Differences from live_xo.py, in this process only, nothing frozen edited:
  * ARM MODULES (D25): mixlab is loaded from D:\wt\core-reflex-mix-improve (branch mix-improve-2026-12-07, READ ONLY, arm code at
    193ff01) as its tools/ai_run.py loads it: mixlab.arms_ext.install(), then import variants_improve5, 6, 7, 8. The LF normalized
    sha256 of the eight mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import and after it
    and recorded in arm.json; a mismatch refuses the run.
  * one arm per process; this check's lane (B, TCP 46280..46289); groups refused unless named for this check in the seed ledger.
  * one episode that fails three attempts goes to <arm>/lost.jsonl and the arm goes on; never replaced.
  * ARMING PROOF per launch (crash relaunches included), one row in <arm>/arming.jsonl: the served tree's sha256 and file count
    measured before the launch (must equal the pin of the mode's build), the launch config's game_root and ufa_bugs (armed: exactly the
    30 ids; otherwise absent), the host node process's own command line from Win32_Process (its tsx path must lie under the mode's
    build folder), and no UFA_BUG* variable in this process. A failing row stops the arm. The rows of every stream are checked after
    the arm by arming_xo8.py (armed: every row carries ufa_marks with exactly the 30 keys; disarmed and clean: no row carries it).
  * own TMP folder under the output root; PYTHONDONTWRITEBYTECODE is set by the batch.

  mix_xo8_run.py --mode armed|disarmed|clean --arm A --root DIR --groups g1,.. --k 3 --launch-seed N [--steps 1000] [--lane B]
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util as iu
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

GAME = "xo_beta"
ARCH = Path(r"D:\wt\core-verify-arch\xo_beta")
BUGS_WT = Path(r"D:\wt\bugs-xo_beta-refill")   # REFILL
TAG = "1a46c47cf70045370982359d47c5dfc6555ae887"   # REFILL: the refill commit
TAG_COMMIT = "1a46c47cf70045370982359d47c5dfc6555ae887"   # REFILL
SPEC_REL = "ufa/adapters/xo_beta/bugs/armed_set-refill-2026-12-14.json"   # REFILL
FROZEN_WT = Path(r"D:\wt\bugs-xo_beta")
FROZEN_TAG = "bugs-xo_beta-freeze1"
FROZEN_COMMIT = "0190d16f6d77bc5a968af06f8453183ea50caab5"
FROZEN_SPEC_REL = "ufa/adapters/xo_beta/bugs/armed_set-2026-12-08-more.json"
NEW_IDS = ['XO2-RF-R01', 'XO2-RF-R02', 'XO2-RF-R03', 'XO2-RF-R04', 'XO2-RF-R05', 'XO2-RF-R06', 'XO2-RF-R07', 'XO2-RF-R08', 'XO2-RF-R09', 'XO2-RF-R10', 'XO2-RF-R11', 'XO2-RF-R12', 'XO2-RF-R13', 'XO2-RF-R14', 'XO2-RF-R15', 'XO2-RF-P01', 'XO2-RF-P02', 'XO2-RF-P03', 'XO2-RF-P04', 'XO2-RF-P05', 'XO2-RF-P06', 'XO2-RF-P07', 'XO2-RF-P08', 'XO2-RF-P09', 'XO2-RF-P10', 'XO2-RF-P11', 'XO2-RF-P12', 'XO2-RF-P13']
LIVE_REL = "bugs-work/more/live_xo.py"
BUILDS = {"patched": (r"D:/fps-slr/bugs-2026-12/xo_beta/refill-2026-12-14/patched",   # REFILL: the refill build
                      "edbe1d0f1e10584e409aa254a3046f51db9ae43f9d4c44f094ea2450556cf9ce", 8370),
          "hook": (r"D:/fps-slr/bugs-2026-12/xo_beta/build/hook_only",
                   "17829ef4de1ebcf4204acb01b6c49954ebb43972b131859cd08a37c18870ad24", 8370)}
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\xo_beta\freeze1-8arms")
# named in SEED-LEDGER-CORE.md 2026-12-10 before any run: DEV block X8 = 536406..536411 (launch 5364069) of the free development tier
# B+60000..B+60069 (B = 476400). Proofs replay SPENT units only: 536400 e0 (launch 5364009, the arm improvement work's xo_beta block)
# and 506410 e0 (launch 5064109, the bug job's confirmation run C).
ALLOWED = [range(566406, 566418)]   # REFILL: RL2 566406..566411 and RLP 566412..566417 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(536406, 536412), range(536400, 536401), range(506410, 506411)]
DRIVER_VERSION = "REFILL COPY of mix_xo8_rl_run (2026-12-15, XO2 + XO2-RF refill build edbe1d0f)"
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
ARMS8 = ("coach", "reflex_v3", "random", "handover_v3", "noisehandover_v3", "coach5l_v3", "handover8_v3", "noisehandover8_v3")
LANES = {"B": {"PORT_BLOCK": (46280, 46290)}}


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tree_sha(p: Path) -> dict:
    """core_reflex/run.py _tree_sha (main tree): sorted relative paths and file contents."""
    h = hashlib.sha256()
    n = 0
    for f in sorted(x for x in p.rglob("*") if x.is_file()):
        h.update(f.relative_to(p).as_posix().encode("utf-8") + b"\0" + hashlib.sha256(f.read_bytes()).digest())
        n += 1
    return {"sha256": h.hexdigest(), "files": n}


def git(*a) -> str:
    return subprocess.run(["git", "-C", str(BUGS_WT), *a], capture_output=True, text=True, check=True).stdout


def check_tree() -> dict:
    tc = git("rev-parse", f"{TAG}^{{commit}}").strip()
    assert tc == TAG_COMMIT, tc
    dirty = [ln for ln in git("diff", "--name-only", TAG, "--", "ufa", LIVE_REL).splitlines() if ln.strip()]
    if dirty:
        raise SystemExit(f"refused: the bug worktree differs from {TAG} in {dirty[:5]}")
    untracked = [ln for ln in git("ls-files", "--others", "--exclude-standard", "--", "ufa", "bugs-work/more").splitlines() if ln.strip()]
    if untracked:
        raise SystemExit(f"refused: untracked files in the bug worktree: {untracked[:5]}")
    t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    spec = json.loads(t)
    fc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert fc == FROZEN_COMMIT, fc   # REFILL: the frozen part of the refill spec equals the frozen spec at the freeze tag
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert spec["causes"][:len(fz["causes"])] == fz["causes"] and spec["support"][:len(fz["support"])] == fz["support"] and spec["spares"] == fz["spares"]
    fids = [b for k in ("R", "P", "RP") for b in fz["armed"][k]]
    ids = fids + list(NEW_IDS)   # REFILL: the frozen 30 in order, then the 28 new
    C = {c["id"]: c for c in spec["causes"]}
    assert all(spec["armed"][k] == fz["armed"][k] + [b for b in NEW_IDS if C[b]["class"] == k] for k in ("R", "P", "RP"))
    assert len(fids) == 30 and len(ids) == 58 and len(set(ids)) == 58 and set(ids) <= set(C) and len(C) == 78
    assert Counter(C[b]["class"] for b in ids) == Counter({"R": 25, "P": 23, "RP": 10})
    assert spec["builds"]["patched"]["sha256"] == BUILDS["patched"][1]
    return {"armed": ids, "spec_sha256": hashlib.sha256(t).hexdigest()}


def cmdlines(pids) -> dict:
    out = {}
    for pid in pids:
        r = subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                            f"(Get-CimInstance Win32_Process -Filter 'ProcessId={int(pid)}').CommandLine"],
                           capture_output=True, text=True, timeout=60)
        out[int(pid)] = (r.stdout or "").strip()
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=("armed", "disarmed", "clean"))
    ap.add_argument("--arm", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--groups", required=True)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--launch-seed", type=int, required=True)
    ap.add_argument("--lane", default="B", choices=sorted(LANES))
    a = ap.parse_args(argv)
    if a.arm not in ARMS8:
        raise SystemExit(f"refused: {a.arm} is not one of the eight arms of this check")
    gs = [int(x) for x in a.groups.split(",") if x]
    if not gs or not all(any(g in r for r in ALLOWED) for g in gs):
        raise SystemExit("refused: only groups named for this work in the seed ledger")
    root = Path(a.root)
    if OUT_BASE.resolve() not in root.resolve().parents:
        raise SystemExit(f"refused: --root must be under {OUT_BASE}")
    for k in [k for k in os.environ if k.startswith("UFA_BUG") or k in ("UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE")]:
        os.environ.pop(k)
    tmp = OUT_BASE / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    os.environ["TMP"] = os.environ["TEMP"] = str(tmp)
    LANE = LANES[a.lane]

    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == BUGS_WT.resolve(), ufa.__file__
    info = check_tree()
    sp_ = iu.spec_from_file_location("live_xo", BUGS_WT / LIVE_REL)
    LX = iu.module_from_spec(sp_)
    sp_.loader.exec_module(LX)
    pins = arm_pins()
    import mixlab
    assert Path(mixlab.__file__).resolve().parent.parent == MIX_WT.resolve(), mixlab.__file__     # the arm improvement tree, read only
    from mixlab import arms_ext
    arms_ext.install()
    from mixlab import variants_improve5  # noqa: F401
    from mixlab import variants_improve6  # noqa: F401
    from mixlab import variants_improve7  # noqa: F401
    from mixlab import variants_improve8  # noqa: F401
    assert arm_pins() == pins
    from core_reflex import games as G
    from core_reflex import arms as core_arms
    from core_reflex.restart import RestartEnv, config_from_spec
    from core_reflex.run import _build_meter
    from core_reflex.config_games import ALL_CONFIGS_V3
    from oq_trial.arms_base import PassHarness
    from oq_trial import isolation
    from oq_trial.gamerun import host_pids
    from ufa.r1f import plan_f as P
    from ufa.r1f import launch_f as L
    from ufa.r1f.actionlog import RecordingEnv
    from ufa.r1f.episode_f import EpisodeCrashed, play_episode
    from ufa.registry import load_adapter_class

    G.register_plan(GAME)
    spec = G.GAMES[GAME]
    rcfg = config_from_spec(spec)
    base = P.GAMES[GAME]
    assert not ({"bug_obs", "ufa_bugs", "game_root", "loadout", "skip_drop", "auto_sprint"} & set(base["launch_config"])), base["launch_config"]
    build = {"armed": "patched", "disarmed": "patched", "clean": "hook"}[a.mode]
    work, want_sha, want_n = BUILDS[build]
    armed = list(info["armed"]) if a.mode == "armed" else []
    cfgv3 = ALL_CONFIGS_V3[GAME]
    CoreMeter = _build_meter(cfgv3.units_per_m, float(getattr(cfgv3, "vel_scale", 1.0)), log_look=hasattr(cfgv3, "own_ff_gain_yaw"))
    gf = iu.spec_from_file_location("core_launch_gate", r"D:\wt\core-reflex\core_reflex\launch_gate.py")
    gate = iu.module_from_spec(gf)
    gf.loader.exec_module(gate)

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
    arm = core_arms.make_arm(a.arm, a.launch_seed, GAME)
    arm.launch_seed = a.launch_seed
    recf = out / "arm.json"
    rec = json.loads(recf.read_text(encoding="utf-8")) if recf.exists() else {"launches": [], "relaunches": 0}
    rec.update(driver=DRIVER_VERSION, driver_sha256=sha(__file__), live_xo_sha256=sha(BUGS_WT / LIVE_REL), live_xo_version=LX.DRIVER_VERSION,
               arm=a.arm, mode=a.mode, armed=armed, build=build, game_root=work, want_tree_sha256=want_sha, want_files=want_n,
               spec_sha256=info["spec_sha256"], freeze_tag=TAG, launch_seed=a.launch_seed, steps=a.steps, groups=gs, k=a.k,
               lane={k: list(v) for k, v in LANE.items()}, restart=str(rcfg), arm_class=type(arm).__name__, aim_version=arm.aim_version,
               core_reflex=core_reflex.__file__, ufa=ufa.__file__, mixlab=mixlab.__file__,
               arm_module_sha256_lf=pins, arm_module_files={f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
               started=rec.get("started") or time.strftime("%F %T"))
    log(f"{DRIVER_VERSION} arm {a.arm} ({type(arm).__name__}) mode {a.mode} build {build} launch seed {a.launch_seed} "
        f"lane {a.lane}: {len(done)} done or lost, {len(todo)} to do")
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

    def fresh():
        close()
        assert not any(k.startswith("UFA_BUG") for k in os.environ)
        h0 = tree_sha(Path(work))
        if h0["sha256"] != want_sha or h0["files"] != want_n:
            raise SystemExit(f"refused: served tree {work} hashes {h0}, not {want_sha} ({want_n} files)")
        adapter = load_adapter_class(P.GAMES[GAME]["adapter_module"])()
        isolation.VALUES[(GAME, "core")] = dict(LANE)
        iso = isolation.apply(GAME, "core", adapter)
        for cls in type(adapter).__mro__:
            mod = sys.modules.get(cls.__module__)
            if mod is not None and hasattr(mod, "PORT_BLOCK"):
                assert tuple(mod.PORT_BLOCK) == LANE["PORT_BLOCK"], (cls.__module__, mod.PORT_BLOCK)
        slot = gate.acquire(log, game=GAME, tag=f"mix-xo_beta f1-8arms {a.arm} {os.getpid()}")
        t0 = time.time()
        with LX.launch_lock():
            env, lrec = LX.make_env_bugs(L, P, adapter, arm.aim_version, a.launch_seed, out, work, armed)
        st.update(env=env, lrec=lrec)
        pids = host_pids(env)
        cl = cmdlines(pids)
        node = [c for c in cl.values() if "ufa_bridge.ts" in c]
        tsx_ok = len(node) == 1 and str(Path(work) / "node_modules" / "tsx").replace("/", "\\").lower() in node[0].replace("/", "\\").lower()
        cfg = lrec.get("config") or {}
        cfg_ok = cfg.get("game_root") == work and (list(cfg.get("ufa_bugs") or []) == armed) and not cfg.get("bug_obs") \
            and not any(cfg.get(x) for x in ("loadout", "skip_drop", "auto_sprint"))
        row = {"at": time.strftime("%F %T"), "mode": a.mode, "arm": a.arm, "launch_seed": a.launch_seed, "host_pids": pids, "cmdlines": cl,
               "tree": work, "tree_sha256_before": h0, "tsx_under_build": tsx_ok, "config_ok": cfg_ok, "config": cfg,
               "own_env_ufa_bugs": sorted(k for k in os.environ if k.startswith("UFA_BUG")), "contract": lrec.get("contract"),
               "server_log": str(lrec.get("server_log"))}
        row["ok"] = bool(tsx_ok and cfg_ok and not row["own_env_ufa_bugs"] and lrec.get("contract") == "1.4")
        with open(out / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row, default=str) + "\n")
        if not row["ok"]:
            close()
            raise SystemExit(f"refused: the game does not run what was asked: {row}")
        arm.bind(env, env.capabilities())
        coach = getattr(arm, "coach", None)
        rec["coach_class"] = type(coach).__name__ if coach is not None else None
        rec["coach_class_module"] = type(coach).__module__ if coach is not None else None
        rec["coach_class_version"] = getattr(coach, "COACH_VERSION", None) if coach is not None else None
        rec["launches"].append({"n": lrec.get("n"), "at": time.strftime("%F %T"), "launch_s": round(time.time() - t0, 1), "isolation": iso,
                                "gate": {"version": getattr(gate, "GATE_VERSION", None), "others_held": (slot or {}).get("others_held")
                                         if isinstance(slot, dict) else None},
                                "host_pids": pids, "contract": lrec.get("contract"), "server_log": str(lrec.get("server_log")),
                                "config": cfg, "coach_class": rec["coach_class"]})
        save()
        m = CoreMeter(RecordingEnv(env if rcfg is None else RestartEnv(env, rcfg)))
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
                    r = play_episode(st["meter"], arm, PassHarness(arm), GAME, f"mixxo8:{a.arm}", g, k, seed, a.steps, sp, apth,
                                     "exploration", kill_own_game=lambda: None,
                                     meta_extra={"launch_seed": a.launch_seed, "attempt": attempt, "ufa_bugs": armed, "mode": a.mode,
                                                 "build": build, "driver": DRIVER_VERSION})
                except EpisodeCrashed as e:
                    log(f"g{g} e{k} attempt {attempt} crashed: {e}")
                    errs.append(str(e)[:600])
                    close()
                    rec["relaunches"] += 1
                    save()
                    continue
                r.update(st["meter"].extra())
                r.update(arm=a.arm, mode=a.mode, armed=armed, attempt=attempt, build=build, game=GAME, stream_file=str(sp))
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
        h1 = tree_sha(Path(work))
        rec["tree_sha256_after"] = h1
        rec["ended"] = time.strftime("%F %T")
        save()
        if h1["sha256"] != want_sha:
            log(f"TREE CHANGED during the run: {h1}")
            rc = 7
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
