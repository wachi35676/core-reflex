r"""EIGHT ARM check on alien_arena freeze2 (2026-12-13, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): a port of mix_nqm8_run.py
(nquake, the same channel hook pattern) to Alien Arena, on the game path the runner F3 registry plays (D:\wt\core-reflex-runner, branch
runner-f3 at 5032610, runner_f3/registry_f3.py entry "alien_arena") and the bug job's own harness
(D:\wt\bugs-alien_arena\bugs-work\more9\aa9_harness.py at tag bugs-alien_arena-freeze2): the frozen archive CORE runner
core_reflex.run.main of D:\wt\core-verify-arch\alien_arena, r1c-prep's ufa (the registry entry has no ufa_root; the alien_arena
adapter.py of r1c-prep is asserted byte equal, after line endings, to its blob at the freeze tag), the registry's lane A ports and display
(PORT_LO 45090, PORT_HI 45095, XVFB_DISPLAY 403) with this check's own WORK_WIN, and aa9_harness.install_runner() (pinned by LF sha256
ecbdd136... and blob equality at tag bugs-alien_arena-freeze2).

install_runner() installs install_channel() on ufa.adapters.alien_arena.adapter.AlienArenaAdapter._to_canonical: the raw state line
key "uc" is copied into obs extra.ufa_chan ([] when absent), recorder only, in every mode (armed, disarmed, clean); no arm reads it.

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
  2. THE CHANNEL HOOK: aa9_harness.install_runner(), pinned, installed in all modes.
  3. THE LANE: the registry lane A ports and display in place of the archive lane (45080..45100, display 403), and WORK_WIN =
     <output base>\work-A (the adapter's server log folder; the archive default D:\fps-slr\adapters\work\R16166 and the bug job's work-A
     are not written). The adapter rewrites /root/ufa-R16166/rt/arena/ufa_env.cfg (same text every launch), so ONE alien_arena server at
     a time on this machine (the batch waits while any alienarena-ded runs; never kills).
  4. ARMING PROOF PER BOOT. Alien Arena boots a fresh alienarena-ded for every episode (reset relaunches the server), so the proof wraps
     ufa.adapters.alien_arena.adapter.AlienArenaAdapter._boot, covering launch boots, episode boots and crash relaunches. Before every
     boot: the asked server binary (cfg ded_path for armed and disarmed, the adapter's DED = the CORE clean pin for clean) hashes to
     6925977f (patched) or b00902c2 (clean), and the adapter module's lane constants equal the lane. After the boot, from the server
     process itself (/proc/<pid>): exe resolves to the asked binary and hashes to the asked hash; environ holds UFA_PORT inside 45090..45094
     equal to the adapter's ctl_port, and UFA_BUGS equal to the 45 armed ids in spec order (armed), "" (disarmed, as the bug job's L9 twin),
     or absent (clean). One "boot" row per boot in <arm>/arming.jsonl; any failure stops the server and refuses.
  5. --mode armed|disarmed|clean, this check's groups and output root, the shared launch gate in place of the archive memory floor. In
     memory only, armed and disarmed: the plan launch config gains ded_path and ufa_bugs; check_launch_config runs with exactly those two
     keys taken out after their values are asserted (the registry_f3 narrowing). Clean: nothing added.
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

GAME = "alien_arena"

def _refill_add(kept):   # REFILL COPY (D169(b)): the spare candidates of this game, from the committed candidate file
    import hashlib as _h, json as _j
    _p = r"D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\spare-candidates-2026-12-14.json"
    _b = open(_p, "rb").read()
    assert _h.sha256(_b).hexdigest() == "16bd7f2628144db5f6eb7efdc31faf5a17d3ec781eb2fcee82dc130399d3646c", "refused: refill candidate file changed"
    _add = list(_j.loads(_b)[GAME]["candidates"])
    assert _add and not set(_add) & set(kept) and len(set(_add)) == len(_add), _add
    return _add

ARCH = Path(r"D:\wt\core-verify-arch\alien_arena")
BUGS_WT = Path(r"D:\wt\bugs-alien_arena")
SPEC_REL = "ufa/adapters/alien_arena/bugs/armed_set_2026-12-10.json"
HARNESS_REL = "bugs-work/more9/aa9_harness.py"
HARNESS_LF_SHA = "ecbdd136a2255871dbf44e8b52c97b54ee928e469187fe829be9a12eb8abb6a8"
TAG = "bugs-alien_arena-freeze2"
TAG_COMMIT = "b54ad175a38af4460515443b0f4166f6c7bbc5f2"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PATCHED_SHA = _TAGSPEC["builds"]["patched"]["sha256"]
PATCHED_DED = _TAGSPEC["builds"]["patched"]["ded_paths"][0]
CLEAN_SHA = _TAGSPEC["builds"]["clean"]["sha256"]
CLEAN_DED = _TAGSPEC["builds"]["clean"]["file"]
assert PATCHED_SHA == "6925977f03b1bb088155a47f039bfda08875255c2cd7a44c90f2ff5e63c64218", PATCHED_SHA
assert PATCHED_DED == "/root/ufa-bugs-alien_arena/aa9patched/build/source/alienarena-ded", PATCHED_DED
assert CLEAN_SHA == "b00902c20d7594f5300d0648dda40f5aabb41dd83f45c59594124e62313b8fbe", CLEAN_SHA
assert CLEAN_DED == "/root/ufa-R16166/build/source/alienarena-ded", CLEAN_DED
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\alien_arena\8arms-2026-12-10")
LANE = {"PORT_LO": 45090, "PORT_HI": 45095, "XVFB_DISPLAY": 403, "WORK_WIN": str(OUT_BASE / "work-A")}
ARCHIVE_LANE = {"PORT_LO": 45080, "PORT_HI": 45100, "XVFB_DISPLAY": 403}
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block AAM8 = 531040..531045 (launch 5310409) in the free development
# tier B+60000..B+60069 (B = 471000); proofs replay the SPENT unit 531020 e0..e2 (launch 5310209, block L9 of the bug job)
ALLOWED = [range(561000, 561018)]   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(531040, 531046), range(531020, 531021)]
DRIVER_VERSION = "REFILL RF COPY (D169) of BUGFIX RL COPY of mix_aam8_run v1 (2026-12-13, alien_arena freeze2)"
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
        import defs_aam8
        defs_aam8.check_worktree()
        defs_aam8.check_against_tag()
    finally:
        sys.path.remove(str(Path(__file__).resolve().parent))
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])                         # spec order, as the bug job armed them (45 ids)
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    assert len(kept) == 45 and len(set(kept)) == 45 and all(sum(cls[b] == k for b in kept) == 15 for k in ("R", "P", "RP")), kept
    kept = kept + _refill_add(kept)   # REFILL COPY (D169(b))
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG}


def check_adapter_source() -> str:
    """r1c-prep's alien_arena adapter.py (the one the runner imports) equals, after line endings, its blob at the freeze tag."""
    rel = "ufa/adapters/alien_arena/adapter.py"
    mine = (Path(r"D:\wt\r1c-prep") / rel).read_bytes().replace(b"\r\n", b"\n")
    tagb = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{rel}"], capture_output=True, check=True).stdout.replace(b"\r\n", b"\n")
    if mine != tagb:
        raise SystemExit("refused: r1c-prep's alien_arena adapter.py differs from its blob at the freeze tag")
    return hashlib.sha256(mine).hexdigest()


