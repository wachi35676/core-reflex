r"""REFILL COPY (openfire, 2026-12-14, BRIEF-NEWCAUSES-2026-12-14) of mix_ofm8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-openfire-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the refill
      commit 693afee624d68d377e0d9ad2dd3d3ca1c89c3a1a (TAG names that commit; the spec file must equal its copy there);
  (2) the patched build is the refill build D:\fps-slr\bugs-2026-12\openfire\refill-2026-12-14\patched (plain tree sha256
      dc580b83c4aa835f..., read from the refill spec builds.patched and asserted); clean build unchanged (hook_only, asserted);
  (3) check_armed: the armed list is the refill spec's 25 ids = the 15 frozen armed ids of tag bugs-openfire-freeze2 (asserted
      equal, frozen causes asserted unchanged) followed by the 10 new OF8-RF ids; the original "15 ids, 5 per class" assertion is
      replaced by these; the frozen worktree check (defs_ofm8.check_worktree) is still run;
  (4) MIX_WT and the defs import point at the ORIGINAL driver worktree (absolute), since this copy lives elsewhere;
  (5) DRIVER_VERSION; ALLOWED narrowed to RL2 565706..565711 and RLP 565712..565717.
Original docstring follows.

EIGHT ARM check on openfire freeze2 (OF8, 2026-12-11, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): a port of mix_om8_run.py
and mix_am8_run.py to OpenFire, on the exact game path the runner F3 registry plays (D:\wt\core-reflex-runner, branch runner-f3 at
5032610, runner_f3/registry_f3.py entry "openfire") and the bug job's harness8.py (D:\wt\bugs-openfire\bugs-work\more1208\harness8.py):
the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\openfire, r1c-prep's ufa, contract 1.4 (adapters14.openfire),
the archive's own CORE lane (PORT_BLOCK (46140, 46160), ENet UDP 36140..36159), and for the armed and disarmed builds:
  - adapters14.openfire.OWN_RUNTIME rebound in this process only to D:\fps-slr\bugs-2026-12\openfire\more1208\b1208\patched (plain tree
    sha256 b09b9d46038850132f58bed7b1fa1fce7c5c0552bbfe4926674e66d768c4215f, 3520 files; OpenFire14Adapter.launch overwrites launch config
    "runtime" with OWN_RUNTIME);
  - armed: plan launch_config gains runtime, ufa_bugs (the 15 armed ids in spec order) and bug_numbers (the 15 numbers from the spec);
  - disarmed: plan launch_config gains runtime only, no ufa_bugs and no bug_numbers (registry_f3 "disarmed": "absent");
  - clean: OWN_RUNTIME left untouched at D:\fps-slr\core-games-2026-11-26\openfire\runtime (plain tree sha256 1c3a8542..., byte equal to
    b1208\hook_only), archive launch_config completely unchanged;
  - check_launch_config narrowed (armed/disarmed) to remove ONLY the added keys (runtime, ufa_bugs, bug_numbers) after asserting their exact
    values and asserting no bug_obs, claim_items, s3_raw, smooth_look.

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of D:\wt\core-reflex-mix-improve at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
     mixlab must resolve into vendor_d25 (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8.
  2. ARMING PROOF PER LAUNCH. Wraps adapters14.openfire.OpenFire14Adapter.launch: before every launch hashes the served runtime tree (plain
     tree sha256, every file, matching run.py _tree_sha and builds.patched.sha256) and asserts OWN_RUNTIME == want_rt; after launch asserts
     adapter._mod.RUNTIME == want_rt, Godot subprocess alive with "--path <want_rt>" in argv, env.bugs == expected numbers, and the game's
     own boot state extra bugs_armed == expected numbers (the 15 numbers when armed; [] when disarmed or clean). Writes one row per launch
     to <arm>/arming.jsonl; any failure closes the adapter and refuses.
  3. --mode armed|disarmed|clean, this check's groups and output root, the shared launch gate in place of the archive memory floor.
bug_obs and claim_items are never set.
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

GAME = "openfire"
ARCH = Path(r"D:\wt\core-verify-arch\openfire")
BUGS_WT = Path(r"D:\wt\bugs-openfire-refill")
SPEC_REL = "ufa/adapters/openfire/bugs/armed_set-refill-2026-12-14.json"
TAG = "693afee624d68d377e0d9ad2dd3d3ca1c89c3a1a"   # REFILL: the refill commit (the tag bugs-openfire-refill-v1-2026-12-14 is made on it or a descendant)
TAG_COMMIT = "693afee624d68d377e0d9ad2dd3d3ca1c89c3a1a"
FROZEN_WT = Path(r"D:\wt\bugs-openfire")
FROZEN_TAG = "bugs-openfire-freeze2"
FROZEN_SPEC_REL = "ufa/adapters/openfire/bugs/armed_set_2026-12-08.json"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PATCHED_RT = Path(_TAGSPEC["builds"]["patched"]["tree"])
PATCHED_SHA = _TAGSPEC["builds"]["patched"]["sha256"]
CLEAN_RT = Path(r"D:\fps-slr\core-games-2026-11-26\openfire\runtime")
CLEAN_SHA = _TAGSPEC["builds"]["hook_only"]["sha256"]
assert PATCHED_SHA == "dc580b83c4aa835f76bf339de0d16e71bb26abee704fcd248e228ec50c4050af", PATCHED_SHA
assert str(PATCHED_RT).replace("\\", "/") == "D:/fps-slr/bugs-2026-12/openfire/refill-2026-12-14/patched", PATCHED_RT
assert CLEAN_SHA == "1c3a85428b953597353785e750789df54bb08919714125b515fa6721e98eb2ec", CLEAN_SHA
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\openfire\8arms-2026-12-10")
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block OFM8 = 535740..535745 (launch 5357409) in the free development
# tier B+60000..B+60069 (B = 475700); proofs replay the SPENT unit 535720 e0..e2 (launch 5357209, block L8 of the bug job)
ALLOWED = [range(565706, 565718)]   # REFILL: RL2 565706..565711 and RLP 565712..565717 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(535740, 535746), range(535720, 535721)]
DRIVER_VERSION = "REFILL COPY of mix_ofm8_rl_run (2026-12-14, openfire OF8 + OF8-RF refill build dc580b83)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-openfire-8arms\vendor_d25")   # REFILL: absolute (original worktree)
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


def plain_tree_sha(root: Path) -> tuple[str, int]:
    """Exact run.py _tree_sha / treehash8.py plain hash over every file in root."""
    h = hashlib.sha256()
    n = 0
    for f in sorted(x for x in root.rglob("*") if x.is_file()):
        h.update(f.relative_to(root).as_posix().encode("utf-8") + b"\0" + hashlib.sha256(f.read_bytes()).digest())
        n += 1
    return h.hexdigest(), n


def check_armed() -> dict:
    _od = r"D:\wt\core-reflex-mix-openfire-8arms\drivers"   # REFILL: the original drivers folder
    sys.path.insert(0, _od)
    try:
        import defs_ofm8
        defs_ofm8.check_worktree()
    finally:
        sys.path.remove(_od)
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])
    by_id = {c["id"]: c for c in spec["causes"]}
    # REFILL: 15 frozen armed ids (equal to the frozen tag's armed key) followed by the 10 new OF8-RF ids; frozen causes unchanged
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert kept[:15] == list(fz["armed"]), kept
    assert kept[15:] == ['OF8-RF-P01', 'OF8-RF-P02', 'OF8-RF-P03', 'OF8-RF-P04', 'OF8-RF-RP01', 'OF8-RF-RP02', 'OF8-RF-RP03', 'OF8-RF-RP04', 'OF8-RF-RP05', 'OF8-RF-RP06'] and len(set(kept)) == 25 and all(b in by_id for b in kept), kept
    assert all(by_id[c["id"]] == c for c in fz["causes"]), "frozen causes changed"
    nums_all = dict(spec["launch"]["config"]["bug_numbers"])
    bug_numbers = {b: int(nums_all[b]) for b in kept}
    assert all(bug_numbers[b] == int(by_id[b]["number"]) for b in kept)
    return {"kept": kept, "bug_numbers": bug_numbers, "numbers_sorted": sorted(bug_numbers.values()),
            "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG, "refill": True}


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
    info = check_armed()
    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == Path(r"D:\wt\r1c-prep").resolve(), ufa.__file__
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
    import adapters14.openfire as A14
    G.register_plan(GAME)
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"PORT_BLOCK": (46140, 46160)}, lane
    # Student lifted the openfire blind wall on 2026-12-03 (BUG-WORKER-BRIEF-2026-12-03.md line 292); allow this check's mandated
    # output root OUT_BASE in memory only without editing the frozen 2026-11-28 archive games.py (Amendment 1, before any game ran).
    G.BLIND_ROOTS = tuple(G.BLIND_ROOTS) + (OUT_BASE,)
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
           "lane": dict(lane)}

    # ---- shared launch gate in place of the archive's memory floor (scheduling only)
    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800, game=GAME):
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-openfire-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice and runtime_rebind (exact runner F3 / harness8.py rule)
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    for k in ("runtime", "ufa_bugs", "bug_numbers"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    if mode in ("armed", "disarmed"):
        want_rt, want_sha = PATCHED_RT, PATCHED_SHA
        A14.OWN_RUNTIME = want_rt                               # this process only, disclosed (runner F3 runtime_rebind)
        if mode == "armed":
            want_bugs = list(info["kept"])
            want_nums = list(info["numbers_sorted"])
            added = {"runtime": str(want_rt), "ufa_bugs": list(want_bugs), "bug_numbers": dict(info["bug_numbers"])}
        else:
            want_bugs = []
            want_nums = []
            added = {"runtime": str(want_rt)}                   # registry_f3 "disarmed": "absent" (no ufa_bugs, no bug_numbers)
        lc = {**base["launch_config"], **added}
        for forbid in ("bug_obs", "claim_items", "s3_raw", "smooth_look"):
            assert forbid not in lc, forbid
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig_check = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for kk, v in added.items():
                assert config.get(kk) == v and plan_config.get(kk) == v, (kk, config.get(kk), v)
            for forbid in ("bug_obs", "claim_items", "s3_raw", "smooth_look"):
                assert not config.get(forbid), forbid
            if mode == "disarmed":
                assert "ufa_bugs" not in config and "bug_numbers" not in config
            return orig_check(game, {k_: v for k_, v in config.items() if k_ not in added},
                              {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
        L.check_launch_config = narrow
        rec.update(bugs=want_bugs, bug_numbers_sorted=want_nums, served_tree=str(want_rt), want_tree_sha256=want_sha,
                   lock_lifted=f"{', '.join(sorted(added))} taken out of check_launch_config after exact assertion; adapters14.openfire.OWN_RUNTIME rebound")
    else:
        want_rt, want_sha = CLEAN_RT, CLEAN_SHA
        assert Path(A14.OWN_RUNTIME).resolve() == want_rt.resolve(), A14.OWN_RUNTIME
        assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("runtime")
        want_bugs, want_nums = [], []
        rec.update(bugs=[], bug_numbers_sorted=[], served_tree=str(want_rt), want_tree_sha256=want_sha)

    # ---- per launch proof that the Godot process serves the asked runtime tree and asked armed list
    state = {"launch": 0}
    orig_launch = A14.OpenFire14Adapter.launch

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def launch_checked(self, seed, config=None):
        if Path(A14.OWN_RUNTIME).resolve() != want_rt.resolve():
            raise SystemExit(f"refused: OWN_RUNTIME {A14.OWN_RUNTIME}, asked {want_rt}")
        t_sha, n_files = plain_tree_sha(want_rt)
        if t_sha != want_sha:
            raise SystemExit(f"refused: served tree {want_rt} sha256 {t_sha} ({n_files} files), asked {want_sha}")
        orig_launch(self, seed, config)
        state["launch"] += 1
        ln = state["launch"]
        served_rt = getattr(getattr(self, "_mod", None), "RUNTIME", None)
        proc = getattr(getattr(self, "_env", None), "_proc", None)
        argv_p = list(getattr(proc, "args", []) or [])
        path_arg = argv_p[argv_p.index("--path") + 1] if "--path" in argv_p and argv_p.index("--path") + 1 < len(argv_p) else None
        env_bugs = sorted(int(x) for x in (getattr(getattr(self, "_env", None), "bugs", []) or []))
        boot_last = getattr(getattr(self, "_env", None), "last", None) or {}
        boot_armed = sorted(int(x) for x in (boot_last.get("bugs_armed") or []))
        live_ok = proc is not None and proc.poll() is None
        rt_ok = served_rt is not None and Path(served_rt).resolve() == want_rt.resolve()
        path_ok = path_arg is not None and Path(path_arg).resolve() == want_rt.resolve()
        bugs_ok = env_bugs == want_nums and boot_armed == want_nums
        cfg_ok = (self.config.get("ufa_bugs") == want_bugs) if mode == "armed" else (not self.config.get("ufa_bugs") and not self.config.get("bug_numbers"))
        row = {
            "kind": "launch", "launch": ln, "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode,
            "pid": getattr(proc, "pid", None), "alive": live_ok, "port": getattr(self, "port", None),
            "tree_sha256": t_sha, "want_tree_sha256": want_sha, "tree_files": n_files,
            "served_runtime": str(served_rt), "path_arg": path_arg, "want_runtime": str(want_rt),
            "env_bugs": env_bugs, "boot_bugs_armed": boot_armed, "want_nums": want_nums,
            "ok": bool(live_ok and rt_ok and path_ok and bugs_ok and cfg_ok and t_sha == want_sha),
        }
        write(row)
        if not row["ok"]:
            try:
                self.close()
            finally:
                raise SystemExit(f"refused: the Godot process does not run what was asked: {row}")
    A14.OpenFire14Adapter.launch = launch_checked

    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after = arm_pins()
        rec["arm_module_sha256_lf_after_run"] = after
        rec["rc"] = rc
        rec["launches_checked"] = state["launch"]
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
