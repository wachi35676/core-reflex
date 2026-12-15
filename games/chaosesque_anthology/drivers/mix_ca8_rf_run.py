r"""REFILL COPY (chaosesque_anthology, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_ca8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-chaosesque_anthology-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at
      the refill commit bc88d94974a244e9ef4093f18ba6edf3282b445f (TAG names that commit; the spec file must equal its copy there);
  (2) the patched build is the refill build (progs eb68facc, folder tree 5bc4f26e) in
      D:\fps-slr\bugs-2026-12\chaosesque_anthology\refill-2026-12-14\patched, read from the refill spec key builds_refill (the
      frozen builds key is asserted unchanged); the clean build is unchanged;
  (3) check_armed: the armed list is the refill spec's 32 ids = the 15 frozen armed ids of tag bugs-chaosesque_anthology-freeze1
      (asserted equal, frozen causes asserted unchanged) followed by the 17 new CE8-RF ids; armed mode arms all 32 (the arming
      proof checks "+set ufa_bugs" on the game process cmdline against all 32);
  (4) MIX_WT points at the ORIGINAL driver worktree (absolute), since this copy lives elsewhere;
  (5) DRIVER_VERSION; ALLOWED narrowed to RL2 565006..565011 and RLP 565012..565017.
Original docstring follows.

EIGHT ARM check on chaosesque_anthology freeze1 (2026-12-11, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): port of
mix_rz8_run.py (the rexuiz eight arm check, same DarkPlaces engine family, same progs_dir and ufa_bugs keys) to ChaosEsque Anthology,
the game path being the one the runner F3 registry plays (D:\wt\core-reflex-runner, branch runner-f3 at 5032610,
runner_f3/registry_f3.py entry "chaosesque_anthology", and the bug job's live8.py): the frozen archive CORE runner core_reflex.run.main
of D:\wt\core-verify-arch\chaosesque_anthology, r1c-prep's ufa, the archive's own CORE lane (TCP 46000..46018, UDP 46019, display 450,
/tmp/core-chaosesque-home), and for the armed and disarmed builds the plan launch config gaining progs_dir = ce8/build8/patched (WSL
path) and ufa_bugs (the 15 armed ids in spec order, or an empty list), with check_launch_config run with exactly those two keys taken
out after their values are asserted, and progs_sha256_must_be_none replaced by: the adapter must report exactly the frozen progs
(9cd82126), as run_f3.py and live8.py do for this game. The clean build is the archive runner unchanged (shipped progs inside the mod
pk3; the plan lock progs_sha256_must_be_none stays and the adapter must report no progs).

Changes against plain run.py, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     unchanged since the red_eclipse check wrote them by `git show 193ff01:mixlab/<file>`). mixlab must resolve into vendor_d25
     (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8. The LF normalized sha256 of the eight files is
     checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after it and after the run, and recorded in
     mix_run.json; a mismatch refuses.
  2. ARMING PROOF per launch (L.make_env wrapped, crash relaunches covered). Before the launch: the build tree (ce8/build8/patched)
     hashes to the frozen c1421b20 (armed, disarmed), the clean hooked engine binary to 2fc1f19a and the shipped mod pk3 to ff110b12
     (every mode). After the launch, from the game process's own /proc/<pid>/cmdline: "+set ufa_bugs <ids>" equal to the 15 armed ids
     in spec order (armed), absent (disarmed and clean; the adapter adds nothing for an empty list); /proc/<pid>/exe hashes to 2fc1f19a;
     the adapter's reported progs_sha256 (launch record adapter_progs_sha256) equals 9cd82126 (armed, disarmed) or is None (clean); the
     copied progs file in the user dir hashes to 9cd82126 (armed, disarmed) or is absent (clean). One row per launch in
     <arm>/arming.jsonl; any failure closes the launch and refuses.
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

GAME = "chaosesque_anthology"
ARCH = Path(r"D:\wt\core-verify-arch\chaosesque_anthology")
BUGS_WT = Path(r"D:\wt\bugs-chaosesque_anthology-refill")   # REFILL
SPEC_REL = "ufa/adapters/chaosesque_anthology/bugs/armed_set-refill-2026-12-14.json"   # REFILL
TAG = "bc88d94974a244e9ef4093f18ba6edf3282b445f"   # REFILL: the refill commit (the tag bugs-chaosesque_anthology-refill-v1-2026-12-14 is made on it)
TAG_COMMIT = "bc88d94974a244e9ef4093f18ba6edf3282b445f"
FROZEN_TAG = "bugs-chaosesque_anthology-freeze1"
FROZEN_SPEC_REL = "ufa/adapters/chaosesque_anthology/bugs/armed_set-2026-12-08.json"
BUILD_WIN = Path(r"D:\fps-slr\bugs-2026-12\chaosesque_anthology\refill-2026-12-14\patched")   # REFILL
ENGINE = "/root/ufa-R61943/game/chaosesque-ufa-glx"
ENGINE_SHA = "2fc1f19a14590f906cd22a750c3f28c6b61b54c2fae13d2a42f45cf6a6ca7b05"
MOD_PK3 = "/root/ufa-R61943/game/data/zzzzzz999999_xmod-chaos-esque-xonotic-full_source_and_exec_binaries.pk3"
MOD_PK3_SHA = "ff110b12a71da236602ef3a878aedcffb06ce1ebca05b7ce5848b7c1cfcf60b0"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
assert _TAGSPEC["builds"]["patched"]["progs_sha256"] == "9cd82126df9ab1292c535737b2e161fde75d1a9c19d3b93a20e9930f281fc83e"   # REFILL: frozen builds key unchanged
PATCHED_DIR = _TAGSPEC["builds_refill"]["patched"]["progs_dir"]   # REFILL
PATCHED_TREE_SHA = _TAGSPEC["builds_refill"]["patched"]["sha256"]
PROGS_SHA = _TAGSPEC["builds_refill"]["patched"]["progs_sha256"]
assert PATCHED_DIR == "/mnt/d/fps-slr/bugs-2026-12/chaosesque_anthology/refill-2026-12-14/patched", PATCHED_DIR
assert PATCHED_TREE_SHA == "5bc4f26e59e7c5743259e944c12146fe599438f08629d30b22ed79d73d0e3ae1", PATCHED_TREE_SHA
assert PROGS_SHA == "eb68facc4e88693c0185b2ceddb642eade48f5ee536c030d409b1dceda2417ff", PROGS_SHA
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\chaosesque_anthology\8arms-2026-12-10")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md 2026-12-11 before any run: NEW DEV block CA8 = 535040..535045 (launch 5350409) in the free development
# tier B+60000..B+60069 (B = 475000); proofs replay the SPENT L8 unit 535020 e0..e2 (launch 5350209) and the SPENT 2026-12-02
# verification handover_v3 unit 475019 e0 (launch 4750199)
ALLOWED = [range(565006, 565018)]   # REFILL: RL2 565006..565011 and RLP 565012..565017 only;
DRIVER_VERSION = "REFILL COPY of mix_ca8_rl_run (2026-12-15, chaosesque CE8 + CE8-RF refill build eb68facc)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-chaosesque_anthology-8arms\vendor_d25")   # REFILL: absolute (original worktree)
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


def tree_sha(p: Path) -> str:
    """core_reflex.run.hash_patched_build / live8.tree_sha: sha256 over (relative posix path, NUL, sha256 of the file) in sorted order."""
    h = hashlib.sha256()
    for f in sorted(x for x in p.rglob("*") if x.is_file()):
        h.update(f.relative_to(p).as_posix().encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


def wsl(script: str, timeout: float = 120.0) -> str:
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", script], capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    return (r.stdout or "").strip()


def check_armed() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    allkept = list(spec["armed"])
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    # REFILL: 15 frozen armed ids (equal to the frozen tag's armed key, frozen causes unchanged) followed by the 17 CE8-RF ids
    fz = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert allkept[:15] == list(fz["armed"]) and spec["causes"][:28] == fz["causes"] and spec["builds"] == fz["builds"], "frozen part changed"
    assert allkept[15:] == ['CE8-RF-RP32', 'CE8-RF-RP33', 'CE8-RF-RP34', 'CE8-RF-RP35', 'CE8-RF-RP36', 'CE8-RF-RP37', 'CE8-RF-RP38', 'CE8-RF-RP39', 'CE8-RF-RP40', 'CE8-RF-RP41', 'CE8-RF-RP42', 'CE8-RF-P43', 'CE8-RF-P44', 'CE8-RF-P45', 'CE8-RF-P46', 'CE8-RF-P47', 'CE8-RF-P48'] and len(set(allkept)) == 32, allkept
    kept = allkept[:15]
    assert len(kept) == 15 and len(set(kept)) == 15 and all(sum(cls[b] == k for b in kept) == 5 for k in ("R", "P", "RP")), kept
    return {"kept": allkept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG, "refill": True}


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
    assert Path(mixlab.__file__).resolve().parent.parent == MIX_WT.resolve(), mixlab.__file__     # the vendored D25 arm files
    from mixlab import arms_ext
    arms_ext.install()
    from mixlab import variants_improve5  # noqa: F401
    from mixlab import variants_improve6  # noqa: F401
    from mixlab import variants_improve7  # noqa: F401
    from mixlab import variants_improve8  # noqa: F401
    assert arm_pins() == pins
    from core_reflex import games as G
    from core_reflex import run as R
    from oq_trial import trialrun
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    G.register_plan(GAME)
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"USERDIR": "/tmp/core-chaosesque-home", "PORT_BLOCK": (46000, 46019), "GAME_UDP_PORT": 46019, "XVFB_DISPLAY": 450}, lane
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
           "lane": {k: (list(v) if isinstance(v, tuple) else v) for k, v in lane.items()}}

    # ---- the shared launch gate in place of the archive's own memory floor (scheduling only)
    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800, game=GAME):
        assert game == GAME, game
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-chaosesque_anthology-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice
    want_bugs: list[str] = []
    info = check_armed()
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    assert base.get("progs_sha256_must_be_none") is True, base
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        added = {"progs_dir": PATCHED_DIR, "ufa_bugs": want_bugs}
        lc = {**base["launch_config"], **added}
        assert "bug_obs" not in lc and "claim_items" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc, "progs_sha256_must_be_none": False}
        orig = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for kk, v in added.items():
                assert config.get(kk) == v and plan_config.get(kk) == v, (kk, config.get(kk), v)
            assert not config.get("bug_obs") and not config.get("claim_items")
            return orig(game, {k_: v for k_, v in config.items() if k_ not in added},
                        {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
        L.check_launch_config = narrow
        rec.update(bugs=want_bugs, build_tree_sha256=PATCHED_TREE_SHA, progs_sha256=PROGS_SHA, progs_dir=PATCHED_DIR,
                   lock_lifted="progs_sha256_must_be_none replaced by: the adapter must report exactly the frozen progs " + PROGS_SHA[:12])
        want_progs = PROGS_SHA
    else:
        assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("progs_dir")
        rec.update(bugs=[], progs_dir=None, progs_sha256=None)
        want_progs = None

    # ---- per launch proof that the game process got what was asked
    orig_make = L.make_env

    def make_env_checked(*a, **k):
        tree_now = tree_sha(BUILD_WIN) if want_progs else None
        if want_progs and tree_now != PATCHED_TREE_SHA:
            raise SystemExit(f"refused: build8/patched now hashes {tree_now}, frozen {PATCHED_TREE_SHA}")
        eng = (wsl(f"sha256sum {ENGINE}").split() or [None])[0]
        if eng != ENGINE_SHA:
            raise SystemExit(f"refused: {ENGINE} is {eng}, not {ENGINE_SHA}")
        pk3 = (wsl(f"sha256sum {MOD_PK3}").split() or [None])[0]
        if pk3 != MOD_PK3_SHA:
            raise SystemExit(f"refused: {MOD_PK3} is {pk3}, not {MOD_PK3_SHA}")
        env, lrec = orig_make(*a, **k)
        pid = trialrun.linux_pid(env)
        row = {"at": time.strftime("%F %T"), "mode": mode, "n": lrec.get("n"), "linux_pid": pid, "build_tree_sha256_checked": tree_now,
               "engine_sha256_checked": eng, "mod_pk3_sha256_checked": pk3, "adapter_progs_sha256": lrec.get("adapter_progs_sha256")}
        if pid:
            cmd = wsl(f"tr '\\0' '\\n' < /proc/{pid}/cmdline 2>/dev/null")
            toks = cmd.split("\n")
            got = None
            for i, tk in enumerate(toks[:-2]):
                if tk == "+set" and toks[i + 1] == "ufa_bugs":
                    got = toks[i + 2]
            got_l = [x for x in (got or "").split(",") if x]
            exe = (wsl(f"sha256sum /proc/{pid}/exe | cut -d' ' -f1") or "").strip()
            exe_path = wsl(f"readlink -f /proc/{pid}/exe")
            ud = lane["USERDIR"]
            dat = (wsl(f"test -f {ud}/data/progs.dat && sha256sum {ud}/data/progs.dat | cut -d' ' -f1 || echo absent") or "").strip()
            row.update(ufa_bugs_cmdline=got_l, ufa_bugs_n=len(got_l), ufa_bugs_on_cmdline=got is not None, exe_sha256=exe, exe_path=exe_path,
                       userdir_progs=dat, cmdline=" ".join(toks)[:500], want_bugs_n=len(want_bugs), want_progs=want_progs)
            ok = (got_l == want_bugs and (got is not None) == bool(want_bugs) and exe == ENGINE_SHA
                  and lrec.get("adapter_progs_sha256") == want_progs and dat == (want_progs or "absent"))
            row["ok"] = bool(ok)
        else:
            row.update(ok=False, why="no linux pid")
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if not row["ok"]:
            try:
                L.close_launch(env, lrec)
            finally:
                raise SystemExit(f"refused: the game process does not run what was asked: {row}")
        return env, lrec
    L.make_env = make_env_checked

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
