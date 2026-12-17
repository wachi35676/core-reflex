# REFILL COPY (refill audioquake 2026-12-14, brief BRIEF-NEWCAUSES-2026-12-14.md) of mix_aqx8_rl_run.py (sha256 6c612afb). Changes, each
# by an exact substitution in refill/audioquake/make_rn_drivers.py: (1) the bug set is the REFILL spec
# ufa/adapters/audioquake/bugs/armed_set-refill-2026-12-14.json of the refill worktree D:\wt\bugs-audioquake-refill, pinned at its build
# record commit d2f5e511 (spec bytes must equal that blob; the tag check is replaced by this commit check); 31 armed (R 14, P 8, RP 9:
# the frozen 24 plus AQ8-RF-R01..R06, AQ8-RF-RP01), guard bits 0..30, mask 2147483647; (2) the patched build is the refill build
# /root/ufa-R00305/bugs/rf1214-patched/data, qwprogs.dat dfa19370; (3) the channel hook is still loaded from the FROZEN bug worktree
# D:\wt\bugs-audioquake at the frozen tag (unchanged pin bfa234b7); (4) DRIVER_VERSION names this copy. Nothing else changes.
r"""EIGHT ARM check on audioquake freeze1 (task MIX-CHECK-8ARMS-2026-12-10, D25, D27, D86, D87, D94 of DECISIONS-LOG-2026-12-08.md).
New driver of this check (file prefix aqx8; aq8 is the bug job's), a port of the librequake eight arm driver mix_lq8a_run.py (branch
mix-librequake-8arms-2026-12-10, 6ff229a) with the arming route of the runner F3 registry entry "audioquake" (D:\wt\core-reflex-runner,
branch runner-f3 at 5032610, runner_f3/registry_f3.py) and of the bug job's harness (bugs-work/more8/aq8_harness.py at the tag):

  1. THE BUG SET: tag bugs-audioquake-freeze1 (5b90e6c57) of D:\wt\bugs-audioquake, spec ufa/adapters/audioquake/bugs/armed_set-2026-12-08.json,
     24 armed (R 8, P 8, RP 8), the only audioquake tag of the runner registry, no later freeze or repair in D77 to D101. The tag commit is
     asserted, the spec bytes must equal the tag blob, the armed list, classes and the guard mask (16777215) are checked.
  2. THE ARM MODULES (D25): mixlab from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at 193ff01), on PYTHONPATH
     in place of this worktree (the batch does that), mixlab.arms_ext.install() then variants_improve5, 6, 7, 8; LF normalised sha256 of the
     eight files against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before the import, after the import and after the run.
  3. PLAY PATH: the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\audioquake (contract 1.4, layer 1.1, CoreMeter
     rows, restart off, its own launch gate call and clean file hash check), r1c-prep's ufa (asserted), the archive lane (TCP 45180..45199,
     display 408). The same path as runner F3 (archive R.main).
  4. ARMING (armed and disarmed), as the runner entry and the harness: the plan's launch config of this process gains exactly
     data_dir = /root/ufa-R00305/bugs/b1208-patched/data, bugs_bits = the spec's launch.config.bugs_bits (always) and ufa_bugs = the 24
     ids (armed) or [] (disarmed); the adapter itself then sends "set ufa_bugs <mask>" once before the first map load (adapter.py 155-164).
     launch_f.check_launch_config is narrowed by exactly those three keys after their values are asserted; every other lock applies.
     bug_obs is never set. Clean: nothing added, the CORE clean data (the plan's own pinned qwprogs 0cdd5e7f).
  5. THE CHANNEL HOOK, every mode (clean included, as the bug job and the runner did): aq8_harness.install_channel, loaded from the bug
     worktree only if its LF sha256 equals bfa234b7 (the runner pin) and its content equals the blob at the tag; it copies the agent edict's
     flags >> 13 into obs extra.ufa_chan (recorder only; no arm reads it). The plan's adapter class must inherit the patched class.
  6. ARMING PROOF per launch: qwprogs.dat hashed in WSL before every launch (d85833a0 armed/disarmed, 0cdd5e7f clean); after the launch
     reset a bare "C ufa_bugs" makes the engine print the guard cvar into its own server log (as the harness did, aq8_harness.make_env,
     one console frame before the first episode's map load); the game command line from /proc must hold "-basedir <data> -game oq". One
     row per launch in <arm>/arming.jsonl; the printed value is read back after the arm by arming_aqx8.py (16777215 armed, 0 disarmed;
     clean: no ufa_bugs cvar is set, so the printout must say 0 or the cvar must be unknown).
  7. ONE INSTANCE: a running zquake refuses the launch (the batch waits before it).
Only groups named for this work in SEED-LEDGER-CORE.md are allowed.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

GAME = "audioquake"
ARCH = Path(r"D:\wt\core-verify-arch\audioquake")
BUGS_WT = Path(r"D:\wt\bugs-audioquake-refill")      # REFILL COPY
FROZEN_WT = Path(r"D:\wt\bugs-audioquake")       # REFILL COPY: the channel hook stays the frozen one
SPEC_REL = "ufa/adapters/audioquake/bugs/armed_set-refill-2026-12-14.json"   # REFILL COPY
TAG = "d2f5e51175d33ab64d341631e1c284e2bcf49cef"   # REFILL COPY: the refill spec's build record commit (pinned)
TAG_COMMIT = "d2f5e51175d33ab64d341631e1c284e2bcf49cef"
FROZEN_TAG = "bugs-audioquake-freeze1"   # REFILL COPY: for the channel hook only
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\audioquake\8arms-2026-12-10")
PATCHED_DATA = "/root/ufa-R00305/bugs/rf1214-patched/data"   # REFILL COPY
PATCHED_SHA = "dfa193703af61f93fafd5ef36c4b1678ce9c761ef43738006ec6a1771757e457"
CLEAN_DATA = "/mnt/d/fps-slr/adapters/work/R00305/data"
CLEAN_SHA = "0cdd5e7f5be431167ee9fa051a6cd52c6d1a76b4ed2fa74e588b299179ac9b38"
WANT_MASK = 2147483647   # REFILL COPY: bits 0..30
ARM_KEYS = ("data_dir", "bugs_bits", "ufa_bugs")
HARNESS_REL = "bugs-work/more8/aq8_harness.py"
HARNESS_LF_SHA = "bfa234b7c7d5c4868b45124a09c494f20a9130f58fef70cd8c07198011b4b690"
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block A8M = 531650..531655 (launch 5316509) in the free tier 531600..531669
# (B = 471600); proofs replay SPENT units only: 531620 e0..e2 (launch 5316209, the bug job's L8 armed and twin) and 471619 e0 (launch
# 4716199, k 1, the 2026-12-02 verification run's handover_v3 recording)
ALLOWED = [range(561600, 561618)]   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(531650, 531656), range(531620, 531621), range(471619, 471620)]
DRIVER_VERSION = "REFILL RN COPY (2026-12-14) of the BUGFIX RL COPY of mix_aqx8_run v1 (2026-12-11)"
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
EIGHT = ("coach", "reflex_v3", "handover_v3", "coach5l_v3", "handover8_v3", "noisehandover_v3", "noisehandover8_v3", "random")
NOWIN = 0x08000000


def wsl(script: str, timeout: float = 60.0) -> str:
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", script], capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    return (r.stdout or "").strip()


def git(*a, text=True, wt=None):   # REFILL COPY: wt selects the frozen worktree for the channel hook
    return subprocess.run(["git", "-C", str(wt or BUGS_WT), *a], capture_output=True, text=text, check=True, creationflags=NOWIN).stdout


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


def check_spec() -> dict:
    assert git("rev-parse", f"{TAG}^{{commit}}").strip() == TAG_COMMIT
    b = (BUGS_WT / SPEC_REL).read_bytes()
    t = git("show", f"{TAG}:{SPEC_REL}", text=False)
    if b.replace(b"\r\n", b"\n") != t.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {SPEC_REL} differs from its copy at the freeze tag")
    spec = json.loads(t)
    kept = [c["id"] for c in spec["causes"]]
    from collections import Counter
    assert kept == spec["armed"] and len(kept) == 31 and Counter(c["class"] for c in spec["causes"]) == Counter({"R": 14, "P": 8, "RP": 9}), kept   # REFILL COPY
    assert spec["builds"]["patched"]["sha256"] == PATCHED_SHA and spec["builds"]["hook_only"]["sha256"] == CLEAN_SHA
    bits = spec["launch"]["config"]["bugs_bits"]
    m = 0
    for cid in kept:
        assert 0 <= int(bits[cid]) <= 30   # REFILL COPY
        m |= 1 << int(bits[cid])
    assert m == WANT_MASK, m
    return {"kept": kept, "bits": dict(bits), "mask": m, "spec_sha256": hashlib.sha256(t).hexdigest(), "tag": TAG}


def load_channel_hook():
    p = FROZEN_WT / HARNESS_REL   # REFILL COPY
    raw = p.read_bytes()
    lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
    if lf != HARNESS_LF_SHA:
        raise SystemExit(f"refused: {p} LF sha256 {lf}, the runner pin is {HARNESS_LF_SHA}")
    if raw.replace(b"\r\n", b"\n") != git("show", f"{FROZEN_TAG}:{HARNESS_REL}", text=False, wt=FROZEN_WT).replace(b"\r\n", b"\n"):   # REFILL COPY
        raise SystemExit(f"refused: {p} differs from its blob at {FROZEN_TAG}")
    spec = importlib.util.spec_from_file_location("mix_aqx8_aq8_harness", str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.install_channel()
    return lf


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
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == Path(r"D:\wt\r1c-prep").resolve(), ufa.__file__
    if arm not in EIGHT:
        raise SystemExit(f"refused: arm {arm} is not one of the eight arms of this check")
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
    if arm not in ("coach", "reflex_v3", "random", "handover_v3") and arm not in arms_ext.REGISTRY:
        raise SystemExit(f"refused: arm {arm} is not registered in mixlab")
    from core_reflex import run as R
    from core_reflex import games as G
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from ufa.registry import load_adapter_class
    from oq_trial import trialrun
    G.register_plan(GAME)
    info = check_spec()
    hook_lf = load_channel_hook()
    from ufa.adapters.audioquake import adapter as AQ
    cls = load_adapter_class(P.GAMES[GAME]["adapter_module"])
    if not issubclass(cls, AQ.AudioQuakeAdapter) or not getattr(AQ.AudioQuakeAdapter, "_aq8_chan", False):
        raise SystemExit(f"refused: the plan's adapter {cls} does not take the installed channel")
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "spec_sha256": info["spec_sha256"], "freeze_tag": TAG,
           "driver_version": DRIVER_VERSION, "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "channel_hook_lf_sha256": hook_lf,
           "adapter_class": f"{cls.__module__}.{cls.__name__}", "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}
    base = P.GAMES[GAME]
    assert not base["launch_config"].get("bug_obs") and not any(k in base["launch_config"] for k in ARM_KEYS)
    if mode in ("armed", "disarmed"):
        added = {"data_dir": PATCHED_DATA, "bugs_bits": dict(info["bits"]), "ufa_bugs": list(info["kept"]) if mode == "armed" else []}
        P.GAMES[GAME] = {**base, "launch_config": {**base["launch_config"], **added}}
        orig_check = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for key in ARM_KEYS:
                assert config.get(key) == added[key] and plan_config.get(key) == added[key], (key, config.get(key))
            assert not config.get("bug_obs") and not plan_config.get("bug_obs")
            return orig_check(game, {k_: v for k_, v in config.items() if k_ not in ARM_KEYS},
                              {k_: v for k_, v in plan_config.items() if k_ not in ARM_KEYS}, *a, **k)
        L.check_launch_config = narrow
        want_mask, data, want_sha = (info["mask"] if mode == "armed" else 0), PATCHED_DATA, PATCHED_SHA
        rec.update(bugs=added["ufa_bugs"], launch_config_added=added, mask=want_mask, data_dir=PATCHED_DATA, progs_sha256=PATCHED_SHA)
    else:
        want_mask, data, want_sha = None, CLEAN_DATA, CLEAN_SHA
        rec.update(bugs=None, launch_config_added={}, mask=None, data_dir=CLEAN_DATA, progs_sha256=CLEAN_SHA)
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    orig_make = L.make_env

    def make_checked(game, aim_version, launch_seed, unit_dir, **kw):
        live = wsl("pgrep -fa '[z]quake' | head -5")
        if live:
            raise SystemExit(f"refused: a zquake is already running (one instance at a time): {live}")
        sha = (wsl(f"sha256sum {data}/oq/qwprogs.dat").split() or ["?"])[0]
        if sha != want_sha:
            raise SystemExit(f"refused: {data}/oq/qwprogs.dat is {sha}, not {want_sha}")
        e, lrec = orig_make(game, aim_version, launch_seed, unit_dir, **kw)
        inner = getattr(e.layer, "inner", None)
        inner._raw("C ufa_bugs")            # the engine prints the guard cvar into its server log (read back after the arm)
        pid = trialrun.linux_pid(e)
        cmd = wsl(f"tr '\\0' ' ' < /proc/{pid}/cmdline 2>/dev/null") if pid else ""
        data_ok = f"-basedir {data} -game oq " in cmd + " "
        row = {"at": time.strftime("%F %T"), "mode": mode, "launch_seed": launch_seed, "linux_pid": pid, "cmdline": cmd,
               "data_dir_ok": data_ok, "mask_wanted": want_mask, "progs_sha256_checked": sha,
               "adapter_progs_sha256": lrec.get("adapter_progs_sha256"), "server_log": str(lrec.get("server_log")),
               "read_back": "after exit, arming_aqx8.py"}
        row["ok"] = bool(data_ok and sha == want_sha)
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if not row["ok"]:
            try:
                L.close_launch(e, lrec)
            finally:
                raise SystemExit(f"refused: the game does not run what was asked: {row}")
        return e, lrec
    L.make_env = make_checked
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
