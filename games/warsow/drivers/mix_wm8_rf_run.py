r"""REFILL COPY (warsow, 2026-12-14, BRIEF-NEWCAUSES-2026-12-14) of mix_wm8_rl_run.py. Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-warsow-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the refill
      commit 5a6f60fd07fc4f4bdeb296ee26076067c3b3a65a (TAG names that commit; the spec file must equal its copy there);
  (2) the patched build is the refill build (libgame c08587b8, module pk3 80748de6), runtime
      /root/bugs-warsow8rf/rf-a (bugs-work/rf/mkrt_rf.sh), in place of the frozen patched runtime; clean build unchanged;
  (3) check_armed: the armed list is the refill spec's 38 ids = the 24 frozen armed ids of tag bugs-warsow-freeze1 (asserted equal)
      followed by the 14 new WS8-RF ids; the frozen mask 00007fbdef87 is computed on the 24 as before;
  (4) stop check, armed and disarmed modes: server.log must ALSO carry exactly one "[ws8rf] armed mask 1fff80000000" (armed) or
      "[ws8rf] armed none" (disarmed), the refill block's own reading of UFA_BUGS (clean: no "ws8" at all, as before);
  (5) MIX_WT points at the ORIGINAL driver worktree (absolute), since this copy lives elsewhere;
  (6) DRIVER_VERSION; ALLOWED narrowed to RL2 566306..566311 and RLP 566312..566317.
Original docstring follows.

EIGHT ARM check on warsow freeze1 (2026-12-11, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): a port of mix_xn8_run.py (the
xonotic eight arm check, itself a port of the red_eclipse mix_re8_run.py) to Warsow, on the game path the runner F3 registry plays
(D:\wt\core-reflex-runner, branch runner-f3 at 5032610, runner_f3/registry_f3.py entry "warsow") and the bug job's own live driver
(bugs-work/more8/live8.py): the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\warsow, r1c-prep's ufa, the
archive's own CORE lane (PORT_LO 46260, PORT_HI 46280, display 463; ONE lane, not the bug job's two half lanes, whose 10 port blocks made
every sixth boot fail at step 0), and for the armed and disarmed builds the plan launch config gaining rt, home, logs (the WS8 patched
runtime /root/bugs-warsow8/patched-a, a frozen runtime of the spec's builds.patched.runtimes) and ufa_bugs (the 24 armed ids in spec
order, or an empty list), with check_launch_config run with exactly those four keys taken out after their values are asserted (the same
narrowing as live8.py and the main tree's run.make_env_armed). The clean build is the archive runner unchanged (clean runtime
/root/ufa-N0036/rt, its plan pins checked by the archive itself).

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     taken over from the xonotic check's branch, LF normalized hashes re-checked against 193ff01). mixlab must resolve into vendor_d25
     (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8. Hashes checked before the import, after it and
     after the run, recorded in mix_run.json; a mismatch refuses.
  2. ARMING PROOF PER BOOT. Warsow boots a fresh server for every episode (the adapter's reset boots unless the server is fresh from the
     launch with the same seed), so the proof wraps the adapter's own _boot and _stop_server (class ufa.adapters.warsow.adapter.WarsowAdapter,
     which adapters14.warsow subclasses), covering launches, episode boots and crash relaunches. Before every boot: the served module pk3
     (rt/basewsw/modules_21.pk3) hashes to the frozen 7debbe7b (armed, disarmed) or to the clean pin 1cdda5e1 (clean), and the server binary
     rt/wsw_server.x86_64 to cad46ca6 (every mode). After the boot, from the server process itself: /proc/<pid>/exe hashes to cad46ca6 and
     resolves where <rt>/wsw_server.x86_64 resolves (the patched runtime links the clean binary) and its cwd is <rt>; /proc/<pid>/environ holds UFA_BUGS equal to the 24 armed ids in spec order (armed), UFA_BUGS
     empty (disarmed; the adapter sets it for every non default runtime) or no UFA_BUGS (clean). After the server stops (its log is then
     flushed and not yet overwritten by the next boot): <logs>/server.log carries "[ws8] armed mask 00007fbdef87" (armed; the module's own
     reading of UFA_BUGS, the 24 bits), "[ws8] armed none" (disarmed) or no "[ws8]" at all (clean). One "boot" row and one "stop" row per
     boot in <arm>/arming.jsonl (with the boot seed); any failure refuses.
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

GAME = "warsow"
ARCH = Path(r"D:\wt\core-verify-arch\warsow")
BUGS_WT = Path(r"D:\wt\bugs-warsow-refill")
SPEC_REL = "ufa/adapters/warsow/bugs/armed_set-refill-2026-12-14.json"
TAG = "5a6f60fd07fc4f4bdeb296ee26076067c3b3a65a"   # REFILL: the refill commit (the tag bugs-warsow-refill-v1-2026-12-14 is made on it or a descendant)
TAG_COMMIT = "5a6f60fd07fc4f4bdeb296ee26076067c3b3a65a"
FROZEN_TAG = "bugs-warsow-freeze1"
FROZEN_SPEC_REL = "ufa/adapters/warsow/bugs/armed_set-2026-12-08.json"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PK3_SHA = "80748de6c38374f994c789b68ea042c0128740667b234ff48242a63e3191fd6d"   # REFILL: the refill module pk3 (frozen patched pk3 was _TAGSPEC["builds"]["patched"]["sha256"])
RUNTIMES = ["/root/bugs-warsow8rf/rf-a/rt"]   # REFILL
CLEAN_PK3_SHA = _TAGSPEC["builds"]["hook_only"]["sha256"]
assert _TAGSPEC["builds"]["patched"]["sha256"] == "7debbe7b3bd36027d324a0d6fa3b6c207d888db64e06268ce568b4cf97aded17"   # REFILL: frozen builds key unchanged
assert CLEAN_PK3_SHA == "1cdda5e18a759fd50408d1bd908fafe127e8c62f9f9e8855c7d7d42d8e0a1edb", CLEAN_PK3_SHA
TOP_PATCHED = "/root/bugs-warsow8rf/rf-a"   # REFILL
assert TOP_PATCHED + "/rt" in RUNTIMES, RUNTIMES
TOP_CLEAN = "/root/ufa-N0036"
SERVER_SHA = "cad46ca6c53e987bf569fb6ced10d520a031a0c2e18076e638a78615ab791b13"
MASK_ARMED = "00007fbdef87"                 # bits of the 24 armed ids in custom_2026_12_08.BIT (checked in check_armed)
MASK_RF = "1fff80000000"   # REFILL: bits 31..44 of the 14 WS8-RF ids (custom_2026_12_14_refill.BIT)
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\warsow\8arms-2026-12-10")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md 2026-12-11 04:37:03 before any run: NEW DEV block W8 = 536340..536345 (launch 5363409) in the free development
# tier B+60000..B+60069 (B = 476300); proofs replay the SPENT unit 536320 e0..e2 (launch 5363209, block L8 of the bug job)
ALLOWED = [range(566306, 566318)]   # REFILL: RL2 566306..566311 and RLP 566312..566317 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(536340, 536346), range(536320, 536321)]
DRIVER_VERSION = "REFILL COPY of mix_wm8_rl_run (2026-12-14, warsow WS8 + WS8-RF refill build 80748de6)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-warsow-8arms\vendor_d25")   # REFILL: absolute (original worktree)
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
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    allkept = list(spec["armed"])
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    # REFILL: 24 frozen armed ids (equal to the frozen tag's armed key, frozen causes unchanged) followed by the 14 WS8-RF ids
    fz = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert allkept[:24] == list(fz["armed"]) and spec["causes"][:31] == fz["causes"], "frozen part changed"
    assert allkept[24:] == ['WS8-RF-P01', 'WS8-RF-P02', 'WS8-RF-P03', 'WS8-RF-RP01', 'WS8-RF-RP02', 'WS8-RF-RP03', 'WS8-RF-RP04', 'WS8-RF-RP05', 'WS8-RF-RP06', 'WS8-RF-RP07', 'WS8-RF-RP08', 'WS8-RF-RP09', 'WS8-RF-RP10', 'WS8-RF-RP11'] and len(set(allkept)) == 38, allkept
    kept = allkept[:24]
    assert len(kept) == 24 and len(set(kept)) == 24 and all(sum(cls[b] == k for b in kept) == 8 for k in ("R", "P", "RP")), kept
    sys.path.insert(0, str(BUGS_WT))
    try:
        from ufa.adapters.warsow.bugs import custom_2026_12_08 as WC   # the frozen module (pure; no game import)
        mask = "%012x" % sum(1 << WC.BIT[b] for b in kept)
    finally:
        sys.path.remove(str(BUGS_WT))
        for k in [k for k in sys.modules if k == "ufa" or k.startswith("ufa.")]:
            del sys.modules[k]                         # CORE's ufa (r1c-prep) must be the one the run imports
    assert mask == MASK_ARMED, mask
    sys.path.insert(0, str(BUGS_WT))
    try:
        from ufa.adapters.warsow.bugs import custom_2026_12_14_refill as RFM   # REFILL: the refill module (pure)
        mask_rf = "%012x" % sum(1 << RFM.BIT[b] for b in allkept[24:])
    finally:
        sys.path.remove(str(BUGS_WT))
        for k in [k for k in sys.modules if k == "ufa" or k.startswith("ufa.")]:
            del sys.modules[k]
    assert mask_rf == MASK_RF, mask_rf
    return {"kept": allkept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG, "mask": mask, "mask_rf": mask_rf, "refill": True}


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
    info = check_armed()                               # before CORE's ufa is imported (it loads the frozen module apart, then unloads it)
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
    from ufa.adapters.warsow import adapter as WA
    G.register_plan(GAME)
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"PORT_LO": 46260, "PORT_HI": 46280, "XVFB_DISPLAY": 463}, lane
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

    def wait_gate(log, limit_s=1800, game=GAME):        # the warsow archive run.py passes game= (xonotic did not)
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-warsow-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    for k in ("rt", "home", "logs", "ufa_bugs"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        top = TOP_PATCHED
        added = {"rt": top + "/rt", "home": top + "/home", "logs": top + "/logs", "ufa_bugs": list(want_bugs)}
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
        want_pk3, want_env, want_log = PK3_SHA, ",".join(want_bugs), (f"[ws8] armed mask {MASK_ARMED}" if want_bugs else "[ws8] armed none")
        want_rf_log = f"[ws8rf] armed mask {MASK_RF}" if want_bugs else "[ws8rf] armed none"   # REFILL
        rec.update(bugs=want_bugs, build_pk3_sha256=PK3_SHA, runtime=top + "/rt", mask=info["mask"],
                   lock_lifted="rt, home, logs, ufa_bugs taken out of check_launch_config after their values are asserted (live8.py narrowing)")
    else:
        assert not base["launch_config"].get("ufa_bugs")
        top = TOP_CLEAN
        want_bugs = []
        want_pk3, want_env, want_log = CLEAN_PK3_SHA, None, None
        want_rf_log = None   # REFILL
        rec.update(bugs=[], runtime=top + "/rt", build_pk3_sha256=CLEAN_PK3_SHA)
    rt, logs = top + "/rt", top + "/logs"

    # ---- per boot proof that the server process got what was asked (launch boots, episode boots, crash relaunches)
    state = {"boot": 0, "open": None}
    orig_boot, orig_stop = WA.WarsowAdapter._boot, WA.WarsowAdapter._stop_server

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
        txt = wsl(f"grep -a -o '\\[ws8\\] armed [a-z]* *[0-9a-f]*' {logs}/server.log 2>/dev/null | head -3; echo '|'; grep -a -c 'ws8' {logs}/server.log 2>/dev/null")
        lines, _, nws8 = txt.partition("|")
        found = [x.strip() for x in lines.strip().split("\n") if x.strip()]
        n = int(nws8.strip() or 0)
        if want_log is None:
            ok = n == 0
            found_rf = []
        else:
            ok = len(found) == 1 and (found[0] == want_log or found[0].startswith(want_log + " ") or found[0] == want_log)
            txt_rf = wsl(f"grep -a -o '\\[ws8rf\\] armed [a-z]* *[0-9a-f]*' {logs}/server.log 2>/dev/null | head -3")   # REFILL
            found_rf = [x.strip() for x in txt_rf.strip().split("\n") if x.strip()]
            ok = ok and found_rf == [want_rf_log]
        row = {"kind": "stop", "boot": ob, "at": time.strftime("%F %T"), "mode": mode, "server_log_ws8": found, "server_log_ws8_lines": n,
               "want_log": want_log, "server_log_ws8rf": found_rf, "want_rf_log": want_rf_log, "ok": bool(ok)}
        write(row)
        if not ok:
            raise SystemExit(f"refused: the server log does not show the asked arming: {row}")

    def boot_checked(self, seed):
        if self.cfg.get("rt") != rt or str(self.cfg.get("logs")) != logs:
            raise SystemExit(f"refused: adapter config rt {self.cfg.get('rt')} logs {self.cfg.get('logs')}, asked {rt} {logs}")
        pk3 = sha_wsl(f"{rt}/basewsw/modules_21.pk3")
        srv = sha_wsl(f"{rt}/wsw_server.x86_64")
        if pk3 != want_pk3 or srv != SERVER_SHA:
            raise SystemExit(f"refused: served module pk3 {pk3} (asked {want_pk3}) or server {srv} (asked {SERVER_SHA})")
        orig_boot(self, seed)                          # its own _stop_server call closes and checks the previous boot
        state["boot"] += 1
        bn = state["boot"]
        ents = [e for e in getattr(self._server, "_entries", []) if e.get("linux_pid")]
        pid = int(ents[-1]["linux_pid"]) if ents else None
        row = {"kind": "boot", "boot": bn, "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode, "linux_pid": pid,
               "pk3_sha256_checked": pk3, "server_sha256_checked": srv, "want_bugs_n": len(want_bugs)}
        if pid:
            exe = sha_wsl(f"/proc/{pid}/exe")
            exe_path = wsl(f"readlink -f /proc/{pid}/exe")
            envs = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^UFA_BUGS=' ; echo '|'")
            env_lines = [x for x in envs.split("|")[0].strip().split("\n") if x.strip()]
            got = env_lines[0][len("UFA_BUGS="):] if env_lines else None
            # the patched runtime links its server binary to the clean runtime's (one binary, hash cad46ca6); only the module pk3
            # is its own file. So the exe must resolve where <rt>/wsw_server.x86_64 resolves, and the process cwd must be <rt>
            # (the adapter starts the server with cwd=rt, which is where it loads basewsw/modules_21.pk3 from).
            exe_want = wsl(f"readlink -f {rt}/wsw_server.x86_64")
            cwd = wsl(f"readlink -f /proc/{pid}/cwd")
            row.update(exe_sha256=exe, exe_path=exe_path, exe_path_want=exe_want, cwd=cwd, ufa_bugs_env=got,
                       ufa_bugs_env_n=len([x for x in (got or "").split(",") if x]))
            ok = exe == SERVER_SHA and exe_path == exe_want and cwd == rt and got == want_env
            row["ok"] = bool(ok)
        else:
            row.update(ok=False, why="no linux pid")
        write(row)
        state["open"] = bn
        if not row["ok"]:
            fail(self, row)
    WA.WarsowAdapter._boot = boot_checked
    WA.WarsowAdapter._stop_server = stop_checked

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
