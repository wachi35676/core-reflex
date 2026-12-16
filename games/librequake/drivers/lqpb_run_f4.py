r"""RUNNER F4 COPY (runner lead, 2026-12-16 evening) of lqpb_run.py (sha256 be5e72c6e87619c3e380fe376270ad44fe14a8d9c9d2b72cb98e9d8e288de9d8). Changes, nothing else: (a) the arm whitelist EIGHT is the
round 2 list plus coach7_v3 (the PB copy allowed only the lone bodies, so the runner could not play the mixed agent arms); (b) the in place narrowing
of ALLOWED to the plan bug round groups in armed and disarmed mode is removed (the runner binds ALLOWED to the groups of each unit). Build, spec,
masks, arm pins, arming proof and step loop are the PB copy unchanged.

PLAN BUG ROUND COPY (D193o, 2026-12-16) of mix_lq8a_rf2_run.py, made by make_pb_drivers.py. Changes: the arm files are the pinned copies
in vendor_pb\mixlab beside this file (the same eight plus variants_improve9, coach_v6, variants_improve10, coach_v7), both new variants modules
imported (so coach7_v3 exists), the groups and the output root of this round, only the lone bodies may be asked. Phase B1: spec, commit, private run
copy, progs.dat hash, masks and class list of the plan bug build (37 causes, LQ8-PB-R01 to R03 new); armed and disarmed only on PB1P, PB1C, PB2P, PB2C.
The phase A copy, used by the coach7_v3 design leg, is kept in phase-a\.
Original docstring follows.

REFILL ROUND 2 COPY (librequake, 2026-12-15/16, ROUND2-NOTES-2026-12-15) of the round 1 copy mix_lq8a_rf_run.py (sha256 dc83633f9f2d234e7dd7b69cfca4c578cf3e3f5080aeac2c27aa736ff66f7054).
Changes, nothing else:
  (1) spec armed_set-refill2-2026-12-15.json at the round 2 commit eb9bfaeb3899bfe80383d27ec43b75f008a5cb5e; (2) the private copy
  /root/core-mix-librequake-rf1215r2/patched/data (progs.dat e96816e46653bd14...); (3) 34 ids: the 12 frozen, the 10 LQ8-RF, the 12
  LQ8-RF2; masks [4194303, 4095, 0, 0]; (4) allowed groups RL3 562818..562823 and RLP3 562824..562829. The clean legs use this copy
  too, in clean mode (clean data, no mask), because the original driver's allowed groups end at 562817.
Docstring of the source follows.

REFILL COPY (librequake, 2026-12-14/15, BRIEF-NEWCAUSES-2026-12-14) of mix_lq8a_rl_run.py (sha256 18e0a6126339122cafe0b53b34f662be379527cf547bfa9770e0c89e76a8ca42).
Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-librequake-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the refill
      commit 5983ba3304e7b62c537a52f58a811b0ae456ffee (TAG names that commit; the spec file must equal its copy there);
  (2) PRIV_DATA = /root/core-mix-librequake-rf1214/patched/data, the private byte copy of the refill build
      /root/ufa-R00045/bugs/rf1214-patched (progs.dat sha256 4cf6e2c9c45655dd..., the refill spec builds.patched, asserted);
      the clean data dir is unchanged;
  (3) check_spec: the armed list is the refill spec's 22 ids = the 12 frozen ids of tag bugs-librequake-freeze3 (asserted equal to
      the frozen spec, every frozen cause asserted unchanged) followed by the 10 new LQ8-RF ids; the original "12 causes, R 4 P 4 RP 4"
      assertion is replaced by these; WANT_MASKS = [4194303, 0, 0, 0] (bits 0 to 21 of scratch1);
  (4) DRIVER_VERSION; ALLOWED narrowed to RL2 562806..562811 and RLP 562812..562817.
Original docstring follows.

EIGHT ARM check on librequake freeze3 (task MIX-CHECK-8ARMS-2026-12-10, D25, D27, D86, D87 of DECISIONS-LOG-2026-12-08.md): a port of
drivers/mix_lq8_run.py of the five (seven) arm check of 2026-12-08 (branch mix-librequake-2026-12-08, commit 3c293fc) with these changes
and nothing else in play:
  1. THE BUG SET is unchanged: tag bugs-librequake-freeze3 (260d248c0), the only librequake tag of the runner registry
     (D:\wt\core-reflex-runner, branch runner-f3 at 5032610, runner_f3/registry_f3.py, entry "librequake"); no later freeze or repair in
     D77 to D93. The tag commit is asserted.
  2. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01),
     put on PYTHONPATH in place of this worktree (the batch does that); mixlab must resolve into that tree (asserted). Import set:
     mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8 (as the et_legacy, ashworth_station and red_eclipse eight arm checks). The
     seven arm driver's extra imports (variants, controls2, variants_bb, variants_re, variants_is, controls_is, controls_is2,
     variants_improve) are NOT made: handoverwr_v3 and handover4_v3 are not run. The LF normalized sha256 of the eight mixlab files is
     checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after the import and after the run, and recorded in
     mix_run.json; a mismatch refuses.
  3. This check's allowed groups (the scored DEV block L8 and the SPENT proof unit 532850) and output root.
  4. The arming path is the seven arm check's (the bug worker's live harness route: guard masks as engine cvars scratch1..scratch4 after
     the launch reset), proven there 7 of 7 identical against the bug worker's L4 units. The runner F3 entry arms the same build through
     the adapter's bugs_bits route with data_dir /root/ufa-R00045/bugs/b1208-patched/data; this driver serves the private byte copy
     /root/core-mix-librequake-1208/patched/data of that tree (made by the seven arm check, read only here, NOT recopied), whose
     ufabugs/progs.dat sha256 equals the spec's builds.patched and is checked before every launch.
  5. The game process of an earlier arm must be gone before a launch: an ironwail already running refuses the launch (one instance).
The play path is unchanged from the seven arm check (header below).

Seven arm header (mix_lq8_run.py):
Run ONE CORE arm on librequake for the mix check of 2026-12-08 on the freeze3 bug set (tag bugs-librequake-freeze3, 260d248c0, spec
armed_set-2026-12-08.json, 12 armed causes R 4 P 4 RP 4): --mode armed (the 12 armed), disarmed (patched build, nothing armed) or clean
(the exact CORE path). New file, a port of drivers/mix_lq_run.py (the freeze2 check of 2026-12-07, kept unchanged); nothing frozen is edited.

It is the frozen CORE runner itself (core_reflex.run.main of the archive D:\wt\core-verify-arch\librequake: same env, contract 1.4, layer
1.1, CoreMeter rows, its own shared launch gate call, its own clean file hash check). The game is played with r1c-prep's ufa, as CORE plays
it. In memory only:
  * mixlab.arms_ext.install() and the mixlab variant modules add the mix arm names (handoverwr_v3, noisehandover_v3, and the exploratory
    handover4_v3 of mixlab/variants_improve.py, git blob 8d220256, the same blob as on branch mix-improve-2026-12-07); the run refuses if
    the asked arm is not registered after the imports;
  * armed and disarmed: the plan's launch config gets exactly the two keys the bug worker's freeze3 live harness uses
    (bugs-work/repair/lq_harness_r1.py make_env_poc): data_dir = a PRIVATE WSL copy of the bug worker's b1208-patched data tree (progs.dat
    sha256 5d0523ad..., the spec's builds.patched, checked before every launch) and game = ufabugs. launch_f.check_launch_config is called
    with those two keys taken out (after checking they hold the checked values), so every other lock applies. bug_obs is never added. The
    adapter's own "bugs_bits" route is NOT used (the harness route is the scratch cvars).
  * L.make_env is wrapped, so EVERY launch (also a crash relaunch inside run.py) does, after the launch reset and before the first episode
    map load, exactly what lq_harness_r1.make_env_poc does: the four guard masks sent as engine cvars scratch1..scratch4 (armed: computed
    from the frozen spec's bugs_bits, equal to the live L4 record [16239, 0, 0, 0]; disarmed: four zeros, as the bug worker's disarmed
    twin). A clean launch sends no mask.
  * ARMING PROOF per launch, every mode: a bare "C scratchN" makes the engine print the cvar's value into its own server log; the four
    values are read back from that log after the arm (drivers/arming_lq.py, run by the batch) and must equal the masks wanted (0 0 0 0 for
    clean and disarmed). The game process command line is read from /proc: -basedir must be the private copy and -game ufabugs for armed
    and disarmed, the clean data dir and no -game for clean. One row per launch in <arm>/arming.jsonl; a mismatch stops the run. The read
    back prints change no game state; the driver proofs (armed, disarmed and clean against the bug worker's recorded L4 units) cover it.
Only groups named for this work in SEED-LEDGER-CORE.md are allowed.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

GAME = "librequake"
ARCH = Path(r"D:\wt\core-verify-arch\librequake")
BUGS_WT = Path(r"D:\wt\bugs-librequake-pb")   # REFILL (1)
SPEC_REL = "ufa/adapters/librequake/bugs/armed_set-planbugs-2026-12-16.json"   # REFILL (1)
TAG = "6b6cbe830192dd785998dded716f9d42f5c02512"   # REFILL (1): the refill commit
FROZEN_WT = Path(r"D:\wt\bugs-librequake")
FROZEN_TAG = "bugs-librequake-freeze3"
FROZEN_SPEC_REL = "ufa/adapters/librequake/bugs/armed_set-2026-12-08.json"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\librequake\planbugs-2026-12-16")   # PB COPY
PRIV_DATA = "/root/core-mix-librequake-pb1216/patched/data"   # REFILL (2)
PATCHED_SHA = "f68363d4883ed4edbe0337bc9b7e68d72a76dc794b64d1796aaa919f2cd6430f"   # REFILL (2)
CLEAN_DATA = "/mnt/d/fps-slr/adapters/work/R00045/data"
WANT_MASKS = [4194303, 118783, 0, 0]   # REFILL (3)
ARM_KEYS = ("data_dir", "game")
TAG_COMMIT = "6b6cbe830192dd785998dded716f9d42f5c02512"   # REFILL (1)
FROZEN_TAG_COMMIT = "260d248c08acf7195248afd99d489e384ccf3db6"
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block L8 = 532856..532861 (launch 5328569) in the free development tier
# B+60000..B+60069 = 532800..532869 (B = 472800); proofs replay the SPENT unit 532850 e0..e2 (launch 5328509, the first launch of block M of
# the seven arm check, recorded armed and clean for coach, reflex_v3, random, handover_v3, noisehandover_v3), no new seed
ALLOWED = [range(562806, 562812), range(562838, 562862)]   # PB COPY: RL2 (the coach7_v3 design leg), PB1P, PB1C, PB2P, PB2C; source line: [range(562818, 562830)]   # ROUND 2: RL3 562818..562823 and RLP3 562824..562829 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(532856, 532862), range(532850, 532851)]
DRIVER_VERSION = "PLAN BUG ROUND COPY (2026-12-16) of mix_lq8a_rf2_run, build f68363d4"
MIX_WT = Path(__file__).resolve().parent / "vendor_pb"   # PB COPY
# ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2, column "sha256 LF normalized"
ARM_PINS = {
    "variants_improve8.py": "c02e551744daac509f61409c1b86b0561749356aa4c2a3f55ca18f50d647b35e",
    "variants_improve7.py": "81f233d1408d6e372f12248829061662efb3a3a16db07653c9e8a603516832d3",
    "variants_improve6.py": "13875f4eefa27db299b84ad1695bd547891a392b3fb93de5f0a04a7e022283d9",
    "variants_improve5.py": "dc924de9f1df4cc03d51dd29766a377b1607c5a8b491cfb95c13d6e53d0e140a",
    "coach_v5.py": "7556baeeb1b06405a6b1c400910321c01b1dc62432635c5d36eb23c999c9be87",
    "coach_v4.py": "244ad8d48102cd115225c3d34dabb530b5b547b61b02f41a7007df0c9b011e63",
    "arms_ext.py": "4e992f291a9ae43d1d03590981078c81183fdb76ae426ebbd54ea9203f03f419",
    "__init__.py": "46bc0c8051ece4fe0ca2d4b4cc4f696e0813b17cd6e130a23cc76094a8de65df",
    "variants_improve9.py": "821e82ea23db813aa25d854bb90e3f01a6a4990e204b6e271e8d9d5d2fa37735",   # PB COPY, armv4/V4-PINS.json
    "coach_v6.py": "84831f22427ca9e736a9c0caa5e47989cbdaa19c3ac607ed3b7f0fa13c84942b",   # PB COPY, armv4/V4-PINS.json
    "variants_improve10.py": "d1f4881f34bb9d0da40c57e7c486ea40fa39028d536e63c8cdfd60d20c671c80",   # PB COPY, armv4/V4-PINS.json
    "coach_v7.py": "baacf41248b77518b439f3f1297a35660c0d070cd5498e96f41b66880fd01e23",   # PB COPY, armv4/V4-PINS.json
}
EIGHT = ("coach", "reflex_v3", "handover_v3", "coach5l_v3", "handover8_v3", "noisehandover_v3", "noisehandover8_v3", "random", "coach7_v3")   # RUNNER F4 (a): the round 2 list plus coach7_v3; the runner rebinds it to the arms of the unit, as for every row
NOWIN = 0x08000000


def wsl(script: str, timeout: float = 60.0) -> str:
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", script], capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    return (r.stdout or "").strip()


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


def check_spec() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    b = (BUGS_WT / SPEC_REL).read_bytes()
    t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if b.replace(b"\r\n", b"\n") != t.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {SPEC_REL} differs from its copy at the freeze tag")
    spec = json.loads(t)
    kept = [c["id"] for c in spec["causes"]]
    from collections import Counter
    # REFILL (3): the 12 frozen ids (equal to the frozen tag's armed key, causes unchanged) followed by the 10 new LQ8-RF ids
    ftc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert ftc == FROZEN_TAG_COMMIT, ftc
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    by_id = {c["id"]: c for c in spec["causes"]}
    assert kept == spec["armed"] and kept[:12] == list(fz["armed"]) and all(by_id[c["id"]] == c for c in fz["causes"]), kept
    assert {c["id"]: c["class"] for c in spec["causes"][12:]} == {'LQ8-RF-R01': 'R', 'LQ8-RF-R02': 'R', 'LQ8-RF-R03': 'R', 'LQ8-RF-R04': 'R', 'LQ8-RF-R05': 'R', 'LQ8-RF-RP01': 'RP', 'LQ8-RF-RP02': 'RP', 'LQ8-RF-RP03': 'RP', 'LQ8-RF-RP04': 'RP', 'LQ8-RF-RP05': 'RP', 'LQ8-RF2-R01': 'R', 'LQ8-RF2-R02': 'R', 'LQ8-RF2-R03': 'R', 'LQ8-RF2-R04': 'R', 'LQ8-RF2-R05': 'R', 'LQ8-RF2-R06': 'R', 'LQ8-RF2-R07': 'R', 'LQ8-RF2-P01': 'P', 'LQ8-RF2-P02': 'P', 'LQ8-RF2-P03': 'P', 'LQ8-RF2-P04': 'P', 'LQ8-RF2-P05': 'P', 'LQ8-PB-R01': 'R', 'LQ8-PB-R02': 'R', 'LQ8-PB-R03': 'R'} and len(set(kept)) == 37, kept
    assert Counter(c["class"] for c in spec["causes"]) == Counter({"R": 19, "P": 9, "RP": 9}), kept
    assert spec["builds"]["patched"]["sha256"] == PATCHED_SHA
    bits = spec["launch"]["config"]["bugs_bits"]
    m = [0, 0, 0, 0]
    for cid in kept:
        g = int(bits[cid])
        m[g // 24] |= 1 << (g % 24)
    assert m == WANT_MASKS, m
    return {"kept": kept, "masks": m, "spec_sha256": hashlib.sha256(t).hexdigest(), "tag": TAG, "refill": True}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    mode = argv[argv.index("--mode") + 1]
    del argv[argv.index("--mode"):argv.index("--mode") + 2]
    assert mode in ("armed", "disarmed", "clean"), mode
    # RUNNER F4 (b): the PB copy narrowed ALLOWED to its own groups here for armed and disarmed; the runner sets ALLOWED to the unit groups.
    gs = [int(x) for x in argv[argv.index("--groups") + 1].split(",")] if "--groups" in argv else []
    if not gs or not all(any(g in r for r in ALLOWED) for g in gs):
        raise SystemExit("refused: give --groups, only groups named for this work in the seed ledger")
    root = Path(argv[argv.index("--root") + 1])
    if OUT_BASE.resolve() not in root.resolve().parents:
        raise SystemExit(f"refused: --root must be under {OUT_BASE}")
    arm = argv[argv.index("--arm") + 1]
    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__     # the frozen archive
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == Path(r"D:\wt\r1c-prep").resolve(), ufa.__file__  # CORE's ufa
    if arm not in EIGHT:
        raise SystemExit(f"refused: arm {arm} is not one of the eight arms of this check")
    pins = arm_pins()
    import mixlab
    assert Path(mixlab.__file__).resolve().parent.parent == MIX_WT.resolve(), mixlab.__file__     # the arm improvement tree, read only
    from mixlab import arms_ext
    arms_ext.install()
    from mixlab import variants_improve5  # noqa: F401
    from mixlab import variants_improve6  # noqa: F401
    from mixlab import variants_improve7  # noqa: F401
    from mixlab import variants_improve8  # noqa: F401
    from mixlab import variants_improve9, variants_improve10  # noqa: F401  PB COPY
    assert arm_pins() == pins
    if arm not in ("coach", "reflex_v3", "random", "handover_v3") and arm not in arms_ext.REGISTRY:
        raise SystemExit(f"refused: arm {arm} is not registered in mixlab")
    from core_reflex import run as R
    from core_reflex import games as G
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from oq_trial import trialrun
    G.register_plan(GAME)
    info = check_spec()
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "spec_sha256": info["spec_sha256"], "freeze_tag": TAG,
           "driver_version": DRIVER_VERSION, "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins,
           "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}
    if mode in ("armed", "disarmed"):
        masks = list(info["masks"]) if mode == "armed" else [0, 0, 0, 0]
        base = P.GAMES[GAME]
        lc = {**base["launch_config"], "data_dir": PRIV_DATA, "game": "ufabugs"}
        assert "bug_obs" not in lc and "bugs_bits" not in lc and "ufa_bugs" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig_check = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for key in ARM_KEYS:
                assert config.get(key) == P.GAMES[GAME]["launch_config"].get(key), (key, config.get(key))
            assert not config.get("bug_obs") and "bugs_bits" not in config and "ufa_bugs" not in config
            return orig_check(game, {k_: v for k_, v in config.items() if k_ not in ARM_KEYS},
                              {k_: v for k_, v in plan_config.items() if k_ not in ARM_KEYS}, *a, **k)
        L.check_launch_config = narrow
        rec.update(bugs=info["kept"] if mode == "armed" else [], masks=masks, data_dir=PRIV_DATA, progs_sha256=PATCHED_SHA)
    else:
        masks = None
        rec.update(bugs=None, masks=None, data_dir=CLEAN_DATA)
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    orig_make = L.make_env

    def make_checked(game, aim_version, launch_seed, unit_dir, **kw):
        sha = None
        live = wsl("pgrep -fa '[i]ronwail' | head -5")
        if live:
            raise SystemExit(f"refused: an ironwail is already running (one instance at a time): {live}")
        if masks is not None:
            sha = wsl(f"sha256sum {PRIV_DATA}/ufabugs/progs.dat").split()[0]
            if sha != PATCHED_SHA:
                raise SystemExit(f"refused: private progs.dat is {sha}, not {PATCHED_SHA}")
        e, lrec = orig_make(game, aim_version, launch_seed, unit_dir, **kw)
        inner = getattr(e.layer, "inner", None)
        if masks is not None:
            for j, m in enumerate(masks):
                inner._raw(f"C scratch{j + 1} {m}")
        for j in range(4):
            inner._raw(f"C scratch{j + 1}")
        inner._raw("C cvarlist")      # several KB of console text: pushes the block buffered stdout (and the four values) into the log
        logp = Path(lrec["server_log"])
        # the engine's stdout is block buffered: the four printed values reach the server log only when the process exits. They are
        # checked after the arm by drivers/arming_lq.py (run by the batch, a failure stops the queue); here only what is visible now.
        pid = trialrun.linux_pid(e)
        cmd = wsl(f"tr '\\0' ' ' < /proc/{pid}/cmdline 2>/dev/null") if pid else ""
        want = masks if masks is not None else [0, 0, 0, 0]
        if masks is not None:
            data_ok = f"-basedir {PRIV_DATA} -game ufabugs " in cmd + " "
        else:
            data_ok = f"-basedir {CLEAN_DATA} " in cmd and "-game" not in cmd
        row = {"at": time.strftime("%F %T"), "mode": mode, "launch_seed": launch_seed, "linux_pid": pid, "cmdline": cmd,
               "data_dir_ok": data_ok, "masks_sent": masks, "want_read_back": want, "read_back": "after exit, arming_lq.py",
               "progs_sha256_checked": sha, "adapter_progs_sha256": lrec.get("adapter_progs_sha256"), "server_log": str(logp)}
        row["ok"] = bool(data_ok and (sha == PATCHED_SHA if masks is not None else True))
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if not row["ok"]:
            try:
                L.close_launch(e, lrec)
            finally:
                raise SystemExit(f"refused: the game does not run what was asked: {row}")
        return e, lrec
    L.make_env = make_checked
    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after = arm_pins()                      # refuses (SystemExit) on a mismatch, also when run.py exits by an exception
        rec["arm_module_sha256_lf_after_run"] = after
        rec["rc"] = rc
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
