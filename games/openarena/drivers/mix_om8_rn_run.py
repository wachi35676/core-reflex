r"""REFILL RN COPY (refill openarena OA8-RF, 2026-12-14, brief BRIEF-NEWCAUSES-2026-12-14.md) of mix_om8_rl_run.py, written by
D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\openarena\make_rn_drivers.py. Every change against the RL copy:
  1. BUGS_WT D:\wt\bugs-openarena-refill (the refill worktree), SPEC_REL armed_set-refill-2026-12-14.json, TAG and TAG_COMMIT the pinned
     refill commit 266af8005 (the refill tag is made only at step 4).
  2. MOD_SHA and PATCHED_RT from the spec's builds.refill (module 70a40221, runtime /mnt/d/fps-slr/bugs-2026-12/openarena/refill-2026-12-14/rt),
     TOP_PATCHED that folder. CLEAN_MOD_SHA and SERVER_SHA unchanged.
  3. check_armed: the refill worktree's spec file must equal its blob at the pinned commit; armed = the spec's armed list (frozen 30 in
     frozen order, then the 6 new ids), R 10, P 10, RP 16; the mask from the frozen BIT plus the refill BIT_RF = 7f2ffef5ff07.
  4. ALLOWED groups: RL2 and RLP of the relabel tier only (565606..565617).
  5. DRIVER_VERSION.
Nothing else: the per boot arming proof (module and engine hash, /proc exe, cwd, maps, UFA_BUGS environ, the "[oa8] armed mask" server
log line) runs unchanged and checks the refill build and the longer list. The original header follows.
EIGHT ARM check on openarena freeze1 (2026-12-11, D25, D27, D29, D86 and D87 of DECISIONS-LOG-2026-12-08.md): a port of mix_wm8_run.py
(the warsow eight arm check) to OpenArena, on the game path the runner F3 registry plays (D:\wt\core-reflex-runner, branch runner-f3 at
5032610, runner_f3/registry_f3.py entry "openarena") and the bug job's own live driver (D:\wt\bugs-openarena\bugs-work\oa8\live8.py):
the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\openarena, r1c-prep's ufa, the archive's own CORE lane
(PORT_LO 46120, PORT_HI 46140, display 456), and for the armed and disarmed builds the plan launch config gaining rt, home (the OA8 patched
runtime /root/ufa-bugs-openarena/oa8patched) and ufa_bugs (the 30 armed ids in spec order, or an empty list), with check_launch_config run
with exactly those three keys taken out after their values are asserted (the same narrowing as live8.py). By D29 the scored "clean" side
on OpenArena is the DISARMED PATCHED build (--mode disarmed), not the shipped build (--mode clean, which runs /root/ufa-N0026/rt for the
proof comparison only).

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
     mixlab must resolve into vendor_d25 (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8.
  2. ARMING PROOF PER BOOT. OpenArena boots a fresh server for every episode (the adapter's reset boots unless the server is fresh from the
     launch with the same seed), so the proof wraps the adapter's own _boot and _stop_server (ufa.adapters.openarena.adapter.OpenArenaAdapter,
     which adapters14.openarena subclasses), covering launches, episode boots and crash relaunches. Before every boot: the served game
     module (rt/baseoa/qagamex86_64.so) hashes to the frozen 9357b2ec (armed, disarmed) or to the clean pin 3adddff5 (clean), and the server
     binary rt/oa_ded.x86_64 to a2c573fb (every mode). After the boot, from the server process itself: /proc/<pid>/exe hashes to a2c573fb
     and resolves where <rt>/oa_ded.x86_64 resolves (the patched runtime links the clean engine binary), its cwd is <rt>, and
     /proc/<pid>/environ holds UFA_BUGS equal to the 30 armed ids in spec order (armed) or empty string "" (disarmed and clean; the adapter
     always sets UFA_BUGS). After the server stops (its Windows log self._log is flushed and not yet overwritten by the next boot):
     server.log carries "[oa8] armed mask 012ffef5ff07" (armed; the module's own reading of UFA_BUGS, the 30 bits),
     "[oa8] armed mask 000000000000" (disarmed) or no "[oa8]" line at all (clean). One "boot" row and one "stop" row per boot in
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

GAME = "openarena"
ARCH = Path(r"D:\wt\core-verify-arch\openarena")
BUGS_WT = Path(r"D:\wt\bugs-openarena-refill")   # REFILL RN COPY
SPEC_REL = "ufa/adapters/openarena/bugs/armed_set-refill-2026-12-14.json"   # REFILL RN COPY
TAG = "266af800598f744f8cee5e2bb6408cd0c058fb50"   # REFILL RN COPY: pinned refill commit
TAG_COMMIT = "266af800598f744f8cee5e2bb6408cd0c058fb50"   # REFILL RN COPY
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
MOD_SHA = _TAGSPEC["builds"]["refill"]["sha256"]   # REFILL RN COPY
PATCHED_RT = _TAGSPEC["builds"]["refill"]["runtime"]   # REFILL RN COPY
CLEAN_MOD_SHA = _TAGSPEC["builds"]["hook_only"]["sha256"]
SERVER_SHA = _TAGSPEC["builds"]["engine"]["sha256"]
assert MOD_SHA == "70a4022124b954f4cbdf68c099e2369080c9328380bb19b7ab82d03507536463", MOD_SHA   # REFILL RN COPY
assert CLEAN_MOD_SHA == "3adddff5b36a8370c5081ea7244e317eb20288bab5de7cd5a6cbbee48442ccb5", CLEAN_MOD_SHA
assert SERVER_SHA == "a2c573fb51e8ed88046a75d63b43ff25d6854474955c62d1722e0018251510b7", SERVER_SHA
TOP_PATCHED = "/mnt/d/fps-slr/bugs-2026-12/openarena/refill-2026-12-14"   # REFILL RN COPY
assert TOP_PATCHED + "/rt" == PATCHED_RT, PATCHED_RT
TOP_CLEAN = "/root/ufa-N0026"
MASK_ARMED = "7f2ffef5ff07"   # REFILL RN COPY: frozen 30 bits plus bits 41..46                 # bits of the 30 armed ids in custom_2026_12_08.BIT (checked in check_armed)
MASK_DISARMED = "000000000000"
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\openarena\8arms-2026-12-10")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block OM8 = 535630..535635 (launch 5356309) in the free development
# tier B+60000..B+60069 (B = 475600); proofs replay the SPENT unit 535620 e0..e2 (launch 5356209, block L8 of the bug job)
ALLOWED = [range(565606, 565618)]   # REFILL RN COPY: RL2 and RLP only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(535630, 535636), range(535620, 535621)]
DRIVER_VERSION = "REFILL RN COPY (OA8-RF 2026-12-14) of BUGFIX RL COPY of mix_om8_run v1 (2026-12-11, openarena freeze1, D29 disarmed-patched clean side)"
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
    # REFILL RN COPY: the refill worktree at the pinned commit (replaces the frozen worktree check of defs_om8)
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the refill spec file differs from its copy at the pinned refill commit")
    for rel in ("ufa/adapters/openarena/bugs/custom_2026_12_08.py", "ufa/adapters/openarena/bugs/custom_2026_12_14_refill.py"):
        if subprocess.run(["git", "-C", str(BUGS_WT), "diff", "--quiet", TAG, "--", rel]).returncode != 0:
            raise SystemExit(f"refused: {rel} differs from the pinned refill commit")
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])                         # frozen 30 in frozen order, then the 6 refill ids
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    assert len(kept) == 36 and len(set(kept)) == 36 and [sum(cls[b] == k for b in kept) for k in ("R", "P", "RP")] == [10, 10, 16], kept
    sys.path.insert(0, str(BUGS_WT))
    try:
        from ufa.adapters.openarena.bugs import custom_2026_12_08 as OC          # the frozen module (pure; no game import)
        from ufa.adapters.openarena.bugs import custom_2026_12_14_refill as RFM  # the refill module
        bit = {**OC.BIT, **RFM.BIT_RF}
        mask = "%012x" % sum(1 << bit[b] for b in kept)
    finally:
        sys.path.remove(str(BUGS_WT))
        for k in [k for k in sys.modules if k == "ufa" or k.startswith("ufa.")]:
            del sys.modules[k]                         # CORE's ufa (r1c-prep) must be the one the run imports
    assert mask == MASK_ARMED, mask
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG, "mask": mask}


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
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from ufa.adapters.openarena import adapter as OA
    G.register_plan(GAME)
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"PORT_LO": 46120, "PORT_HI": 46140, "XVFB_DISPLAY": 456}, lane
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

    def wait_gate(log, limit_s=1800, game=GAME):        # the openarena archive run.py passes game=GAME
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-openarena-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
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
        want_log = f"[oa8] armed mask {MASK_ARMED}" if want_bugs else f"[oa8] armed mask {MASK_DISARMED}"
        rec.update(bugs=want_bugs, build_mod_sha256=MOD_SHA, runtime=top + "/rt", home=top + "/home", mask=info["mask"],
                   lock_lifted="rt, home, ufa_bugs taken out of check_launch_config after their values are asserted (live8.py narrowing)")
    else:
        assert not base["launch_config"].get("ufa_bugs")
        top = TOP_CLEAN
        want_bugs = []
        want_mod = CLEAN_MOD_SHA
        want_env = ""                                   # OpenArenaAdapter._boot always sets env={"UFA_BUGS": ""}
        want_log = None
        rec.update(bugs=[], runtime=top + "/rt", home=top + "/home", build_mod_sha256=CLEAN_MOD_SHA)
    rt, home = top + "/rt", top + "/home"

    # ---- per boot proof that the server process got what was asked (launch boots, episode boots, crash relaunches)
    state = {"boot": 0, "open": None, "log_path": None}
    orig_boot, orig_stop = OA.OpenArenaAdapter._boot, OA.OpenArenaAdapter._stop_server
    LOG_RE = re.compile(r"\[oa8\] armed mask [0-9a-f]{12}")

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
        n = txt.count("[oa8]")
        if want_log is None:
            ok = n == 0 and len(found) == 0
        else:
            ok = len(found) == 1 and found[0] == want_log and n == 1
        row = {"kind": "stop", "boot": ob, "at": time.strftime("%F %T"), "mode": mode, "log_path": lp,
               "server_log_oa8": found, "server_log_oa8_lines": n, "want_log": want_log, "ok": bool(ok)}
        write(row)
        if not ok:
            raise SystemExit(f"refused: the server log does not show the asked arming: {row}")

    def boot_checked(self, seed):
        if str(self.cfg.get("rt")) != rt or str(self.cfg.get("home")) != home:
            raise SystemExit(f"refused: adapter config rt {self.cfg.get('rt')} home {self.cfg.get('home')}, asked {rt} {home}")
        mod = sha_wsl(f"{rt}/baseoa/qagamex86_64.so")
        srv = sha_wsl(f"{rt}/oa_ded.x86_64")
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
            # the patched runtime links oa_ded.x86_64 to the clean runtime's binary (hash a2c573fb); only baseoa/qagamex86_64.so
            # is its own file. So exe must resolve where <rt>/oa_ded.x86_64 resolves, cwd must be <rt>, and maps must load
            # <rt>/baseoa/qagamex86_64.so (checked via /proc/<pid>/maps).
            exe_want = wsl(f"readlink -f {rt}/oa_ded.x86_64")
            cwd = wsl(f"readlink -f /proc/{pid}/cwd")
            maps_so = wsl(f"grep -o '/[^ ]*qagamex86_64\\.so' /proc/{pid}/maps 2>/dev/null | sort -u")
            want_so = f"{rt}/baseoa/qagamex86_64.so"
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
    OA.OpenArenaAdapter._boot = boot_checked
    OA.OpenArenaAdapter._stop_server = stop_checked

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
