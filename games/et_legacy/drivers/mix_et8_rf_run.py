r"""REFILL COPY (et_legacy, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_et8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-et_legacy-refill, SPEC_REL = armed_set-refill-2026-12-14.json, TAG = the refill
      run commit b91003165258b61826c8322798040407cbdb33b7 (the spec file must equal its copy there);
  (2) the patched build is the refill build, runtime /root/bg-et-rf14/rt (qagame d83027f4; etlded 366cde10 and det_shim 13eb7876 as
      pat4), read from builds.patched of the refill spec at that commit, in place of /root/bg-et-pat4/rt (qagame 87091feb); clean unchanged;
  (3) check_spec: the armed list is the refill spec's 52 ids = the 39 frozen armed ids of tag bugs-et_legacy-freeze3 (asserted equal,
      the 39 frozen causes asserted equal to the tag's) followed by the 13 new ETM-RF ids; R 13, P 13, RP 13 is asserted on the 39;
      armed launches get all 52 (arming_et8.py then checks the game's printout holds the 52 in order);
  (4) DRIVER_VERSION; ALLOWED narrowed to RL2 565106..565111 and RLP 565112..565117.
Original docstring follows.

EIGHT ARM check on et_legacy freeze3 (2026-12-11 task, D25, D27, D73, D84 of DECISIONS-LOG-2026-12-08.md): a port of mix_et_run.py
(the five arm check of 2026-12-08 on freeze2, branch mix-et_legacy-2026-12-08) with these changes and nothing else in play:
  1. THE BUG SET: tag bugs-et_legacy-freeze3 (bc14d4c70), the tag the runner registry names (D:\wt\core-reflex-runner, branch runner-f3
     at 5032610, runner_f3/registry_f3.py, entry "et_legacy"), spec ufa/adapters/et_legacy/bugs/armed_set_2026-12-08-freeze3.json. The
     armed list is the spec's own key "armed" (39 ids, R 13, P 13, RP 13), the build pins are read from builds.patched AT THE TAG.
  2. THE RUNTIME: the one the registry and the spec name, /root/bg-et-pat4/rt (rt = home), not the five arm check's private byte copy
     /root/bg-et-mx08/rt (same qagame, etlded and det_shim; the copy held the same 3233 files apart from two config files naming its path).
     Before every launch the served qagame, etlded and det_shim are hashed in WSL against builds.patched (qagame 87091feb,
     etlded_sha256, det_shim_sha256) for armed and disarmed, and against the clean CORE pin (qagame 057e0867 = builds.hook_only) for
     clean.
  3. THE ARM MODULES (D25): mixlab is loaded from the READ ONLY arm improvement tree D:\wt\core-reflex-mix-improve (arm code at
     193ff01), put on PYTHONPATH in place of this worktree (the batch does that); mixlab must resolve into that tree (asserted). Import
     set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8. The five arm driver's extra imports (variants, controls2,
     variants_bb, variants_re, variants_is, controls_is, controls_is2, variants_improve) are NOT made: handoverwr_v3 and handover4_v3 are
     not run. The LF normalized sha256 of the eight mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before
     the import, after the import and after the run, and recorded in mix_run.json; a mismatch refuses.
  4. --mode armed|disarmed|clean as before; this check's allowed groups and output root.
The play path is unchanged from the five arm check: the frozen CORE runner core_reflex.run.main of the archive
D:\wt\core-verify-arch\et_legacy (same env, contract 1.4, layer 1.1, aim helper, CoreMeter rows, its own shared launch gate call, its own
clean file hash check of the CORE runtime /root/ufa-R48712/rt), r1c-prep's ufa; armed and disarmed get exactly the three launch keys the
bug harness sets (rt = home = the runtime, ufa_bugs = the 39 ids or []), launch_f.check_launch_config is called with those three keys
taken out after their values are asserted (every other lock applies); bug_obs is never added. L.make_env is wrapped so EVERY launch (also
a crash relaunch inside run.py) is checked: runtime hashes before, then the server's /proc cmdline (fs_basepath = fs_homepath = the
runtime), exe and environ (UFA_BUGS = the 39 ids in spec order armed, empty disarmed, unset clean); after the arm, arming_et8.py reads
the game's own printout "ufa_bugs: armed ,<ids>," from the adapter's server log. One row per launch in <arm>/arming.jsonl.
Only groups named for this work in SEED-LEDGER-CORE.md are allowed.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

GAME = "et_legacy"
ARCH = Path(r"D:\wt\core-verify-arch\et_legacy")
BUGS_WT = Path(r"D:\wt\bugs-et_legacy-refill")   # REFILL
SPEC_REL = "ufa/adapters/et_legacy/bugs/armed_set-refill-2026-12-14.json"   # REFILL
FROZEN_WT = Path(r"D:\wt\bugs-et_legacy")   # REFILL: read only (git show of the freeze tag)
FROZEN_SPEC_REL = "ufa/adapters/et_legacy/bugs/armed_set_2026-12-08-freeze3.json"
FROZEN_TAG = "bugs-et_legacy-freeze3"
TAG = "b91003165258b61826c8322798040407cbdb33b7"   # REFILL: the refill run commit
TAG_COMMIT = "b91003165258b61826c8322798040407cbdb33b7"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\et_legacy\freeze3-8arms")
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
_BP = _TAGSPEC["builds"]["patched"]
PAT_RT = _BP["rt"]
PAT = {_BP["rel"]: _BP["sha256"], "etlded.x86_64": _BP["etlded_sha256"], "det_shim.so": _BP["det_shim_sha256"]}
assert PAT_RT == "/root/bg-et-rf14/rt" and PAT == {   # REFILL: the refill build
    "legacy/qagame.mp.x86_64.so": "d83027f4752e96989ee4ae91b5cbc7f40c030ade469faddbfa9feb1df1229149",
    "etlded.x86_64": "366cde107926d1297e59c21b9bfa655ae594b78b3a85fa09b5858026eb53dc7a",
    "det_shim.so": "13eb7876c6a1c3499ee70ca03891ee32344093df74634706d289c6de15970e53"}, (PAT_RT, PAT)
CLEAN_RT = "/root/ufa-R48712/rt"
CLEAN = {"legacy/qagame.mp.x86_64.so": _TAGSPEC["builds"]["hook_only"]["sha256"],
         "etlded.x86_64": "366cde107926d1297e59c21b9bfa655ae594b78b3a85fa09b5858026eb53dc7a",
         "det_shim.so": "13eb7876c6a1c3499ee70ca03891ee32344093df74634706d289c6de15970e53"}
assert CLEAN["legacy/qagame.mp.x86_64.so"] == "057e08676d26cb58eb0da12e3c02f739f053e5a4eac5c7b782b59a9dc9fe64ca"
ARM_KEYS = ("rt", "home", "ufa_bugs")
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block E8 = 535112..535117 (launch 5351129) in the free development tier
# B+60000..B+60069 = 535100..535169 (B = 475100); proofs replay the SPENT unit 475126 e0..e2 (launch 4751269, block M of the five arm check)
ALLOWED = [range(565106, 565118)]   # REFILL: RL2 565106..565111 and RLP 565112..565117 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(535112, 535118), range(475126, 475127)]
DRIVER_VERSION = "REFILL COPY of mix_et8_rl_run (2026-12-15, et_legacy freeze3 + ETM-RF refill build d83027f4)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-improve")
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
NOWIN = 0x08000000


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


def wsl(script: str, timeout: float = 60.0) -> str:
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "bash", "-c", script], capture_output=True, text=True,
                       timeout=timeout, creationflags=NOWIN)
    return (r.stdout or "").strip()


def rt_hashes(rt: str) -> dict:
    out = wsl(f"cd {rt} && sha256sum " + " ".join(PAT))
    return {ln.split()[1].lstrip("*"): ln.split()[0] for ln in out.splitlines() if len(ln.split()) == 2}


def check_spec() -> dict:
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    b = (BUGS_WT / SPEC_REL).read_bytes()
    t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if b.replace(b"\r\n", b"\n") != t.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {SPEC_REL} differs from its copy at the freeze tag")
    spec = json.loads(t)
    kept = list(spec["armed"])
    from collections import Counter
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    # REFILL: the 39 frozen armed ids and causes equal to the freeze tag, followed by the 13 ETM-RF ids
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert kept[:39] == list(fz["armed"]) and spec["causes"][:39] == fz["causes"], "frozen part changed"
    assert kept[39:] == ['ETM-RF-P01', 'ETM-RF-P02', 'ETM-RF-P03', 'ETM-RF-P04', 'ETM-RF-P05', 'ETM-RF-RP01', 'ETM-RF-RP02', 'ETM-RF-RP03', 'ETM-RF-RP04', 'ETM-RF-RP05', 'ETM-RF-RP06', 'ETM-RF-RP07', 'ETM-RF-RP08'], kept
    assert kept == [c["id"] for c in spec["causes"]] and len(kept) == 52 and len(set(kept)) == 52, kept
    assert Counter(cls[b] for b in kept[:39]) == Counter({"R": 13, "P": 13, "RP": 13})
    assert spec["launch"]["bugs_key"] == "ufa_bugs"
    return {"kept": kept, "spec_sha256": hashlib.sha256(t).hexdigest(), "tag": TAG}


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
    from core_reflex import games as G
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from oq_trial import trialrun
    G.register_plan(GAME)
    info = check_spec()
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "spec_sha256": info["spec_sha256"], "freeze_tag": TAG, "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins,
           "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}}
    if mode in ("armed", "disarmed"):
        bugs = list(info["kept"]) if mode == "armed" else []
        base = P.GAMES[GAME]
        lc = {**base["launch_config"], "rt": PAT_RT, "home": PAT_RT, "ufa_bugs": bugs}
        assert "bug_obs" not in lc and "bugs_bits" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig_check = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for key in ARM_KEYS:
                assert config.get(key) == P.GAMES[GAME]["launch_config"].get(key), (key, config.get(key))
            assert not config.get("bug_obs") and "bugs_bits" not in config
            return orig_check(game, {k_: v for k_, v in config.items() if k_ not in ARM_KEYS},
                              {k_: v for k_, v in plan_config.items() if k_ not in ARM_KEYS}, *a, **k)
        L.check_launch_config = narrow
        want_rt, want_hash, want_env = PAT_RT, PAT, ",".join(bugs)
        rec.update(bugs=bugs, rt=PAT_RT, build_pins=PAT)
    else:
        bugs = None
        want_rt, want_hash, want_env = CLEAN_RT, CLEAN, None
        rec.update(bugs=None, rt=CLEAN_RT, build_pins=CLEAN)
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    orig_make = L.make_env

    def make_checked(game, aim_version, launch_seed, unit_dir, **kw):
        hs = rt_hashes(want_rt)
        if hs != want_hash:
            raise SystemExit(f"refused: runtime {want_rt} hashes {hs} are not {want_hash}")
        live = wsl("pgrep -fa '[e]tlded' | head -5")
        if live:
            raise SystemExit(f"refused: an etlded is already running (one instance at a time): {live}")
        e, lrec = orig_make(game, aim_version, launch_seed, unit_dir, **kw)
        adapter = kw.get("adapter")
        pid = trialrun.linux_pid(e)
        cmd = wsl(f"tr '\\0' ' ' < /proc/{pid}/cmdline 2>/dev/null") if pid else ""
        exe = wsl(f"readlink /proc/{pid}/exe 2>/dev/null") if pid else ""
        envl = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^UFA_BUGS=' || echo UFA_BUGS-unset") if pid else ""
        rt_ok = f"+set fs_basepath {want_rt} +set fs_homepath {want_rt} " in cmd + " " and exe == f"{want_rt}/etlded.x86_64"
        env_ok = (envl == "UFA_BUGS-unset") if want_env is None else (envl == f"UFA_BUGS={want_env}")
        row = {"at": time.strftime("%F %T"), "mode": mode, "launch_seed": launch_seed, "linux_pid": pid, "cmdline": cmd, "exe": exe,
               "runtime_hashes": hs, "rt_ok": rt_ok, "ufa_bugs_env": envl, "env_ok": env_ok, "want_bugs": bugs,
               "adapter_log": getattr(adapter, "_log", None), "server_log": str(lrec.get("server_log"))}
        row["ok"] = bool(rt_ok and env_ok and hs == want_hash and pid)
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
        after = arm_pins()                      # refuses (SystemExit) on a mismatch, also when run.py exits by an exception
        rec["arm_module_sha256_lf_after_run"] = after
        rec["rc"] = rc
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
