r"""REFILL COPY (red_eclipse, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_re8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-red_eclipse-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the
      refill commit ca035cec3fcf9cc1de8d79ff555335d36c9e00fd (TAG and TAG_COMMIT name that commit; the spec file must equal its copy there);
  (2) the patched build is the refill build /mnt/d/fps-slr/bugs-2026-12/red_eclipse/refill-2026-12-14/patchedrf/game (sha256 2aeacfcc6d121bf5..., the refill
      spec's builds.patchedrf, asserted; the frozen builds.patched20 entry asserted unchanged); clean build unchanged (c14 f96375ca);
  (3) check_armed: the armed list is the refill spec's R, then P, then RP lists (47 ids): each class list starts with the frozen 11 of
      tag bugs-red_eclipse-freeze7 (asserted equal to the frozen spec in the frozen worktree, frozen causes, support and final
      asserted unchanged) followed by the new RE-RF ids (R01..R07 in R, RP01..RP07 in RP); the original "33 ids, 11 per class"
      assertion is replaced by these;
  (4) DRIVER_VERSION; ALLOWED narrowed to RL2 560706..560711 and RLP 560712..560717.
Original docstring follows.

EIGHT ARM check on red_eclipse freeze7 (2026-12-10, D25, D27 and D73 of DECISIONS-LOG-2026-12-08.md): a port of mix_re7_run.py (the
five arm check of 2026-12-08 on freeze7, branch mix-red_eclipse-2026-12-08) with three changes and nothing else in play:
  1. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01),
     put on PYTHONPATH in place of this worktree (the batch does that); mixlab must resolve into that tree (asserted). Import set:
     mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8 (the order of that tree's tools/ai_run.py). The old extra imports of the
     five arm driver (variants, controls2, variants_bb, variants_re, variants_re2, variants_re3, variants_improve) are NOT made:
     handoverwr_v3 and handover4_v3 are not run. The LF normalized sha256 of the eight mixlab files is checked against
     ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after the import and after the run, and recorded in mix_run.json;
     a mismatch refuses.
  2. --mode armed|disarmed|clean in place of the flags --armed / --patched-disarmed (same meaning; --disarm is dropped). Before every
     launch the asked binary is hashed (patched20 7ce50f1b for armed and disarmed, clean c14 f96375ca for clean); the process cmdline is
     recorded beside the arming row.
  3. Allowed groups and the output root are this check's.
The play path is unchanged: the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\red_eclipse, r1c-prep's ufa,
the CORE lane (TCP 44980..45000, display 399), the narrowed launch check (only ufa_bugs taken out of check_launch_config after its value
is asserted; game_dir compared with the plan entry), c14.check_launch skipping only its "bug guard list must be empty" refusal (the
runner registry's c14_allow_bugs hook does the same), and the per launch arming proof from /proc (the adapter exports UFA_BUGS EMPTY on
a clean launch, the five arm check's 03:42 amendment: clean and disarmed need an empty or unset list). bug_obs and claim_items are never set.

Original header of mix_re7_run.py (kept in that file on branch mix-red_eclipse-2026-12-08) describes the archive path and why the bug
worker's live driver is not used; the runner F3 registry plays red_eclipse on the same archive path (RUNNER-F3-2026-12-08.md, table row
red_eclipse: "archive").
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

GAME = "red_eclipse"
ARCH = Path(r"D:\wt\core-verify-arch\red_eclipse")
BUGS_WT = Path(r"D:\wt\bugs-red_eclipse-refill")   # REFILL
FROZEN_WT = Path(r"D:\wt\bugs-red_eclipse")
SPEC_REL = "ufa/adapters/red_eclipse/bugs/armed_set-refill-2026-12-14.json"   # REFILL
FROZEN_SPEC_REL = "ufa/adapters/red_eclipse/bugs/armed_set-2026-12-07-final7.json"
TAG = "ca035cec3fcf9cc1de8d79ff555335d36c9e00fd"   # REFILL: the refill commit
TAG_COMMIT = "ca035cec3fcf9cc1de8d79ff555335d36c9e00fd"   # REFILL
FROZEN_TAG = "bugs-red_eclipse-freeze7"
FROZEN_COMMIT = "b9127040e6ed5c3d3e1764814a17ed696e9c3269"
CLEAN_DIR = "/mnt/d/wt/c14-build/red_eclipse/c14/game"
CLEAN_SHA = "f96375cafad1432c2814826f62b14830978204a7109f7592b8e46d42d086155d"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PATCHED_SHA = _TAGSPEC["builds"]["patchedrf"]["sha256"]   # REFILL
PATCHED_DIR = _TAGSPEC["builds"]["patchedrf"]["game_dir"]   # REFILL
assert PATCHED_SHA == "2aeacfcc6d121bf5b9bc189df135776aa6c8d35a6e08165e6671adad7ac07086" and PATCHED_DIR == "/mnt/d/fps-slr/bugs-2026-12/red_eclipse/refill-2026-12-14/patchedrf/game", (PATCHED_SHA, PATCHED_DIR)   # REFILL
assert _TAGSPEC["builds"]["patched20"]["sha256"] == "7ce50f1b5cb1bf4707b96ef48621a1288c81bd0b17ec782fef23f1374f428c1f"
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\red_eclipse\freeze7-8arms")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md 2026-12-10 before any run: NEW DEV block R8E = 530752..530757 (launch 5307529) in the free development tier
# B+60000..B+60069 (B = 470700); proofs replay the SPENT unit 530746 e0..e2 (launch 5307469, block R7M of the five arm check)
ALLOWED = [range(560706, 560718)]   # REFILL: RL2 560706..560711 and RLP 560712..560717 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(530752, 530758), range(530746, 530747)]
DRIVER_VERSION = "REFILL COPY of mix_re8_rl_run (2026-12-15, red_eclipse freeze7 + RE-RF refill build 2aeacfcc)"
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


def wsl(script: str, timeout: float = 120.0) -> str:
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", script], capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    return (r.stdout or "").strip()


def check_armed() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    ck = spec["armed"]
    kept = list(ck["R"] + ck["P"] + ck["RP"])              # REFILL: R, then P, then RP; frozen 11 first in each, then the new ids
    fc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert fc == FROZEN_COMMIT, fc
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    fk = fz["armed"]
    assert all(len(fk[c]) == 11 for c in ("R", "P", "RP")) and {c: list(v) for c, v in fz["final"]["kept"].items()} == {c: list(fk[c]) for c in ("R", "P", "RP")}
    assert spec["causes"][:50] == fz["causes"] and spec["support"][:11] == fz["support"] and spec["final"] == fz["final"], "REFILL: frozen part changed"
    assert spec["armed_frozen"] == fk and spec["builds"]["patched20"] == fz["builds"]["patched20"]
    assert list(ck["R"]) == list(fk["R"]) + ['RE-RF-R01', 'RE-RF-R02', 'RE-RF-R03', 'RE-RF-R04', 'RE-RF-R05', 'RE-RF-R06', 'RE-RF-R07'] and list(ck["P"]) == list(fk["P"]) and list(ck["RP"]) == list(fk["RP"]) + ['RE-RF-RP01', 'RE-RF-RP02', 'RE-RF-RP03', 'RE-RF-RP04', 'RE-RF-RP05', 'RE-RF-RP06', 'RE-RF-RP07'], ck
    assert len(kept) == 47 and len(set(kept)) == 47
    assert spec["builds"]["patchedrf"]["sha256"] == PATCHED_SHA
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG}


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
    from core_reflex import games as G
    from core_reflex import run as R
    from oq_trial import trialrun
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from ufa.adapters.red_eclipse import c14 as C14
    G.register_plan(GAME)
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}

    # ---- the shared launch gate in place of the archive's own memory floor (scheduling only)
    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800):
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-red_eclipse-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice
    want_bugs: list[str] = []
    info = check_armed()
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG, refill=True)
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        base = P.GAMES[GAME]
        lc = {**base["launch_config"], "game_dir": PATCHED_DIR, "ufa_bugs": want_bugs}
        assert "bug_obs" not in lc and "claim_items" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            assert config.get("ufa_bugs") == P.GAMES[GAME]["launch_config"]["ufa_bugs"]
            assert config.get("game_dir") == PATCHED_DIR
            assert not config.get("bug_obs") and not config.get("claim_items")
            return orig(game, {k_: v for k_, v in config.items() if k_ != "ufa_bugs"},
                        {k_: v for k_, v in plan_config.items() if k_ != "ufa_bugs"}, *a, **k)
        L.check_launch_config = narrow
        orig_c14 = C14.check_launch

        def check_launch_bugs_allowed(config, merged):
            m = dict(merged)
            m["ufa_bugs"] = []          # the ONE refusal skipped: the empty bug list. The shared tree refusal stays.
            return orig_c14(config, m)
        C14.check_launch = check_launch_bugs_allowed
        rec.update(bugs=want_bugs, build_sha256=PATCHED_SHA, game_dir=PATCHED_DIR)
        want_dir, want_exe = PATCHED_DIR, PATCHED_SHA
    else:
        assert "ufa_bugs" not in P.GAMES[GAME]["launch_config"] or not P.GAMES[GAME]["launch_config"]["ufa_bugs"]
        rec.update(bugs=[], game_dir=CLEAN_DIR, build_sha256=CLEAN_SHA)
        want_dir, want_exe = CLEAN_DIR, CLEAN_SHA

    # ---- per launch proof that the game process got what was asked
    orig_make = L.make_env

    def make_env_checked(*a, **k):
        sha = (wsl(f"sha256sum {want_dir}/bin/redeclipse_ufa").split() or [None])[0]
        if sha != want_exe:
            raise SystemExit(f"refused: {want_dir}/bin/redeclipse_ufa is {sha}, not {want_exe}")
        env, lrec = orig_make(*a, **k)
        pid = trialrun.linux_pid(env)
        row = {"at": time.strftime("%F %T"), "mode": mode, "n": lrec.get("n"), "linux_pid": pid, "binary_sha256_checked": sha}
        if pid:
            envs = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ | grep -E '^UFA_BUGS=' || true")
            exe = (wsl(f"sha256sum /proc/{pid}/exe | cut -d' ' -f1") or "").strip()
            got = envs.split("=", 1)[1] if envs.startswith("UFA_BUGS=") else ""
            got_l = [x for x in got.split(",") if x]
            exe_path = wsl(f"readlink -f /proc/{pid}/exe")
            cmd = wsl(f"tr '\\0' ' ' < /proc/{pid}/cmdline 2>/dev/null")
            unset = not envs.startswith("UFA_BUGS=")
            row.update(ufa_bugs_seen=got_l, ufa_bugs_n=len(got_l), ufa_bugs_unset=unset, exe_sha256=exe, exe_path=exe_path,
                       cmdline=cmd[:400], want_bugs_n=len(want_bugs), want_exe=want_exe,
                       ok=(got_l == want_bugs and exe == want_exe and sha == want_exe))   # clean and disarmed: UFA_BUGS empty or unset
        else:
            row.update(ok=False, why="no linux pid")
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if not row["ok"]:
            try:
                L.close_launch(env, lrec)
            finally:
                raise SystemExit(f"refused: the game process does not run what was asked: {row}")
        return env, lrec
    L.make_env = make_env_checked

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