def load_channel_hook() -> str:
    p = BUGS_WT / HARNESS_REL
    raw = p.read_bytes()
    lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
    if lf != HARNESS_LF_SHA:
        raise SystemExit(f"refused: {p} LF sha256 {lf}, the runner pin is {HARNESS_LF_SHA}")
    tag_raw = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{HARNESS_REL}"], capture_output=True, check=True).stdout
    if raw.replace(b"\r\n", b"\n") != tag_raw.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {p} differs from its blob at {TAG}")
    spec = importlib.util.spec_from_file_location("mix_aam8_aa9_harness", str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.install_runner()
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
    info = check_armed()
    adapter_lf = check_adapter_source()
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
    from ufa.registry import load_adapter_class
    from ufa.adapters.alien_arena import adapter as AAA
    G.register_plan(GAME)
    hook_lf = load_channel_hook()
    cls = load_adapter_class(P.GAMES[GAME]["adapter_module"])
    if not issubclass(cls, AAA.AlienArenaAdapter) or not getattr(AAA.AlienArenaAdapter, "_aa9_runner", False) \
            or not getattr(AAA.AlienArenaAdapter, "_aa9_chan", False):
        raise SystemExit(f"refused: the plan's adapter {cls} does not carry the installed aa9 channel/runner hook")
    assert AAA.DED == CLEAN_DED, AAA.DED
    arch_lane = dict(G.GAMES[GAME]["lane"])
    assert arch_lane == ARCHIVE_LANE, arch_lane
    G.GAMES[GAME] = {**G.GAMES[GAME], "lane": dict(LANE)}          # registry lane A ports and display, this check's WORK_WIN
    Path(LANE["WORK_WIN"]).mkdir(parents=True, exist_ok=True)
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
           "channel_hook_lf_sha256": hook_lf, "adapter_lf_sha256": adapter_lf, "adapter_class": f"{cls.__module__}.{cls.__name__}",
           "lane": dict(LANE), "archive_lane_replaced": arch_lane}

    # ---- the shared launch gate in place of the archive's own memory floor (scheduling only)
    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800, game=GAME):
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-alien_arena-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    trialrun.wait_memory = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    for k in ("ded_path", "ufa_bugs"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        want_ded, want_sha = PATCHED_DED, PATCHED_SHA
        added = {"ded_path": want_ded, "ufa_bugs": list(want_bugs)}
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
        want_env = ",".join(want_bugs)
        rec.update(bugs=want_bugs, build_sha256=want_sha, ded_path=want_ded,
                   lock_lifted="ded_path and ufa_bugs taken out of check_launch_config after their values are asserted (registry_f3 narrowing)")
    else:
        assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("ded_path")
        want_bugs = []
        want_ded, want_sha = CLEAN_DED, CLEAN_SHA
        want_env = None                                  # clean: ufa_bugs absent, so UFA_BUGS must not be set in /proc/<pid>/environ
        rec.update(bugs=[], ded_path=want_ded, build_sha256=CLEAN_SHA)

    # ---- per boot proof that the server process got what was asked (launch boots, episode boots, crash relaunches)
    state = {"boot": 0}
    orig_boot, orig_stop = AAA.AlienArenaAdapter._boot, AAA.AlienArenaAdapter._stop_server

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def fail(adapter, row):
        try:
            orig_stop(adapter)
        finally:
            raise SystemExit(f"refused: the game process does not run what was asked: {row}")

    def boot_checked(self, seed):
        served = str((getattr(self, "cfg", {}) or {}).get("ded_path") or AAA.DED)
        if served != want_ded:
            raise SystemExit(f"refused: adapter server binary {served!r}, asked {want_ded!r}")
        lane_now = {k: getattr(AAA, k) for k in LANE}
        if lane_now != LANE:
            raise SystemExit(f"refused: adapter lane constants {lane_now}, asked {LANE}")
        h = sha_wsl(want_ded)
        if h != want_sha:
            raise SystemExit(f"refused: served binary {want_ded} hashes to {h}, asked {want_sha}")
        orig_boot(self, seed)
        state["boot"] += 1
        bn = state["boot"]
        pg = getattr(self, "_server", None)
        ents = [e for e in getattr(pg, "_entries", []) if e.get("linux_pid")]
        pid = int(ents[-1]["linux_pid"]) if ents else None
        row = {"kind": "boot", "boot": bn, "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode, "linux_pid": pid,
               "ded_path": served, "ded_sha256_checked": h, "want_bugs_n": len(want_bugs), "lane": lane_now,
               "ctl_port": getattr(self, "ctl_port", None), "net_port": getattr(self, "net_port", None)}
        if pid:
            exe = sha_wsl(f"/proc/{pid}/exe")
            exe_path = wsl(f"readlink -f /proc/{pid}/exe")
            exe_want = wsl(f"readlink -f {want_ded}")
            envs = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep -E '^UFA_(BUGS|PORT)=' ; echo '|'")
            env_lines = [x for x in envs.split("|")[0].strip().split("\n") if x.strip()]
            got = next((x[len("UFA_BUGS="):] for x in env_lines if x.startswith("UFA_BUGS=")), None)
            port = next((x[len("UFA_PORT="):] for x in env_lines if x.startswith("UFA_PORT=")), None)
            row.update(exe_sha256=exe, exe_path=exe_path, exe_path_want=exe_want, ufa_port_env=port, ufa_bugs_env=got,
                       ufa_bugs_env_n=(len([x for x in got.split(",") if x]) if got is not None else None))
            port_ok = port is not None and port.isdigit() and int(port) == int(row["ctl_port"] or -1) \
                and LANE["PORT_LO"] <= int(port) < LANE["PORT_HI"] and LANE["PORT_LO"] <= int(row["net_port"] or -1) < LANE["PORT_HI"]
            ok = exe == want_sha and exe_path == exe_want and got == want_env and port_ok
            row["port_ok"] = bool(port_ok)
            row["ok"] = bool(ok)
        else:
            row.update(ok=False, why="no linux pid")
        write(row)
        if not row["ok"]:
            fail(self, row)
    AAA.AlienArenaAdapter._boot = boot_checked

    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        after = arm_pins()                      # refuses (SystemExit) on a mismatch, also when run.py exits by an exception
        rec["arm_module_sha256_lf_after_run"] = after
        rec["rc"] = rc
        rec["boots"] = state["boot"]
        rec["ded_sha256_after_run"] = sha_wsl(want_ded)
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
        assert rec["ded_sha256_after_run"] == want_sha, rec["ded_sha256_after_run"]
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
