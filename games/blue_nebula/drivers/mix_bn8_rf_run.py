r"""REFILL COPY (blue_nebula, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_bn8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-blue_nebula-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the
      refill commit 4dd011a1024f9e8165f34749fa4c926b32f4d6b7 (TAG names that commit; the spec file must equal its copy there);
  (2) the patched build is the refill build /root/ufa-bugs/blue_nebula/patchedrf/bin/blue-nebula_ufa (sha256 9f0f9257c8b76209..., the refill spec's
      builds.patchedrf, asserted); clean build unchanged (CORE clean pin 405ec976, asserted);
  (3) check_spec: the armed list is the refill spec's 56 ids = the 45 frozen armed ids of tag bugs-blue_nebula-freeze2 (asserted equal
      to the frozen spec and FINAL-SET record, frozen causes asserted unchanged) followed by the 11 new BN7-RF ids; the original
      "45 ids, 15 per class" and patched7 assertions are replaced by these;
  (4) DRIVER_VERSION; ALLOWED narrowed to RL2 562206..562211 and RLP 562212..562217.
Original docstring follows.

EIGHT ARM check on blue_nebula freeze2 (2026-12-10, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): copy of mix_bn_run.py
(the five arm check of 2026-12-08 on freeze2, branch mix-blue_nebula-2026-12-08) with these changes and nothing else in play:
  1. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01),
     put on PYTHONPATH in place of this worktree (the batch does that); mixlab must resolve into that tree (asserted). Import set exactly that
     tree's tools/ai_run.py: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8. The old extra imports (variants, controls2,
     variants_bb, variants_re, variants_is, controls_is, controls_is2, variants_improve) are NOT made: handoverwr_v3 and handover4_v3 are not
     run. The LF normalized sha256 of the eight mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the
     import, after the import and after the run, and recorded in mix_run.json; a mismatch refuses.
  2. The freeze tag is checked by commit (305952dc5...); the process cmdline is recorded beside each arming row.
  3. Allowed groups and the output root are this check's.
The play path is unchanged (see the original header below): the frozen archive CORE runner, r1c-prep's ufa, the CORE lane, the two
narrowed refusals on armed launches, and the per launch arming proof from /proc.

Original header of mix_bn_run.py follows.
Run ONE CORE arm on blue_nebula for the mix check of 2026-12-08 on the freeze2 bug set (tag bugs-blue_nebula-freeze2, 305952dc5, spec
ufa/adapters/blue_nebula/bugs/armed_set_2026-12-07.json, 58 designed causes, key "armed" = 45: R 15, P 15, RP 15; record
FINAL-SET-2026-12-07.json): --mode armed (the 45 armed on the patched build patched7), disarmed (patched7, nothing armed, proofs only)
or clean (the exact CORE path). New file, ported from drivers/mix_rind_run.py; nothing frozen is edited.

It is the frozen CORE runner itself (core_reflex.run.main of the archive D:\wt\core-verify-arch\blue_nebula: same env, contract 1.4, layer
1.1, aim helper, adapter ufa.adapters.blue_nebula.adapter with contract_1_4, per launch home, CoreMeter rows, its own shared launch gate
call, its own clean pin check H496 of the CORE binary path). The game is played with r1c-prep's ufa, as CORE plays it. In memory only:
  * mixlab.arms_ext.install() and the mixlab variant modules add the mix arm names (handoverwr_v3, noisehandover_v3, and the exploratory
    handover4_v3 of mixlab/variants_improve.py, branch mix-improve-2026-12-07);
  * armed and disarmed: the plan's launch_config key "binary" (already in the plan, not a refused key) is set to the patched build
    /root/ufa-bugs/blue_nebula/patched7/bin/blue-nebula_ufa (sha256 6d995bbf..., the spec's builds.patched7). Disarmed changes nothing else.
  * armed only: the plan's launch_config gets "ufa_bugs" = the 45 armed ids in spec order. Two checks refuse that key and are narrowed IN
    THIS PROCESS ONLY: (1) ufa.r1f.launch_f.check_launch_config is called with "ufa_bugs" taken out of both sides after asserting its value,
    so every other lock applies; (2) the adapter's contract_1_4 check (ufa.adapters.blue_nebula.c14.check_launch) reads a copy of the merged
    config with the bug list blanked, exactly as the bug worker's harness does it (bugs-work/bn_run.wrap_check_launch); its binary and
    home_dir refusals stay in force. bug_obs is never added.
  * L.make_env is wrapped so EVERY launch (also a crash relaunch inside run.py) is checked before it plays:
      - before the launch: the binary to be served is hashed in WSL and must equal patched7 (armed, disarmed) or the CORE clean pin 405ec976
        (clean), and no blue nebula process may be running (one game process at a time; read from /proc/*/exe, not from command lines).
      - after the launch reset: sha256 of the game's /proc/<pid>/exe must equal that binary's hash (the game starts under setarch, so the
        hash is compared, not the path) and /proc/<pid>/environ must carry UFA_BUGS equal to the comma list of the 45 (armed) or no
        UFA_BUGS at all (disarmed, clean).
    One row per launch in <arm>/arming.jsonl; a mismatch closes the launch and stops the run. NOTE: run.py's arm.json says
    "build_check": "clean (H496)" for every mode, because H496 hashes the plan's clean pin path only, never the served binary; for this
    check the arming rows govern.
Only groups named for this work in SEED-LEDGER-CORE.md are allowed.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

GAME = "blue_nebula"
ARCH = Path(r"D:\wt\core-verify-arch\blue_nebula")
BUGS_WT = Path(r"D:\wt\bugs-blue_nebula-refill")   # REFILL
SPEC_REL = "ufa/adapters/blue_nebula/bugs/armed_set-refill-2026-12-14.json"   # REFILL
LIST_REL = "ufa/adapters/blue_nebula/bugs/FINAL-SET-2026-12-07.json"
TAG = "4dd011a1024f9e8165f34749fa4c926b32f4d6b7"   # REFILL: the refill commit
FROZEN_WT = Path(r"D:\wt\bugs-blue_nebula")
FROZEN_TAG = "bugs-blue_nebula-freeze2"
FROZEN_SPEC_REL = "ufa/adapters/blue_nebula/bugs/armed_set_2026-12-07.json"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\blue_nebula\8arms-2026-12-10")
PATCHED_BIN = "/root/ufa-bugs/blue_nebula/patchedrf/bin/blue-nebula_ufa"   # REFILL
PATCHED_SHA = "9f0f9257c8b762099d53dc60330127510358bf9388fdb66872165273f03d8b4f"   # REFILL
FROZEN_PATCHED_SHA = "6d995bbf4ef6b22be515facce2ee04e45647d73347686a6a9402a91082698c24"
CLEAN_BIN = "/root/ufa-c14/blue_nebula/c14/bin/blue-nebula_ufa"
CLEAN_SHA = "405ec9760bc2daef929e590353b0778cfd17cc81e48870b2ee85729a950fbfcc"
TAG_COMMIT = "4dd011a1024f9e8165f34749fa4c926b32f4d6b7"   # REFILL
FROZEN_COMMIT = "305952dc50793e568765e9f72ccf923eb451ab0c"
# named in SEED-LEDGER-CORE.md 2026-12-10 before any run: NEW DEV block B8 = 532200..532205 (launch 5322009) in the free development tier
# B+60000..B+60069 (B = 472200); proofs replay the SPENT unit 502224 e0..e2 only (launch 5022249, block N of the five arm check)
ALLOWED = [range(562206, 562218)]   # REFILL: RL2 562206..562211 and RLP 562212..562217 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(532200, 532206), range(502224, 502225)]
DRIVER_VERSION = "REFILL COPY of mix_bn8_rl_run (2026-12-15, blue_nebula BN7 + BN7-RF refill build 9f0f9257)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-improve")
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
}


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


NOWIN = 0x08000000
FIND_GAME = ("for p in /proc/[0-9]*; do e=$(readlink $p/exe 2>/dev/null); case \"$e\" in *blue-nebula*) echo \"${p#/proc/} $e\";; esac; done")


def wsl(script: str, timeout: float = 120.0) -> str:
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", script], capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    return (r.stdout or "").replace("\x00", "").strip()


def git_show(rel: str) -> bytes:
    return subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{rel}"], capture_output=True, check=True).stdout


def check_spec() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    t = git_show(SPEC_REL)
    b = (BUGS_WT / SPEC_REL).read_bytes()
    if b.replace(b"\r\n", b"\n") != t.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {SPEC_REL} differs from its copy at the freeze tag")
    spec = json.loads(t)
    fl = json.loads(git_show(LIST_REL))
    # REFILL: the frozen record and spec at the freeze tag; the refill spec = frozen causes unchanged + 11 new, armed = frozen 45 + 11
    fc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert fc == FROZEN_COMMIT, fc
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert fl["tag"] == FROZEN_TAG and fl["N"] == 45 and fl["builds"]["patched7"] == FROZEN_PATCHED_SHA
    assert spec["builds"]["patchedrf"] == PATCHED_SHA and spec["builds"]["patched7"] == FROZEN_PATCHED_SHA
    assert spec["builds"]["clean_pin"] == CLEAN_SHA
    armed = list(spec["refill"]["armed_order"])
    f45 = [b for k in ("R", "P", "RP") for b in fl["armed"][k]]
    assert f45 == [b for k in ("R", "P", "RP") for b in fz["armed"][k]], "frozen spec armed differs from the final set record"
    assert armed[:45] == f45 and armed[45:] == ['BN7-RF-P01', 'BN7-RF-P02', 'BN7-RF-P03', 'BN7-RF-P04', 'BN7-RF-RP01', 'BN7-RF-RP02', 'BN7-RF-RP03', 'BN7-RF-RP04', 'BN7-RF-RP05', 'BN7-RF-RP06', 'BN7-RF-RP07'], armed
    assert sorted(armed) == sorted(b for k in ("R", "P", "RP") for b in spec["armed"][k]) and len(set(armed)) == 56
    assert spec["causes"][:58] == fz["causes"], "frozen causes changed"
    ids = {c["id"] for c in spec["causes"]}
    assert set(armed) <= ids, set(armed) - ids
    assert spec["launch"]["bugs_key"] == "ufa_bugs"
    return {"armed": armed, "spec_sha256": hashlib.sha256(t).hexdigest(), "list_sha256": hashlib.sha256(git_show(LIST_REL)).hexdigest()}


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
    from core_reflex import run as R
    from core_reflex import games as G
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from oq_trial import trialrun
    G.register_plan(GAME)
    info = check_spec()
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "spec_sha256": info["spec_sha256"],
           "final_set_sha256": info["list_sha256"], "freeze_tag": TAG, "refill": True, "freeze_commit": TAG_COMMIT, "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins1, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
           "arm_modules_loaded": sorted(m for m in sys.modules if m.startswith("mixlab"))}
    base = P.GAMES[GAME]
    assert base["launch_config"]["binary"] == CLEAN_BIN and "ufa_bugs" not in base["launch_config"]
    if mode in ("armed", "disarmed"):
        bugs = list(info["armed"]) if mode == "armed" else []
        lc = {**base["launch_config"], "binary": PATCHED_BIN}
        if bugs:
            lc["ufa_bugs"] = bugs
        assert "bug_obs" not in lc and "claim_items" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc}
        if bugs:
            orig_check = L.check_launch_config

            def narrow(game, config, plan_config, *a, **k):
                assert config.get("ufa_bugs") == bugs and plan_config.get("ufa_bugs") == bugs, config.get("ufa_bugs")
                assert not config.get("bug_obs")
                return orig_check(game, {k_: v for k_, v in config.items() if k_ != "ufa_bugs"},
                                  {k_: v for k_, v in plan_config.items() if k_ != "ufa_bugs"}, *a, **k)
            L.check_launch_config = narrow
            from ufa.adapters.blue_nebula import c14
            orig_c14 = c14.check_launch

            def c14_check(config, merged):          # the bug worker's bn_run.wrap_check_launch: only the bug list refusal is dropped
                m = dict(merged)
                assert list(m.get("ufa_bugs") or []) == bugs, m.get("ufa_bugs")
                m["ufa_bugs"] = []
                return orig_c14(config, m)
            c14.check_launch = c14_check
        want_bin, want_sha, want_env = PATCHED_BIN, PATCHED_SHA, (",".join(bugs) if bugs else None)
        rec.update(bugs=bugs, binary=PATCHED_BIN)
    else:
        bugs = None
        want_bin, want_sha, want_env = CLEAN_BIN, CLEAN_SHA, None
        rec.update(bugs=None, binary=CLEAN_BIN)
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    orig_make = L.make_env

    def make_checked(game, aim_version, launch_seed, unit_dir, **kw):
        hs = (wsl(f"sha256sum {want_bin}").split() or [None])[0]
        if hs != want_sha:
            raise SystemExit(f"refused: binary {want_bin} hashes {hs}, not {want_sha}")
        live = wsl(FIND_GAME)
        if live:
            raise SystemExit(f"refused: a blue nebula process is already running (one game process at a time): {live}")
        e, lrec = orig_make(game, aim_version, launch_seed, unit_dir, **kw)
        pid = trialrun.linux_pid(e)
        exe_sha = (wsl(f"sha256sum /proc/{pid}/exe 2>/dev/null").split() or [None])[0] if pid else None
        exe = wsl(f"readlink /proc/{pid}/exe 2>/dev/null") if pid else ""
        cmd = wsl(f"tr '\\0' ' ' < /proc/{pid}/cmdline 2>/dev/null") if pid else ""
        envl = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^UFA_BUGS=' || echo UFA_BUGS-unset") if pid else ""
        exe_ok = exe_sha == want_sha
        env_ok = (envl == "UFA_BUGS-unset") if want_env is None else (envl == f"UFA_BUGS={want_env}")
        row = {"at": time.strftime("%F %T"), "mode": mode, "launch_seed": launch_seed, "linux_pid": pid, "exe": exe, "exe_sha256": exe_sha,
               "binary_sha256": hs, "exe_ok": exe_ok, "ufa_bugs_env": envl, "env_ok": env_ok, "want_bugs": bugs,
               "cmdline": cmd[:400], "home_dir": lrec.get("home_dir"), "server_log": str(lrec.get("server_log"))}
        row["ok"] = bool(exe_ok and env_ok and hs == want_sha and pid)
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
        assert after == pins1
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
