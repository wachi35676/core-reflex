r"""REFILL COPY (assaultcube, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_ac8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-assaultcube-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the
      refill commit f6d91ff643043216ca3f99ce9ccc2d007cfe9505 (TAG and TAG_COMMIT name that commit, SPEC_SHA its spec file bea12105707d5eee...;
      the spec file must equal its copy there);
  (2) the patched build is the refill build /mnt/d/fps-slr/bugs-2026-12/assaultcube/refill-2026-12-14/rf1p/bin/linux_64_client_ufa (sha256 5d64f82fdf80f0e4...,
      the refill spec's builds.patchedrf, asserted; the frozen builds.patched more5p fcd9d734 asserted unchanged); clean build unchanged;
  (3) check_spec: the armed list is the refill spec's R, then P, then RP lists (86 ids): each class list starts with the frozen 20 of
      tag bugs-assaultcube-freeze4 (asserted equal to the frozen spec in D:\wt\bugs-assaultcube; frozen causes, support and counted
      asserted unchanged) followed by the new AC-RF ids (R01..R12 in R, RP01..RP14 in RP); the original "60 armed, 20 per class" and
      builds.patched assertions are replaced by these; the counted check (57) is kept on the frozen part;
  (4) DRIVER_VERSION; ALLOWED narrowed to RL2 561406..561411 and RLP 561412..561417.
Original docstring follows.

EIGHT ARM check on assaultcube freeze4 (2026-12-10, D25, D27 and D73 of DECISIONS-LOG-2026-12-08.md): a port of mix_ac_run.py (the five
arm check of 2026-12-08 on freeze3, branch mix-assaultcube-2026-12-08) with three changes and nothing else:
  1. THE SET: tag bugs-assaultcube-freeze4 (3ab20bbf3) of D:\wt\bugs-assaultcube, spec ufa/adapters/assaultcube/bugs/armed_set_2026-12-08.json
     (key "armed": 60, R 20 P 20 RP 20, the same ids as freeze3; key "counted": 57), the build the runner registry names
     (D:\wt\core-reflex-runner, branch runner-f3 at af358cb, runner_f3/registry_f3.py, entry "assaultcube"): the patched client more5p,
     /mnt/d/fps-slr/bugs-2026-12/assaultcube/repair/more5p/bin/linux_64_client_ufa, sha256 fcd9d734... (the spec's builds.patched).
  2. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01),
     put on PYTHONPATH in place of this worktree (the batch does that); mixlab must resolve into that tree (asserted). Import set:
     mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8 (the order of that tree's tools/ai_run.py). The old extra imports of the
     five arm driver (variants, controls2, variants_bb, variants_improve) are NOT made: handoverwr_v3 and handover4_v3 are not run. The LF
     normalized sha256 of the eight mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after
     the import and after the run, and recorded in mix_run.json; a mismatch refuses.
  3. Allowed groups and the output root are this check's.
The play path is unchanged: the frozen CORE runner core_reflex.run.main of the archive D:\wt\core-verify-arch\assaultcube, r1c-prep's ufa,
the CORE lane (TCP 45140..45159, display 406), the narrowed launch check (only the two bug keys binary and ufa_bugs taken out after their
values are asserted), and the per launch arming proof from /proc (exe, environ, cmdline). bug_obs and claim_items are never set.

Original header of mix_ac_run.py follows.
Run ONE CORE arm on assaultcube for the mix check of 2026-12-08 on the freeze3 bug set (tag bugs-assaultcube-freeze3, 93ccd0807,
spec ufa/adapters/assaultcube/bugs/armed_set_2026-12-07.json, key "armed": 60 causes, R 20 P 20 RP 20; 57 are scored). --mode armed
(the 60 armed as frozen), disarmed (patched build more4p, nothing armed, proofs only) or clean (the exact CORE path). New file, ported from
drivers/mix_lq_run.py; nothing frozen is edited.

It is the frozen CORE runner itself (core_reflex.run.main of the archive D:\wt\core-verify-arch\assaultcube: same env, contract 1.4, layer
1.1, CoreMeter rows, its own shared launch gate call, CORE lane TCP 45140..45159 and display 406, the CORE work folder and home). The
game is played with r1c-prep's ufa, as CORE plays it. In memory only:
  * mixlab.arms_ext.install() and the mixlab variant modules add the mix arm names (handoverwr_v3, noisehandover_v3, handover4_v3);
  * armed and disarmed: the plan's launch config gets exactly the two keys the bug harness sets (bugs-work/more/live/ac_run.py):
    binary = the frozen patched build more4p (sha256 f910dffb..., checked before every launch) and, armed only, ufa_bugs = the 60 ids
    of the spec's "armed" key (read from the tag). launch_f.check_launch_config is called with those two keys taken out (after checking
    that they hold exactly these values), so EVERY other lock applies (config equal to the plan, adapter_fixes contract_1_4, the per
    launch log path, the forbidden key list). This is narrower than the bug harness, which replaces check_launch_config by a no op.
    bug_obs and claim_items are never added.
  * clean: the plan's own config, and the driver checks the clean binary hash c7acf662... before every launch.
  * L.make_env is wrapped, so EVERY launch (also a crash relaunch inside run.py) is checked after it starts: the game process's own
    /proc/<pid>/environ must carry UFA_BUGS equal to the 60 ids (armed) or no UFA_BUGS at all (disarmed, clean), and its
    /proc/<pid>/exe must resolve to the patched binary (armed, disarmed) or the clean binary (clean). The capabilities' obs keys are
    recorded. One row per launch in <arm>/arming.jsonl; a mismatch closes the launch and stops the run.
Only groups named for this work in SEED-LEDGER-CORE.md are allowed.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

GAME = "assaultcube"
ARCH = Path(r"D:\wt\core-verify-arch\assaultcube")
BUGS_WT = Path(r"D:\wt\bugs-assaultcube-refill")   # REFILL
FROZEN_WT = Path(r"D:\wt\bugs-assaultcube")
SPEC_REL = "ufa/adapters/assaultcube/bugs/armed_set-refill-2026-12-14.json"   # REFILL
FROZEN_SPEC_REL = "ufa/adapters/assaultcube/bugs/armed_set_2026-12-08.json"
TAG = "f6d91ff643043216ca3f99ce9ccc2d007cfe9505"   # REFILL: the refill commit
TAG_COMMIT = "f6d91ff643043216ca3f99ce9ccc2d007cfe9505"   # REFILL
SPEC_SHA = "bea12105707d5eee673ef865846cef494bc2c71fc3cfc2fcfd8dd65a984e58d7"   # REFILL
FROZEN_TAG = "bugs-assaultcube-freeze4"
FROZEN_COMMIT = "3ab20bbf373077e80aa9aae1efde6091d410a7aa"
FROZEN_SPEC_SHA = "49301c18f81e764147318325781ec8389e539be319316f47d925a9da46d97ea4"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\assaultcube\freeze4-8arms")
PATCHED_BIN = "/mnt/d/fps-slr/bugs-2026-12/assaultcube/refill-2026-12-14/rf1p/bin/linux_64_client_ufa"   # REFILL
PATCHED_SHA = "5d64f82fdf80f0e4f50f78fd2b8b6643e4f1a83b969b4bc2ed6fd3b827893829"   # REFILL
FROZEN_PATCHED_SHA = "fcd9d734ffb05a8bbca22679714bef81d710252492e6d8e2b345a059db670da3"
CLEAN_BIN = "/mnt/d/fps-slr/adapters/work/N0041/ac/bin_unix/linux_64_client_ufa"
CLEAN_SHA = "c7acf662a7ae0c8bf35164d9c1ce346e3cb02dc1184d5f21ffc7ad8b4b3a081e"
ARM_KEYS = ("binary", "ufa_bugs")
# named in SEED-LEDGER-CORE.md 2026-12-10 before any run: NEW DEV block A10 = 531432..531437 (launch 5314329) in the free development
# tier B+60000..B+60069 (B = 471400); proofs replay the SPENT unit 471408 e0..e2 (launch 4714089, block A8 of the five arm check, recorded
# there in dev-armed and clean-A8)
ALLOWED = [range(561406, 561418)]   # REFILL: RL2 561406..561411 and RLP 561412..561417 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(531432, 531438), range(471408, 471409)]
DRIVER_VERSION = "REFILL COPY of mix_ac8_rl_run (2026-12-15, assaultcube freeze4 + AC-RF refill build 5d64f82f)"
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


def wsl(script: str, timeout: float = 120.0) -> str:
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", script], capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    return (r.stdout or "").strip()


def check_spec() -> dict:
    b = (BUGS_WT / SPEC_REL).read_bytes()
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    assert hashlib.sha256(t).hexdigest() == SPEC_SHA
    if b.replace(b"\r\n", b"\n") != t.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {SPEC_REL} differs from its copy at the freeze tag")
    spec = json.loads(t)
    armed = list(spec["armed"]["R"]) + list(spec["armed"]["P"]) + list(spec["armed"]["RP"])
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    # REFILL: frozen 20 per class first (frozen tag in the frozen worktree), then the new AC-RF ids
    fc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert fc == FROZEN_COMMIT, fc
    ft = subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout
    assert hashlib.sha256(ft).hexdigest() == FROZEN_SPEC_SHA
    fz = json.loads(ft)
    fk = fz["armed"]
    assert all(len(fk[c]) == 20 for c in ("R", "P", "RP"))
    assert spec["causes"][:64] == fz["causes"] and spec["support"][:15] == fz["support"] and spec["counted"] == fz["counted"], "REFILL: frozen part changed"
    assert spec["armed_frozen"] == fk and spec["builds"]["patched"] == FROZEN_PATCHED_SHA == fz["builds"]["patched"]
    assert list(spec["armed"]["R"]) == list(fk["R"]) + ['AC-RF-R01', 'AC-RF-R02', 'AC-RF-R03', 'AC-RF-R04', 'AC-RF-R05', 'AC-RF-R06', 'AC-RF-R07', 'AC-RF-R08', 'AC-RF-R09', 'AC-RF-R10', 'AC-RF-R11', 'AC-RF-R12'] and list(spec["armed"]["P"]) == list(fk["P"]) and list(spec["armed"]["RP"]) == list(fk["RP"]) + ['AC-RF-RP01', 'AC-RF-RP02', 'AC-RF-RP03', 'AC-RF-RP04', 'AC-RF-RP05', 'AC-RF-RP06', 'AC-RF-RP07', 'AC-RF-RP08', 'AC-RF-RP09', 'AC-RF-RP10', 'AC-RF-RP11', 'AC-RF-RP12', 'AC-RF-RP13', 'AC-RF-RP14']
    assert len(armed) == len(set(armed)) == 86 and Counter(cls[x] for x in armed) == Counter({"R": 32, "P": 20, "RP": 34}), armed
    assert spec["builds"]["patchedrf"] == PATCHED_SHA
    counted = list(spec["counted"]["R"]) + list(spec["counted"]["P"]) + list(spec["counted"]["RP"])
    assert set(fk["R"] + fk["P"] + fk["RP"]) - set(counted) == {"AC-RP18", "AC-P17", "AC-R18"} and len(counted) == 57
    return {"armed": armed, "spec_sha256": hashlib.sha256(t).hexdigest(), "tag": TAG}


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
    from oq_trial import trialrun
    G.register_plan(GAME)
    info = check_spec()
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "spec_sha256": info["spec_sha256"], "freeze_tag": TAG, "refill": True,
           "driver_version": DRIVER_VERSION, "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins,
           "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}
    want_bugs = ",".join(info["armed"]) if mode == "armed" else ""
    if mode in ("armed", "disarmed"):
        base = P.GAMES[GAME]
        lc = {**base["launch_config"], "binary": PATCHED_BIN}
        if mode == "armed":
            lc["ufa_bugs"] = list(info["armed"])
        assert "bug_obs" not in lc and "claim_items" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig_check = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            assert config.get("binary") == PATCHED_BIN, config.get("binary")
            assert list(config.get("ufa_bugs") or []) == (list(info["armed"]) if mode == "armed" else []), config.get("ufa_bugs")
            assert not config.get("bug_obs") and not config.get("claim_items")
            return orig_check(game, {k_: v for k_, v in config.items() if k_ not in ARM_KEYS},
                              {k_: v for k_, v in plan_config.items() if k_ not in ARM_KEYS}, *a, **k)
        L.check_launch_config = narrow
        rec.update(bugs=info["armed"] if mode == "armed" else [], binary=PATCHED_BIN, binary_sha256=PATCHED_SHA)
        want_bin, want_sha = PATCHED_BIN, PATCHED_SHA
    else:
        rec.update(bugs=None, binary=CLEAN_BIN, binary_sha256=CLEAN_SHA)
        want_bin, want_sha = CLEAN_BIN, CLEAN_SHA
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    orig_make = L.make_env

    def make_checked(game, aim_version, launch_seed, unit_dir, **kw):
        sha = wsl(f"sha256sum {want_bin}").split()[0]
        if sha != want_sha:
            raise SystemExit(f"refused: {want_bin} is {sha}, not {want_sha}")
        e, lrec = orig_make(game, aim_version, launch_seed, unit_dir, **kw)
        pid = trialrun.linux_pid(e)
        cmd = wsl(f"tr '\\0' ' ' < /proc/{pid}/cmdline 2>/dev/null") if pid else ""
        envb = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^UFA_BUGS=' || echo UFA_BUGS-unset") if pid else ""
        caps = e.capabilities()
        obs_keys = sorted((caps.get("obs") or {}).keys()) if isinstance(caps.get("obs"), dict) else None
        got_bugs = envb[len("UFA_BUGS="):] if envb.startswith("UFA_BUGS=") else None
        bugs_ok = (got_bugs == want_bugs) if want_bugs else (envb == "UFA_BUGS-unset")
        exe = wsl(f"readlink -f /proc/{pid}/exe 2>/dev/null") if pid else ""      # the clean CORE launch names its binary relative to the work folder
        bin_ok = bool(exe) and exe == wsl(f"readlink -f {want_bin}")
        row = {"at": time.strftime("%F %T"), "mode": mode, "launch_seed": launch_seed, "linux_pid": pid, "cmdline": cmd, "exe": exe,
               "binary_ok": bin_ok, "binary_sha256_checked": sha, "ufa_bugs_in_process_env": envb[:60] + ("..." if len(envb) > 60 else ""),
               "ufa_bugs_n": len(got_bugs.split(",")) if got_bugs else 0, "ufa_bugs_ok": bugs_ok, "caps_obs_keys": obs_keys,
               "caps_items_claim": caps.get("items_claim_r20261124") if isinstance(caps, dict) else None,
               "server_log": lrec.get("server_log")}
        row["ok"] = bool(bin_ok and bugs_ok and sha == want_sha)
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row, default=str) + "\n")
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
