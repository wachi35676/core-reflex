r"""ROUND 2 COPY (dungeon_of_quake, 2026-12-16) of the round 1 refill driver mix_dq8_rf_run.py (sha256 3f8876d609d67262110b0bcdee82dfa55f9a72f5426e500aa8fd1434a55c850c).
Changes, nothing else: (1) pinned at the round 2 commit 6dc5252c072922cc633c8233c27fc908bb45b139, spec armed_set-refill2-2026-12-15.json;
(2) armed and disarmed serve the round 2 build /root/ufa-R00105/rf1215r2/patched/game (UFAHK.dll c5893b5d6bf4a8e7...); (3) the armed list
is 40 ids: frozen 12, round 1 11, round 2 17; (4) DRIVER_VERSION; ALLOWED is RL3 563718..563723 and RLP3 563724..563729 only.
Round 1 docstring follows.

REFILL COPY (dungeon_of_quake, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_dq8_rl_run.py (sha256 6099dd106034afb410ce9256f9193871ea8f827149f791ca2a7d58c79b3ca254).
Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-dungeon_of_quake-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the
      refill commit fda4e391dbe553f056848ee6f4845c83bac7e4f3 (TAG names that commit; ufa, live_dq8.py and dq_run.py must equal it there);
  (2) armed and disarmed serve the REFILL build /root/ufa-R00105/rf1214/patched/game (UFAHK.dll sha256 4e8dd038f9667239..., the refill
      spec builds.patched, asserted); clean serves the frozen hook_only build /root/ufa-R00105/b1208/hook_only/game unchanged;
      dq_run.BUILD_ROOT is set to the root of the mode's build;
  (3) check_tree: the armed list is the refill spec's 23 ids = the 12 frozen ids of tag bugs-dungeon_of_quake-freeze2 (asserted equal
      to the frozen spec in D:\wt\bugs-dungeon_of_quake, read only, every frozen cause and support block asserted unchanged)
      followed by the 11 new DQ8-RF ids; the original "12 causes, R 4 P 4 RP 4" assertion is replaced by these;
  (4) DRIVER_VERSION; ALLOWED narrowed to RL2 563706..563711 and RLP 563712..563717.
Original docstring follows.

EIGHT ARM mix check on dungeon_of_quake, freeze2 (set DQ8, 12 bugs), 2026-12-11 (D25, D86, D87 of DECISIONS-LOG-2026-12-08.md).
New file.

Run ONE arm on dungeon_of_quake in one of three modes:
  armed     the patched build /root/ufa-R00105/b1208/patched/game (hook DLL UFAHK.dll sha256 e9a51a07..., the spec's builds.patched;
            dq_ufa.exe 5155fb8a...) with the 12 frozen ids of tag bugs-dungeon_of_quake-freeze2 armed (key "armed" of
            ufa/adapters/dungeon_of_quake/bugs/armed_set_2026-12-08.json)
  disarmed  the same patched build, nothing armed (proofs only)
  clean     the hook only build /root/ufa-R00105/b1208/hook_only/game (UFAHK.dll 39ec1a44..., the pinned CORE DLL; the bug job's clean
            build of DEV8-HOOK and of the fresh block F8), nothing armed

PLAY PATH: the bug worker's live driver bugs-work/more1208/live_dq8.py of D:\wt\bugs-dungeon_of_quake on its harness
bugs-work/harness/dq_run.py (both equal to the tag, checked at start). dq_run is loaded as a module and used UNCHANGED for the lane
(apply_lane: ports 45590..45600, display 428), the private close (kills only the wineserver of the private prefix
/root/ufa-R00105/bugs1203/wp), preflight (no other dq_ufa.exe or Xvfb :428 anywhere in WSL, ports free), the shared launch gate, and
make_env_dq (launch_f.make_env minus check_launch_config, game_dir and wine_prefix and ufa_bugs in the launch config, never bug_obs),
with dq_run.BUILD_ROOT = /root/ufa-R00105/b1208 exactly as live_dq8 sets it. The rest is live_dq8's main loop, copied: the archive
D:\wt\core-verify-arch\dungeon_of_quake (core_reflex.arms.make_arm, PassHarness, play_episode, RestartEnv with the game's restart config,
CoreMeter, RecordingEnv, 1000 steps), one launch per arm, episodes in order group then k, a crash relaunches (at most 3 attempts).
Differences from live_dq8.py, in this process only, nothing frozen edited:
  * ARM MODULES (D25): mixlab is loaded from D:\wt\core-reflex-mix-improve (READ ONLY, arm code at 193ff01) as its tools/ai_run.py
    loads it: mixlab.arms_ext.install(), then import variants_improve5, 6, 7, 8. The LF normalized sha256 of the eight mixlab files is
    checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after it and after the run, and recorded in arm.json;
    a mismatch refuses the run.
  * one arm per process; groups refused unless named for this check in the seed ledger; every loaded mixlab module must be one of the
    eight pinned files (the tree also holds the v4 engineer's new files, which are never imported here).
  * one episode that fails three attempts goes to <arm>/lost.jsonl and the arm goes on; never replaced.
  * ARMING PROOF per launch (crash relaunches included), one row in <arm>/arming.jsonl: UFAHK.dll and dq_ufa.exe of the served folder
    hashed in WSL before the launch (must equal the mode's pins), the launch config's game_dir and ufa_bugs (armed: exactly the 12 ids;
    otherwise absent), UFA_BUGS read from the launched process's own /proc environ (live_dq8's reading, the pass criterion:
    armed exactly the comma list, otherwise absent) and, beside it, from every running dq_ufa.exe process (armed: at least one carries
    exactly the list; otherwise none carries any), and no UFA_BUG* variable in this process. A failing row stops
    the arm. arming_dq8.py checks the rows and the bug channel of every stream after the arm.
  * the driver hashes UFAHK.dll again after the last episode (arm.json dll_sha256_after).

  mix_dq8_run.py --mode armed|disarmed|clean --arm A --root DIR --groups g1,.. --k 3 --launch-seed N [--steps 1000]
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

GAME = "dungeon_of_quake"
ARCH = Path(r"D:\wt\core-verify-arch\dungeon_of_quake")
BUGS_WT = Path(r"D:\wt\bugs-dungeon_of_quake-refill")   # REFILL (1)
FROZEN_WT = Path(r"D:\wt\bugs-dungeon_of_quake")
TAG = "6dc5252c072922cc633c8233c27fc908bb45b139"   # ROUND 2 (1): the round 2 commit
TAG_COMMIT = "6dc5252c072922cc633c8233c27fc908bb45b139"
SPEC_REL = "ufa/adapters/dungeon_of_quake/bugs/armed_set-refill2-2026-12-15.json"
FROZEN_TAG = "bugs-dungeon_of_quake-freeze2"
FROZEN_TAG_COMMIT = "ca2882ade7c708ca4ac870b2bde44081b0cb1f08"
FROZEN_SPEC_REL = "ufa/adapters/dungeon_of_quake/bugs/armed_set_2026-12-08.json"
LIVE_REL = "bugs-work/more1208/live_dq8.py"
HARN_REL = "bugs-work/harness/dq_run.py"
B1208 = "/root/ufa-R00105/b1208"
RF1214 = "/root/ufa-R00105/rf1215r2"   # ROUND 2 (2); the name is kept   # REFILL (2)
DLL_PATCHED = "c5893b5d6bf4a8e742ddd9518669b32310decb9a5ced7002f8931d8dc86c8b51"   # REFILL (2): the refill build
FROZEN_DLL_PATCHED = "e9a51a07f70cdf27f48ee4ffd658b016c6e00df4347009959b6c15a7c9eb9c44"
DLL_CLEAN = "39ec1a44120799b460cb513971b6ea4c9f9d7f369efc6880dd7782895fb56078"
EXE = "5155fb8a8cc9d4224dfcdf01f6a0b44b23680eae8031f5c6280ccfcb9f6c4bfe"
BUILDS = {"patched": DLL_PATCHED, "hook_only": DLL_CLEAN}
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\dungeon_of_quake\8arms-2026-12-10")
# named in SEED-LEDGER-CORE.md 2026-12-11 before any run: DEV block Q8 = 533700..533705 (launch 5337009) of the free development tier
# B+60000..B+60069 (B = 473700). Proofs replay the SPENT unit 503702 e0..e2 only (launch 5037029, the bug job's DEV8 block).
ALLOWED = [range(563718, 563730)]   # ROUND 2 (4): RL3 563718..563723 and RLP3 563724..563729 only;   # REFILL (4): RL2 563706..563711 and RLP 563712..563717 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(533700, 533706), range(503702, 503703)]
DRIVER_VERSION = "ROUND 2 COPY of mix_dq8_rf_run (2026-12-16, dungeon_of_quake freeze2 + DQ8-RF + DQ8-RF2 build c5893b5d)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-improve")
# ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2, column "sha256 LF normalized" (as every eight arm check pins them)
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


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*a) -> str:
    return subprocess.run(["git", "-C", str(BUGS_WT), *a], capture_output=True, text=True, check=True).stdout


def check_tree() -> dict:
    tc = git("rev-parse", f"{TAG}^{{commit}}").strip()
    assert tc == TAG_COMMIT, tc
    dirty = [ln for ln in git("diff", "--name-only", TAG, "--", "ufa", LIVE_REL, HARN_REL).splitlines() if ln.strip()]
    if dirty:
        raise SystemExit(f"refused: the bug worktree differs from {TAG} in {dirty[:5]}")
    untracked = [ln for ln in git("ls-files", "--others", "--exclude-standard", "--", "ufa", "bugs-work/harness").splitlines() if ln.strip()
                 and not ln.endswith((".pyc",)) and "__pycache__" not in ln]
    if untracked:
        raise SystemExit(f"refused: untracked files in the bug worktree: {untracked[:5]}")
    t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    spec = json.loads(t)
    arm = spec["armed"]
    ids = [b for k in ("R", "P", "RP") for b in arm[k]] if isinstance(arm, dict) else list(arm)
    C = {c["id"]: c for c in spec["causes"]}
    # REFILL (3): the 12 frozen ids (equal to the frozen tag's armed key, causes and support blocks unchanged) then the 11 new ids
    ftc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert ftc == FROZEN_TAG_COMMIT, ftc
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert ids[:12] == list(fz["armed"]) and spec["causes"][:len(fz["causes"])] == fz["causes"], ids
    assert spec["support"][:len(fz["support"])] == fz["support"]
    assert {b: C[b]["class"] for b in ids[12:23]} == {'DQ8-RF-R01': 'R', 'DQ8-RF-R02': 'R', 'DQ8-RF-R03': 'R', 'DQ8-RF-P01': 'P', 'DQ8-RF-P02': 'P', 'DQ8-RF-P03': 'P', 'DQ8-RF-P04': 'P', 'DQ8-RF-RP01': 'RP', 'DQ8-RF-RP02': 'RP', 'DQ8-RF-RP03': 'RP', 'DQ8-RF-RP04': 'RP'}
    assert {b: C[b]["class"] for b in ids[23:]} == {'DQ8-RF2-P01': 'P', 'DQ8-RF2-P02': 'P', 'DQ8-RF2-P03': 'P', 'DQ8-RF2-P04': 'P', 'DQ8-RF2-P05': 'P', 'DQ8-RF2-P06': 'P', 'DQ8-RF2-P07': 'P', 'DQ8-RF2-P08': 'P', 'DQ8-RF2-RP01': 'RP', 'DQ8-RF2-RP02': 'RP', 'DQ8-RF2-RP03': 'RP', 'DQ8-RF2-RP04': 'RP', 'DQ8-RF2-RP05': 'RP', 'DQ8-RF2-RP06': 'RP', 'DQ8-RF2-RP07': 'RP', 'DQ8-RF2-RP08': 'RP', 'DQ8-RF2-RP09': 'RP'}
    assert len(ids) == 40 and len(set(ids)) == 40 and set(ids) <= set(C), ids
    assert Counter(C[b]["class"] for b in ids) == Counter({"R": 7, "P": 16, "RP": 17})
    assert spec["builds"]["patched"]["sha256"] == DLL_PATCHED and fz["builds"]["patched"]["sha256"] == FROZEN_DLL_PATCHED
    return {"armed": ids, "spec_sha256": hashlib.sha256(t).hexdigest()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=("armed", "disarmed", "clean"))
    ap.add_argument("--arm", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--groups", required=True)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--launch-seed", type=int, required=True)
    a = ap.parse_args(argv)
    if a.arm not in ARMS8:
        raise SystemExit(f"refused: {a.arm} is not one of the eight arms of this check")
    gs = [int(x) for x in a.groups.split(",") if x]
    if not gs or not all(any(g in r for r in ALLOWED) for g in gs) or not any(a.launch_seed // 10 in r for r in ALLOWED):
        raise SystemExit("refused: only groups named for this work in the seed ledger")
    root = Path(a.root)
    if OUT_BASE.resolve() not in root.resolve().parents:
        raise SystemExit(f"refused: --root must be under {OUT_BASE}")
    for k in [k for k in os.environ if k.startswith("UFA_BUG") or k in ("UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE")]:
        os.environ.pop(k)

    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == BUGS_WT.resolve(), ufa.__file__
    info = check_tree()
    sp_ = iu.spec_from_file_location("dq_run", BUGS_WT / HARN_REL)
    DQ = iu.module_from_spec(sp_)
    sys.modules["dq_run"] = DQ
    sp_.loader.exec_module(DQ)
    sp2 = iu.spec_from_file_location("live_dq8", BUGS_WT / LIVE_REL)
    LV = iu.module_from_spec(sp2)
    sp2.loader.exec_module(LV)                     # loaded for its version string and its BUILD_ROOT only; its main() is not called
    assert LV.B1208 == B1208 and DQ.PREFIX == "/root/ufa-R00105/bugs1203/wp", (LV.B1208, DQ.PREFIX)
    DQ.BUILD_ROOT = RF1214 if a.mode in ("armed", "disarmed") else B1208   # REFILL (2); the prefix stays the private one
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
    loaded = {Path(m.__file__).name for k_, m in sys.modules.items() if k_.startswith("mixlab") and getattr(m, "__file__", None)}
    if not loaded <= set(ARM_PINS):
        raise SystemExit(f"refused: mixlab modules loaded beyond the eight pinned files: {sorted(loaded - set(ARM_PINS))}")
    from core_reflex import games as G
    from core_reflex import arms as core_arms
    from core_reflex.restart import RestartEnv, config_from_spec
    from core_reflex.run import _build_meter
    from core_reflex.config_games import ALL_CONFIGS_V3
    from oq_trial.arms_base import PassHarness
    from ufa.r1f import plan_f as P
    from ufa.r1f import launch_f as L
    from ufa.r1f.actionlog import RecordingEnv
    from ufa.r1f.episode_f import EpisodeCrashed, play_episode
    from ufa.r1f.pidkill import identity, kill_checked
    from ufa.registry import load_adapter_class

    G.register_plan(GAME)
    rcfg = config_from_spec(G.GAMES[GAME])
    base = P.GAMES[GAME]
    assert not ({"bug_obs", "ufa_bugs", "game_dir", "wine_prefix"} & set(base["launch_config"])), base["launch_config"]
    build = {"armed": "patched", "disarmed": "patched", "clean": "hook_only"}[a.mode]
    gdir = f"{DQ.BUILD_ROOT}/{build}/game"   # REFILL (2)
    want_dll = BUILDS[build]
    armed = list(info["armed"]) if a.mode == "armed" else []
    cfgv3 = ALL_CONFIGS_V3[GAME]
    CoreMeter = _build_meter(cfgv3.units_per_m, float(getattr(cfgv3, "vel_scale", 1.0)), log_look=hasattr(cfgv3, "own_ff_gain_yaw"))
    gate = DQ.load_gate()

    out = root / a.arm
    out.mkdir(parents=True, exist_ok=True)
    logf = open(out / "run.log", "a", encoding="utf-8")

    def log(m):
        s = time.strftime("%H:%M:%S ") + m
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()

    def hashes() -> dict:
        return {f: (DQ.wsl(f"sha256sum {gdir}/{f}").split() or [None])[0] for f in ("UFAHK.dll", "dq_ufa.exe")}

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
    assert getattr(arm, "aim_version", "1.0") == DQ.AIM_VERSION, getattr(arm, "aim_version", None)
    recf = out / "arm.json"
    rec = json.loads(recf.read_text(encoding="utf-8")) if recf.exists() else {"launches": [], "relaunches": 0}
    rec.update(driver=DRIVER_VERSION, driver_sha256=sha(__file__), live_dq8_sha256=sha(BUGS_WT / LIVE_REL), live_dq8_version=LV.DRIVER_VERSION,
               dq_run_sha256=sha(BUGS_WT / HARN_REL), arm=a.arm, mode=a.mode, armed=armed, build=build, game_dir=gdir,
               want_dll_sha256=want_dll, want_exe_sha256=EXE, spec_sha256=info["spec_sha256"], freeze_tag=TAG, freeze_commit=TAG_COMMIT,
               launch_seed=a.launch_seed, steps=a.steps, groups=gs, k=a.k, lane={k: list(v) if isinstance(v, tuple) else v for k, v in DQ.LANE.items()},
               prefix=DQ.PREFIX, restart=str(rcfg), arm_class=type(arm).__name__, arm_class_module=type(arm).__module__,
               aim_version=getattr(arm, "aim_version", None), core_reflex=core_reflex.__file__, ufa=ufa.__file__, mixlab=mixlab.__file__,
               arm_module_sha256_lf=pins, arm_module_files={f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
               arm_modules_loaded=sorted(m for m in sys.modules if m.startswith("mixlab")),
               started=rec.get("started") or time.strftime("%F %T"))
    log(f"{DRIVER_VERSION} arm {a.arm} ({type(arm).__name__}) mode {a.mode} build {build} launch seed {a.launch_seed}: "
        f"{len(done)} done or lost, {len(todo)} to do")
    st = {"env": None, "lrec": None, "meter": None, "ident": None}

    def save():
        recf.write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")

    def kill_own():
        if st["ident"]:
            kill_checked(st["ident"])

    def close():
        if st["env"] is not None:
            try:
                L.close_launch(st["env"], st["lrec"])
            except Exception as e:  # noqa: BLE001
                log(f"close error {e!r}")
            st["env"] = None
        if st["ident"]:
            try:
                kill_checked(st["ident"])
            except Exception:  # noqa: BLE001
                pass
            st["ident"] = None

    def fresh():
        close()
        assert not any(k.startswith("UFA_BUG") for k in os.environ)
        h0 = hashes()
        if h0 != {"UFAHK.dll": want_dll, "dq_ufa.exe": EXE}:
            raise SystemExit(f"refused: served folder {gdir} hashes {h0}, not dll {want_dll} exe {EXE}")
        adapter = load_adapter_class(P.GAMES[GAME]["adapter_module"])()
        DQ.private_close(adapter)
        iso = DQ.apply_lane(adapter)
        slot = gate.acquire(log, game=GAME, tag=f"mix-dungeon_of_quake f2-8arms {a.arm} pid {os.getpid()}", limit_s=6 * 3600)
        pre = DQ.preflight(log)
        t0 = time.time()
        env, lrec = DQ.make_env_dq(adapter, build, armed, a.launch_seed, out)
        pid = DQ.linux_pid(env)
        st.update(env=env, lrec=lrec, ident=identity(pid) if pid else None)
        penv = DQ.wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ | grep '^UFA_BUGS=' || echo UFA_BUGS_ABSENT") if pid else None
        gpids = [x for x in DQ.wsl("pgrep -f '[d]q_ufa.exe' || true").split() if x.isdigit()]
        genv = {p: DQ.wsl(f"tr '\\0' '\\n' < /proc/{p}/environ 2>/dev/null | grep '^UFA_BUGS=' || echo UFA_BUGS_ABSENT") for p in gpids}
        gfull = {p: DQ.wsl(f"tr '\\0' ' ' < /proc/{p}/cmdline 2>/dev/null") for p in gpids}
        gcmd = {p: c[:300] for p, c in gfull.items()}   # stored cut; exe_ok reads the whole cmdline (the setsid wrapper names dq_ufa.exe
                                                        # only after its long env prefix: first proof launch 00:53 had exe_ok wrongly false)
        gcwd = {p: DQ.wsl(f"readlink /proc/{p}/cwd 2>/dev/null") for p in gpids}
        want_env = f"UFA_BUGS={','.join(armed)}" if armed else "UFA_BUGS_ABSENT"
        cfg = lrec.get("config") or {}
        cfg_ok = cfg.get("game_dir") == gdir and cfg.get("wine_prefix") == DQ.PREFIX and (list(cfg.get("ufa_bugs") or []) == armed) \
            and ("ufa_bugs" in cfg) == bool(armed) and not cfg.get("bug_obs")
        exe_ok = bool(gfull) and all("dq_ufa.exe" in c for c in gfull.values())
        # pass criterion: the launched process's own environ (live_dq8's proven reading); beside it, armed: at least one dq_ufa.exe
        # process carries exactly the list; disarmed and clean: no dq_ufa.exe process carries any UFA_BUGS
        env_ok = penv == want_env and (any(v == want_env for v in genv.values()) if armed
                                       else all(v == "UFA_BUGS_ABSENT" for v in genv.values()))
        row = {"at": time.strftime("%F %T"), "mode": a.mode, "arm": a.arm, "launch_seed": a.launch_seed, "linux_pid": pid,
               "linux_pid_identity": st["ident"], "hashes_before": h0, "config": cfg, "config_ok": cfg_ok,
               "ufa_bugs_in_process_env": penv, "dq_ufa_pids": gpids, "dq_ufa_env": genv, "dq_ufa_cmdline": gcmd, "dq_ufa_cwd": gcwd, "env_ok": env_ok,
               "exe_ok": exe_ok, "own_env_ufa_bugs": sorted(k for k in os.environ if k.startswith("UFA_BUG")), "contract": lrec.get("contract"),
               "server_log": str(lrec.get("server_log")), "isolation": iso, "preflight": pre}
        row["ok"] = bool(cfg_ok and env_ok and exe_ok and pid and not row["own_env_ufa_bugs"] and lrec.get("contract") == "1.4")
        with open(out / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row, default=str) + "\n")
        if not row["ok"]:
            close()
            raise SystemExit(f"refused: the game does not run what was asked: {row}")
        arm.bind(env, env.capabilities())
        coach = getattr(arm, "coach", None)
        rec["coach_class"] = type(coach).__name__ if coach is not None else None
        rec["coach_class_module"] = type(coach).__module__ if coach is not None else None
        rec["launches"].append({"n": lrec.get("n"), "at": time.strftime("%F %T"), "launch_s": round(time.time() - t0, 1), "isolation": iso,
                                "gate": {"version": getattr(gate, "GATE_VERSION", None), "others": (slot or {}).get("others")
                                         if isinstance(slot, dict) else None},
                                "linux_pid_identity": st["ident"], "contract": lrec.get("contract"), "server_log": str(lrec.get("server_log")),
                                "config": cfg, "ufa_bugs_in_process_env": penv, "coach_class": rec["coach_class"]})
        save()
        log(f"launched pid {pid} UFA_BUGS in process: {(penv or '')[:200]}")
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
                    r = play_episode(st["meter"], arm, PassHarness(arm), GAME, f"mixdq8:{a.arm}", g, k, seed, a.steps, sp, apth,
                                     "exploration", kill_own_game=kill_own,
                                     meta_extra={"launch_seed": a.launch_seed, "attempt": attempt, "ufa_bugs": armed, "mode": a.mode,
                                                 "build": build, "driver": DRIVER_VERSION})
                except EpisodeCrashed as e:
                    log(f"g{g} e{k} attempt {attempt} crashed: {e}")
                    errs.append(str(e)[:600])
                    kill_own()
                    close()
                    rec["relaunches"] += 1
                    save()
                    continue
                r.update(st["meter"].extra())
                r.update(arm=a.arm, mode=a.mode, armed=armed, attempt=attempt, build=build, game=GAME, stream_file=str(sp))
                st["meter"].flush(out / "core" / f"{a.arm}_g{g}_e{k}.jsonl.gz")
                with open(jl, "a", encoding="utf-8") as f:
                    f.write(json.dumps(r, default=str) + "\n")
                log(f"g{g} e{k}: steps {r.get('steps')} hits {r.get('hits')} kills {r.get('kills')} deaths {r.get('deaths')} "
                    f"restarts {r.get('restarts')} wall {r.get('wall_s')}s")
                break
            else:
                with open(lostf, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"group": g, "episode": k, "arm": a.arm, "mode": a.mode, "attempts": 3, "errors": errs,
                                        "at": time.strftime("%F %T")}) + "\n")
                log(f"g{g} e{k}: LOST after 3 attempts (recorded in lost.jsonl, not replaced)")
    finally:
        close()
        rec["hashes_after"] = hashes()
        rec["arm_module_sha256_lf_after_run"] = arm_pins()
        rec["leftover"] = DQ.game_processes()
        rec["ended"] = time.strftime("%F %T")
        save()
        if rec["hashes_after"] != {"UFAHK.dll": want_dll, "dq_ufa.exe": EXE}:
            log(f"BUILD CHANGED during the run: {rec['hashes_after']}")
            rc = 7
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
