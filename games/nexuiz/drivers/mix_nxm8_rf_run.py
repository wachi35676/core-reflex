r"""REFILL COPY (nexuiz, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_nxm8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-nexuiz-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the refill
      commit c4b6e9ca1889d66d285dfd2adb0d3891dd6c4f92 (TAG names that commit; the spec file must equal its copy there);
  (2) the patched engine is the refill engine /root/bugs-nexuiz/refill-patched/darkplaces-glx (503bf65d), read from the refill spec key
      builds_refill (the frozen builds key is asserted unchanged); the clean engine is unchanged;
  (3) check_armed: the armed list is the refill spec's 38 ids = the 18 frozen armed ids of tag bugs-nexuiz-freeze1 (asserted
      equal, frozen causes asserted unchanged) followed by the 20 new NX10-RF ids; armed mode arms all 38 (the per launch
      proof checks "+set ufa_bugs" on the game process cmdline against all 38);
  (4) MIX_WT points at the ORIGINAL driver worktree (absolute), since this copy lives elsewhere;
  (5) DRIVER_VERSION; ALLOWED narrowed to RL2 565506..565511 and RLP 565512..565517.
Original docstring follows.

EIGHT ARM check on nexuiz freeze1 (2026-12-13, D25, D27, D86, D87 and D127 of DECISIONS-LOG-2026-12-08.md): a port of mix_rz8_run.py
(the rexuiz eight arm check, same engine family and the same bot name channel) to Nexuiz 2.5.2, the game path being the one the runner F3
registry plays (D:\wt\core-reflex-runner, branch runner-f3 at 5032610, runner_f3/registry_f3.py entry "nexuiz", and the bug job's
live10.py): the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\nexuiz, r1c-prep's ufa, the archive's own CORE
lane (TCP 46100..46117, UDP 46119, display 455, /tmp/core-nexuiz-home), and for the armed and disarmed builds the plan launch config
gaining engine = /root/bugs-nexuiz/patched/darkplaces-glx (the patched engine 9e44d382, D41: the evaluator lives in the shipped
DarkPlaces engine, the shipped progs.dat is played unchanged) and ufa_bugs (the 18 armed ids in spec order, the order runner F3's "all"
passes, or an empty list), with check_launch_config run with exactly those two keys taken out after their values are asserted. The plan
lock progs_sha256_must_be_none is KEPT in every mode (D42): the adapter must report no progs hash and no progs.dat may be copied into
the user dir. The clean build is the archive runner unchanged (frozen hooked engine a6b1da9e in /root/ufa-N0409-run, shipped progs).

Changes against plain run.py, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     unchanged since the red_eclipse check wrote them by `git show 193ff01:mixlab/<file>`). mixlab must resolve into vendor_d25
     (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8. The LF normalized sha256 of the eight files is
     checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after it and after the run, and recorded in
     mix_run.json; a mismatch refuses.
  2. ARMING PROOF per launch (L.make_env wrapped, crash relaunches covered). Before the launch: the asked engine hashes (in WSL) to the
     frozen 9e44d382 (armed, disarmed) or a6b1da9e (clean). After the launch, from the game process's own /proc/<pid>: cmdline
     "+set ufa_bugs <ids>" equal to the 18 armed ids in spec order (armed), absent (disarmed and clean; the adapter adds nothing for an
     empty list); exe hashes to 9e44d382 (armed, disarmed) or a6b1da9e (clean) and resolves to the asked binary; the adapter's reported
     progs_sha256 (launch record adapter_progs_sha256) is None and the user dir holds no progs.dat (every mode, D42). One row per launch
     in <arm>/arming.jsonl; any failure closes the launch and refuses. arming_nxm8.py adds after the arm the engine's own arming record
     (server log "NX10 armed mask", one line per reset).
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

GAME = "nexuiz"
ARCH = Path(r"D:\wt\core-verify-arch\nexuiz")
BUGS_WT = Path(r"D:\wt\bugs-nexuiz-refill")   # REFILL
SPEC_REL = "ufa/adapters/nexuiz/bugs/armed_set-refill-2026-12-14.json"   # REFILL
TAG = "c4b6e9ca1889d66d285dfd2adb0d3891dd6c4f92"   # REFILL: the refill commit (the tag bugs-nexuiz-refill-v1-2026-12-14 is made on it)
TAG_COMMIT = "c4b6e9ca1889d66d285dfd2adb0d3891dd6c4f92"
FROZEN_TAG = "bugs-nexuiz-freeze1"
FROZEN_SPEC_REL = "ufa/adapters/nexuiz/bugs/armed_set-2026-12-10.json"
CLEAN_ENGINE = "/root/ufa-N0409-run/nexuiz-ufa-glx"
CLEAN_SHA = "a6b1da9e707d114fe925bb9af6d0302bed184a3171edf4763579bcb7271dd4a0"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
assert _TAGSPEC["builds"]["patched"]["sha256"] == "9e44d38216e4174469c3eb934d4c744d93e5eb51734a36e07468ee29dda41361"   # REFILL: frozen builds key unchanged
PATCHED_ENGINE = _TAGSPEC["builds_refill"]["patched"]["engine"]   # REFILL
PATCHED_SHA = _TAGSPEC["builds_refill"]["patched"]["sha256"]
assert PATCHED_ENGINE == "/root/bugs-nexuiz/refill-patched/darkplaces-glx", PATCHED_ENGINE
assert PATCHED_SHA == "503bf65d644d989a6e3648360ce45b2b139efcd8a8a9340eef5b4a3f39d0ee72", PATCHED_SHA
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\nexuiz\8arms-2026-12-10")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md 2026-12-13 before any run: NEW DEV block NXM8 = 535540..535545 (launch 5355409) in the free development tier
# B+60000..B+60069 (B = 475500); proofs replay the SPENT unit 535520 e0..e2 (launch 5355209, block L10 of the bug job)
ALLOWED = [range(565506, 565518)]   # REFILL: RL2 565506..565511 and RLP 565512..565517 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(535540, 535546), range(535520, 535521)]
DRIVER_VERSION = "REFILL COPY of mix_nxm8_rl_run (2026-12-15, nexuiz NX10 + NX10-RF refill engine 503bf65d)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-nexuiz-8arms\vendor_d25")   # REFILL: absolute (original worktree)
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
    # REFILL: 18 frozen armed ids (equal to the frozen tag's armed key, frozen causes unchanged) followed by the 20 NX10-RF ids
    fz = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert allkept[:18] == list(fz["armed"]) and spec["causes"][:28] == fz["causes"] and spec["builds"] == fz["builds"], "frozen part changed"
    assert allkept[18:] == ['NX10-RF-R01', 'NX10-RF-R02', 'NX10-RF-P01', 'NX10-RF-P02', 'NX10-RF-P03', 'NX10-RF-P04', 'NX10-RF-P05', 'NX10-RF-P06', 'NX10-RF-P07', 'NX10-RF-RP01', 'NX10-RF-RP02', 'NX10-RF-RP03', 'NX10-RF-RP04', 'NX10-RF-RP05', 'NX10-RF-RP06', 'NX10-RF-RP07', 'NX10-RF-RP08', 'NX10-RF-RP09', 'NX10-RF-RP10', 'NX10-RF-RP11'] and len(set(allkept)) == 38, allkept
    kept = allkept[:18]
    assert len(kept) == 18 and len(set(kept)) == 18 and all(sum(cls[b] == k for b in kept) == 6 for k in ("R", "P", "RP")), kept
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
    assert lane == {"USERDIR": "/tmp/core-nexuiz-home", "PORT_BLOCK": (46100, 46118), "GAME_UDP_PORT": 46119, "XVFB_DISPLAY": 455}, lane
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

    def wait_gate(log, limit_s=1800, game=GAME):     # this archive's run.py calls wait_memory_floor(log, game=GAME) (fixed 06:05 after the first proof launch)
        assert game == GAME, game
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-nexuiz-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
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
    assert base.get("progs_sha256_must_be_none") is True, base          # D42: kept in every mode, never lifted
    assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("engine") and not base["launch_config"].get("progs_dir")
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        added = {"engine": PATCHED_ENGINE, "ufa_bugs": want_bugs}
        lc = {**base["launch_config"], **added}
        assert "bug_obs" not in lc and "claim_items" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for kk, v in added.items():
                assert config.get(kk) == v and plan_config.get(kk) == v, (kk, config.get(kk), v)
            assert not config.get("bug_obs") and not config.get("claim_items") and not config.get("progs_dir")
            return orig(game, {k_: v for k_, v in config.items() if k_ not in added},
                        {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
        L.check_launch_config = narrow
        rec.update(bugs=want_bugs, engine=PATCHED_ENGINE, engine_sha256=PATCHED_SHA,
                   lock_kept="progs_sha256_must_be_none kept (D42): the adapter must report no progs hash")
        want_exe, want_sha = PATCHED_ENGINE, PATCHED_SHA
    else:
        rec.update(bugs=[], engine=CLEAN_ENGINE, engine_sha256=CLEAN_SHA)
        want_exe, want_sha = CLEAN_ENGINE, CLEAN_SHA

    # ---- per launch proof that the game process got what was asked
    orig_make = L.make_env

    def make_env_checked(*a, **k):
        eng = (wsl(f"sha256sum {want_exe}").split() or [None])[0]
        if eng != want_sha:
            raise SystemExit(f"refused: {want_exe} is {eng}, not {want_sha}")
        env, lrec = orig_make(*a, **k)
        pid = trialrun.linux_pid(env)
        row = {"at": time.strftime("%F %T"), "mode": mode, "n": lrec.get("n"), "linux_pid": pid, "engine_sha256_checked": eng,
               "adapter_progs_sha256": lrec.get("adapter_progs_sha256")}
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
                       userdir_progs=dat, cmdline=" ".join(toks)[:500], want_bugs_n=len(want_bugs), want_exe=want_exe)
            ok = (got_l == want_bugs and (got is not None) == bool(want_bugs) and exe == want_sha and exe_path == want_exe
                  and lrec.get("adapter_progs_sha256") is None and dat == "absent")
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
