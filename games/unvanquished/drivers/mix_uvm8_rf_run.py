r"""REFILL COPY (unvanquished UN8-RF, 2026-12-14, brief BRIEF-NEWCAUSES-2026-12-14.md) of mix_uvm8_rl_run.py (sha256 fc987cbe...).
Changes, and nothing else:
  1. modes armed and disarmed run the REFILL build: runtime RF_RT (sgame RF_SHA, built by bugs-work/un8rf/build_rf.sh of the refill
     worktree), homes RF_HOMES (own homes, never the frozen ones); armed arms the refill spec's "armed_refill" list (the frozen 33 ids in
     spec order, then the 6 refill ids), read from the refill spec, whose sha256 is pinned (RF_SPEC_SHA) and which must equal its copy at the
     refill commit RF_COMMIT. Mode clean is unchanged (CORE clean runtime, no cvar).
  2. check_armed checks the refill spec (frozen 33 = the frozen spec's armed list, unchanged; + 6 refill ids; 39 in all).
  3. DRIVER_VERSION names this copy. Allowed groups, output base, arm pins, the arming proof per boot and the play path are unchanged.
Original header follows.
EIGHT ARM check on unvanquished freeze1 (2026-12-11, D25, D86, D87 of DECISIONS-LOG-2026-12-08.md): run ONE CORE arm.
Port of drivers/mix_bsm8_run.py (bserene_alifegames eight arm check, a2c56e4) and drivers/mix_et8_run.py (et_legacy eight arm check,
9dc74cf) to unvanquished, a WSL game (daemonded + native sgame), with these settings and nothing else in play:
  1. THE ARM MODULES (D25): mixlab from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01), put on
     PYTHONPATH by the batch; mixlab must resolve into that tree (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5,
     6, 7, 8. The LF normalized sha256 of the eight pinned mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2
     before the import, after the import and after the run, and recorded in mix_run.json; a mismatch refuses.
  2. --mode armed|disarmed|clean. armed: the patched runtime /root/bugs-unv/un8/rt (sgame a3211ac3 = builds.patched of the spec at the
     tag bugs-unvanquished-freeze1) with this check's own home /root/mix-uvm8/home-armed and ufa_bugs = the 33 ids of the spec key
     "armed" (R, P, RP lists in their order, the order the bug worker's live8.py gave on L8); disarmed: the same runtime, own home
     /root/mix-uvm8/home-disarmed, no ufa_bugs key (registry "disarmed": "absent"; the adapter then gives the game the cvar ufa_bugs ","
     as for the bug worker's twin); clean: no rt, home or ufa_bugs key, so the adapter starts its default runtime /root/ufa-N0035/rt
     (sgame 9ad3bbe3 = builds.hook_only and the archive plan's clean_files pin) with its default home, as every CORE clean run. These are
     the launch keys of the bug worker's live8.py and of the runner registry (own home: two servers on one home refuse to start).
  3. Allowed groups and the output root are this check's.
The play path is unchanged: the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\unvanquished (contract 1.4,
layer, aim helper, CoreMeter rows, its shared launch gate call, its lane 45560..45579, its clean build check of /root/ufa-N0035/rt),
r1c-prep's ufa (asserted); launch_f.check_launch_config is called with rt, home and ufa_bugs taken out after their values are asserted
(every other lock applies; the plan's refusal of those keys exists to keep CLEAN runs clean); bug_obs is never set.
ARMING PROOF, every BOOT (each episode reset reboots the server, so one launch has three boots): ufa.base.ProcessGroup.start is wrapped in
this process only to record its arguments (the call itself is unchanged); right before each daemonded start the served
sgame-native-exe is hashed in WSL; one row per boot in <arm>/arming.jsonl with the runtime in the argv (-libpath <rt>/bin), the home
(-homepath), the cvar ufa_bugs value (absent for clean), the sgame hash and the server log path; the run stops when a boot differs from
what was asked. arming_uvm8.py then reads the game's own line "ufa_bugs: armed ..." from every boot's server log. Before the first
launch no other daemonded may run in WSL (one game process at a time).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

GAME = "unvanquished"
ARCH = Path(r"D:\wt\core-verify-arch\unvanquished")
BUGS_WT = Path(r"D:\wt\bugs-unvanquished")
TAG = "bugs-unvanquished-freeze1"
TAG_COMMIT = "1c8d261ed71d0294903a983d2ff919de45b14be8"
SPEC_REL = "ufa/adapters/unvanquished/bugs/frozen_set-2026-12-08.json"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\unvanquished\8arms-2026-12-10")
PAT_RT = "/root/bugs-unv/un8/rt"
CLEAN_RT = "/root/ufa-N0035/rt"
CLEAN_HOME = "/root/ufa-N0035/home"
PATCHED_SHA = "a3211ac365b68ee681a8a9417046776bb5811df309eb6f827395c0c3a1768905"
CLEAN_SHA = "9ad3bbe35460e5eabf1f2f44c3418bea782f1b483499bccc6986437778ccff9f"
DAEMON_SHA = "98ce3b40a8b7161172d33ba011e920a428daabfd68a4204edbb9adfdcb037b09"
HOMES = {"armed": "/root/mix-uvm8/home-rf-armed", "disarmed": "/root/mix-uvm8/home-rf-disarmed"}   # REFILL: own homes
RF_WT = Path(r"D:\wt\bugs-unvanquished-refill")
RF_SPEC_REL = "ufa/adapters/unvanquished/bugs/armed_set-refill-2026-12-14.json"
RF_COMMIT = "3431ffb34644de22211437d2dabe66aa9892de9f"
RF_SPEC_SHA = "a41b504f3d5a79843fa7a13c574ed940f00072ed46b19e8f26c413470bac1ece"
RF_RT = "/mnt/d/fps-slr/bugs-2026-12/unvanquished/refill-2026-12-14/rt"
RF_SHA = "63716c7e8efa96361725c8184110e68c875b23eb8812a38e392175d5e680655e"
ARM_KEYS = ("rt", "home", "ufa_bugs")
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block UVM8 = 533630..533635 (launch 5336309); proofs replay the SPENT unit 533621
# e0..e2 (launch 5336209, block L8 of the bug worker's freeze1 live set test) and the SPENT unit 473619 e0 (launch 4736199, k 1, the
# 2026-12-02 verification run's recorded coach, reflex_v3 and handover_v3 episodes)
ALLOWED = [range(563600, 563618)]   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(533630, 533636), range(533621, 533622), range(473619, 473620)]
DRIVER_VERSION = "REFILL COPY (UN8-RF 2026-12-14) of the BUGFIX RL COPY of mix_uvm8_run v1"
MIX_WT = Path(r"D:\wt\core-reflex-mix-improve")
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
NOWIN = 0x08000000


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


def wsl(script: str, timeout: float = 60.0) -> str:
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", script], capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    return (r.stdout or "").strip()


def sgame_sha(rt: str) -> dict:
    out = wsl(f"sha256sum {rt}/bin/sgame-native-exe {rt}/bin/daemonded")
    return {ln.split()[1].rsplit("/", 1)[1]: ln.split()[0] for ln in out.splitlines() if len(ln.split()) == 2}


def check_armed() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(spec_t)
    kept = list(sp["armed"]["R"]) + list(sp["armed"]["P"]) + list(sp["armed"]["RP"])
    assert len(kept) == 33 and len(set(kept)) == 33, kept
    rf_t = subprocess.run(["git", "-C", str(RF_WT), "show", f"{RF_COMMIT}:{RF_SPEC_REL}"], capture_output=True, check=True).stdout
    rb = (RF_WT / RF_SPEC_REL).read_bytes()
    if rb.replace(b"\r\n", b"\n") != rf_t.replace(b"\r\n", b"\n") or hashlib.sha256(rf_t).hexdigest() != RF_SPEC_SHA:
        raise SystemExit("refused: the refill spec differs from its pinned copy")
    rs = json.loads(rf_t)
    rf_ids = list(rs["refill_ids"])
    assert len(rf_ids) == 6 and rs["armed"] == sp["armed"], rf_ids
    armed = kept + rf_ids
    assert sorted(sum(rs["armed_refill"].values(), [])) == sorted(armed) and len(set(armed)) == 39
    byid = {c["id"]: c for c in rs["causes"]}
    assert all(byid[x]["class"] in ("R", "RP") for x in rf_ids)
    return {"kept": armed, "spec_sha256": RF_SPEC_SHA, "tag": f"{RF_COMMIT} (refill of {TAG})"}


def argval(argv, key):
    return argv[argv.index(key) + 1] if key in argv else None


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    mode = argv[argv.index("--mode") + 1]
    del argv[argv.index("--mode"):argv.index("--mode") + 2]
    assert mode in ("armed", "disarmed", "clean"), mode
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
    from core_reflex import run as R
    from core_reflex import games as G
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    import ufa.base as UB
    G.register_plan(GAME)
    info = check_armed()
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "spec_sha256": info["spec_sha256"], "freeze_tag": TAG, "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins,
           "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}
    base = P.GAMES[GAME]
    lc = dict(base["launch_config"])
    assert not set(ARM_KEYS) & set(lc) and "bug_obs" not in lc, lc
    if mode in ("armed", "disarmed"):
        home = HOMES[mode]
        wsl(f"mkdir -p {home}")
        add = {"rt": RF_RT, "home": home}
        bugs = None
        if mode == "armed":
            bugs = list(info["kept"])
            add["ufa_bugs"] = bugs
        lc.update(add)
        want_rt, want_home, want_sha = RF_RT, home, RF_SHA
        want_cvar = ",".join(bugs) if bugs else ","
    else:
        bugs = None
        want_rt, want_home, want_sha, want_cvar = CLEAN_RT, CLEAN_HOME, CLEAN_SHA, None
    P.GAMES[GAME] = {**base, "launch_config": lc}
    orig_check = L.check_launch_config

    def narrow(game, config, plan_config, *a, **k):
        for key in ARM_KEYS:
            assert config.get(key) == lc.get(key) and plan_config.get(key) == lc.get(key), (key, config.get(key), plan_config.get(key))
        assert not config.get("bug_obs")
        return orig_check(game, {k_: v for k_, v in config.items() if k_ not in ARM_KEYS},
                          {k_: v for k_, v in plan_config.items() if k_ not in ARM_KEYS}, *a, **k)
    L.check_launch_config = narrow
    rec.update(bugs=bugs, rt=want_rt, home=want_home, build_sha256=want_sha, cvar_ufa_bugs=want_cvar)
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    orig_start = UB.ProcessGroup.start

    def start_rec(self, argv_, *a, **k):          # records the arguments and hashes the served build; the call itself is unchanged
        av = [str(x) for x in argv_]
        dm = [x for x in av if x.endswith("/bin/daemonded")]
        if dm:
            hs = sgame_sha(want_rt)
            row = {"at": time.strftime("%F %T"), "mode": mode, "daemonded": dm[0], "libpath": argval(av, "-libpath"),
                   "homepath": argval(av, "-homepath"), "cvar_ufa_bugs": argval(av, "ufa_bugs") if "ufa_bugs" in av else None,
                   "thesis_seed": argval(av, "thesis_seed"), "hashes": hs, "log_path": str(k.get("log_path")), "want_rt": want_rt,
                   "want_home": want_home, "want_cvar": want_cvar}
            row["ok"] = bool(dm[0] == f"{want_rt}/bin/daemonded" and row["libpath"] == f"{want_rt}/bin" and row["homepath"] == want_home
                             and row["cvar_ufa_bugs"] == want_cvar and hs.get("sgame-native-exe") == want_sha
                             and hs.get("daemonded") == DAEMON_SHA)
            with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            if not row["ok"]:
                raise SystemExit(f"refused: the boot does not run what was asked: {row}")
        return orig_start(self, argv_, *a, **k)
    UB.ProcessGroup.start = start_rec
    orig_make = L.make_env
    first = {"done": False}

    def make_checked(game, aim_version, launch_seed, unit_dir, **kw):
        if not first["done"]:
            live = wsl("pgrep -a -x daemonded | head -5")
            if live:
                raise SystemExit(f"refused: a daemonded is already running (one game process at a time): {live}")
            first["done"] = True
        return orig_make(game, aim_version, launch_seed, unit_dir, **kw)
    L.make_env = make_checked
    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after = arm_pins()                      # refuses (SystemExit) on a mismatch, also when run.py exits by an exception
        rec["arm_module_sha256_lf_after_run"] = after
        rec["build_sha256_after_run"] = sgame_sha(want_rt).get("sgame-native-exe")
        rec["rc"] = rc
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins and rec["build_sha256_after_run"] == want_sha
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
