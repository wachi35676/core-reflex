r"""PLAN BUG ROUND COPY (2026-12-16, D193o) of mix_ds8_rf_run.py. Changes, nothing else: (a) mixlab = the 12 files vendored in this folder
(vendor_pb/mixlab: the eight D25 files plus variants_improve9, coach_v6, variants_improve10, coach_v7 pinned by armv4/V4-PINS.json), all imported
so that coach7_v3 is registered; (b) ALLOWED = PB1P, PB1C, PB2P and PB2C, 562538..562561; (c) OUT_BASE = planbugs-2026-12-16.
(d) BUGS_WT, SPEC_REL, TAG, the patched build and its tree hash = the plan bug round's (worktree bugs-dead_signal_exclusion_zone-pb, 67 armed ids = the
refill's 63 followed by DS8-PB-R01..R04; the refill spec's causes, armed list and support asserted unchanged); (e) an armed set that holds DS8-R10 is
refused (never_armed). What the refill header below says about these is replaced by (d).
REFILL COPY (dead_signal_exclusion_zone, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14 + addendum lead3) of mix_ds8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-dead_signal_exclusion_zone-refill, SPEC_REL = armed_set-refill-2026-12-14.json,
      TAG and TAG_COMMIT = the refill commit 9b8bb50ed1382423159ceb6d3bbea3cf467328b9;
  (2) PATCHED_ROOT = the refill build D:\fps-slr\bugs-2026-12\dead_signal_exclusion_zone\refill-2026-12-14\patched\dist-ufa (tree 420b2f29bd8fd834..., the refill spec's builds.patchedrf,
      asserted; the frozen build8 pin d2f5cd35 asserted still in the spec's builds.patched); the clean build is unchanged (5dea708a);
  (3) check_armed: the armed list is the refill spec's 63 ids: the frozen 27 of tag bugs-dead_signal_exclusion_zone-freeze1 of
      D:\wt\bugs-dead_signal_exclusion_zone (asserted equal to the frozen spec, R 9 P 9 RP 9, the 38 frozen causes and 7 support
      blocks asserted unchanged) followed by the 36 new DS8-RF ids (R 16, RP 20); the original "27 ids, 38 causes" assertions are
      replaced by these;
  (4) DRIVER_VERSION; ALLOWED narrowed to RL2 562506..562511 and RLP 562512..562517.
Original docstring follows.

EIGHT ARM check on dead_signal_exclusion_zone freeze1 (2026-12-11, D25, D86, D87 of DECISIONS-LOG-2026-12-08.md): run ONE CORE arm.
Port of drivers/mix_as8_run.py of the ashworth_station eight arm check (D:\wt\core-reflex-mix-ashworth_station-8arms, fe7bcee, itself a port
of the sandstorm mix_ss8_run.py; the same Edge/CDP adapter family) to dead_signal_exclusion_zone, with these settings and nothing else in play:
  1. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01),
     put on PYTHONPATH by the batch; mixlab must resolve into that tree (asserted). Import set: mixlab.arms_ext.install(), then
     variants_improve5, 6, 7, 8. The LF normalized sha256 of the eight pinned mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md
     section 7.2 before the import, after the import and after the run, and recorded in mix_run.json; a mismatch refuses.
  2. --mode armed|disarmed|clean. armed: build8 patched dist-ufa with ufa_bugs = the 27 ids of the spec key "armed" AT THE TAG
     bugs-dead_signal_exclusion_zone-freeze1, in its order; disarmed: build8 patched dist-ufa with ufa_bugs = []; clean: no dist_root and
     no ufa_bugs key, so the adapter serves its own default DIST D:\fps-slr\adapters\work\R26875\game\dist-ufa (tree 5dea708a,
     builds.hook_only of the spec, the CORE clean pin of the archive plan). The patched tree
     D:\fps-slr\bugs-2026-12\dead_signal_exclusion_zone\build8\patched\dist-ufa (d2f5cd35, builds.patched) is served IN PLACE through the
     adapter's own dist_root (not copied). The served tree is hashed before every launch; a mismatch refuses.
  3. Allowed groups and the output root are this check's. Edge profile folders go to <OUT>\build: in THIS PROCESS ONLY the adapter module's
     WORK is pointed at <OUT>\build (the adapter puts its per launch profile and, absent a log_dir, its http and edge logs under WORK, and
     removes every WORK\edge-profile-* folder at each launch); DIST is computed at import from the original WORK and is unchanged, so the
     clean build served is the CORE one. The batch deletes <OUT>\build\edge-profile-* after every arm.
The play path is unchanged: the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\dead_signal_exclusion_zone (contract
1.4, CoreMeter rows, in episode restart on death of this one life game, its own shared launch gate call, its own PORT_BLOCK 45340..45360),
r1c-prep's ufa (asserted), check_launch_config with only dist_root and ufa_bugs taken out after their values are asserted, and the per
launch arming proof: right after every launch (the adapter's launch() opens index.html?ufa[&ufa_bugs=...] and waits for the page) the
page's own location.search, whether the DS8 tap record exists (globalThis.__UFA8_T, set only when a DS8 id is armed), the served folder and
its tree hash are read back into <arm>/arming.jsonl, one row per launch; the run stops if they differ from what was asked. bug_obs is never set.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

GAME = "dead_signal_exclusion_zone"
ARCH = Path(r"D:\wt\core-verify-arch\dead_signal_exclusion_zone")
BUGS_WT = Path(r"D:\wt\bugs-dead_signal_exclusion_zone-pb")   # PB
TAG = "a6603d2b1288c0fc2b8906437bdf9bfa2dc71fd9"   # PB: the plan bug build commit (the tag bugs-dead_signal_exclusion_zone-planbugs-v1-2026-12-16 is made on it or a descendant)
TAG_COMMIT = "a6603d2b1288c0fc2b8906437bdf9bfa2dc71fd9"
REFILL_TAG = "bugs-dead_signal_exclusion_zone-refill-v1-2026-12-14"
REFILL_SPEC_REL = "ufa/adapters/dead_signal_exclusion_zone/bugs/armed_set-refill-2026-12-14.json"
SPEC_REL = "ufa/adapters/dead_signal_exclusion_zone/bugs/armed_set-planbugs-2026-12-16.json"   # PB
FROZEN_WT = Path(r"D:\wt\bugs-dead_signal_exclusion_zone")
FROZEN_TAG = "bugs-dead_signal_exclusion_zone-freeze1"
FROZEN_COMMIT = "9e1995f031b376c4a369ba0f9c067992b2ed8e0f"
FROZEN_SPEC_REL = "ufa/adapters/dead_signal_exclusion_zone/bugs/armed_set-2026-12-08.json"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\dead_signal_exclusion_zone\planbugs-2026-12-16")   # PB
BUILD = OUT_BASE / "build"                      # Edge profile folders (and the adapter's own http/edge logs) only
PATCHED_ROOT = Path(r"D:\fps-slr\bugs-2026-12\dead_signal_exclusion_zone\planbugs-2026-12-16\patched\dist-ufa")   # PB
CLEAN_ROOT = Path(r"D:\fps-slr\adapters\work\R26875\game\dist-ufa")
PATCHED_SHA = "40e6a4365c5cefabe337d79e0cbc6af6eb543710f519dd71bee36399127fafbb"   # PB
FROZEN_PATCHED_SHA = "d2f5cd35aa4adc02fe7bdbd109d49a9efd08e732fe62173e96915103839408cb"
CLEAN_SHA = "5dea708a13c75778880acd6e97ef037ce7717672cc4037449bd9a16e1a51345e"
ARM_KEYS = ("dist_root", "ufa_bugs")
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block DS8M = 532500..532505 (launch 5325009); proofs replay the SPENT unit 502520
# e0..e2 (launch 5025209, block L8 of the bug worker's freeze1 live set test) and the SPENT unit 472519 e0 (launch 4725199, the
# 2026-12-02 verification run's recorded handover_v3 episode)
ALLOWED = [range(562538, 562562)]   # PB: PB1P, PB1C, PB2P, PB2C   # REFILL: RL2 562506..562511 and RLP 562512..562517 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(532500, 532506), range(502520, 502521), range(472519, 472520)]
DRIVER_VERSION = "PLANBUGS COPY of REFILL COPY of mix_ds8_rl_run (2026-12-15, DS8 + DS8-RF + DS8-PB plan bug tree 40e6a436)"
MIX_WT = Path(__file__).resolve().parent / "vendor_pb"
ARM_PINS = {
    "variants_improve8.py": "c02e551744daac509f61409c1b86b0561749356aa4c2a3f55ca18f50d647b35e",
    "variants_improve7.py": "81f233d1408d6e372f12248829061662efb3a3a16db07653c9e8a603516832d3",
    "variants_improve6.py": "13875f4eefa27db299b84ad1695bd547891a392b3fb93de5f0a04a7e022283d9",
    "variants_improve5.py": "dc924de9f1df4cc03d51dd29766a377b1607c5a8b491cfb95c13d6e53d0e140a",
    "coach_v5.py": "7556baeeb1b06405a6b1c400910321c01b1dc62432635c5d36eb23c999c9be87",
    "coach_v4.py": "244ad8d48102cd115225c3d34dabb530b5b547b61b02f41a7007df0c9b011e63",
    "arms_ext.py": "4e992f291a9ae43d1d03590981078c81183fdb76ae426ebbd54ea9203f03f419",
    "variants_improve9.py": "821e82ea23db813aa25d854bb90e3f01a6a4990e204b6e271e8d9d5d2fa37735",
    "coach_v6.py": "84831f22427ca9e736a9c0caa5e47989cbdaa19c3ac607ed3b7f0fa13c84942b",
    "variants_improve10.py": "d1f4881f34bb9d0da40c57e7c486ea40fa39028d536e63c8cdfd60d20c671c80",
    "coach_v7.py": "baacf41248b77518b439f3f1297a35660c0d070cd5498e96f41b66880fd01e23",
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


NEVER_ARMED = {"DS8-R10": "its Python gate and its page patch disagree on a reused zombie object (old-gates-compare.json)"}   # PB


def never_armed(ids, where) -> None:
    bad = {b: NEVER_ARMED[b] for b in ids if b in NEVER_ARMED}
    if bad:
        raise SystemExit(f"refused: {where} holds a bug that must never be armed in this round: {bad}")



def check_armed() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(spec_t)
    kept = list(sp["armed"])                         # PB: the frozen 27 in frozen order, the 36 DS8-RF ids, the 4 DS8-PB ids
    never_armed(kept, "the armed list of the spec")
    fc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert fc == FROZEN_COMMIT, fc
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    f27 = list(fz["armed"])
    fby = {c["id"]: c for c in fz["causes"]}
    assert len(f27) == 27 and len(set(f27)) == 27 and len(fby) == 38
    fcls = {}
    for b in f27:
        fcls[fby[b]["class"]] = fcls.get(fby[b]["class"], 0) + 1
    assert fcls == {"R": 9, "P": 9, "RP": 9}, fcls
    assert sp["causes"][:38] == fz["causes"] and sp["support"][:7] == fz["support"] and len(sp["support"]) == 9, "frozen causes or support changed"
    rf = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{REFILL_TAG}:{REFILL_SPEC_REL}"], capture_output=True, check=True).stdout)   # PB
    assert sp["causes"][:74] == rf["causes"] and kept[:63] == list(rf["armed"]) and sp["support"][:7] == rf["support"], "refill causes, armed list or support changed"
    assert kept == f27 + ['DS8-RF-R01', 'DS8-RF-R02', 'DS8-RF-R03', 'DS8-RF-R04', 'DS8-RF-R05', 'DS8-RF-R06', 'DS8-RF-R07', 'DS8-RF-R08', 'DS8-RF-R09', 'DS8-RF-R10', 'DS8-RF-R11', 'DS8-RF-R12', 'DS8-RF-R13', 'DS8-RF-R14', 'DS8-RF-R15', 'DS8-RF-R16', 'DS8-RF-RP01', 'DS8-RF-RP02', 'DS8-RF-RP03', 'DS8-RF-RP04', 'DS8-RF-RP05', 'DS8-RF-RP06', 'DS8-RF-RP07', 'DS8-RF-RP08', 'DS8-RF-RP09', 'DS8-RF-RP10', 'DS8-RF-RP11', 'DS8-RF-RP12', 'DS8-RF-RP13', 'DS8-RF-RP14', 'DS8-RF-RP15', 'DS8-RF-RP16', 'DS8-RF-RP17', 'DS8-RF-RP18', 'DS8-RF-RP19', 'DS8-RF-RP20'] + ['DS8-PB-R01', 'DS8-PB-R02', 'DS8-PB-R03', 'DS8-PB-R04'], kept
    byid = {c["id"]: c for c in sp["causes"]}
    assert len(kept) == 67 and len(set(kept)) == 67 and len(byid) == 78 and all(byid[b]["class"] == "R" for b in kept[63:])
    assert all(byid[b]["class"] == ("RP" if "-RP" in b else "R") for b in ['DS8-RF-R01', 'DS8-RF-R02', 'DS8-RF-R03', 'DS8-RF-R04', 'DS8-RF-R05', 'DS8-RF-R06', 'DS8-RF-R07', 'DS8-RF-R08', 'DS8-RF-R09', 'DS8-RF-R10', 'DS8-RF-R11', 'DS8-RF-R12', 'DS8-RF-R13', 'DS8-RF-R14', 'DS8-RF-R15', 'DS8-RF-R16', 'DS8-RF-RP01', 'DS8-RF-RP02', 'DS8-RF-RP03', 'DS8-RF-RP04', 'DS8-RF-RP05', 'DS8-RF-RP06', 'DS8-RF-RP07', 'DS8-RF-RP08', 'DS8-RF-RP09', 'DS8-RF-RP10', 'DS8-RF-RP11', 'DS8-RF-RP12', 'DS8-RF-RP13', 'DS8-RF-RP14', 'DS8-RF-RP15', 'DS8-RF-RP16', 'DS8-RF-RP17', 'DS8-RF-RP18', 'DS8-RF-RP19', 'DS8-RF-RP20'])
    assert sp["builds"]["patchedpb"]["sha256"] == PATCHED_SHA and sp["builds"]["patched"]["sha256"] == FROZEN_PATCHED_SHA, sp["builds"]
    assert sp["builds"]["patchedpb"]["dist_root"].replace("/", "\\") == str(PATCHED_ROOT), sp["builds"]["patchedpb"]
    assert sp["builds"]["hook_only"]["sha256"] == CLEAN_SHA, sp["builds"]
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
    from mixlab import variants_improve9, variants_improve10  # noqa: F401  PB
    assert arm_pins() == pins
    from core_reflex import run as R
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from core_reflex import games as G
    from ufa.adapters.dead_signal_exclusion_zone import adapter as AD
    G.register_plan(GAME)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}
    info = check_armed()
    if mode in ("armed", "disarmed"):
        src, want_sha = PATCHED_ROOT, PATCHED_SHA
        bugs = list(info["kept"]) if mode == "armed" else []
        never_armed(bugs, "the list for the page")   # PB
    else:
        src, want_sha = CLEAN_ROOT, CLEAN_SHA
        bugs = None
    got = tree(src)
    if got != want_sha:
        raise SystemExit(f"refused: served tree {src} is {got}, not {want_sha}")
    base = P.GAMES[GAME]
    lc = dict(base["launch_config"])
    assert "dist_root" not in lc and "ufa_bugs" not in lc and "bug_obs" not in lc
    if bugs is not None:
        lc["dist_root"] = str(src)
        lc["ufa_bugs"] = bugs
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
    assert AD.WORK == Path(r"D:\fps-slr\adapters\work\R26875") and AD.DIST == CLEAN_ROOT, (AD.WORK, AD.DIST)
    AD.WORK = BUILD                                 # per launch Edge profiles under BUILD (this process only); DIST unchanged
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    cls = AD.DeadSignalAdapter
    orig_launch = cls.launch
    want_search = "?ufa" + ("&ufa_bugs=" + ",".join(bugs) if bugs else "")

    def launch_checked(self, seed, config=None):
        tr = tree(src)                              # the served tree, hashed right before this launch
        res = orig_launch(self, seed, config)
        seen = json.loads(self._cdp.eval("JSON.stringify({search: location.search, ufa8_taps: !!globalThis.__UFA8_T, href: location.href})"))
        row = {"at": time.strftime("%F %T"), "mode": mode, "seed": seed, "dist_root": self.config.get("dist_root"),
               "served": str(self._dist), "tree_sha256": tr, "ufa_bugs_cfg": self.config.get("ufa_bugs"), "page": seen,
               "want_bugs": bugs, "want_tree": want_sha, "want_search": want_search, "profile": str(getattr(self, "_profile", None)),
               "http_port": getattr(self, "http_port", None)}
        prof_ok = BUILD.resolve() in Path(row["profile"]).resolve().parents
        served_ok = Path(row["served"]).resolve() == src.resolve() and tr == want_sha
        page_ok = seen.get("search") == want_search and str(seen.get("href", "")).startswith(f"http://127.0.0.1:{row['http_port']}/index.html")
        taps_ok = bool(seen.get("ufa8_taps")) == bool(bugs)
        row["ok"] = bool(prof_ok and served_ok and page_ok and taps_ok)
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if not row["ok"]:
            raise SystemExit(f"refused: the page does not run what was asked: {row}")
        return res
    cls.launch = launch_checked
    rec.update(bugs=bugs, spec_sha256=info["spec_sha256"], served_tree=str(src), served_tree_sha256=got, freeze_tag=TAG, refill=True,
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
