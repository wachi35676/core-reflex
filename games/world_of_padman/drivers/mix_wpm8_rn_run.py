r"""REFILL RN COPY (refill world_of_padman W9-RF, 2026-12-15, brief BRIEF-NEWCAUSES-2026-12-14.md) of mix_wpm8_rl_run.py, written by
D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\world_of_padman\make_rn_drivers.py. Every change against the RL copy:
  1. BUGS_WT D:\wt\bugs-world_of_padman-refill (the refill worktree), SPEC_REL armed_set-refill-2026-12-14.json, TAG and TAG_COMMIT the
     pinned refill commit e8f8365ae (the refill tag is made only at step 4).
  2. MOD_SHA and PATCHED_RT from the spec's builds.refill (module bea6d7ea, runtime
     /mnt/d/fps-slr/bugs-2026-12/world_of_padman/refill-2026-12-14/refill/rt), TOP_PATCHED that folder. CLEAN_MOD_SHA and SERVER_SHA unchanged.
  3. check_armed: the refill worktree's spec, frozen module and refill module must equal their blobs at the pinned commit; armed = the
     spec's armed list (frozen 27 in frozen order, then the 18 new ids), R 17, P 9, RP 19; the frozen mask of the frozen ids
     (custom_2026_12_09.BIT) stays 003b7dff7f01 and the refill mask (custom_2026_12_14_refill.BIT_RF) is 3ffff.
  4. The per boot stop check also requires exactly one "[w9rf] armed mask" server log line equal to "[w9rf] armed mask 3ffff" (armed) or
     "[w9rf] armed mask 00000" (disarmed), and no "[w9rf]" line in clean mode.
  5. ALLOWED groups: RL2 and RLP of the relabel tier only (560606..560617).
  6. DRIVER_VERSION.
Nothing else: the per boot arming proof (module and engine hash, /proc exe, cwd, maps, UFA_BUGS environ, the "[w9] armed mask" line)
runs unchanged and checks the refill build and the longer list. The original header follows.
EIGHT ARM check on world_of_padman freeze3 (2026-12-11, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): a port of mix_om8_run.py
(the openarena eight arm check) to World of Padman, on the game path the runner F3 registry plays (D:\wt\core-reflex-runner, branch runner-f3
at 5032610, runner_f3/registry_f3.py entry "world_of_padman") and the bug job's own live driver (D:\wt\bugs-world_of_padman\bugs-work\more-2026-12-09\live9.py):
the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\world_of_padman, r1c-prep's ufa, the archive's own CORE lane
(PORT_LO 44940, PORT_HI 44960), and for the armed and disarmed builds the plan launch config gaining rt, home (the W9 patched runtime
/root/bugs-wop/w9patched) and ufa_bugs (the 27 armed ids in spec order, or an empty list), with check_launch_config run with exactly those
three keys taken out after their values are asserted (the same narrowing as live9.py). Unlike OpenArena (D29), on World of Padman the
rebuilt module is play identical to the CORE clean pin (108/108 probe + 216/216 D9), so the scored clean side uses --mode clean (the CORE
clean pin /root/ufa-R61940/rt), and --mode disarmed is checked in the proofs.

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
     mixlab must resolve into vendor_d25 (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8.
  2. ARMING PROOF PER BOOT. World of Padman boots a fresh server for every episode (reset relaunches wopded.x86_64), so the proof wraps
     ufa.adapters.world_of_padman.adapter.WorldOfPadmanAdapter._boot and _stop_server, covering launches, episode boots and crash relaunches.
     Before every boot: the served game module (rt/wop/qagame_x86_64.so) hashes to the frozen 2a9021eb (armed, disarmed) or to the clean pin
     22792881 (clean), and the server binary rt/wopded.x86_64 to e5e7cd8e (every mode). After the boot, from the server process itself:
     /proc/<pid>/exe hashes to e5e7cd8e and resolves where <rt>/wopded.x86_64 resolves, its cwd is <rt>, /proc/<pid>/maps loads
     <rt>/wop/qagame_x86_64.so, and /proc/<pid>/environ holds UFA_BUGS equal to the 27 armed ids in spec order (armed) or "" (disarmed and
     clean; WorldOfPadmanAdapter._boot always sets UFA_BUGS). After the server stops (its Windows log self._log is flushed and not yet
     overwritten by the next boot): server.log carries "[w9] armed mask 003b7dff7f01" (armed; the module's own reading of UFA_BUGS, the 27 bits),
     "[w9] armed mask 000000000000" (disarmed) or no "[w9]" line at all (clean). One "boot" row and one "stop" row per boot in
     <arm>/arming.jsonl (with the boot seed); any failure refuses.
  3. --mode armed|disarmed|clean, this check's groups and output root, the shared launch gate in place of the archive memory floor.
bug_obs and claim_items are never set.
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

GAME = "world_of_padman"
ARCH = Path(r"D:\wt\core-verify-arch\world_of_padman")
BUGS_WT = Path(r"D:\wt\bugs-world_of_padman-refill")   # REFILL RN COPY
SPEC_REL = "ufa/adapters/world_of_padman/bugs/armed_set-refill-2026-12-14.json"   # REFILL RN COPY
TAG = "e8f8365ae8af7b03fc058d39fa1bd1482f3e1755"   # REFILL RN COPY: pinned refill commit
TAG_COMMIT = "e8f8365ae8af7b03fc058d39fa1bd1482f3e1755"   # REFILL RN COPY
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
MOD_SHA = _TAGSPEC["builds"]["refill"]["sha256"]   # REFILL RN COPY
PATCHED_RT = _TAGSPEC["builds"]["refill"]["runtime"]   # REFILL RN COPY
CLEAN_MOD_SHA = _TAGSPEC["builds"]["hook_only"]["sha256"]
SERVER_SHA = _TAGSPEC["builds"]["engine"]["sha256"]
assert MOD_SHA == "bea6d7ea5742fa949cd380e450902e9deb73cfe0ade64577eca141249db16157", MOD_SHA   # REFILL RN COPY
assert CLEAN_MOD_SHA == "22792881c6198ec07079245c3aee0cc0826c5868a28633ddd6833a3d5ec2bf3c", CLEAN_MOD_SHA
assert SERVER_SHA == "e5e7cd8e32dea48110411f5fc90d056a3a29363c3f98a1edd50aee3cc1680e94", SERVER_SHA
TOP_PATCHED = "/mnt/d/fps-slr/bugs-2026-12/world_of_padman/refill-2026-12-14/refill"   # REFILL RN COPY
assert TOP_PATCHED + "/rt" == PATCHED_RT, PATCHED_RT
TOP_CLEAN = "/root/ufa-R61940"
MASK_ARMED = "003b7dff7f01"                 # bits of the 27 armed ids in custom_2026_12_09.BIT (checked in check_armed)
MASK_DISARMED = "000000000000"
MASK_RF_ARMED = "3ffff"                   # REFILL RN COPY: bits 0..17 of the refill word
MASK_RF_DISARMED = "00000"                 # REFILL RN COPY
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\world_of_padman\8arms-2026-12-10")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block WPM8 = 530642..530647 (launch 5306429) in the free development
# tier B+60000..B+60069 (B = 470600); proofs replay the SPENT unit 530630 e0..e2 (launch 5306309, block L9 of the bug job)
ALLOWED = [range(560606, 560618)]   # REFILL RN COPY: RL2 and RLP only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(530642, 530648), range(530630, 530631)]
DRIVER_VERSION = "REFILL RN COPY (W9-RF 2026-12-15) of BUGFIX RL COPY of mix_wpm8_run v1 (2026-12-11, world_of_padman freeze3)"
MIX_WT = Path(__file__).resolve().parents[1] / "vendor_d25"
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


def sha_wsl(path: str) -> str | None:
    out = wsl(f"sha256sum {path} 2>/dev/null | cut -d' ' -f1")
    return out.split()[-1] if out else None


def check_armed() -> dict:
    # REFILL RN COPY: the refill worktree at the pinned commit (replaces the frozen worktree check of defs_wpm8)
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the refill spec file differs from its copy at the pinned refill commit")
    for rel in ("ufa/adapters/world_of_padman/bugs/custom_2026_12_09.py", "ufa/adapters/world_of_padman/bugs/custom_2026_12_14_refill.py"):
        if subprocess.run(["git", "-C", str(BUGS_WT), "diff", "--quiet", TAG, "--", rel]).returncode != 0:
            raise SystemExit(f"refused: {rel} differs from the pinned refill commit")
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])                         # frozen 27 in frozen order, then the 18 refill ids
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    assert len(kept) == 45 and len(set(kept)) == 45 and [sum(cls[b] == k for b in kept) for k in ("R", "P", "RP")] == [17, 9, 19], kept
    sys.path.insert(0, str(BUGS_WT))
    try:
        from ufa.adapters.world_of_padman.bugs import custom_2026_12_09 as WC          # the frozen module (pure; no game import)
        from ufa.adapters.world_of_padman.bugs import custom_2026_12_14_refill as RFM  # the refill module
        mask = "%012x" % sum(1 << WC.BIT[b] for b in kept if b in WC.BIT)
        mask_rf = "%05x" % sum(1 << RFM.BIT_RF[b] for b in kept if b in RFM.BIT_RF)
        assert all((b in WC.BIT) != (b in RFM.BIT_RF) for b in kept)
    finally:
        sys.path.remove(str(BUGS_WT))
        for k in [k for k in sys.modules if k == "ufa" or k.startswith("ufa.")]:
            del sys.modules[k]                         # CORE's ufa (r1c-prep) must be the one the run imports
    assert mask == MASK_ARMED, mask
    assert mask_rf == MASK_RF_ARMED, mask_rf
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG, "mask": mask, "mask_rf": mask_rf}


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
    info = check_armed()                               # before CORE's ufa is imported (loads frozen module apart, then unloads it)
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
    from ufa.adapters.world_of_padman import adapter as WOP
    G.register_plan(GAME)
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"PORT_LO": 44940, "PORT_HI": 44960}, lane
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
           "lane": dict(lane)}

    # ---- the shared launch gate in place of the archive's own memory floor (scheduling only)
    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800, game=GAME):
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-world_of_padman-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    trialrun.wait_memory = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    for k in ("rt", "home", "ufa_bugs"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        top = TOP_PATCHED
        added = {"rt": top + "/rt", "home": top + "/home", "ufa_bugs": list(want_bugs)}
        lc = {**base["launch_config"], **added}
        assert "bug_obs" not in lc and "claim_items" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for kk, v in added.items():
                assert config.get(kk) == v and plan_config.get(kk) == v, (kk, config.get(kk), v)
            assert not config.get("bug_obs") and not config.get("claim_items")
            return orig(game, {k_: v for k_, v in config.items() if k_ not in added},
                        {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
        L.check_launch_config = narrow
        want_mod = MOD_SHA
        want_env = ",".join(want_bugs)
        want_log = f"[w9] armed mask {MASK_ARMED}" if want_bugs else f"[w9] armed mask {MASK_DISARMED}"
        want_rf = f"[w9rf] armed mask {MASK_RF_ARMED}" if want_bugs else f"[w9rf] armed mask {MASK_RF_DISARMED}"   # REFILL RN COPY
        rec.update(bugs=want_bugs, build_mod_sha256=MOD_SHA, runtime=top + "/rt", home=top + "/home", mask=info["mask"], mask_rf=info["mask_rf"],
                   lock_lifted="rt, home, ufa_bugs taken out of check_launch_config after their values are asserted (live9.py narrowing)")
    else:
        assert not base["launch_config"].get("ufa_bugs")
        top = TOP_CLEAN
        want_bugs = []
        want_mod = CLEAN_MOD_SHA
        want_env = ""                                   # WorldOfPadmanAdapter._boot always sets env={"UFA_BUGS": ""}
        want_log = None
        want_rf = None                                  # REFILL RN COPY
        rec.update(bugs=[], runtime=top + "/rt", home=top + "/home", build_mod_sha256=CLEAN_MOD_SHA)
    rt, home = top + "/rt", top + "/home"

    # ---- per boot proof that the server process got what was asked (launch boots, episode boots, crash relaunches)
    state = {"boot": 0, "open": None, "log_path": None}
    orig_boot, orig_stop = WOP.WorldOfPadmanAdapter._boot, WOP.WorldOfPadmanAdapter._stop_server
    LOG_RE = re.compile(r"\[w9\] armed mask [0-9a-f]{12}")
    LOG_RF = re.compile(r"\[w9rf\] armed mask [0-9a-f]{5}")   # REFILL RN COPY

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def fail(adapter, row):
        try:
            orig_stop(adapter)
        finally:
            raise SystemExit(f"refused: the game process does not run what was asked: {row}")

    def stop_checked(self):
        orig_stop(self)
        ob = state["open"]
        if ob is None:
            return
        state["open"] = None
        lp = state["log_path"] or getattr(self, "_log", "")
        txt = Path(lp).read_text(encoding="utf-8", errors="replace") if lp and Path(lp).exists() else ""
        found = LOG_RE.findall(txt)
        n = txt.count("[w9]")
        if want_log is None:
            ok = n == 0 and len(found) == 0
        else:
            ok = len(found) == 1 and found[0] == want_log and n == 1
        found_rf = LOG_RF.findall(txt)                 # REFILL RN COPY
        n_rf = txt.count("[w9rf]")
        ok = ok and ((n_rf == 0 and not found_rf) if want_rf is None else (len(found_rf) == 1 and found_rf[0] == want_rf and n_rf == 1))
        row = {"kind": "stop", "boot": ob, "at": time.strftime("%F %T"), "mode": mode, "log_path": lp,
               "server_log_w9rf": found_rf, "server_log_w9rf_lines": n_rf, "want_rf": want_rf,
               "server_log_w9": found, "server_log_w9_lines": n, "want_log": want_log, "ok": bool(ok)}
        write(row)
        if not ok:
            raise SystemExit(f"refused: the server log does not show the asked arming: {row}")

    def boot_checked(self, seed):
        if str(self.cfg.get("rt")) != rt or str(self.cfg.get("home")) != home:
            raise SystemExit(f"refused: adapter config rt {self.cfg.get('rt')} home {self.cfg.get('home')}, asked {rt} {home}")
        mod = sha_wsl(f"{rt}/wop/qagame_x86_64.so")
        srv = sha_wsl(f"{rt}/wopded.x86_64")
        if mod != want_mod or srv != SERVER_SHA:
            raise SystemExit(f"refused: served module {mod} (asked {want_mod}) or server {srv} (asked {SERVER_SHA})")
        orig_boot(self, seed)                          # its own _stop_server call closes and checks the previous boot
        state["boot"] += 1
        bn = state["boot"]
        state["log_path"] = getattr(self, "_log", "")
        ents = [e for e in getattr(self._server, "_entries", []) if e.get("linux_pid")]
        pid = int(ents[-1]["linux_pid"]) if ents else None
        row = {"kind": "boot", "boot": bn, "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode, "linux_pid": pid,
               "mod_sha256_checked": mod, "server_sha256_checked": srv, "want_bugs_n": len(want_bugs)}
        if pid:
            exe = sha_wsl(f"/proc/{pid}/exe")
            exe_path = wsl(f"readlink -f /proc/{pid}/exe")
            envs = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^UFA_BUGS=' ; echo '|'")
            env_lines = [x for x in envs.split("|")[0].strip().split("\n") if x.strip()]
            got = env_lines[0][len("UFA_BUGS="):] if env_lines else None
            # the patched runtime links wopded.x86_64 to the clean runtime's binary (hash e5e7cd8e); only wop/qagame_x86_64.so
            # is its own file. So exe must resolve where <rt>/wopded.x86_64 resolves, cwd must be <rt>, and maps must load
            # <rt>/wop/qagame_x86_64.so (checked via /proc/<pid>/maps).
            exe_want = wsl(f"readlink -f {rt}/wopded.x86_64")
            cwd = wsl(f"readlink -f /proc/{pid}/cwd")
            maps_so = wsl(f"grep -o '/[^ ]*qagame_x86_64\\.so' /proc/{pid}/maps 2>/dev/null | sort -u")
            want_so = f"{rt}/wop/qagame_x86_64.so"
            row.update(exe_sha256=exe, exe_path=exe_path, exe_path_want=exe_want, cwd=cwd, maps_so=maps_so, want_so=want_so,
                       ufa_bugs_env=got, ufa_bugs_env_n=len([x for x in (got or "").split(",") if x]))
            ok = exe == SERVER_SHA and exe_path == exe_want and cwd == rt and maps_so == want_so and got == want_env
            row["ok"] = bool(ok)
        else:
            row.update(ok=False, why="no linux pid")
        write(row)
        state["open"] = bn
        if not row["ok"]:
            fail(self, row)
    WOP.WorldOfPadmanAdapter._boot = boot_checked
    WOP.WorldOfPadmanAdapter._stop_server = stop_checked

    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after = arm_pins()                      # refuses (SystemExit) on a mismatch, also when run.py exits by an exception
        rec["arm_module_sha256_lf_after_run"] = after
        rec["rc"] = rc
        rec["boots"] = state["boot"]
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
