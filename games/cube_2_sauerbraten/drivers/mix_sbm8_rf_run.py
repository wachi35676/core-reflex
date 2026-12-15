r"""REFILL COPY (cube_2_sauerbraten, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_sbm8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-cube_2_sauerbraten-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at
      the refill commit 2ba27c8558ac0221ea20e1de12df691a79fe6f27 (TAG names that commit; the spec file must equal its copy there; the channel hook
      live_sb10.py is read from the refill worktree, same LF pin df3f3968 and blob equality at the refill commit);
  (2) the patched build is the refill build /mnt/d/fps-slr/bugs-2026-12/cube_2_sauerbraten/refill-2026-12-14/patchedrf/bin/linux_64_client_ufa (sha256 94c4fe5a8fcf5811..., the refill spec's
      builds.patchedrf, asserted); clean build unchanged (CORE clean pin d5427d12, asserted);
  (3) check_armed: the armed list is the refill spec's 53 ids = the 36 frozen armed ids of tag bugs-cube_2_sauerbraten-freeze1
      (asserted equal to the frozen spec, 12 per class, frozen causes asserted unchanged) followed by the 17 new SB-RF ids; the
      original "36 ids, 12 per class" assertion is replaced by these; defs_sbm8.check_worktree (frozen worktree) still runs;
  (4) MIX_WT and the defs_sbm8 import path point at the ORIGINAL worktree (absolute), since this copy lives elsewhere;
  (5) DRIVER_VERSION; ALLOWED narrowed to RL2 560306..560311 and RLP 560312..560317.
Original docstring follows.

EIGHT ARM check on cube_2_sauerbraten freeze1 (2026-12-13, D25, D27, D86, D87 and D127 of DECISIONS-LOG-2026-12-08.md): a port of
mix_cum8_run.py (original Cube) and mix_ixm8_run.py (Inexor) to Cube 2 Sauerbraten, on the game path the runner F3 registry plays
(D:\wt\core-reflex-runner, branch runner-f3 at 5032610, runner_f3/registry_f3.py entry "cube_2_sauerbraten": freeze1, lane A by default)
and the bug job's own channel hook (D:\wt\bugs-cube_2_sauerbraten\bugs-work\sb10\live_sb10.py at tag bugs-cube_2_sauerbraten-freeze1).

ARCHIVE (D45): this game's 2026-11-26 archive lacks games.register_plan, so the runner plays it on the MAIN TREE D:\wt\core-reflex as
archive, pinned by commit 630e9cb and by the LF sha256 of every core_reflex/*.py there (25 files). This driver reads those 25 pins from the
registry entry at runner-f3 and refuses unless every file equals its pin AND its blob at 630e9cb and no other core_reflex/*.py exists,
checked before core_reflex is imported and again after the run. core_reflex.run.main of the main tree is the runner; r1c-prep's ufa.

BLIND WALL: the main tree games.py still marks cube_2_sauerbraten blind and its run.py wants --root under games.BLIND_ROOTS. The student
lifted the blind wall for this game on 2026-12-03 (BUG-WORKER-BRIEF-2026-12-03.md line 292, "Blind wall is gone"); as the openfire check
did (its amendment 1), this driver appends this check's output root to G.BLIND_ROOTS IN MEMORY before run.main. No file is edited and
nothing in play changes. run.py still keeps hit, kill and death numbers out of its console lines (episodes.jsonl holds them).

Changes against a plain main tree run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
     mixlab must resolve into vendor_d25 (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8.
  2. THE CHANNEL HOOK: live_sb10.install_channel(), pinned by LF sha256 df3f3968 and blob equality at the freeze tag, installed in all
     modes. It wraps SauerbratenAdapter._to_canonical, copying the raw "sb" list into obs extra.ufa_chan ([] when absent); recorder only,
     no arm reads extra.ufa_chan.
  3. ARMING PROOF PER LAUNCH AND PER RESET. Sauerbraten launches one linux_64_client_ufa WSL process per arm launch (beside its Xvfb)
     and resets the map in place per episode. Wrapping SauerbratenAdapter.launch checks before launch that the served binary hashes to
     fdb9737e (armed, disarmed) or d5427d12 (clean); after launch, from the running process itself: /proc/<pid>/exe hashes to that sha256
     and resolves to the asked binary, /proc/<pid>/cwd resolves to /mnt/d/fps-slr/adapters/work/N0306-S/sauerbraten, /proc/<pid>/environ
     holds UFA_BUGS equal to the 36 armed ids in spec order (armed) or none (disarmed and clean; the adapter sets it only when non
     empty), and UFA_PORT lies in lane A. Wrapping SauerbratenAdapter.reset verifies on every episode reset that the same process is
     alive with the asked exe path and UFA_BUGS. One "launch" row per launch and one "reset" row per reset in <arm>/arming.jsonl; any
     failure closes the adapter and refuses.
  4. --mode armed|disarmed|clean, this check's groups and output root, LANE A (passed to run.py as --tcp-lo 44900 --tcp-hi 44910
     --display 397, the lane the bug job's L10 block played). Scheduling stays the main tree run.py's own shared launch gate.
  5. armed and disarmed: the plan launch config's binary key (the CORE clean pin path) is replaced by the patched binary and ufa_bugs is
     added (the 36 ids, or []); check_launch_config runs with exactly those two keys taken out after their values are asserted (the
     registry_f3 narrowing, the same as the bug job's live_sb10.make_env_sb10). clean: the plan launch config unchanged.
bug_obs and item_list are never set; claim_items stays the plan's own value (True), unchanged in every mode.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

GAME = "cube_2_sauerbraten"
ARCH = Path(r"D:\wt\core-reflex")
ARCH_COMMIT = "630e9cb"
RUNNER_WT = Path(r"D:\wt\core-reflex-runner")
RUNNER_REF = "runner-f3"
BUGS_WT = Path(r"D:\wt\bugs-cube_2_sauerbraten-refill")   # REFILL
FROZEN_WT = Path(r"D:\wt\bugs-cube_2_sauerbraten")
SPEC_REL = "ufa/adapters/cube_2_sauerbraten/bugs/armed_set-refill-2026-12-14.json"   # REFILL
FROZEN_SPEC_REL = "ufa/adapters/cube_2_sauerbraten/bugs/armed_set_2026-12-10.json"
HARNESS_REL = "bugs-work/sb10/live_sb10.py"
HARNESS_LF_SHA = "df3f39682dfcf9075c98253ac9596596e735f50f435f6e93b99d51d056d2ddb4"
TAG = "2ba27c8558ac0221ea20e1de12df691a79fe6f27"   # REFILL: the refill commit
TAG_COMMIT = "2ba27c8558ac0221ea20e1de12df691a79fe6f27"   # REFILL
FROZEN_TAG = "bugs-cube_2_sauerbraten-freeze1"
FROZEN_COMMIT = "d498ffbf3cb5e07e9512f0052b6b6951444a089d"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PATCHED_SHA = _TAGSPEC["builds"]["patchedrf"]["sha256"]   # REFILL
PATCHED_BIN = _TAGSPEC["builds"]["patchedrf"]["file"]   # REFILL
CLEAN_SHA = _TAGSPEC["builds"]["clean_pin"]["sha256"]
CLEAN_BIN = _TAGSPEC["builds"]["clean_pin"]["file"]
HOOK_ONLY_SHA = _TAGSPEC["builds"]["hook_only"]["sha256"]
assert PATCHED_SHA == "94c4fe5a8fcf5811b0d651359bc07982f9c480ce0efacccc275f9d9123f55c5a", PATCHED_SHA   # REFILL
assert PATCHED_BIN == "/mnt/d/fps-slr/bugs-2026-12/cube_2_sauerbraten/refill-2026-12-14/patchedrf/bin/linux_64_client_ufa", PATCHED_BIN   # REFILL
assert _TAGSPEC["builds"]["patched_sb10_frozen"]["sha256"] == "fdb9737e99408ab6200ee6a36e44ddf47586f2f14cf4c086e5f1dd743eef6605"
assert CLEAN_SHA == "d5427d12a5a5a8c6a9c73d2a6dbf0fa5cb5d77bb802b6ef22ded3b237592900c", CLEAN_SHA
assert CLEAN_BIN == "/mnt/d/fps-slr/adapters/work/N0306-S/bugs/rollout-2026-11-08/hook/bin/linux_64_client_ufa", CLEAN_BIN
assert HOOK_ONLY_SHA == CLEAN_SHA, (HOOK_ONLY_SHA, CLEAN_SHA)
WORK_WSL = "/mnt/d/fps-slr/adapters/work/N0306-S/sauerbraten"
LANE_A = {"PORT_BLOCK": (44900, 44910), "XVFB_DISPLAY": 397}
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\cube_2_sauerbraten\8arms-2026-12-10")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block SBM8 = 530361..530366 (launch 5303619) in the free development
# tier B+60000..B+60069 (B = 470300); proofs replay the SPENT unit 530340 e0..e2 (launch 5303409, block L10 of the bug job)
ALLOWED = [range(560306, 560318)]   # REFILL: RL2 560306..560311 and RLP 560312..560317 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(530361, 530367), range(530340, 530341)]
DRIVER_VERSION = "REFILL COPY of mix_sbm8_rl_run (2026-12-15, cube_2_sauerbraten SB10 + SB-RF refill build 94c4fe5a)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-cube_2_sauerbraten-8arms") / "vendor_d25"   # REFILL: absolute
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
    extra = sorted(p.name for p in (MIX_WT / "mixlab").glob("*.py") if p.name not in ARM_PINS)
    if bad or extra:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad} extra {extra}")
    return got


def archive_pins() -> dict:
    """D45: the 25 LF sha256 pins of the registry entry at runner-f3; each main tree file must equal its pin and its blob at 630e9cb,
    and no other core_reflex/*.py may exist."""
    t = subprocess.run(["git", "-C", str(RUNNER_WT), "show", f"{RUNNER_REF}:runner_f3/registry_f3.py"], capture_output=True, text=True,
                       check=True).stdout
    i = t.index('"cube_2_sauerbraten": {')
    j = t.index('"dust_corridor": {', i)
    blk = t[i:j]
    assert f'"archive_pin": {{"commit": "{ARCH_COMMIT}"' in blk and r'"archive": r"D:\wt\core-reflex"' in blk, "registry archive pin"
    pins = dict(re.findall(r'"(core_reflex/[a-z_0-9]+\.py)": "([0-9a-f]{64})"', blk))
    if len(pins) != 25:
        raise SystemExit(f"refused: the registry names {len(pins)} archive pins, not 25")
    bad = {}
    for rel, want in pins.items():
        lf = hashlib.sha256((ARCH / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        blob = subprocess.run(["git", "-C", str(ARCH), "show", f"{ARCH_COMMIT}:{rel}"], capture_output=True, check=True).stdout
        if lf != want or hashlib.sha256(blob.replace(b"\r\n", b"\n")).hexdigest() != want:
            bad[rel] = lf
    have = sorted(f"core_reflex/{p.name}" for p in (ARCH / "core_reflex").glob("*.py"))
    extra = [p for p in have if p not in pins]
    if bad or extra:
        raise SystemExit(f"refused: the main tree archive differs from the D45 pin: changed {bad} extra {extra}")
    return pins


def wsl(script: str, timeout: float = 120.0) -> str:
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", script], capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    return (r.stdout or "").strip()


def sha_wsl(path: str) -> str | None:
    out = wsl(f"sha256sum {path} 2>/dev/null | cut -d' ' -f1")
    return out.split()[-1] if out else None


def check_armed() -> dict:
    _od = r"D:\wt\core-reflex-mix-cube_2_sauerbraten-8arms\drivers"   # REFILL: the original drivers folder
    sys.path.insert(0, _od)
    try:
        import defs_sbm8
        defs_sbm8.check_worktree()
    finally:
        sys.path.remove(_od)
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])                         # REFILL: spec order, frozen 36 then the 17 new ids
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    fc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert fc == FROZEN_COMMIT, fc
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    f36 = list(fz["armed"])
    fcls = {c["id"]: c["class"] for c in fz["causes"]}
    assert len(f36) == 36 and len(set(f36)) == 36 and all(sum(fcls[b] == k for b in f36) == 12 for k in ("R", "P", "RP")), f36
    assert spec["causes"][:51] == fz["causes"] and spec["support"][:7] == fz["support"], "REFILL: frozen causes or support changed"
    assert kept[:36] == f36 and kept[36:] == ['SB-RF-R01', 'SB-RF-R02', 'SB-RF-R03', 'SB-RF-R04', 'SB-RF-R05', 'SB-RF-R06', 'SB-RF-R07', 'SB-RF-RP01', 'SB-RF-RP02', 'SB-RF-RP03', 'SB-RF-RP04', 'SB-RF-RP05', 'SB-RF-RP06', 'SB-RF-RP07', 'SB-RF-RP08', 'SB-RF-RP09', 'SB-RF-RP10'], kept
    assert len(kept) == 53 and len(set(kept)) == 53
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG}


def load_channel_hook() -> str:
    p = BUGS_WT / HARNESS_REL
    raw = p.read_bytes()
    lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
    if lf != HARNESS_LF_SHA:
        raise SystemExit(f"refused: {p} LF sha256 {lf}, the runner pin is {HARNESS_LF_SHA}")
    tag_raw = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{HARNESS_REL}"], capture_output=True, check=True).stdout
    if raw.replace(b"\r\n", b"\n") != tag_raw.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {p} differs from its blob at {TAG}")
    spec = importlib.util.spec_from_file_location("mix_sbm8_sb10_live", str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.install_channel()
    return lf


def _opt(argv, name, value):
    if name in argv:
        i = argv.index(name)
        assert argv[i + 1] == str(value), (name, argv[i + 1], value)
        return argv
    return argv + [name, str(value)]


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
    argv = _opt(argv, "--tcp-lo", LANE_A["PORT_BLOCK"][0])
    argv = _opt(argv, "--tcp-hi", LANE_A["PORT_BLOCK"][1])
    argv = _opt(argv, "--display", LANE_A["XVFB_DISPLAY"])
    arm = argv[argv.index("--arm") + 1]
    info = check_armed()
    apins = archive_pins()                              # before core_reflex is imported
    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__     # the D45 main tree archive
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == Path(r"D:\wt\r1c-prep").resolve(), ufa.__file__  # CORE's ufa
    pins = arm_pins()
    import mixlab
    assert Path(mixlab.__file__).resolve().parent.parent == MIX_WT.resolve(), mixlab.__file__             # the vendored D25 arm files
    from mixlab import arms_ext
    arms_ext.install()
    from mixlab import variants_improve5  # noqa: F401
    from mixlab import variants_improve6  # noqa: F401
    from mixlab import variants_improve7  # noqa: F401
    from mixlab import variants_improve8  # noqa: F401
    assert arm_pins() == pins
    from core_reflex import games as G
    from core_reflex import run as R
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from ufa.registry import load_adapter_class
    from ufa.adapters.cube_2_sauerbraten import adapter as SBA
    G.register_plan(GAME)
    hook_lf = load_channel_hook()
    cls = load_adapter_class(P.GAMES[GAME]["adapter_module"])
    if not issubclass(cls, SBA.SauerbratenAdapter) or not getattr(SBA.SauerbratenAdapter, "_sb10_chan", False):
        raise SystemExit(f"refused: the plan's adapter {cls} does not carry the installed sb10 channel hook")
    assert SBA.WORK_WSL == WORK_WSL, SBA.WORK_WSL
    assert dict(G.GAMES[GAME]["lane"]) == {"PORT_BLOCK": (44900, 44920), "XVFB_DISPLAY": 397}, G.GAMES[GAME]["lane"]
    # blind wall lifted by the student on 2026-12-03 (BUG-WORKER-BRIEF-2026-12-03.md line 292): allow this check's output root, in memory
    assert G.GAMES[GAME]["blind"] is True
    G.BLIND_ROOTS = tuple(G.BLIND_ROOTS) + (OUT_BASE,)
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
           "archive": str(ARCH), "archive_commit": ARCH_COMMIT, "archive_pins_lf": apins,
           "blind_roots_added_in_memory": [str(OUT_BASE)],
           "channel_hook_lf_sha256": hook_lf, "adapter_class": f"{cls.__module__}.{cls.__name__}",
           "lane": {"PORT_BLOCK": list(LANE_A["PORT_BLOCK"]), "XVFB_DISPLAY": LANE_A["XVFB_DISPLAY"]}}

    # ---- scheduling: the main tree run.py already takes a slot of the shared launch gate itself (run.wait_memory_floor, gate loaded by
    # file path from D:\wt\core-reflex\core_reflex\launch_gate.py, keyed on the game's config hash); it is NOT overridden here
    assert callable(getattr(R, "wait_memory_floor", None)) and Path(R.SHARED_GATE) == GATE, R.SHARED_GATE
    os.environ.setdefault("CORE_GATE_TAG", "mix-cube_2_sauerbraten-8arms")
    rec["gate"] = "main tree run.wait_memory_floor (shared launch gate, not overridden)"

    # ---- build choice
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG, refill=True)
    base = P.GAMES[GAME]
    assert base["launch_config"].get("binary") == CLEAN_BIN, base["launch_config"]
    assert "ufa_bugs" not in base["launch_config"] and not base.get("refuse_config_keys"), base
    assert base["launch_config"].get("claim_items") is True
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        want_bin = PATCHED_BIN
        want_sha = PATCHED_SHA
        added = {"binary": want_bin, "ufa_bugs": list(want_bugs)}
        lc = {**base["launch_config"], **added}
        assert "bug_obs" not in lc and "item_list" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for kk, v in added.items():
                assert config.get(kk) == v and plan_config.get(kk) == v, (kk, config.get(kk), v)
            assert not config.get("bug_obs") and not config.get("item_list")
            return orig(game, {k_: v for k_, v in config.items() if k_ not in added},
                        {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
        L.check_launch_config = narrow
        want_env = ",".join(want_bugs) if want_bugs else None   # the adapter sets UFA_BUGS only when non-empty
        rec.update(bugs=want_bugs, build_binary_sha256=PATCHED_SHA, binary=want_bin,
                   lock_lifted="binary and ufa_bugs taken out of check_launch_config after their values are asserted (registry_f3 narrowing)")
    else:
        want_bugs = []
        want_bin = CLEAN_BIN
        want_sha = CLEAN_SHA
        want_env = None
        rec.update(bugs=[], binary=want_bin, build_binary_sha256=CLEAN_SHA)
    lo, hi = LANE_A["PORT_BLOCK"]

    # ---- per launch and per reset proof that the linux_64_client_ufa process runs what was asked
    state = {"launch": 0, "reset": 0, "pid": None, "exe_want": None}
    orig_launch, orig_reset, orig_close = SBA.SauerbratenAdapter.launch, SBA.SauerbratenAdapter.reset, SBA.SauerbratenAdapter.close

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def fail(adapter, row):
        try:
            orig_close(adapter)
        finally:
            raise SystemExit(f"refused: the game process does not run what was asked: {row}")

    def proc_env(pid, key):
        envs = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^{key}=' ; echo '|'")
        lines = [x for x in envs.split("|")[0].strip().split("\n") if x.strip()]
        return lines[0][len(key) + 1:] if lines else None

    def launch_checked(self, seed, config=None):
        bsha = sha_wsl(want_bin)
        if bsha != want_sha:
            raise SystemExit(f"refused: target binary {want_bin} hashes {bsha}, asked {want_sha}")
        orig_launch(self, seed, config)
        state["launch"] += 1
        ln = state["launch"]
        ents = [e for e in getattr(self._procs, "_entries", []) if e.get("linux_pid")]
        pid = int(ents[-1]["linux_pid"]) if ents else None
        state["pid"] = pid
        row = {"kind": "launch", "launch": ln, "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode, "linux_pid": pid,
               "binary": want_bin, "binary_sha256_checked": bsha, "want_bugs_n": len(want_bugs),
               "config_binary": str(self.config.get("binary")), "config_claim_items": self.config.get("claim_items")}
        if pid:
            exe = sha_wsl(f"/proc/{pid}/exe")
            exe_path = wsl(f"readlink -f /proc/{pid}/exe")
            exe_want = wsl(f"readlink -f {want_bin}")
            state["exe_want"] = exe_want
            cwd = wsl(f"readlink -f /proc/{pid}/cwd")
            cwd_want = wsl(f"readlink -f {WORK_WSL}")
            got = proc_env(pid, "UFA_BUGS")
            port = proc_env(pid, "UFA_PORT")
            row.update(exe_sha256=exe, exe_path=exe_path, exe_path_want=exe_want, cwd=cwd, cwd_want=cwd_want, ufa_port=port,
                       ufa_bugs_env=got, ufa_bugs_env_n=(len([x for x in got.split(",") if x]) if got is not None else None))
            ok = (exe == want_sha and exe_path == exe_want and cwd == cwd_want and got == want_env and port is not None
                  and port.isdigit() and lo <= int(port) < hi and str(self.config.get("binary")) == want_bin)
            row["ok"] = bool(ok)
        else:
            row.update(ok=False, why="no linux pid")
        write(row)
        if not row["ok"]:
            fail(self, row)

    def reset_checked(self, seed):
        obs = orig_reset(self, seed)
        state["reset"] += 1
        rn = state["reset"]
        pid = state["pid"]
        row = {"kind": "reset", "reset": rn, "launch": state["launch"], "seed": int(seed), "at": time.strftime("%F %T"),
               "mode": mode, "linux_pid": pid}
        if pid:
            chk = wsl(f"readlink -f /proc/{pid}/exe 2>/dev/null; echo '---'; tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^UFA_BUGS=' || true")
            parts = chk.split("---", 1)
            exe_path = parts[0].strip()
            env_lines = [x for x in (parts[1].strip().split("\n") if len(parts) > 1 else []) if x.strip()]
            got = env_lines[0][len("UFA_BUGS="):] if env_lines else None
            ok = (exe_path == state["exe_want"] and got == want_env)
            row.update(exe_path=exe_path, ufa_bugs_env_ok=(got == want_env), ok=bool(ok))
        else:
            row.update(ok=False, why="no linux pid")
        write(row)
        if not row["ok"]:
            fail(self, row)
        return obs

    SBA.SauerbratenAdapter.launch = launch_checked
    SBA.SauerbratenAdapter.reset = reset_checked

    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after = arm_pins()                      # refuses (SystemExit) on a mismatch, also when run.py exits by an exception
        rec["arm_module_sha256_lf_after_run"] = after
        rec["archive_pins_after_run_ok"] = archive_pins() == apins
        rec["rc"] = rc
        rec["launches"] = state["launch"]
        rec["resets"] = state["reset"]
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
