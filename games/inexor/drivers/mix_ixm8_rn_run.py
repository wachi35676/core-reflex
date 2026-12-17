r"""REFILL RN COPY (2026-12-14, refill by adding D164 D167(d) D169, brief BRIEF-NEWCAUSES-2026-12-14.md) of mix_ixm8_rl_run.py. Changes:
  1. BUGS_WT D:\wt\bugs-inexor-refill, SPEC_REL armed_set-refill-2026-12-14.json, TAG = the pinned refill commit (TAG_COMMIT, a commit
     not a tag name), so the spec is read with git show <commit>:<spec>. PATCHED_SHA and PATCHED_DIR are the refill build
     (/root/bugs-inexor/ns_patched_rf1/bin); the server and the clean pin are unchanged.
  2. check_armed uses defs_ixm8_rn (the refill worktree at the commit, plus the frozen worktree still equal to bugs-inexor-freeze3) and
     expects the 18 armed ids (frozen 15 in their order, then IXN-RF-R01, R02, R03; classes R 8, P 5, RP 5).
  3. DRIVER_VERSION names this copy. The UFA_BUGS check per launch and per reset is unchanged and checks the 18 ids.
Original docstring follows.

EIGHT ARM check on inexor freeze3 (2026-12-13, D25, D27, D86, D87 and D127 of DECISIONS-LOG-2026-12-08.md): a port of
mix_cum8_run.py (cube) to Inexor, on the game path the runner F3 registry plays (D:\wt\core-reflex-runner, branch runner-f3 at 5032610,
runner_f3/registry_f3.py entry "inexor": freeze3 only, lane A only, one process): the frozen archive CORE runner core_reflex.run.main
of D:\wt\core-verify-arch\inexor, r1c-prep's ufa, LANE A (PORT_BLOCK 46060..46070, XVFB_DISPLAY 453, passed as --tcp-lo 46060
--tcp-hi 46070 --display 453), and the bug job's launch shape (bugs-work/r9/live_ix9.py at tag bugs-inexor-freeze3: the plan launch
config plus bin_dir and ufa_bugs, check_launch_config narrowed for exactly those two keys).

No channel hook: the symptom of every cause is a bit added to the fist count extra.ammo_all[0], already in the shipped observation.

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
     mixlab must resolve into vendor_d25 (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8.
  2. ARMING PROOF PER LAUNCH AND PER RESET. Inexor launches two WSL programs per arm launch (inexor-core-server, then
     inexor-core-client, both from bin_dir, cwd /root/ufa_build/R01045/run) and resets the map in place per episode. Wrapping
     InexorAdapter._start_game checks before the start that the client in bin_dir hashes to 8f2680b0 (armed, disarmed) or 295c5539
     (clean) and the server to 76215d61; after the start, from the running processes themselves (ProcessGroup linux pids): the client's
     /proc/<pid>/exe hashes to the asked sha256 and resolves to the asked file, the server's /proc/<pid>/exe hashes to 76215d61, both
     cwd resolve to the run folder, and /proc/<pid>/environ of BOTH holds UFA_BUGS equal to the 15 armed ids in spec order (armed) or
     no UFA_BUGS (disarmed and clean; the adapter sets it only when non empty), and the client's UFA_PORT lies in lane A. Wrapping
     InexorAdapter.reset re-checks on every episode reset that the same client pid is alive with the asked exe path and UFA_BUGS.
     One "launch" row per program start and one "reset" row per reset in <arm>/arming.jsonl; any failure closes the adapter and refuses.
  3. --mode armed|disarmed|clean, this check's groups and output root, the shared launch gate in place of the archive memory floor.
bug_obs, item_list and claim_items are never set.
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

GAME = "inexor"
ARCH = Path(r"D:\wt\core-verify-arch\inexor")
BUGS_WT = Path(r"D:\wt\bugs-inexor-refill")   # REFILL RN COPY
SPEC_REL = "ufa/adapters/inexor/bugs/armed_set-refill-2026-12-14.json"   # REFILL RN COPY
TAG = "4bb6f44bf3235431aab20c417d64d90a154bb37d"   # REFILL RN COPY: the pinned refill commit
TAG_COMMIT = "4bb6f44bf3235431aab20c417d64d90a154bb37d"   # REFILL RN COPY
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PATCHED_SHA = _TAGSPEC["builds"]["patched"]["sha256"]
PATCHED_DIR = _TAGSPEC["builds"]["patched"]["bin_dir"]
SERVER_SHA = _TAGSPEC["builds"]["patched"]["server_sha256"]
CLEAN_SHA = _TAGSPEC["builds"]["clean_pin"]["sha256"] if "sha256" in _TAGSPEC["builds"]["clean_pin"] else _TAGSPEC["builds"]["clean_pin"]["client_sha256"]
assert PATCHED_SHA == "085b28f81dadbaddbf8de17495ce053db1e97c78893a61a0df541b0c82474fc8", PATCHED_SHA   # REFILL RN COPY
assert PATCHED_DIR == "/root/bugs-inexor/ns_patched_rf1/bin", PATCHED_DIR   # REFILL RN COPY
assert SERVER_SHA == "76215d61957a2104632ffbfbf74882bc474ec4acbfea96585b150e3a87563306", SERVER_SHA
assert CLEAN_SHA == "295c55398259fc7e4c3a2dde2010d14914efea043b4dbe40ae89d680800a28fe", CLEAN_SHA
RUN_WSL = "/root/ufa_build/R01045/run"
LANE_A = {"PORT_BLOCK": (46060, 46070), "XVFB_DISPLAY": 453}
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\inexor\8arms-2026-12-10")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block IXM8 = 535340..535345 (launch 5353409) in the free development
# tier B+60000..B+60069 (B = 475300); proofs replay the SPENT unit 535300 e0..e2 (launch 5353009, block L9 of the bug job)
ALLOWED = [range(565300, 565318)]   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(535340, 535346), range(535300, 535301)]
DRIVER_VERSION = "REFILL RN COPY (2026-12-14) of BUGFIX RL COPY of mix_ixm8_run v1 (inexor refill spec, 18 armed)"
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
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import defs_ixm8_rn                    # REFILL RN COPY
        defs_ixm8_rn.check_worktree()
        defs_ixm8_rn.check_frozen_worktree()
    finally:
        sys.path.remove(str(Path(__file__).resolve().parent))
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])                         # spec order, as the bug job armed them (15 ids)
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    assert len(kept) == 18 and len(set(kept)) == 18 and [sum(cls[b] == k for b in kept) for k in ("R", "P", "RP")] == [8, 5, 5], kept   # REFILL RN COPY
    assert kept[15:] == ["IXN-RF-R01", "IXN-RF-R02", "IXN-RF-R03"], kept
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG}


def _opt(argv, name, value):
    if name in argv:
        i = argv.index(name)
        assert argv[i + 1] == str(value), (name, argv[i + 1], value)
        return argv
    return argv + [name, str(value)]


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
    # LANE A only (runner registry entry "inexor"): the archive lane is 46060..46080; run.py narrows it from its own arguments
    argv = _opt(argv, "--tcp-lo", LANE_A["PORT_BLOCK"][0])
    argv = _opt(argv, "--tcp-hi", LANE_A["PORT_BLOCK"][1])
    argv = _opt(argv, "--display", LANE_A["XVFB_DISPLAY"])
    arm = argv[argv.index("--arm") + 1]
    info = check_armed()
    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__     # the frozen archive
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == Path(r"D:\wt\r1c-prep").resolve(), ufa.__file__  # CORE's ufa
    pins = arm_pins()
    import mixlab
    assert Path(mixlab.__file__).resolve().parent.parent == MIX_WT.resolve(), mixlab.__file__             # the vendored D25 arm files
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
    from ufa.registry import load_adapter_class
    from ufa.adapters.inexor import adapter as IXA
    G.register_plan(GAME)
    cls = load_adapter_class(P.GAMES[GAME]["adapter_module"])
    if not issubclass(cls, IXA.InexorAdapter):
        raise SystemExit(f"refused: the plan's adapter {cls} is not an InexorAdapter")
    assert IXA.RUN_WSL == RUN_WSL, IXA.RUN_WSL
    assert dict(G.GAMES[GAME]["lane"]) == {"PORT_BLOCK": (46060, 46080), "XVFB_DISPLAY": 453}, G.GAMES[GAME]["lane"]
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
           "adapter_class": f"{cls.__module__}.{cls.__name__}", "lane": {"PORT_BLOCK": list(LANE_A["PORT_BLOCK"]), "XVFB_DISPLAY": 453}}

    # ---- the shared launch gate in place of the archive's own memory floor (scheduling only)
    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800, game=GAME):
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-inexor-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    trialrun.wait_memory = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    for k in ("bin_dir", "ufa_bugs"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        want_dir, want_sha = PATCHED_DIR, PATCHED_SHA
        added = {"bin_dir": PATCHED_DIR, "ufa_bugs": list(want_bugs)}
        lc = {**base["launch_config"], **added}
        assert "bug_obs" not in lc and "claim_items" not in lc and "item_list" not in lc
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for kk, v in added.items():
                assert config.get(kk) == v and plan_config.get(kk) == v, (kk, config.get(kk), v)
            assert not config.get("bug_obs") and not config.get("claim_items") and not config.get("item_list")
            return orig(game, {k_: v for k_, v in config.items() if k_ not in added},
                        {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
        L.check_launch_config = narrow
        want_env = ",".join(want_bugs) if want_bugs else None   # the adapter sets UFA_BUGS only when non-empty
        rec.update(bugs=want_bugs, build_client_sha256=PATCHED_SHA, bin_dir=want_dir,
                   lock_lifted="bin_dir and ufa_bugs taken out of check_launch_config after their values are asserted (registry_f3 narrowing)")
    else:
        assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("bin_dir")
        want_bugs = []
        want_dir, want_sha = RUN_WSL, CLEAN_SHA
        want_env = None
        rec.update(bugs=[], bin_dir=".", bin_dir_resolves=RUN_WSL, build_client_sha256=CLEAN_SHA)
    want_client = f"{want_dir}/inexor-core-client"
    want_server = f"{want_dir}/inexor-core-server"
    lo, hi = LANE_A["PORT_BLOCK"]

    # ---- per launch and per reset proof that the two Inexor processes run what was asked
    state = {"launch": 0, "reset": 0, "pid": None, "spid": None, "exe_want": None}
    orig_start, orig_reset, orig_close = IXA.InexorAdapter._start_game, IXA.InexorAdapter.reset, IXA.InexorAdapter.close

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def fail(adapter, row):
        try:
            orig_close(adapter)
        finally:
            raise SystemExit(f"refused: the game process does not run what was asked: {row}")

    def proc_env(pid, key):
        envs = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^{key}=' ; echo '|'")
        lines = [x for x in envs.split("|")[0].strip().split("\n") if x.strip()]
        return lines[0][len(key) + 1:] if lines else None

    def start_checked(self):
        csha, ssha = sha_wsl(want_client), sha_wsl(want_server)
        if csha != want_sha or ssha != SERVER_SHA:
            raise SystemExit(f"refused: target client {want_client} hashes {csha} (asked {want_sha}), server {ssha} (asked {SERVER_SHA})")
        orig_start(self)
        state["launch"] += 1
        ln = state["launch"]
        ents = [e for e in getattr(self._game, "_entries", []) if e.get("linux_pid")]
        spid = int(ents[0]["linux_pid"]) if len(ents) >= 2 else None
        pid = int(ents[1]["linux_pid"]) if len(ents) >= 2 else None
        state["pid"], state["spid"] = pid, spid
        row = {"kind": "launch", "launch": ln, "at": time.strftime("%F %T"), "mode": mode, "linux_pid": pid, "server_linux_pid": spid,
               "bin_dir": want_dir, "client_sha256_checked": csha, "server_sha256_checked": ssha, "want_bugs_n": len(want_bugs)}
        if pid and spid:
            exe = sha_wsl(f"/proc/{pid}/exe")
            sexe = sha_wsl(f"/proc/{spid}/exe")
            exe_path = wsl(f"readlink -f /proc/{pid}/exe")
            exe_want = wsl(f"readlink -f {want_client}")
            sexe_path = wsl(f"readlink -f /proc/{spid}/exe")
            sexe_want = wsl(f"readlink -f {want_server}")
            state["exe_want"] = exe_want
            cwd, scwd = wsl(f"readlink -f /proc/{pid}/cwd"), wsl(f"readlink -f /proc/{spid}/cwd")
            cwd_want = wsl(f"readlink -f {RUN_WSL}")
            got, sgot = proc_env(pid, "UFA_BUGS"), proc_env(spid, "UFA_BUGS")
            port = proc_env(pid, "UFA_PORT")
            row.update(exe_sha256=exe, exe_path=exe_path, exe_path_want=exe_want, server_exe_sha256=sexe, server_exe_path=sexe_path,
                       server_exe_path_want=sexe_want, cwd=cwd, server_cwd=scwd, cwd_want=cwd_want, ufa_port=port,
                       ufa_bugs_env=got, server_ufa_bugs_env=sgot,
                       ufa_bugs_env_n=(len([x for x in got.split(",") if x]) if got is not None else None))
            ok = (exe == want_sha and exe_path == exe_want and sexe == SERVER_SHA and sexe_path == sexe_want and cwd == cwd_want
                  and scwd == cwd_want and got == want_env and sgot == want_env and port is not None and port.isdigit()
                  and lo <= int(port) < hi)
            row["ok"] = bool(ok)
        else:
            row.update(ok=False, why=f"linux pids {pid} {spid}")
        write(row)
        if not row["ok"]:
            fail(self, row)

    def reset_checked(self, seed):
        obs = orig_reset(self, seed)
        state["reset"] += 1
        rn = state["reset"]
        pid = state["pid"]
        row = {"kind": "reset", "reset": rn, "launch": state["launch"], "seed": int(seed), "at": time.strftime("%F %T"),
               "mode": mode, "linux_pid": pid}
        if pid:
            chk = wsl(f"readlink -f /proc/{pid}/exe 2>/dev/null; echo '---'; tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^UFA_BUGS=' || true")
            parts = chk.split("---", 1)
            exe_path = parts[0].strip()
            env_lines = [x for x in (parts[1].strip().split("\n") if len(parts) > 1 else []) if x.strip()]
            got = env_lines[0][len("UFA_BUGS="):] if env_lines else None
            ok = (exe_path == state["exe_want"] and got == want_env)
            row.update(exe_path=exe_path, ufa_bugs_env_ok=(got == want_env), ok=bool(ok))
        else:
            row.update(ok=False, why="no linux pid")
        write(row)
        if not row["ok"]:
            fail(self, row)
        return obs

    IXA.InexorAdapter._start_game = start_checked
    IXA.InexorAdapter.reset = reset_checked

    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after = arm_pins()                      # refuses (SystemExit) on a mismatch, also when run.py exits by an exception
        rec["arm_module_sha256_lf_after_run"] = after
        rec["rc"] = rc
        rec["launches"] = state["launch"]
        rec["resets"] = state["reset"]
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
