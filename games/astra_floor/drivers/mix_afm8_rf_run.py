r"""REFILL COPY (astra_floor, 2026-12-14, BRIEF-NEWCAUSES-2026-12-14) of mix_afm8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-astra_floor-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the refill
      commit f3a9880f4c55dc81b9c3ec91b795b25b1f3b4e68 (TAG names that commit; the spec file must equal its copy there);
  (2) the patched build is the refill build D:\fps-slr\bugs-2026-12\astra_floor\refill-2026-12-14\patched (lib/game.ts 134c4d2a...,
      lib tree 254d8782..., app and components trees as frozen); clean build unchanged;
  (3) check_armed: the armed list is the refill spec's 27 ids = the 18 frozen armed ids of tag bugs-astra_floor-freeze2 (asserted
      equal) followed by the 9 new AF9-RF ids; the frozen worktree check (defs_afm8.check_worktree) is still run;
  (4) MIX_WT and the defs import point at the ORIGINAL driver worktree (absolute), since this copy lives elsewhere;
  (5) DRIVER_VERSION; ALLOWED narrowed to RL2 561506..561511 and RLP 561512..561517.
Original docstring follows.

EIGHT ARM check on astra_floor freeze2 (AF9, 2026-12-12, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): port of mix_im8_run.py
to ASTRA FLOOR, on the exact game path the runner F3 registry plays (D:\wt\core-reflex-runner, branch runner-f3 at 5032610,
runner_f3/registry_f3.py entry "astra_floor") and the bug job's harness9.py (D:\wt\bugs-astra_floor\bugs-work\more1209\harness9.py):
the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\astra_floor, r1c-prep's ufa, contract 1.4
(adapters14.astra_floor.AstraFloorCore, gpu renderer installed by archive run.py, RestartEnv on death, headless Edge via CDP,
lockstep 8 frames/step), the archive's own CORE lane (PORT_BLOCK (45160, 45180)), and:
  - armed: plan launch_config gains src_root (D:\fps-slr\bugs-2026-12\astra_floor\more1209\b9\patched, pinned by lib/game.ts acc7c531...
    plus source trees lib ae76c568..., app dc9c2fa0..., components 3fe7eb79...) and ufa_bugs (the 18 armed ids in spec order);
  - disarmed: plan launch_config gains src_root (patched) and ufa_bugs [] (exact registry_f3 "disarmed": "empty_list" and L9t rule);
  - clean: archive launch_config completely unchanged (no src_root, no ufa_bugs; serves CORE clean pin D:\fps-slr\adapters\work\R15350\src
    lib/game.ts e6db1ed1..., lib d5720fe9..., app dc9c2fa0..., components 3fe7eb79...);
  - check_launch_config narrowed (armed/disarmed) to remove ONLY src_root and ufa_bugs after asserting their exact values and asserting no
    bug_obs, bugs_obs, claim_items, s3_raw, smooth_look, layer_inputs, buy, shop_ammo, difficulty, port_block, rt.

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of D:\wt\core-reflex-mix-improve at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
     mixlab must resolve into vendor_d25 (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8.
  2. ARMING PROOF PER LAUNCH AND PER RESET. Wraps adapters14.astra_floor.AstraFloorCore.launch and reset:
     - before every launch hashes the served build pins (patched lib/game.ts + lib/app/components trees, or clean lib/game.ts + trees) and,
       for armed/disarmed only, removes any stale .vinext/dev/lock.json inside PATCHED_SRC (never touches the clean copy), matching
       custom_2026_12_09.memguard() and harness9.py;
     - after every launch checks config src_root and ufa_bugs and writes a kind="launch" row to <arm>/arming.jsonl;
     - after every reset() (called at episode start AND on every death-restart page reload) reads back [window.__af9_armed || null,
       location.search] over CDP and asserts exact match (armed: sorted 18 ids and exact ufa_bugs query param; disarmed/clean: null and
       no ufa_bugs param), writing a kind="reset" row to <arm>/arming.jsonl; any failure closes the adapter and refuses.
  3. --mode armed|disarmed|clean, this check's groups and output root, the shared launch gate in place of the archive memory floor.
bug_obs, bugs_obs, claim_items, buy, shop_ammo are never set.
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

GAME = "astra_floor"
ARCH = Path(r"D:\wt\core-verify-arch\astra_floor")
BUGS_WT = Path(r"D:\wt\bugs-astra_floor-refill")
SPEC_REL = "ufa/adapters/astra_floor/bugs/armed_set-refill-2026-12-14.json"
TAG = "f3a9880f4c55dc81b9c3ec91b795b25b1f3b4e68"   # REFILL: the refill commit (the tag bugs-astra_floor-refill-v1-2026-12-14 is made on it or a descendant)
TAG_COMMIT = "f3a9880f4c55dc81b9c3ec91b795b25b1f3b4e68"
FROZEN_WT = Path(r"D:\wt\bugs-astra_floor")
FROZEN_TAG = "bugs-astra_floor-freeze2"
FROZEN_SPEC_REL = "ufa/adapters/astra_floor/bugs/armed_set_2026-12-09.json"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PATCHED_SRC = Path(_TAGSPEC["builds"]["patched"]["src_root"])
PATCHED_GAME_SHA = _TAGSPEC["builds"]["patched"]["sha256"]
PATCHED_TREES = {
    "lib": _TAGSPEC["builds"]["patched"]["lib_tree"],
    "app": _TAGSPEC["builds"]["patched"]["app_tree"],
    "components": _TAGSPEC["builds"]["patched"]["components_tree"],
}
CLEAN_SRC = Path(_TAGSPEC["builds"]["hook_only"]["src_root"])
CLEAN_GAME_SHA = _TAGSPEC["builds"]["hook_only"]["sha256"]
CLEAN_TREES = {
    "lib": "d5720fe93855779b8be74a392e219160fe55ed9e6a6e44434991afacc8b3b41b",
    "app": "dc9c2fa028dfa7c51bb0c2341f85abfac63bb53aa1b6292fd5111c498f9d53b9",
    "components": "3fe7eb79866b82e3f9a35d32a68aef9fe0c27eebb2dbd647f1c9bd43b1da1125",
}
assert PATCHED_GAME_SHA == "134c4d2a27ab7de6284a1e3e5fa684227e5b047533684fe836af197cc3b6d507", PATCHED_GAME_SHA
assert str(PATCHED_SRC).replace("\\", "/") == "D:/fps-slr/bugs-2026-12/astra_floor/refill-2026-12-14/patched", PATCHED_SRC
assert PATCHED_TREES == {"lib": "254d8782af155f2e8d53570a41261a4efaebb86e63b96ab85eae766e0426d58a", "app": "dc9c2fa028dfa7c51bb0c2341f85abfac63bb53aa1b6292fd5111c498f9d53b9", "components": "3fe7eb79866b82e3f9a35d32a68aef9fe0c27eebb2dbd647f1c9bd43b1da1125"}, PATCHED_TREES
assert CLEAN_GAME_SHA == "e6db1ed172d5a0b7c1b86fc76d1f8577ab646a18ca9371c629c1a1228b259095", CLEAN_GAME_SHA
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\astra_floor\8arms-2026-12-10")
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block AFM8 = 531540..531545 (launch 5315409) in the free development tier
# B+60000..B+60069 (B = 471500); proofs replay SPENT units only: 531520 e0..e2 (launch 5315209, bug job L9 first group) and
# 471507 e0..e1 (launch 4715079, k 2, 2026-11-30 CORE dev iter it2-mix2 handover_v3)
ALLOWED = [range(561506, 561518)]   # REFILL: RL2 561506..561511 and RLP 561512..561517 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(531540, 531546), range(531520, 531521), range(471507, 471508)]
DRIVER_VERSION = "REFILL COPY of mix_afm8_rl_run (2026-12-14, astra_floor AF9 + AF9-RF refill build 134c4d2a)"
READBACK = "JSON.stringify([globalThis.__af9_armed === undefined ? null : globalThis.__af9_armed, String(location.search || '')])"
MIX_WT = Path(r"D:\wt\core-reflex-mix-astra_floor-8arms\vendor_d25")   # REFILL: absolute (original worktree)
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


def plain_tree_sha(root: Path) -> str:
    """Exact core_reflex.run._tree_sha hash over every file in root."""
    h = hashlib.sha256()
    for f in sorted(x for x in root.rglob("*") if x.is_file()):
        h.update(f.relative_to(root).as_posix().encode("utf-8") + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_build_pins(src_root: Path, want_game_sha: str, want_trees: dict[str, str]) -> dict:
    gsha = file_sha(src_root / "lib" / "game.ts")
    tshas = {sub: plain_tree_sha(src_root / sub) for sub in ("lib", "app", "components")}
    if gsha != want_game_sha or tshas != want_trees:
        raise SystemExit(f"refused: build pin mismatch in {src_root}: game.ts={gsha} (want {want_game_sha}), trees={tshas} (want {want_trees})")
    return {"game_ts_sha256": gsha, **{f"{k}_tree": v for k, v in tshas.items()}}


def check_armed() -> dict:
    _od = r"D:\wt\core-reflex-mix-astra_floor-8arms\drivers"   # REFILL: the original drivers folder
    sys.path.insert(0, _od)
    try:
        import defs_afm8
        defs_afm8.check_worktree()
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
    # REFILL: 18 frozen armed ids (equal to the frozen tag's armed key) followed by the 9 new AF9-RF ids
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert kept[:18] == list(fz["armed"]), kept
    newids = ["AF9-RF-R01", "AF9-RF-R02", "AF9-RF-R03", "AF9-RF-R04", "AF9-RF-R05", "AF9-RF-R06", "AF9-RF-P01", "AF9-RF-P02", "AF9-RF-P03"]
    assert kept[18:] == newids and len(set(kept)) == 27 and all(b in by_id for b in kept), kept
    assert all(by_id[b]["class"] == fz_c["class"] for fz_c in fz["causes"] for b in [fz_c["id"]]), "frozen causes changed"
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG, "refill": True}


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
    import adapters14.astra_floor as A14
    G.register_plan(GAME)
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"PORT_BLOCK": (45160, 45180)}, lane
    assert not G.GAMES[GAME]["blind"], "astra_floor is not behind a blind wall"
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
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-astra_floor-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice (exact runner F3 / harness9.py rule)
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    for k in ("src_root", "ufa_bugs"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    FORBID = ("bug_obs", "bugs_obs", "claim_items", "s3_raw", "smooth_look", "layer_inputs", "buy", "shop_ammo", "difficulty", "port_block", "rt")
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []      # registry_f3 "disarmed": "empty_list" (matches L9t)
        added = {"src_root": str(PATCHED_SRC), "ufa_bugs": list(want_bugs)}
        lc = {**base["launch_config"], **added}
        for forbid in FORBID:
            assert forbid not in lc, forbid
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig_check = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for kk, v in added.items():
                assert config.get(kk) == v and plan_config.get(kk) == v, (kk, config.get(kk), v)
            for forbid in FORBID:
                assert not config.get(forbid), forbid
            return orig_check(game, {k_: v for k_, v in config.items() if k_ not in added},
                              {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
        L.check_launch_config = narrow
        rec.update(bugs=want_bugs, served_tree=str(PATCHED_SRC), want_game_ts_sha256=PATCHED_GAME_SHA, want_trees=dict(PATCHED_TREES),
                   lock_lifted="src_root, ufa_bugs taken out of check_launch_config after exact assertion (plan files not edited)")
    else:
        want_bugs = None
        assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("src_root")
        rec.update(bugs=[], served_tree=str(CLEAN_SRC), want_game_ts_sha256=CLEAN_GAME_SHA, want_trees=dict(CLEAN_TREES),
                   lock_lifted="none (clean launch_config unchanged)")

    # ---- per launch and per reset proof that the Edge page serves the asked tree and asked armed list
    state = {"launch": 0, "reset": 0}
    orig_launch = A14.AstraFloorCore.launch
    orig_reset = A14.AstraFloorCore.reset

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def readback(adapter):
        raw = adapter._cdp.eval(READBACK, timeout=30)
        vals = json.loads(raw) if isinstance(raw, str) else raw
        return vals[0], vals[1]

    def launch_checked(self, seed, config=None):
        if mode in ("armed", "disarmed"):
            bpins = verify_build_pins(PATCHED_SRC, PATCHED_GAME_SHA, PATCHED_TREES)
            lock = PATCHED_SRC / ".vinext" / "dev" / "lock.json"       # stale dev lock of patched mirror only (memguard)
            if lock.is_file():
                lock.unlink()
        else:
            bpins = verify_build_pins(CLEAN_SRC, CLEAN_GAME_SHA, CLEAN_TREES)
        orig_launch(self, seed, config)
        state["launch"] += 1
        ln = state["launch"]
        cfg_src = self.config.get("src_root")
        cfg_bugs = self.config.get("ufa_bugs")
        self_bugs = list(getattr(self, "_bugs", []))
        if mode in ("armed", "disarmed"):
            src_ok = cfg_src == str(PATCHED_SRC)
            bugs_ok = cfg_bugs == want_bugs and self_bugs == want_bugs
        else:
            src_ok = cfg_src is None
            bugs_ok = cfg_bugs == [] and self_bugs == []
        row = {
            "kind": "launch", "launch": ln, "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode,
            "http_port": getattr(self, "_http_port", None), "src_root": cfg_src,
            **bpins, "cfg_bugs_n": None if cfg_bugs is None else len(cfg_bugs),
            "want_bugs_n": None if want_bugs is None else len(want_bugs),
            "ok": bool(src_ok and bugs_ok),
        }
        write(row)
        if not row["ok"]:
            try:
                self.close()
            finally:
                raise SystemExit(f"refused: launch config mismatch at launch {ln}: {row}")

    def reset_checked(self, seed):
        obs = orig_reset(self, seed)
        state["reset"] += 1
        rn = state["reset"]
        seen_armed, seen_search = readback(self)
        if mode == "armed":
            want_q = "ufa_bugs=" + ",".join(want_bugs)
            ok = (seen_armed == sorted(want_bugs) and want_q in seen_search)
        else:
            ok = (seen_armed is None and "ufa_bugs" not in seen_search)
        row = {
            "kind": "reset", "launch": state["launch"], "reset": rn, "seed": int(seed), "at": time.strftime("%F %T"),
            "mode": mode, "page_armed_n": None if seen_armed is None else len(seen_armed),
            "page_armed_match": (seen_armed == sorted(want_bugs)) if mode == "armed" else (seen_armed is None),
            "search_has_bugs": ("ufa_bugs" in seen_search),
            "ok": bool(ok),
        }
        write(row)
        if not row["ok"]:
            try:
                self.close()
            finally:
                raise SystemExit(f"refused: the Edge page does not run what was asked after reset {rn}: {row} (seen={seen_armed}, search={seen_search})")
        return obs

    A14.AstraFloorCore.launch = launch_checked
    A14.AstraFloorCore.reset = reset_checked

    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after = arm_pins()
        rec["arm_module_sha256_lf_after_run"] = after
        rec["rc"] = rc
        rec["launches_checked"] = state["launch"]
        rec["resets_checked"] = state["reset"]
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
