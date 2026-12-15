r"""REFILL COPY (ashworth_station, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_as8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-ashworth_station-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at
      the refill commit 3b1c99f7a8a712eaac2eada225b47d6fc11777ae (TAG and TAG_COMMIT name that commit);
  (2) PATCHED_ROOT / PATCHED_SHA = the refill build D:\fps-slr\bugs-2026-12\ashworth_station\refill-2026-12-14\patched (tree 9a8b5cfe, the refill spec's builds.patched, asserted);
      the clean build is unchanged (build8 hook_only ae380992);
  (3) check_armed: the armed list is the refill spec's 76 ids = the frozen 30 of tag bugs-ashworth_station-freeze1 in order
      (asserted equal to the frozen spec, whose 30 causes, 3 spares and 10 support blocks are asserted unchanged in the refill spec)
      followed by the 46 AS8-RF ids (R 20, RP 26); class counts R 30, P 10, RP 36. These replace the original 30 / 10-10-10 asserts;
  (4) the per reset page check also reads the refill guard window.ASRF_ON (armed: true; disarmed: false; clean: undefined);
  (5) DRIVER_VERSION; ALLOWED narrowed to RL2 561306..561311 and RLP 561312..561317.
Original docstring follows.

EIGHT ARM check on ashworth_station freeze1 (2026-12-10, D25, D86, D87 of DECISIONS-LOG-2026-12-08.md): run ONE CORE arm.
Port of drivers/mix_ss8_run.py of the sandstorm_cla_go eight arm check (D:\wt\core-reflex-mix-sandstorm_cla_go-8arms, 09aa3ef, the same
Edge/CDP adapter family) to ashworth_station, with these settings and nothing else in play:
  1. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01),
     put on PYTHONPATH by the batch; mixlab must resolve into that tree (asserted). Import set: mixlab.arms_ext.install(), then
     variants_improve5, 6, 7, 8. The LF normalized sha256 of the eight pinned mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md
     section 7.2 before the import, after the import and after the run, and recorded in mix_run.json; a mismatch refuses.
  2. --mode armed|disarmed|clean. armed: build8 patched with ufa_bugs = the 30 ids of the spec key "armed" AT THE TAG
     bugs-ashworth_station-freeze1, in its order; disarmed: build8 patched with ufa_bugs = []; clean: build8 hook_only with no ufa_bugs key.
     Served IN PLACE through the adapter's own src_root (not copied): patched D:\fps-slr\bugs-2026-12\ashworth_station\build8\patched
     (tree bd108a6c, builds.patched of the spec at the tag), hook_only ...\build8\hook_only (tree ae380992, builds.hook_only; the same tree
     as the adapter's default working copy D:\fps-slr\adapters\work\R41865\src, so "clean" is the CORE clean build). Both trees are hashed
     before every launch; a mismatch refuses.
  3. Allowed groups and the output root are this check's. Edge profile folders go to <OUT>\build (the adapter writes them under
     apply_hook.WORK; in THIS PROCESS ONLY apply_hook.WORK is pointed at <OUT>\build after the hook's own idempotent apply() has run with
     its original WORK, so the shared working copy and its manifest are never rewritten), deleted by the batch after every arm.
The play path is unchanged: the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\ashworth_station (contract,
CoreMeter rows, in episode restart on death of this one life game, its own shared launch gate call, its own PORT_BLOCK isolation), r1c-prep's
ufa (asserted), check_launch_config with only src_root and ufa_bugs taken out after their values are asserted, and the per launch arming
proof (the page's own window.UFA_BUGS, the served root and its tree hash read back after every launch into <arm>/arming.jsonl; the run
stops if they differ). bug_obs is never set.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

GAME = "ashworth_station"
ARCH = Path(r"D:\wt\core-verify-arch\ashworth_station")
BUGS_WT = Path(r"D:\wt\bugs-ashworth_station-refill")   # REFILL
TAG = "3b1c99f7a8a712eaac2eada225b47d6fc11777ae"   # REFILL: the refill commit
TAG_COMMIT = "3b1c99f7a8a712eaac2eada225b47d6fc11777ae"   # REFILL
SPEC_REL = "ufa/adapters/ashworth_station/bugs/armed_set-refill-2026-12-14.json"   # REFILL
FROZEN_WT = Path(r"D:\wt\bugs-ashworth_station")
FROZEN_TAG = "bugs-ashworth_station-freeze1"
FROZEN_COMMIT = "ec3b3eab56b184f7701deecf0d7e62c53cdc56fc"
FROZEN_SPEC_REL = "ufa/adapters/ashworth_station/bugs/armed_set-2026-12-08.json"
NEW_IDS = ['AS8-RF-R01', 'AS8-RF-R02', 'AS8-RF-R03', 'AS8-RF-R04', 'AS8-RF-R05', 'AS8-RF-R06', 'AS8-RF-R07', 'AS8-RF-R08', 'AS8-RF-R09', 'AS8-RF-R10', 'AS8-RF-R11', 'AS8-RF-R12', 'AS8-RF-R13', 'AS8-RF-R14', 'AS8-RF-R15', 'AS8-RF-R16', 'AS8-RF-R17', 'AS8-RF-R18', 'AS8-RF-R19', 'AS8-RF-R20', 'AS8-RF-RP01', 'AS8-RF-RP02', 'AS8-RF-RP03', 'AS8-RF-RP04', 'AS8-RF-RP05', 'AS8-RF-RP06', 'AS8-RF-RP07', 'AS8-RF-RP08', 'AS8-RF-RP09', 'AS8-RF-RP10', 'AS8-RF-RP11', 'AS8-RF-RP12', 'AS8-RF-RP13', 'AS8-RF-RP14', 'AS8-RF-RP15', 'AS8-RF-RP16', 'AS8-RF-RP17', 'AS8-RF-RP18', 'AS8-RF-RP19', 'AS8-RF-RP20', 'AS8-RF-RP21', 'AS8-RF-RP22', 'AS8-RF-RP23', 'AS8-RF-RP24', 'AS8-RF-RP25', 'AS8-RF-RP26']
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\ashworth_station\8arms-2026-12-10")
BUILD = OUT_BASE / "build"                      # Edge profile folders only
PATCHED_ROOT = Path(r"D:\fps-slr\bugs-2026-12\ashworth_station\refill-2026-12-14\patched")   # REFILL
CLEAN_ROOT = Path(r"D:\fps-slr\bugs-2026-12\ashworth_station\build8\hook_only")
PATCHED_SHA = "9a8b5cfe08acfec318521c1ab0879931874f7988b2b44be08755dea80c685493"   # REFILL
CLEAN_SHA = "ae38099261d39ee5492c35d89912d398e21f8d679cfa7e15b647a467d217242e"
ARM_KEYS = ("src_root", "ufa_bugs")
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block A8 = 531330..531335 (launch 5313309); proofs replay the SPENT unit 531322
# e0..e2 (launch 5313229, block L8 of the bug worker's freeze1 live set test) and the SPENT unit 471319 e0 (launch 4713199, the
# 2026-12-02 verification run's recorded handover_v3 episode)
ALLOWED = [range(561306, 561318)]   # REFILL: RL2 561306..561311 and RLP 561312..561317 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(531330, 531336), range(531322, 531323), range(471319, 471320)]
DRIVER_VERSION = "REFILL COPY of mix_as8_rl_run (2026-12-15, AS8 + AS8-RF refill build 9a8b5cfe)"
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


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


def tree(p: Path) -> str:
    from ufa.c14_pilot import tree_hash
    return tree_hash(Path(p)).get("sha256")


def check_armed() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(spec_t)
    kept = list(sp["armed"])   # REFILL: the frozen 30 in order + the 46 new
    fc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert fc == FROZEN_COMMIT, fc
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert kept == list(fz["armed"]) + NEW_IDS and len(set(kept)) == 76, kept
    assert sp["causes"][:30] == fz["causes"] and sp["support"][:10] == fz["support"] and sp["spares"] == fz["spares"]
    assert sorted(kept) == sorted(c["id"] for c in sp["causes"])
    cls = {}
    for c in sp["causes"]:
        cls[c["class"]] = cls.get(c["class"], 0) + 1
    assert cls == {"R": 30, "P": 10, "RP": 36}, cls
    assert sp["builds"]["patched"]["sha256"] == PATCHED_SHA and sp["builds"]["hook_only"]["sha256"] == CLEAN_SHA, sp["builds"]
    return {"kept": kept, "spec_sha256": hashlib.sha256(spec_t).hexdigest(), "tag": TAG}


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
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from core_reflex import games as G
    from ufa.adapters.ashworth_station import adapter as AD
    from ufa.adapters.ashworth_station.hook import apply_hook as H
    G.register_plan(GAME)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}
    info = check_armed()
    if mode in ("armed", "disarmed"):
        src, want_sha = PATCHED_ROOT, PATCHED_SHA
        bugs = list(info["kept"]) if mode == "armed" else []
    else:
        src, want_sha = CLEAN_ROOT, CLEAN_SHA
        bugs = None
    got = tree(src)
    if got != want_sha:
        raise SystemExit(f"refused: served tree {src} is {got}, not {want_sha}")
    base = P.GAMES[GAME]
    lc = {**base["launch_config"], "src_root": str(src)}
    if bugs is not None:
        lc["ufa_bugs"] = bugs
    assert "bug_obs" not in lc and "claim_items" not in lc
    P.GAMES[GAME] = {**base, "launch_config": lc}
    orig = L.check_launch_config

    def narrow(game, config, plan_config, *a, **k):
        for key in ARM_KEYS:
            assert config.get(key) == P.GAMES[GAME]["launch_config"].get(key), (key, config.get(key))
        assert not config.get("bug_obs")
        return orig(game, {k_: v for k_, v in config.items() if k_ not in ARM_KEYS},
                    {k_: v for k_, v in plan_config.items() if k_ not in ARM_KEYS}, *a, **k)
    L.check_launch_config = narrow
    BUILD.mkdir(parents=True, exist_ok=True)
    WORK0 = H.WORK
    assert WORK0 == Path(r"D:\fps-slr\adapters\work\R41865") and H.WORK_SRC == WORK0 / "src", (WORK0, H.WORK_SRC)
    orig_apply = H.apply

    def apply_then_profiles_here():
        H.WORK = WORK0                              # the hook's own apply() with its own WORK (idempotent when the copy is current)
        try:
            return orig_apply()
        finally:
            H.WORK = BUILD                          # the adapter then writes its per launch Edge profile under BUILD
    H.apply = apply_then_profiles_here
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    cls = AD.AshworthStationAdapter if hasattr(AD, "AshworthStationAdapter") else next(
        v for k, v in vars(AD).items() if isinstance(v, type) and k.endswith("Adapter") and v.__module__ == AD.__name__)
    orig_launch = cls.launch
    orig_reset = cls.reset

    def launch_checked(self, seed, config=None):
        self._as8_tree = tree(src)                  # the served tree, hashed right before this launch
        self._as8_rows = 0
        return orig_launch(self, seed, config)

    def reset_checked(self, seed):
        # The adapter's launch() ends on about:blank and only registers the UFA_BUGS script for new documents; window.UFA_BUGS exists
        # once reset() has navigated to the served index.html. So the page is read back after EVERY reset: the first reset after a
        # launch writes the launch's arming row (one row per launch), every later reset (episode starts and in episode restarts) is
        # checked the same way and stops the run on any difference. With an empty list the adapter injects nothing (null by design).
        obs = orig_reset(self, seed)
        seen = self._cdp.eval("JSON.stringify(window.UFA_BUGS === undefined ? null : window.UFA_BUGS)")
        seen = json.loads(seen) if seen else None
        rfon = self._cdp.eval("JSON.stringify(window.ASRF_ON === undefined ? null : window.ASRF_ON)")   # REFILL: the refill guard
        rfon = json.loads(rfon) if rfon else None   # REFILL
        href = self._cdp.eval("location.href")
        row = {"at": time.strftime("%F %T"), "mode": mode, "seed": seed, "src_root": self.config.get("src_root"),
               "tree_sha256": getattr(self, "_as8_tree", None), "ufa_bugs_seen": seen, "want_bugs": bugs, "want_tree": want_sha, "ASRF_ON": rfon,
               "profile": str(getattr(self, "_profile", None)), "href": href, "http_port": self._http_port}
        prof_ok = BUILD.resolve() in Path(row["profile"]).resolve().parents
        page_ok = isinstance(href, str) and href.startswith(f"http://127.0.0.1:{self._http_port}/index.html")
        base_ok = row["src_root"] == str(src) and row["tree_sha256"] == want_sha and prof_ok and page_ok
        if bugs:
            row["ok"] = base_ok and seen is not None and list(seen) == list(bugs) and rfon is True   # REFILL
        else:                                       # disarmed ([]) and clean (no key): nothing injected
            row["ok"] = base_ok and not seen and rfon is (False if mode == "disarmed" else None)   # REFILL: disarmed false, clean undefined
        if self._as8_rows == 0 or not row["ok"]:
            with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
        self._as8_rows += 1
        with open(out_arm / "arming-resets.txt", "a", encoding="utf-8") as f:
            f.write(f"{row['at']} seed {seed} ok {row['ok']} seen {None if seen is None else len(seen)}\n")
        if not row["ok"]:
            raise SystemExit(f"refused: the page does not run what was asked: {row}")
        return obs
    cls.launch = launch_checked
    cls.reset = reset_checked
    rec.update(bugs=bugs, spec_sha256=info["spec_sha256"], served_tree=str(src), served_tree_sha256=got, freeze_tag=TAG,
               adapter_class=f"{cls.__module__}.{cls.__name__}")
    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after = arm_pins()
        rec["arm_module_sha256_lf_after_run"] = after
        rec["rc"] = rc
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
