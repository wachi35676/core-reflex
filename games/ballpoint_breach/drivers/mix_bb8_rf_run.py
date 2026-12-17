r"""EIGHT ARM check on ballpoint_breach freeze5 (2026-12-10, D25, D27, D86, D87 of DECISIONS-LOG-2026-12-08.md). Run ONE CORE arm.
New file: a PORT of drivers/mix_bbf5_run.py (the freeze5 baseline check of 2026-12-08, its proofs passed at a8821e0; that file is not
edited and itself ports the bug worker's live driver bugs-work/repair5/live_r5_run.py). Changes from mix_bbf5_run.py, all of them:
  1. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01),
     put on PYTHONPATH in place of this worktree by the batch; mixlab must resolve into that tree (asserted). Import set, as the red_eclipse
     eight arm driver (mix_re8_run.py): mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8. The old imports (variants, controls2,
     variants_bb, variants_improve) are NOT made (handoverwr_v3 and handover4_v3 are not run). The LF normalized sha256 of the eight mixlab
     files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after the import and after the run, and
     recorded in mix_run.json; a mismatch refuses.
  2. --mode armed|disarmed|clean in place of --armed / --patched-disarmed (same meaning).
  3. OUT_BASE, BUILD (the isolated Edge profile folder) and the allowed groups are this check's.
Everything else in play is unchanged: the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\ballpoint_breach, the
in memory launch config (dist_root, hook_dir, ufa_bugs taken out of check_launch_config only after asserting their values), the per
launch arming proof (page URL ufa_bugs from Edge's DevTools list, index.html and scripts fetched from the game's HTTP port equal to the
expected dist byte for byte, dist tree hash), bug_obs asserted never set. The runner registry F3.4 (D:\wt\core-reflex-runner runner-f3
5032610) arms this game with the same launch keys (dist_root, hook_dir; ufa_bugs the empty list when disarmed).
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

GAME = "ballpoint_breach"

def _refill_add(kept):   # REFILL COPY (D169(b)): the spare candidates of this game, from the committed candidate file
    import hashlib as _h, json as _j
    _p = r"D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\spare-candidates-2026-12-14.json"
    _b = open(_p, "rb").read()
    assert _h.sha256(_b).hexdigest() == "16bd7f2628144db5f6eb7efdc31faf5a17d3ec781eb2fcee82dc130399d3646c", "refused: refill candidate file changed"
    _add = list(_j.loads(_b)[GAME]["candidates"])
    assert _add and not set(_add) & set(kept) and len(set(_add)) == len(_add), _add
    return _add

ARCH = Path(r"D:\wt\core-verify-arch\ballpoint_breach")
BUGS_WT = Path(r"D:\wt\bugs-ballpoint_breach")
SPEC_REL = "ufa/adapters/ballpoint_breach/bugs/armed_set-2026-12-08-frozen5.json"
TAG = "bugs-ballpoint_breach-freeze5"
SPEC_BYTES_SHA = "d5e51083af83e6bcb22e9d036261d1c950be515a7c0a239da5d1cf28b6e5814f"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\ballpoint_breach\8arms-2026-12-10")
BUILD = OUT_BASE / "build"
PATCHED = Path(r"D:\fps-slr\bugs-2026-12\ballpoint_breach\build\patched0608\dist")
HOOK = Path(r"D:\fps-slr\bugs-2026-12\ballpoint_breach\build\hook")
CLEAN_DIST = Path(r"D:\fps-slr\adapters\work\R52200\dist")
PATCHED_SHA = "a8fc687ca12661917bd92b391382a562a15006ef1897985b32beb9091294197f"
HOOK_SHA = "ba2e4fcefd552c6fba1dca8b618ef092bb187e9afefea4ebbcd7db0dca8752b4"
CLEAN_SHA = "3965eee9bc1fbcbeb73193f566824e06ac6152bd91d4acb5be68522858bee2ba"
ARM_KEYS = ("dist_root", "hook_dir", "ufa_bugs")
# named in SEED-LEDGER-CORE.md 2026-12-10 before any run: NEW DEV block B8 = 531718, 531719, 531728, 531729, 531737, 531738 (launch 5317189;
# the bug worker's closing record of 2026-12-08 06:49 lists them as never used, the freeze5 check's 15:15 line left them untouched);
# proofs replay the SPENT unit 531700 e0..e2 only (launch 5317009, the bug worker's D5).
ALLOWED = [range(561700, 561718)]   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(531718, 531720), range(531728, 531730), range(531737, 531739), range(531700, 531701)]
DRIVER_VERSION = "REFILL RF COPY (D169) of BUGFIX RL COPY of mix_bb8_run v1 (2026-12-10)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-improve")
# ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2, column "sha256 LF normalized" (same table as the red_eclipse eight arm driver)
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


def load_arms():
    """Import the D25 arm modules exactly as the run does; returns the pins (checked before and after the import)."""
    pins = arm_pins()
    import mixlab
    assert Path(mixlab.__file__).resolve().parent.parent == MIX_WT.resolve(), mixlab.__file__
    from mixlab import arms_ext
    arms_ext.install()
    from mixlab import variants_improve5  # noqa: F401
    from mixlab import variants_improve6  # noqa: F401
    from mixlab import variants_improve7  # noqa: F401
    from mixlab import variants_improve8  # noqa: F401
    assert arm_pins() == pins
    return pins, mixlab.__file__


def tree(p: Path) -> str:
    from ufa.c14_pilot import tree_hash
    return tree_hash(p).get("sha256")


def frozen_spec() -> tuple[dict, str]:
    if subprocess.run(["git", "-C", str(BUGS_WT), "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0 or \
            subprocess.run(["git", "-C", str(BUGS_WT), "ls-files", "--others", "--exclude-standard", "ufa"], capture_output=True, text=True).stdout.strip():
        raise SystemExit(f"refused: the bug worktree's ufa/ differs from {TAG}")
    t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sha = hashlib.sha256(t).hexdigest()
    if sha != SPEC_BYTES_SHA or (BUGS_WT / SPEC_REL).read_bytes() != t:
        raise SystemExit(f"refused: frozen spec bytes hash {sha}, not {SPEC_BYTES_SHA}, or the worktree file differs")
    spec = json.loads(t)
    assert spec["builds"] == {"patched0608_dist": PATCHED_SHA, "clean_dist": CLEAN_SHA}, spec["builds"]
    assert spec["freeze5"]["freeze"] == TAG and spec["freeze5"]["hook"]["tree_sha256"] == HOOK_SHA
    assert spec["kept_armed"] == spec["repair_0608"]["armed_candidate"] and spec["launch"]["bugs_key"] == "ufa_bugs"
    assert {k: len(v) for k, v in spec["kept_classes"].items()} == {"R": 20, "P": 20, "RP": 20}
    assert sorted(b for v in spec["kept_classes"].values() for b in v) == sorted(spec["kept_armed"])
    return spec, sha


def _get(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=20) as r:
        return r.read()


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
    pins, mixlab_file = load_arms()
    from core_reflex import games as G
    from core_reflex import run as R
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from ufa.adapters.ballpoint_breach import adapter as AD
    G.register_plan(GAME)
    spec, spec_sha = frozen_spec()
    ids = {c["id"] for c in spec["causes"]}
    want = list(spec["kept_armed"])
    assert len(want) == 60 and all(b in ids for b in want) and len(set(want)) == 60, want
    want = want + _refill_add(want)   # REFILL COPY (D169(b))
    assert all(b in ids for b in want), want
    assert not P.GAMES[GAME]["launch_config"].get("bug_obs") and "ufa_bugs" not in P.GAMES[GAME]["launch_config"]
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "freeze_tag": TAG, "spec_sha256": spec_sha, "bugs_key": "kept_armed", "mixlab": mixlab_file,
           "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}
    if mode in ("armed", "disarmed"):
        bugs = want if mode == "armed" else []
        for p, w in ((PATCHED, PATCHED_SHA), (HOOK, HOOK_SHA)):
            got = tree(p)
            if got != w:
                raise SystemExit(f"refused: {p} is {got}, not {w}")
        dist = PATCHED
        base = P.GAMES[GAME]
        P.GAMES[GAME] = {**base, "launch_config": {**base["launch_config"], "dist_root": str(PATCHED), "hook_dir": str(HOOK), "ufa_bugs": bugs}}
        orig = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            assert not config.get("bug_obs") and not plan_config.get("bug_obs")
            for key in ARM_KEYS:
                assert config.get(key) == P.GAMES[GAME]["launch_config"][key], (key, config.get(key))
            return orig(game, {k_: v for k_, v in config.items() if k_ not in ARM_KEYS},
                        {k_: v for k_, v in plan_config.items() if k_ not in ARM_KEYS}, *a, **k)
        L.check_launch_config = narrow
        rec.update(bugs=bugs, dist_root=str(PATCHED), hook_dir=str(HOOK), patched_sha256=PATCHED_SHA, hook_sha256=HOOK_SHA)
    else:
        bugs = []
        dist = CLEAN_DIST
        got = tree(CLEAN_DIST)
        if got != CLEAN_SHA:
            raise SystemExit(f"refused: clean dist is {got}, not {CLEAN_SHA}")
        rec.update(bugs=[], dist_root=str(CLEAN_DIST), clean_sha256=got)
    assert AD.DIST == CLEAN_DIST and AD.WORK == Path(r"D:\fps-slr\adapters\work\R52200"), (AD.DIST, AD.WORK)
    BUILD.mkdir(parents=True, exist_ok=True)
    AD.WORK = BUILD / "R52200"
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    cls = AD.BallpointBreachAdapter
    orig_launch = cls.launch

    def launch_checked(self, seed, config=None):
        t = tree(dist)
        orig_launch(self, seed, config)
        prof = Path(self._profile)
        cdp = int(re.search(r"-(\d+)$", prof.name).group(1))
        pages = [x for x in json.loads(_get(f"http://127.0.0.1:{cdp}/json/list")) if x.get("type") == "page"]
        url = pages[0]["url"] if len(pages) == 1 else None
        q = urllib.parse.urlparse(url or "")
        seen = [b for b in (urllib.parse.parse_qs(q.query).get("ufa_bugs", [""])[0]).split(",") if b]
        base_url = f"{q.scheme}://{q.netloc}"
        idx = _get(base_url + "/index.html")
        js = re.findall(rb'src="/?(assets/[^"]+\.js)"', idx)
        served_ok = idx == (dist / "index.html").read_bytes() and len(js) >= 1 and all(_get(base_url + "/" + j.decode()) == (dist / j.decode()).read_bytes() for j in js)
        row = {"at": time.strftime("%F %T"), "mode": mode, "seed": seed, "profile": str(prof), "page_url_query": q.query, "ufa_bugs_seen": seen,
               "n_seen": len(seen), "want_n": len(bugs), "dist": str(dist), "tree_sha256": t, "served_bytes_equal_dist": served_ok,
               "scripts": [j.decode() for j in js]}
        row["ok"] = (url is not None and sorted(seen) == sorted(bugs) and served_ok and prof.parent == BUILD
                     and t == (CLEAN_SHA if dist == CLEAN_DIST else PATCHED_SHA))
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if not row["ok"]:
            raise SystemExit(f"refused: the page does not run what was asked: {row}")
    cls.launch = launch_checked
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
