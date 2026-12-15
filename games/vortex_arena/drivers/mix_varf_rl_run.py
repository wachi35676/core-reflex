r"""REFILL COPY (vortex_arena, brief 2026-12-14 + addendum LEAD3, written 2026-12-15) of mix_va8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-vortex_arena-refill, SPEC_REL = armed_set-refill-2026-12-14.json, TAG and TAG_COMMIT = the refill build
      commit 4e073d9d85fd0f29c885505e24f93bd563fc5b7d (the ufa folder must equal it, no untracked file; the spec must equal its copy there);
  (2) PATCHED_TREE / PATCHED_SHA / PATCHED_HOST_DLL_SHA = the refill build D:\fps-slr\bugs-2026-12\vortex_arena\refill-2026-12-14\game-varf (tree 2d9bf09f..., host dll 8b7e27ea...;
      every other file byte equal to game-va8; exe and the five game libraries checked against the same pins); clean build unchanged;
  (3) check_armed: the armed list (UFA_BUGS order) is the 36 frozen armed ids in the frozen order (asserted equal to the frozen spec at
      tag bugs-vortex_arena-freeze1 of D:\wt\bugs-vortex_arena, read with git show) followed by the 36 new ids VA8-RF-R01..R18,
      VA8-RF-RP01..RP18 (the refill spec's refill.new_ids, asserted); the 36 frozen causes of the refill spec must equal the frozen
      spec's causes; class counts R 30, P 12, RP 30;
  (4) a fourth mode "armed36" (proof (c) only): the refill build with ONLY the 36 frozen ids armed;
  (5) ALLOWED narrowed to RL2 566206..566211 and RLP 566212..566217; DRIVER_VERSION;
  (6) MIX_WT = the ORIGINAL vendor_d25 folder D:\wt\core-reflex-mix-vortex_arena-8arms\vendor_d25 (absolute; was relative to the
      driver file, which this copy does not share).
The per launch arming proof is unchanged (UFA_BUGS must equal the asked list in order). Original docstring follows.

EIGHT ARM check on vortex_arena freeze1 (2026-12-11, D25, D27, D33, D86 and D87 of DECISIONS-LOG-2026-12-08.md): run ONE CORE arm.

Play path: the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\vortex_arena (adapter
adapters14.vortex_arena, contract 1.4, CoreMeter, archive lane TCP 46240..46260, deathmatch respawns with restart OFF), with ufa
imported from the frozen bug worktree D:\wt\bugs-vortex_arena (asserted equal to tag bugs-vortex_arena-freeze1 with 0 untracked files).

Modes (--mode armed|disarmed|clean):
  armed     game_dir = D:\fps-slr\bugs-2026-12\vortex_arena\build\game-va8 (tree sha256 5cb54678..., host dll f8452a4c...),
            ufa_bugs = the 36 frozen armed ids in spec order
  disarmed  game_dir = ...\game-va8 (tree sha256 5cb54678..., host dll f8452a4c...), ufa_bugs = [] (proofs only)
  clean     game_dir = ...\game-hook (tree sha256 4925bbff..., host dll f3dba407..., all 7 binaries equal to CORE clean pin),
            ufa_bugs = [] (never touches the shared R15601 working copy)

Changes against plain run.py, in this process only, nothing frozen edited:
  1. THE ARM MODULES (D25): the eight mixlab files of D:\wt\core-reflex-mix-improve at 193ff01, vendored in vendor_d25/mixlab.
     LF normalized sha256 checked before import, after import, and after run against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2.
  2. Launch config sets game_dir (game-va8 or game-hook) and ufa_bugs (36 ids or []); check_launch_config is called with exactly those
     two keys stripped after asserting their exact values and asserting bug_obs, bugs_obs, claim_items, extra_args, zero_view_at_mark
     absent/false.
  3. Build verification: full tree sha256 of game_dir plus exe and all 6 VortexArena DLLs hashed BEFORE launch and AFTER the run;
     any mismatch refuses.
  4. ARMING PROOF per launch (crash relaunches covered): ufa.base.ProcessGroup.start is wrapped in this process only to verify and log
     every VortexArena.exe boot into <arm>/arming.jsonl (exe path and sha256, host dll sha256, 5 game library dll shas equal to clean pin,
     cwd equal to game_dir, env UFA_BUGS exact match to want_env, no inherited UFA_BUG* env var). A mismatch stops the run.
  5. Shared launch gate wait_memory_floor limit_s widened to 8 hours (scheduling only).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

GAME = "vortex_arena"
ARCH = Path(r"D:\wt\core-verify-arch\vortex_arena")
BUGS_WT = Path(r"D:\wt\bugs-vortex_arena-refill")   # REFILL
SPEC_REL = "ufa/adapters/vortex_arena/bugs/armed_set-refill-2026-12-14.json"   # REFILL
TAG = "4e073d9d85fd0f29c885505e24f93bd563fc5b7d"   # REFILL: the refill build commit
TAG_COMMIT = "4e073d9d85fd0f29c885505e24f93bd563fc5b7d"
FROZEN_WT = Path(r"D:\wt\bugs-vortex_arena")
FROZEN_TAG = "bugs-vortex_arena-freeze1"
FROZEN_SPEC_REL = "ufa/adapters/vortex_arena/bugs/armed_set_2026-12-08.json"
BUILD_ROOT = Path(r"D:\fps-slr\bugs-2026-12\vortex_arena\build")
PATCHED_TREE = Path(r"D:\fps-slr\bugs-2026-12\vortex_arena\refill-2026-12-14\game-varf")   # REFILL build
HOOK_TREE = BUILD_ROOT / "game-hook"
PATCHED_SHA = "2d9bf09f25c4d0fa4afce054d8803fc9c47250fc96a76ff196d742482cf2c96c"   # REFILL
HOOK_SHA = "4925bbffce8196f03a1a7c2fb103ab782c53c3950c148e4c467b484c208856ba"
EXE_SHA = "cb9b034091be3594e8ebc33cf67ceaefecb7111f59deec88e185c4a36ac03c2b"
PATCHED_HOST_DLL_SHA = "8b7e27ea24ca65d58b5ad11a055d274e1336bdc346ef655286ef09bdc98d4717"   # REFILL
CLEAN_HOST_DLL_SHA = "f3dba407a7d700594f05d18f82991d5d05625a0c27bdf006643ba190456bdbda"
SHARED_LIB_PINS = {
    "data_VortexArena_windows_x86_64/VortexArena.Common.dll": "63323f34ada06a002792dd1ee59f4e1441a7d98c6dadfaecb2c1845488a2f91f",
    "data_VortexArena_windows_x86_64/VortexArena.Engine.dll": "db55e6b8e1c47b3037fe3059a0491dfdda62b3be2506ba38bcf7b2b73948fcea",
    "data_VortexArena_windows_x86_64/VortexArena.Formats.dll": "f560882c0076011566589de12137b0990fa09c201a2527c5442c9fde0b0316ad",
    "data_VortexArena_windows_x86_64/VortexArena.Net.dll": "746f5a2be766da1e7f7d583fdbc52d5a0b98b0c8dd7e81fa2bc44d429b784023",
    "data_VortexArena_windows_x86_64/VortexArena.Server.dll": "00cac7220391285585278d025d0c36dbce96d7730a0d97e0ab96f333a3549288",
}
HOST_DLL_REL = "data_VortexArena_windows_x86_64/VortexArena.dll"
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\vortex_arena\8arms-2026-12-10")
# Named in SEED-LEDGER-CORE.md before any run: NEW DEV block VA8M = 536240..536245 (launch 5362409) in free dev tier 536200..536269;
# proofs replay ONLY spent L8 unit 536220 e0..e2 (launch 5362209).
ALLOWED = [range(566206, 566218)]   # REFILL: RL2 566206..566211 and RLP 566212..566217 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(536240, 536246), range(536220, 536221)]
DRIVER_VERSION = "REFILL COPY of mix_va8_rl_run (2026-12-15, freeze1 + VA8-RF refill build 2d9bf09f)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-vortex_arena-8arms\vendor_d25")   # REFILL: the original folder (absolute)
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


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tree_sha(p: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(x for x in p.rglob("*") if x.is_file()):
        h.update(f.relative_to(p).as_posix().encode("utf-8") + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


def check_binaries(tree: Path, want_host_dll_sha: str) -> dict:
    exe_sha = sha(tree / "VortexArena.exe")
    host_sha = sha(tree / HOST_DLL_REL)
    libs = {rel: sha(tree / rel) for rel in SHARED_LIB_PINS}
    bad_libs = {rel: got for rel, got in libs.items() if got != SHARED_LIB_PINS[rel]}
    if exe_sha != EXE_SHA or host_sha != want_host_dll_sha or bad_libs:
        raise SystemExit(f"refused: binary pin mismatch in {tree}: exe={exe_sha} host={host_sha} bad_libs={bad_libs}")
    return {"exe_sha256": exe_sha, "host_dll_sha256": host_sha, "game_libs_equal_clean_pin": True}


def check_armed() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    if subprocess.run(["git", "-C", str(BUGS_WT), "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
        raise SystemExit("refused: bug worktree ufa differs from freeze tag")
    untr = [ln for ln in subprocess.run(["git", "-C", str(BUGS_WT), "ls-files", "--others", "--exclude-standard", "--", "ufa"],
                                        capture_output=True, text=True, check=True).stdout.splitlines()
            if ln.strip() and not ln.endswith(".pyc") and "__pycache__" not in ln]
    if untr:
        raise SystemExit(f"refused: untracked files under bug worktree ufa: {untr[:5]}")
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: spec differs from freeze tag")
    spec = json.loads(tag_bytes)
    # REFILL: the 36 frozen armed ids in the frozen order, then the 36 new ids
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    fkept = list(fz["armed"])
    assert len(fkept) == 36 == len(set(fkept)), fkept
    newids = ['VA8-RF-R01', 'VA8-RF-R02', 'VA8-RF-R03', 'VA8-RF-R04', 'VA8-RF-R05', 'VA8-RF-R06', 'VA8-RF-R07', 'VA8-RF-R08', 'VA8-RF-R09', 'VA8-RF-R10', 'VA8-RF-R11', 'VA8-RF-R12', 'VA8-RF-R13', 'VA8-RF-R14', 'VA8-RF-R15', 'VA8-RF-R16', 'VA8-RF-R17', 'VA8-RF-R18', 'VA8-RF-RP01', 'VA8-RF-RP02', 'VA8-RF-RP03', 'VA8-RF-RP04', 'VA8-RF-RP05', 'VA8-RF-RP06', 'VA8-RF-RP07', 'VA8-RF-RP08', 'VA8-RF-RP09', 'VA8-RF-RP10', 'VA8-RF-RP11', 'VA8-RF-RP12', 'VA8-RF-RP13', 'VA8-RF-RP14', 'VA8-RF-RP15', 'VA8-RF-RP16', 'VA8-RF-RP17', 'VA8-RF-RP18']
    assert list(spec["refill"]["new_ids"]) == newids
    assert spec["causes"][:36] == fz["causes"], "frozen causes changed"
    kept = list(spec["armed"])
    assert kept == fkept + newids and len(set(kept)) == 72, kept
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    assert Counter(cls[b] for b in kept) == Counter({"R": 30, "P": 12, "RP": 30}), kept
    assert spec["builds"]["patched"]["sha256"] == PATCHED_SHA and spec["builds"]["hook_only"]["sha256"] == HOOK_SHA, spec["builds"]
    assert spec["builds"]["patched"]["host_dll_sha256"] == PATCHED_HOST_DLL_SHA
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    mode = argv[argv.index("--mode") + 1]
    del argv[argv.index("--mode"):argv.index("--mode") + 2]
    assert mode in ("armed", "armed36", "disarmed", "clean"), mode   # REFILL: armed36
    gs = [int(x) for x in argv[argv.index("--groups") + 1].split(",")] if "--groups" in argv else []
    if not gs or not all(any(g in r for r in ALLOWED) for g in gs):
        raise SystemExit("refused: give --groups, only groups named for this work in the seed ledger")
    root = Path(argv[argv.index("--root") + 1])
    if OUT_BASE.resolve() not in root.resolve().parents:
        raise SystemExit(f"refused: --root must be under {OUT_BASE}")
    arm = argv[argv.index("--arm") + 1]

    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == BUGS_WT.resolve(), ufa.__file__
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

    from core_reflex import games as G
    from core_reflex import run as R
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    import ufa.base as UB

    G.register_plan(GAME)
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"PORT_BLOCK": (46240, 46260)}, lane
    info = check_armed()

    want_tree = PATCHED_TREE if mode in ("armed", "armed36", "disarmed") else HOOK_TREE   # REFILL: armed36
    want_tree_sha = PATCHED_SHA if mode in ("armed", "armed36", "disarmed") else HOOK_SHA
    want_host_sha = PATCHED_HOST_DLL_SHA if mode in ("armed", "armed36", "disarmed") else CLEAN_HOST_DLL_SHA
    want_bugs = list(info["kept"]) if mode == "armed" else (list(info["kept"][:36]) if mode == "armed36" else [])   # REFILL
    want_env = ",".join(want_bugs)  # VortexArenaAdapter sets UFA_BUGS = ",".join(armed) whenever game_dir is set

    bins_before = check_binaries(want_tree, want_host_sha)
    tree_before = tree_sha(want_tree)
    if tree_before != want_tree_sha:
        raise SystemExit(f"refused: served tree {want_tree} sha {tree_before} != frozen {want_tree_sha}")

    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {
        "arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"),
        "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
        "driver_sha256": sha(Path(__file__)), "driver_version": DRIVER_VERSION,
        "bug_set_sha256": info["set_sha256"], "freeze_tag": TAG, "freeze_commit": TAG_COMMIT,
        "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins,
        "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
        "lane": {k: (list(v) if isinstance(v, tuple) else v) for k, v in lane.items()},
        "game_dir": str(want_tree), "build_tree_sha256": want_tree_sha,
        "exe_sha256": bins_before["exe_sha256"], "host_dll_sha256": bins_before["host_dll_sha256"],
        "bugs": want_bugs, "want_env_UFA_BUGS": want_env,
    }

    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800, game=GAME):
        assert game == GAME, game
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-vortex_arena-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    base = P.GAMES[GAME]
    assert not ({"game_dir", "ufa_bugs", "bug_obs", "bugs_obs", "claim_items", "extra_args", "zero_view_at_mark"} & set(base["launch_config"])), base["launch_config"]
    added = {"game_dir": str(want_tree), "ufa_bugs": list(want_bugs)}
    lc = {**base["launch_config"], **added}
    P.GAMES[GAME] = {**base, "launch_config": lc}
    orig_check = L.check_launch_config

    def narrow(game, config, plan_config, *a, **k):
        for kk, v in added.items():
            assert config.get(kk) == v and plan_config.get(kk) == v, (kk, config.get(kk), v)
        for badk in ("bug_obs", "bugs_obs", "claim_items", "extra_args", "zero_view_at_mark"):
            assert not config.get(badk), (badk, config.get(badk))
        return orig_check(game, {k_: v for k_, v in config.items() if k_ not in added},
                          {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
    L.check_launch_config = narrow

    orig_start = UB.ProcessGroup.start
    boot_n = {"n": 0}

    def start_rec(self, argv_, *a, **k):
        av = [str(x) for x in argv_]
        if av and Path(av[0]).name.lower() == "vortexarena.exe":
            boot_n["n"] += 1
            e = k.get("env") or {}
            got_env = e.get("UFA_BUGS")
            got_cwd = k.get("cwd")
            bins_now = check_binaries(want_tree, want_host_sha)
            want_exe = (want_tree / "VortexArena.exe").resolve()
            ok = bool(
                Path(av[0]).resolve() == want_exe
                and got_cwd is not None and Path(got_cwd).resolve() == want_tree.resolve()
                and got_env == want_env
                and "--headless" in av and "--fixed-fps" in av
                and bins_now["exe_sha256"] == EXE_SHA
                and bins_now["host_dll_sha256"] == want_host_sha
                and not any(k_.startswith("UFA_BUG") for k_ in os.environ)
            )
            row = {
                "at": time.strftime("%F %T"), "boot": boot_n["n"], "mode": mode, "exe": av[0],
                "cwd": got_cwd, "exe_sha256": bins_now["exe_sha256"], "host_dll_sha256": bins_now["host_dll_sha256"],
                "tree_sha256": tree_before, "UFA_BUGS": got_env, "want_UFA_BUGS": want_env,
                "ufa_bugs_n": len([x for x in (got_env or "").split(",") if x]),
                "ok": ok,
            }
            with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            if not ok:
                raise SystemExit(f"refused: VortexArena boot does not match requested mode: {row}")
        return orig_start(self, argv_, *a, **k)
    UB.ProcessGroup.start = start_rec

    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after_pins = arm_pins()
        after_bins = check_binaries(want_tree, want_host_sha)
        after_tree = tree_sha(want_tree)
        rec["arm_module_sha256_lf_after_run"] = after_pins
        rec["build_tree_sha256_after_run"] = after_tree
        rec["exe_sha256_after_run"] = after_bins["exe_sha256"]
        rec["host_dll_sha256_after_run"] = after_bins["host_dll_sha256"]
        rec["boots"] = boot_n["n"]
        rec["rc"] = rc
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after_pins == pins and after_tree == want_tree_sha and after_bins["host_dll_sha256"] == want_host_sha
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
