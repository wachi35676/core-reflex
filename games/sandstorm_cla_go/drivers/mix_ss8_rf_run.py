r"""EIGHT ARM check on sandstorm_cla_go freeze6 (2026-12-10, D25, D86, D87 of DECISIONS-LOG-2026-12-08.md): run ONE CORE arm.
Port of the bug worker's live driver bugs-work/repair/live/live_ss9_run.py (itself a port of mix_ss_run.py of the 2026-12-07 five arm
check, copied unchanged into this branch as drivers/mix_ss_run.py) with these changes and nothing else in play:
  1. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01),
     put on PYTHONPATH by the batch; mixlab must resolve into that tree (asserted). Import set: mixlab.arms_ext.install(), then
     variants_improve5, 6, 7, 8 (as the red_eclipse eight arm driver). The old extra imports (variants, controls2) are NOT made. The LF
     normalized sha256 of the eight mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after
     the import and after the run, and recorded in mix_run.json; a mismatch refuses.
  2. --mode armed|disarmed|clean. armed: patched9 with ufa_bugs = the 39 armed ids of frozen_set-2026-12-08-freeze6.json AT THE TAG, in
     its order; disarmed: patched9 with ufa_bugs = []; clean: the clean hook only tree with no ufa_bugs key. The served tree is SERVED IN
     PLACE (not copied): patched9 D:\fps-slr\bugs-2026-12\sandstorm_cla_go\build\patched9 (tree c1b1d396, builds.patched9 of the frozen
     set at the tag), clean D:\fps-slr\bugs-2026-12\sandstorm_cla_go\repair\build\clean (tree 184eae41, builds.clean). Both trees are
     hashed before every launch; a mismatch refuses.
  3. Allowed groups and the output root are this check's. Edge profile folders go to <out>\build (profile path only, H.WORK), deleted by
     the batch after every arm.
The play path is unchanged: the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\sandstorm_cla_go (contract 1.4,
CoreMeter rows, in episode restart on death, its own shared launch gate call), r1c-prep's ufa (asserted), check_launch_config with only
src_root and ufa_bugs taken out after their values are asserted, and the per launch arming proof (the page's own window.UFA_BUGS, the
served root and its tree hash read back after every launch into <arm>/arming.jsonl; the run stops if they differ). bug_obs is never set.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

GAME = "sandstorm_cla_go"

def _refill_add(kept):   # REFILL COPY (D169(b)): the spare candidates of this game, from the committed candidate file
    import hashlib as _h, json as _j
    _p = r"D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\spare-candidates-2026-12-14.json"
    _b = open(_p, "rb").read()
    assert _h.sha256(_b).hexdigest() == "16bd7f2628144db5f6eb7efdc31faf5a17d3ec781eb2fcee82dc130399d3646c", "refused: refill candidate file changed"
    _add = list(_j.loads(_b)[GAME]["candidates"])
    assert _add and not set(_add) & set(kept) and len(set(_add)) == len(_add), _add
    return _add

ARCH = Path(r"D:\wt\core-verify-arch\sandstorm_cla_go")
BUGS_WT = Path(r"D:\wt\bugs-sandstorm_cla_go")
TAG = "bugs-sandstorm_cla_go-freeze6"
TAG_COMMIT = "8ef2a1b3199320967f65e7c00136b9f58cdaefae"
SPEC_REL = "ufa/adapters/sandstorm_cla_go/bugs/armed_set-2026-12-08.json"
FROZEN_REL = "ufa/adapters/sandstorm_cla_go/bugs/frozen_set-2026-12-08-freeze6.json"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\sandstorm_cla_go\8arms-2026-12-10")
BUILD = OUT_BASE / "build"                      # Edge profile folders only
PATCHED_ROOT = Path(r"D:\fps-slr\bugs-2026-12\sandstorm_cla_go\build\patched9")
CLEAN_ROOT = Path(r"D:\fps-slr\bugs-2026-12\sandstorm_cla_go\repair\build\clean")
PATCHED_SHA = "c1b1d396c57bafdac30611b40a4248564f5e569201871cf8ccca837b617305b6"
CLEAN_SHA = "184eae41fd4e762b180fe98164e3f9c1b83b81dbf927c5e5bee074da5f33fea5"
ARM_KEYS = ("src_root", "ufa_bugs")
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block S8 = 532750..532755 (launch 5327509); proofs replay the SPENT unit 532720
# e0..e2 (launch 5327209, block L9 of the bug worker) and the SPENT unit 472726 e0..e2 (launch 4727269, block D of the 2026-12-07 check)
ALLOWED = [range(562700, 562718)]   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(532750, 532756), range(532720, 532721), range(472726, 472727)]
DRIVER_VERSION = "REFILL RF COPY (D169) of BUGFIX RL COPY of mix_ss8_run v1 (2026-12-10)"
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


def _tag_bytes(rel: str) -> bytes:
    b = (BUGS_WT / rel).read_bytes()
    t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{rel}"], capture_output=True, check=True).stdout
    if b.replace(b"\r\n", b"\n") != t.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {rel} differs from its copy at the freeze tag")
    return t


def check_armed() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    froz_t = _tag_bytes(FROZEN_REL)
    spec_t = _tag_bytes(SPEC_REL)
    fz = json.loads(froz_t)
    kept = list(fz["armed"])
    assert len(kept) == 39 and len(set(kept)) == 39 and {k: len(v) for k, v in fz["classes"].items()} == {"R": 13, "P": 13, "RP": 13}
    assert fz["builds"]["patched9"] == PATCHED_SHA and fz["builds"]["clean"] == CLEAN_SHA, fz["builds"]
    ids = {c["id"] for c in json.loads(spec_t)["causes"]}
    assert set(kept) <= ids and len(ids) == 58
    kept = kept + _refill_add(kept)   # REFILL COPY (D169(b))
    return {"kept": kept, "set_sha256": hashlib.sha256(froz_t).hexdigest(), "spec_sha256": hashlib.sha256(spec_t).hexdigest(), "tag": TAG}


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
    from ufa.adapters.sandstorm_cla_go import adapter as AD
    from ufa.adapters.sandstorm_cla_go.hook import apply_hook as H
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
    H.WORK = BUILD                                  # Edge profile folders land in this check's build folder (profile path only)
    assert H.work_src(None) == Path(r"D:\fps-slr\adapters\work\R49872\src")
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    cls = AD.SandstormClaGoAdapter
    orig_launch = cls.launch

    def launch_checked(self, seed, config=None):
        t = tree(src)
        orig_launch(self, seed, config)
        seen = self._cdp.eval("JSON.stringify(globalThis.UFA_BUGS === undefined ? null : globalThis.UFA_BUGS)")
        seen = json.loads(seen) if seen else None
        row = {"at": time.strftime("%F %T"), "mode": mode, "seed": seed, "src_root": self.config.get("src_root"), "tree_sha256": t,
               "ufa_bugs_seen": seen, "want_bugs": bugs, "want_tree": want_sha}
        if bugs is None:
            row["ok"] = row["src_root"] == str(src) and t == want_sha and not seen
        else:
            row["ok"] = (row["src_root"] == str(src) and t == want_sha and seen is not None and sorted(seen) == sorted(bugs))
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if not row["ok"]:
            raise SystemExit(f"refused: the page does not run what was asked: {row}")
    cls.launch = launch_checked
    rec.update(bugs=bugs, bug_set_sha256=info["set_sha256"], spec_sha256=info["spec_sha256"], served_tree=str(src),
               served_tree_sha256=got, freeze_tag=TAG)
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
