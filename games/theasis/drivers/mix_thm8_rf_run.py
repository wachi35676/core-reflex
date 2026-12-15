r"""REFILL COPY (theasis, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_thm8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-theasis-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the
      refill commit 75efc52919f21b1a6a9b651065214acb3c70059c (TAG names that commit; the spec file must equal its copy there);
  (2) the patched build is the refill build D:/fps-slr/bugs-2026-12/theasis/refill-2026-12-14/patched (plain tree 69096a3c94a7c300..., the refill spec's builds.patched,
      asserted; the frozen TH10 build 985be159 is asserted as the spec's builds.frozen_patched); clean build unchanged (115632cf);
  (3) check_armed: the armed list is the refill spec's 46 ids, the frozen 30 of tag bugs-theasis-freeze2 in order (asserted equal
      to the frozen spec, 10 per class; the frozen 37 causes, support block and spares asserted unchanged) followed by the 16 new
      TH10-RF ids (R 9, RP 7); the original "30 ids, 10 per class" assertion is replaced by these; defs_thm8.check_worktree and
      check_against_tag (frozen worktree) still run, imported from the ORIGINAL drivers folder;
  (4) READBACK also reads window.__thrf_armed (set only by the THRF guard block): armed must see the 16 new ids (as a set) there,
      the frozen 30 in window.__th10_armed, the 46 in window.UFA_BUGS; disarmed and clean must see null in all three;
  (5) MIX_WT points at the ORIGINAL worktree's vendor_d25 (absolute), since this copy lives elsewhere;
  (6) DRIVER_VERSION; ALLOWED narrowed to RL2 564506..564511 and RLP 564512..564517.
Original docstring follows.

EIGHT ARM check on theasis freeze2 (TH10, 2026-12-13, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): port of
mix_afm8_run.py (astra_floor, the other headless Edge src_root game) to THEASIS, on the exact game path the runner F3 registry plays
(D:\wt\core-reflex-runner, branch runner-f3 at 5032610, runner_f3/registry_f3.py entry "theasis": archive default
D:\wt\core-verify-arch\theasis, launch key src_root, hash kind tree, disarmed "empty_list", lane A PORT_BLOCK (45740, 45760),
one_process) and the bug job's harness10.py (D:\wt\bugs-theasis\bugs-work\th10\harness10.py): the frozen archive CORE runner
core_reflex.run.main of D:\wt\core-verify-arch\theasis, r1c-prep's ufa, contract 1.4 (ufa.adapters.theasis.adapter.TheasisAdapter
with adapter_fixes contract_1_4, headless Edge via CDP, swiftshader renderer as the archive run.py installs, RestartEnv on death,
page reload per reset, lockstep 8 frames per step), the archive's own CORE lane (PORT_BLOCK (45740, 45760)), and:
  - armed: plan launch_config gains src_root (D:\fps-slr\bugs-2026-12\theasis\th10\b10\patched, pinned by the spec's
    builds.patched.sha256 985be159... = the plain tree hash of the served folder, dist tree f19bd792..., main.js a1718796...) and
    ufa_bugs (the 30 armed ids in spec order);
  - disarmed: plan launch_config gains src_root (patched) and ufa_bugs [] (registry_f3 "disarmed": "empty_list", the L10 twin rule);
  - clean: archive launch_config completely unchanged (no src_root, no ufa_bugs; serves the CORE clean pin
    D:\fps-slr\adapters\work\R00162\src, dist tree 115632cf... = spec builds.hook_only.sha256);
  - check_launch_config narrowed (armed/disarmed) to remove ONLY src_root and ufa_bugs after asserting their exact values and asserting
    no bug_obs, bugs_obs, claim_items, layer_inputs, rt, buy, shop_ammo.

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of D:\wt\core-reflex-mix-improve at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
  2. ARMING PROOF PER LAUNCH AND PER RESET. Wraps TheasisAdapter.launch and reset:
     - before every launch hashes the served tree (patched folder 985be159 or clean dist 115632cf); after every launch hashes it again
       (apply_hook.apply() runs inside launch and may rewrite only the working copy) and checks config src_root and ufa_bugs and the
       adapter's own _bugs list; a kind="launch" row goes to <arm>/arming.jsonl;
     - after every reset() (episode start AND every death restart page reload) reads back over CDP
       [window.__th10_armed (set only by the TH10 guard block when armed), window.UFA_BUGS (set only for a non empty list)]:
       armed must see the 30 ids (as a set, the page lists them in bit order) in both; disarmed and clean must see null and null.
       A kind="reset" row goes to <arm>/arming.jsonl; any failure closes the adapter and refuses.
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

GAME = "theasis"
ARCH = Path(r"D:\wt\core-verify-arch\theasis")
BUGS_WT = Path(r"D:\wt\bugs-theasis-refill")   # REFILL
FROZEN_WT = Path(r"D:\wt\bugs-theasis")
SPEC_REL = "ufa/adapters/theasis/bugs/armed_set-refill-2026-12-14.json"   # REFILL
FROZEN_SPEC_REL = "ufa/adapters/theasis/bugs/armed_set_2026-12-10.json"
TAG = "75efc52919f21b1a6a9b651065214acb3c70059c"   # REFILL: the refill commit
TAG_COMMIT = "75efc52919f21b1a6a9b651065214acb3c70059c"   # REFILL
FROZEN_TAG = "bugs-theasis-freeze2"
FROZEN_COMMIT = "09b1ebbb8bd64517a76cab06fcd969630bf88650"
NEW_IDS = ['TH10-RF-R01', 'TH10-RF-R02', 'TH10-RF-R03', 'TH10-RF-R04', 'TH10-RF-R05', 'TH10-RF-R06', 'TH10-RF-R07', 'TH10-RF-R08', 'TH10-RF-R09', 'TH10-RF-RP01', 'TH10-RF-RP02', 'TH10-RF-RP03', 'TH10-RF-RP04', 'TH10-RF-RP05', 'TH10-RF-RP06', 'TH10-RF-RP07']
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PATCHED_SRC = Path(_TAGSPEC["builds"]["patched"]["src_root"])
PATCHED_SHA = _TAGSPEC["builds"]["patched"]["sha256"]
CLEAN_SRC = Path(_TAGSPEC["builds"]["hook_only"]["src_root"])
CLEAN_DIST_SHA = _TAGSPEC["builds"]["hook_only"]["sha256"]
assert PATCHED_SHA == "69096a3c94a7c300a174e21d4a5ffe900340501cf33d7f477b30aac41cad7404", PATCHED_SHA   # REFILL
assert str(PATCHED_SRC).replace("\\", "/") == "D:/fps-slr/bugs-2026-12/theasis/refill-2026-12-14/patched", PATCHED_SRC   # REFILL
assert _TAGSPEC["builds"]["frozen_patched"]["sha256"] == "985be159f1b407c4560ffdd3ce57326d89495c8e8600b86186f2c815540b328a"   # REFILL
assert CLEAN_DIST_SHA == "115632cf7939e6f5146d694f615cf39b1274dfdf419584f8751dbfef39c77e2a", CLEAN_DIST_SHA
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\theasis\8arms-2026-12-10")
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block THM8 = 534540..534545 (launch 5345409) in the free development tier
# B+60000..B+60069 (B = 474500); proofs replay the SPENT unit 534520 e0..e2 only (launch 5345209, the bug job's L10 first group)
ALLOWED = [range(564506, 564518)]   # REFILL: RL2 564506..564511 and RLP 564512..564517 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(534540, 534546), range(534520, 534521)]
DRIVER_VERSION = "REFILL COPY of mix_thm8_rl_run (2026-12-15, theasis TH10 + TH10-RF refill build 69096a3c)"
READBACK = ("JSON.stringify([window.__th10_armed === undefined ? null : window.__th10_armed, "
            "window.UFA_BUGS === undefined ? null : Array.from(window.UFA_BUGS), "
            "window.__thrf_armed === undefined ? null : window.__thrf_armed])")   # REFILL: third value
MIX_WT = Path(r"D:\wt\core-reflex-mix-theasis-8arms") / "vendor_d25"   # REFILL: absolute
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
    """The tree hash of the frozen record (main tree run.py _tree_sha form): sorted relative path, NUL, file sha256."""
    h = hashlib.sha256()
    for f in sorted(x for x in root.rglob("*") if x.is_file()):
        h.update(f.relative_to(root).as_posix().encode("utf-8") + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


def verify_build(mode: str) -> dict:
    if mode in ("armed", "disarmed"):
        got = plain_tree_sha(PATCHED_SRC)
        if got != PATCHED_SHA:
            raise SystemExit(f"refused: patched tree {PATCHED_SRC} hashes {got}, the frozen record says {PATCHED_SHA}")
        return {"tree": str(PATCHED_SRC), "tree_sha256": got}
    got = plain_tree_sha(CLEAN_SRC / "dist")
    if got != CLEAN_DIST_SHA:
        raise SystemExit(f"refused: clean dist tree {CLEAN_SRC}\\dist hashes {got}, the clean pin is {CLEAN_DIST_SHA}")
    return {"tree": str(CLEAN_SRC / "dist"), "tree_sha256": got}


def check_armed() -> dict:
    _od = r"D:\wt\core-reflex-mix-theasis-8arms\drivers"   # REFILL: the original drivers folder
    sys.path.insert(0, _od)
    try:
        import defs_thm8
        defs_thm8.check_worktree()
        defs_thm8.check_against_tag()
    finally:
        sys.path.remove(_od)
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])   # REFILL: 46 ids
    by_id = {c["id"]: c for c in spec["causes"]}
    fc = subprocess.run(["git", "-C", str(FROZEN_WT), "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert fc == FROZEN_COMMIT, fc
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    fby = {c["id"]: c for c in fz["causes"]}
    f30 = list(fz["armed"])
    assert len(f30) == 30 and len(set(f30)) == 30 and all(sum(fby[b]["class"] == k for b in f30) == 10 for k in ("R", "P", "RP")), f30
    assert spec["causes"][:37] == fz["causes"] and spec["support"][:len(fz["support"])] == fz["support"], "REFILL: frozen causes or support changed"
    assert spec["spares"] == fz["spares"], "REFILL: spares changed"
    assert kept == f30 + NEW_IDS, kept
    assert len(kept) == 46 and len(set(kept)) == 46 and all(by_id[b]["class"] == ("RP" if "-RF-RP" in b else "R") for b in NEW_IDS)
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG}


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
    from ufa.adapters.theasis import adapter as TA
    assert Path(TA.__file__).resolve().is_relative_to(Path(r"D:\wt\r1c-prep").resolve()), TA.__file__
    G.register_plan(GAME)
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"PORT_BLOCK": (45740, 45760)}, lane
    assert not G.GAMES[GAME]["blind"], "theasis is not behind a blind wall"
    assert P.GAMES[GAME]["adapter_module"] == "ufa.adapters.theasis.adapter"
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "adapter": TA.__file__, "adapter_sha256_lf": hashlib.sha256(Path(TA.__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
           "lane": dict(lane)}

    # ---- shared launch gate in place of the archive's memory floor (scheduling only)
    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800, game=GAME):
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-theasis-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice (exact runner F3 / harness10.py rule)
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG, refill=True)
    base = P.GAMES[GAME]
    for k in ("src_root", "ufa_bugs"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    FORBID = ("bug_obs", "bugs_obs", "claim_items", "layer_inputs", "rt", "buy", "shop_ammo")
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []      # registry_f3 "disarmed": "empty_list" (matches L10t)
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
        rec.update(bugs=want_bugs, served_tree=str(PATCHED_SRC), want_tree_sha256=PATCHED_SHA,
                   lock_lifted="src_root, ufa_bugs taken out of check_launch_config after exact assertion (plan files not edited)")
    else:
        want_bugs = []
        assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("src_root")
        rec.update(bugs=[], served_tree=str(CLEAN_SRC), want_tree_sha256=CLEAN_DIST_SHA,
                   lock_lifted="none (clean launch_config unchanged)")

    # ---- per launch and per reset proof that the Edge page serves the asked tree and asked armed list
    state = {"launch": 0, "reset": 0}
    orig_launch = TA.TheasisAdapter.launch
    orig_reset = TA.TheasisAdapter.reset

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def readback(adapter):
        raw = adapter._cdp.eval(READBACK)
        vals = json.loads(raw) if isinstance(raw, str) else raw
        return vals[0], vals[1], vals[2]   # REFILL: __thrf_armed third

    def launch_checked(self, seed, config=None):
        b0 = verify_build(mode)
        orig_launch(self, seed, config)
        b1 = verify_build(mode)
        state["launch"] += 1
        ln = state["launch"]
        cfg_src = self.config.get("src_root")
        cfg_bugs = list(self.config.get("ufa_bugs") or [])
        self_bugs = list(getattr(self, "_bugs", []))
        if mode in ("armed", "disarmed"):
            src_ok = cfg_src == str(PATCHED_SRC)
        else:
            src_ok = cfg_src is None
        bugs_ok = cfg_bugs == want_bugs and self_bugs == want_bugs
        row = {"kind": "launch", "launch": ln, "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode,
               "http_port": getattr(self, "_http_port", None), "src_root": cfg_src, "tree_before": b0["tree_sha256"],
               "tree_after": b1["tree_sha256"], "cfg_bugs_n": len(cfg_bugs), "want_bugs_n": len(want_bugs),
               "ok": bool(src_ok and bugs_ok and b0 == b1)}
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
        seen_armed, seen_ufa, seen_rf = readback(self)   # REFILL
        if mode == "armed":
            ok = (seen_armed is not None and seen_ufa is not None and seen_rf is not None
                  and sorted(seen_armed) == sorted(b for b in want_bugs if b not in NEW_IDS)
                  and sorted(seen_rf) == sorted(NEW_IDS) and list(seen_ufa) == want_bugs)
        else:
            ok = (seen_armed is None and seen_ufa is None and seen_rf is None)
        row = {"kind": "reset", "launch": state["launch"], "reset": rn, "seed": int(seed), "at": time.strftime("%F %T"),
               "mode": mode, "page_armed_n": None if seen_armed is None else len(seen_armed),
               "page_ufa_bugs_n": None if seen_ufa is None else len(seen_ufa),
               "page_thrf_armed_n": None if seen_rf is None else len(seen_rf), "ok": bool(ok)}   # REFILL
        write(row)
        if not row["ok"]:
            try:
                self.close()
            finally:
                raise SystemExit(f"refused: the Edge page does not run what was asked after reset {rn}: {row} (seen={seen_armed}, ufa={seen_ufa}, rf={seen_rf})")
        return obs

    TA.TheasisAdapter.launch = launch_checked
    TA.TheasisAdapter.reset = reset_checked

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
        rec["tree_after_run"] = verify_build(mode)
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
