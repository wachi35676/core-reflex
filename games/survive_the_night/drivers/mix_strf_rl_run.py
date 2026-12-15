r"""REFILL COPY (survive_the_night, 2026-12-14 brief + addendum LEAD3, written 2026-12-15) of mix_st8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-survive_the_night-refill, SPEC_REL = armed_set-refill-2026-12-14.json, TAG and TAG_COMMIT = the refill build
      commit 0705017e47efab21e08de82c3c068adc74a4e985 (the spec file must equal its copy there, as before);
  (2) PATCHED_ROOT / PATCHED_SHA = the refill build D:\fps-slr\bugs-2026-12\survive_the_night\refill-2026-12-14\patched (tree e51a50d7..., build9 server/game.js plus the 28 STN-RF
      blocks, every other file byte equal to build9); clean build unchanged (CORE path R26731\src);
  (3) check_spec: the armed list (UFA_BUGS order) is the 42 frozen armed ids in the frozen order (R, P, RP lists of the frozen spec at
      tag bugs-survive_the_night-freeze7, asserted equal) followed by the 28 new ids STN-RF-P01..P16, STN-RF-RP01..RP12 (the refill
      spec's refill.new_ids, asserted); the 46 frozen causes of the refill spec must equal the frozen spec's causes;
  (4) ALLOWED narrowed to RL2 563006..563011 and RLP 563012..563017; DRIVER_VERSION;
  (5) the ORIGINAL drivers folder is put on sys.path after this folder (for peb_env, the arming reader), since this copy lives elsewhere.
The per launch arming proof is unchanged (UFA_BUGS must equal the asked list in order). Original docstring follows.

EIGHT ARM check on survive_the_night freeze7 (2026-12-10, D25, D27, D86, D87 of DECISIONS-LOG-2026-12-08.md): a port of the
five arm check's mix_stn_run.py (branch mix-survive_the_night-2026-12-07, freeze6) with the changes the red_eclipse eight arm driver
(mix_re8_run.py) made, and the freeze7 set:
  1. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01),
     put on PYTHONPATH in place of this worktree (the batch does that); mixlab must resolve into that tree (asserted). Import set:
     mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8. The five arm driver's extra imports (variants, controls2, variants_bb,
     variants_re, variants_is, controls_is, controls_is2) are NOT made (handoverwr_v3 is not run). The LF normalized sha256 of the eight
     mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after the import and after the run,
     and recorded in mix_run.json; a mismatch refuses.
  2. --mode armed|disarmed|clean. armed and disarmed serve the bug worker's build9 patched tree DIRECTLY (as the runner registry
     does; no copy of game data), whose tree sha256 05541526 is read from the spec AT THE TAG and checked before every launch; armed
     sets ufa_bugs = the 42 armed ids in spec order (R, P, RP), disarmed sets ufa_bugs = [] (the server then has NO UFA_BUGS, registry
     "disarmed": "absent"). clean adds nothing at all (the exact CORE path, the adapter's own work copy R26731\src).
  3. The freeze7 set: tag bugs-survive_the_night-freeze7 (61fbe8cd0), spec armed_set-2026-12-08-frozen7.json (42 armed, R 14 P 14 RP 14);
     the spec file in the bug worktree must equal its copy at the tag.
  4. Allowed groups and the output root are this check's.
The play path is unchanged from the five arm check: the frozen CORE runner core_reflex.run.main of the archive
D:\wt\core-verify-arch\survive_the_night (env, contract 1.4, layer 1.1, CoreMeter rows, in episode restart on death, its own shared
launch gate call, its own clean file hash check), r1c-prep's ufa (asserted), launch_f.check_launch_config called with ONLY work_root and
ufa_bugs taken out after their values are asserted (every other lock applies), bug_obs never set (asserted false on every launch).
ARMING PROOF per launch (peb_env, the five arm check's reader): the node server's own command line and environment block; UFA_BUGS must
equal the asked list in order (armed) or be ABSENT (disarmed, clean); --work must name the asked tree; no other UFA_BUG* variable.
One row per launch in <arm>/arming.jsonl; a mismatch stops the run. Only groups named for this work in SEED-LEDGER-CORE.md are allowed.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

GAME = "survive_the_night"
ARCH = Path(r"D:\wt\core-verify-arch\survive_the_night")
BUGS_WT = Path(r"D:\wt\bugs-survive_the_night-refill")   # REFILL
SPEC_REL = "ufa/adapters/survive_the_night/bugs/armed_set-refill-2026-12-14.json"   # REFILL
TAG = "0705017e47efab21e08de82c3c068adc74a4e985"   # REFILL: the refill build commit
TAG_COMMIT = "0705017e47efab21e08de82c3c068adc74a4e985"
FROZEN_WT = Path(r"D:\wt\bugs-survive_the_night")
FROZEN_TAG = "bugs-survive_the_night-freeze7"
FROZEN_SPEC_REL = "ufa/adapters/survive_the_night/bugs/armed_set-2026-12-08-frozen7.json"
SPEC_SHA = "f6a4a648cce8279c46bffc7c2cba861f9a0f7d9a0688858a822f83cc1e2d5d70"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\survive_the_night\8arms-2026-12-10")
PATCHED_ROOT = Path(r"D:\fps-slr\bugs-2026-12\survive_the_night\refill-2026-12-14\patched")   # REFILL build
PATCHED_SHA = "e51a50d7ad9ecd5124606357726d3d5b8c3a057e64c9bf1e2b6ded92f7c22483"
CLEAN_WORK = Path(r"D:\fps-slr\adapters\work\R26731\src")
ARM_KEYS = ("work_root", "ufa_bugs")
# named in SEED-LEDGER-CORE.md 2026-12-10 before any run: NEW DEV block S8 = 533046..533051 (launch 5330469) in the free development
# tier B+60000..B+60069 (B = 473000); proofs replay SPENT units only: 533020 e0..e2 (launch 5330209, the bug worker's final set test) and
# 473032 e0..e2 (launch 4730329, block L1 of the five arm check)
ALLOWED = [range(563006, 563018)]   # REFILL: RL2 563006..563011 and RLP 563012..563017 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(533046, 533052), range(533020, 533021), range(473032, 473033)]
DRIVER_VERSION = "REFILL COPY of mix_st8_rl_run (2026-12-15, freeze7 + STN-RF refill build e51a50d7)"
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
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, r"D:\wt\core-reflex-mix-survive_the_night-8arms\drivers")   # REFILL: peb_env from the original folder


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


def tree(p: Path) -> str:
    from ufa.c14_pilot import tree_hash
    return tree_hash(Path(p)).get("sha256")


def check_spec() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    b = (BUGS_WT / SPEC_REL).read_bytes()
    t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if b.replace(b"\r\n", b"\n") != t.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {SPEC_REL} differs from its copy at the freeze tag")
    spec = json.loads(t)
    # REFILL: the 42 frozen armed ids in the frozen order, then the 28 new ids
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    fkept = [x for k in ("R", "P", "RP") for x in fz["armed"][k]]
    assert len(fkept) == 42 == len(set(fkept)), fkept
    newids = ['STN-RF-P01', 'STN-RF-P02', 'STN-RF-P03', 'STN-RF-P04', 'STN-RF-P05', 'STN-RF-P06', 'STN-RF-P07', 'STN-RF-P08', 'STN-RF-P09', 'STN-RF-P10', 'STN-RF-P11', 'STN-RF-P12', 'STN-RF-P13', 'STN-RF-P14', 'STN-RF-P15', 'STN-RF-P16', 'STN-RF-RP01', 'STN-RF-RP02', 'STN-RF-RP03', 'STN-RF-RP04', 'STN-RF-RP05', 'STN-RF-RP06', 'STN-RF-RP07', 'STN-RF-RP08', 'STN-RF-RP09', 'STN-RF-RP10', 'STN-RF-RP11', 'STN-RF-RP12']
    assert list(spec["refill"]["new_ids"]) == newids
    assert spec["causes"][:46] == fz["causes"], "frozen causes changed"
    assert {k: list(v) for k, v in spec["armed"].items()} == {"R": fz["armed"]["R"], "P": fz["armed"]["P"] + newids[:16], "RP": fz["armed"]["RP"] + newids[16:]}
    kept = fkept + newids
    assert len(kept) == 70 == len(set(kept)), kept
    assert spec["builds"]["patched"]["sha256"] == PATCHED_SHA, spec["builds"]
    assert Path(spec["builds"]["patched"]["path"]).resolve() == PATCHED_ROOT.resolve(), spec["builds"]["patched"]["path"]
    return {"kept": kept, "spec_sha256_at_tag": hashlib.sha256(t).hexdigest(), "tag": TAG}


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
    assert Path(ufa.__file__).resolve().parent.parent == Path(r"D:\wt\r1c-prep").resolve(), ufa.__file__  # CORE's ufa, not the bug worktree's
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
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from core_reflex import games as G
    from ufa.adapters.survive_the_night import adapter as AD
    import peb_env
    G.register_plan(GAME)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}
    info = check_spec()
    rec.update(spec_sha256_at_tag=info["spec_sha256_at_tag"], freeze_tag=TAG, tag_commit=TAG_COMMIT)
    if mode in ("armed", "disarmed"):
        work, want_sha = PATCHED_ROOT, PATCHED_SHA
        bugs = list(info["kept"]) if mode == "armed" else []
        got = tree(work)
        if got != want_sha:
            raise SystemExit(f"refused: served tree {work} is {got}, not {want_sha}")
        base = P.GAMES[GAME]
        lc = {**base["launch_config"], "work_root": str(work), "ufa_bugs": bugs}
        assert "bug_obs" not in lc or not lc["bug_obs"]
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for key in ARM_KEYS:
                assert config.get(key) == P.GAMES[GAME]["launch_config"].get(key), (key, config.get(key))
            assert not config.get("bug_obs")
            return orig(game, {k_: v for k_, v in config.items() if k_ not in ARM_KEYS},
                        {k_: v for k_, v in plan_config.items() if k_ not in ARM_KEYS}, *a, **k)
        L.check_launch_config = narrow
    else:
        assert not P.GAMES[GAME]["launch_config"].get("ufa_bugs") and not P.GAMES[GAME]["launch_config"].get("work_root")
        work, want_sha, bugs, got = CLEAN_WORK, None, None, None
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    cls = AD.SurviveTheNightAdapter
    orig_launch = cls.launch

    def launch_checked(self, seed, config=None):
        t = tree(work) if want_sha else None
        if want_sha and t != want_sha:
            raise SystemExit(f"refused: served tree {work} is {t}, not {want_sha} (checked before the launch)")
        orig_launch(self, seed, config)
        ent = self._procs._entries[-1]
        pr = peb_env.read(ent["pid"])
        envb = pr["env"].get("UFA_BUGS")
        seen = None if envb is None else [x for x in envb.split(",") if x]
        row = {"at": time.strftime("%F %T"), "mode": mode, "seed": seed, "pid": ent["pid"], "cmdline": pr["cmdline"], "UFA_BUGS_seen": seen,
               "UFA_BUGS_n": None if seen is None else len(seen), "UFA_BUGS_raw_present": envb is not None,
               "UFA_BUG_other_vars": sorted(k for k in pr["env"] if k.upper().startswith("UFA_BUG") and k != "UFA_BUGS"),
               "want_bugs_n": len(bugs) if bugs else 0, "work_root_config": self.config.get("work_root"),
               "bug_obs_config": self.config.get("bug_obs"), "tree_sha256": t, "want_tree": want_sha}
        work_ok = f"--work {work}" in pr["cmdline"] or f'--work "{work}"' in pr["cmdline"]
        row["work_in_cmdline"] = work_ok
        row["ok"] = bool(work_ok and not row["bug_obs_config"] and not row["UFA_BUG_other_vars"]
                         and (seen == bugs if bugs else envb is None)
                         and (t == want_sha if want_sha else self.config.get("work_root") is None))
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if not row["ok"]:
            raise SystemExit(f"refused: the server does not run what was asked: {row}")
    cls.launch = launch_checked
    rec.update(bugs=bugs, served_tree=str(work), served_tree_sha256=got)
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
