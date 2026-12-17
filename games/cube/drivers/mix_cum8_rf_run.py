r"""EIGHT ARM check on cube freeze2 (2026-12-12, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): a port of mix_nqm8_run.py
to original Cube (2005, slug cube, NOT cube_2_sauerbraten), on the game path the runner F3 registry plays (D:\wt\core-reflex-runner,
branch runner-f3 at 5032610, runner_f3/registry_f3.py entry "cube") and the bug job's own channel hook (D:\wt\bugs-cube\bugs-work\more9\live_cu9.py
at tag bugs-cube-freeze2): the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\cube, r1c-prep's ufa, the archive's
own CORE lane (PORT_BLOCK 45060..45080, XVFB_DISPLAY 402), and live_cu9.install_channel() (pinned by LF sha256 8be1c44c... and blob equality
at tag bugs-cube-freeze2).

install_channel() wraps ufa.adapters.cube.adapter.CubeAdapter._to_canonical, copying the raw "uc" list into obs extra.ufa_chan
([] when absent), recorder only, in every mode (armed, disarmed, clean); no arm reads extra.ufa_chan.

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
     mixlab must resolve into vendor_d25 (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8.
  2. THE CHANNEL HOOK: live_cu9.install_channel(), pinned by LF sha256 and freeze2 tag blob, installed in all modes.
  3. ARMING PROOF PER LAUNCH AND PER RESET. Cube launches one cube_client_ufa WSL process per arm launch and resets the map in place per
     episode. Wrapping CubeAdapter.launch checks before launch that the served binary hashes to ae47ed2c (armed, disarmed) or 12773417
     (clean); after launch, from the running process itself: /proc/<pid>/exe hashes to that sha256 and resolves to the asked binary,
     /proc/<pid>/cwd resolves to /mnt/d/fps-slr/adapters/work/R61859/cube, and /proc/<pid>/environ holds UFA_BUGS equal to the 18 armed ids
     in spec order (armed) or absent (disarmed and clean, since CubeAdapter.launch sets UFA_BUGS only when non-empty). Wrapping
     CubeAdapter.reset verifies on every episode reset that the same process is alive with the asked exe path and UFA_BUGS env.
     One "launch" row per launch and one "reset" row per reset in <arm>/arming.jsonl; any failure closes the adapter and refuses.
  4. --mode armed|disarmed|clean, this check's groups and output root, the shared launch gate in place of the archive memory floor.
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

GAME = "cube"

def _refill_add(kept):   # REFILL COPY (D169(b)): the spare candidates of this game, from the committed candidate file
    import hashlib as _h, json as _j
    _p = r"D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\spare-candidates-2026-12-14.json"
    _b = open(_p, "rb").read()
    assert _h.sha256(_b).hexdigest() == "16bd7f2628144db5f6eb7efdc31faf5a17d3ec781eb2fcee82dc130399d3646c", "refused: refill candidate file changed"
    _add = list(_j.loads(_b)[GAME]["candidates"])
    assert _add and not set(_add) & set(kept) and len(set(_add)) == len(_add), _add
    return _add

ARCH = Path(r"D:\wt\core-verify-arch\cube")
BUGS_WT = Path(r"D:\wt\bugs-cube")
SPEC_REL = "ufa/adapters/cube/bugs/armed_set_2026-12-09.json"
HARNESS_REL = "bugs-work/more9/live_cu9.py"
HARNESS_LF_SHA = "8be1c44c5c746cd3c4126f22e25d34a33fbe9ead66b24aafcc627979f6391c2c"
TAG = "bugs-cube-freeze2"
TAG_COMMIT = "811d3e84ddcd08b313e27b8099de91ea6ea3ad02"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PATCHED_SHA = _TAGSPEC["builds"]["patched"]["sha256"]
PATCHED_BIN = _TAGSPEC["builds"]["patched"]["file"]
CLEAN_SHA = _TAGSPEC["builds"]["clean_pin"]["sha256"]
HOOK_ONLY_SHA = _TAGSPEC["builds"]["hook_only"]["sha256"]
assert PATCHED_SHA == "ae47ed2c9ea86c387b23bb007af267006cd13fa59887492c1d5badae2ae2a89b", PATCHED_SHA
assert PATCHED_BIN == "/mnt/d/fps-slr/bugs-2026-12/cube/cu9/patched/bin/cube_client_ufa", PATCHED_BIN
assert CLEAN_SHA == "127734175100028f5657231ba9d95680052dea1b685a99f38830966fcbc41ffe", CLEAN_SHA
assert HOOK_ONLY_SHA == CLEAN_SHA, (HOOK_ONLY_SHA, CLEAN_SHA)
WORK_WSL = "/mnt/d/fps-slr/adapters/work/R61859/cube"
CLEAN_BIN = f"{WORK_WSL}/bin_unix/cube_client_ufa"
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\cube\8arms-2026-12-10")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block CUM8 = 530920..530925 (launch 5309209) in the free development
# tier B+60000..B+60069 (B = 470900); proofs replay the SPENT unit 530940 e0..e2 (launch 5309409, block L9 of the bug job)
ALLOWED = [range(560900, 560918)]   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(530920, 530926), range(530940, 530941)]
DRIVER_VERSION = "REFILL RF COPY (D169) of BUGFIX RL COPY of mix_cum8_run v1 (2026-12-12, cube freeze2)"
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
        import defs_cum8
        defs_cum8.check_worktree()
    finally:
        sys.path.remove(str(Path(__file__).resolve().parent))
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])                         # spec order, as the bug job armed them (18 ids)
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    assert len(kept) == 18 and len(set(kept)) == 18 and all(sum(cls[b] == k for b in kept) == 6 for k in ("R", "P", "RP")), kept
    kept = kept + _refill_add(kept)   # REFILL COPY (D169(b))
    return {"kept": kept, "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG}


def load_channel_hook() -> str:
    p = BUGS_WT / HARNESS_REL
    raw = p.read_bytes()
    lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
    if lf != HARNESS_LF_SHA:
        raise SystemExit(f"refused: {p} LF sha256 {lf}, the runner pin is {HARNESS_LF_SHA}")
    tag_raw = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{HARNESS_REL}"], capture_output=True, check=True).stdout
    if raw.replace(b"\r\n", b"\n") != tag_raw.replace(b"\r\n", b"\n"):
        raise SystemExit(f"refused: {p} differs from its blob at {TAG}")
    spec = importlib.util.spec_from_file_location("mix_cum8_cu9_live", str(p))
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
    from ufa.adapters.cube import adapter as CUA
    G.register_plan(GAME)
    hook_lf = load_channel_hook()
    cls = load_adapter_class(P.GAMES[GAME]["adapter_module"])
    if not issubclass(cls, CUA.CubeAdapter) or not getattr(CUA.CubeAdapter, "_cu9_chan", False):
        raise SystemExit(f"refused: the plan's adapter {cls} does not carry the installed cu9 channel hook")
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"PORT_BLOCK": (45060, 45080), "XVFB_DISPLAY": 402}, lane
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins, "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
           "channel_hook_lf_sha256": hook_lf, "adapter_class": f"{cls.__module__}.{cls.__name__}", "lane": dict(lane)}

    # ---- the shared launch gate in place of the archive's own memory floor (scheduling only)
    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800, game=GAME):
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-cube-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    trialrun.wait_memory = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    for k in ("binary", "ufa_bugs"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        want_bin = PATCHED_BIN
        want_sha = PATCHED_SHA
        added = {"binary": want_bin, "ufa_bugs": list(want_bugs)}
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
        want_env = ",".join(want_bugs) if want_bugs else None   # CubeAdapter sets UFA_BUGS only when non-empty
        rec.update(bugs=want_bugs, build_binary_sha256=PATCHED_SHA, binary=want_bin,
                   lock_lifted="binary and ufa_bugs taken out of check_launch_config after their values are asserted (registry_f3 narrowing)")
    else:
        assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("binary")
        want_bugs = []
        want_bin = CLEAN_BIN
        want_sha = CLEAN_SHA
        want_env = None
        rec.update(bugs=[], binary=want_bin, build_binary_sha256=CLEAN_SHA)

    # ---- per launch and per reset proof that the cube_client_ufa process runs what was asked
    state = {"launch": 0, "reset": 0, "pid": None, "exe_want": None}
    orig_launch, orig_reset, orig_close = CUA.CubeAdapter.launch, CUA.CubeAdapter.reset, CUA.CubeAdapter.close

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def fail(adapter, row):
        try:
            orig_close(adapter)
        finally:
            raise SystemExit(f"refused: the game process does not run what was asked: {row}")

    def launch_checked(self, seed, config=None):
        bsha = sha_wsl(want_bin)
        if bsha != want_sha:
            raise SystemExit(f"refused: target binary {want_bin} hashes {bsha}, asked {want_sha}")
        orig_launch(self, seed, config)
        state["launch"] += 1
        ln = state["launch"]
        ents = [e for e in getattr(self._procs, "_entries", []) if e.get("linux_pid")]
        pid = int(ents[-1]["linux_pid"]) if ents else None
        state["pid"] = pid
        row = {"kind": "launch", "launch": ln, "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode, "linux_pid": pid,
               "binary": want_bin, "binary_sha256_checked": bsha, "want_bugs_n": len(want_bugs)}
        if pid:
            exe = sha_wsl(f"/proc/{pid}/exe")
            exe_path = wsl(f"readlink -f /proc/{pid}/exe")
            exe_want = wsl(f"readlink -f {want_bin}")
            state["exe_want"] = exe_want
            cwd = wsl(f"readlink -f /proc/{pid}/cwd")
            cwd_want = wsl(f"readlink -f {WORK_WSL}")
            envs = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^UFA_BUGS=' ; echo '|'")
            env_lines = [x for x in envs.split("|")[0].strip().split("\n") if x.strip()]
            got = env_lines[0][len("UFA_BUGS="):] if env_lines else None
            row.update(exe_sha256=exe, exe_path=exe_path, exe_path_want=exe_want, cwd=cwd, cwd_want=cwd_want,
                       ufa_bugs_env=got, ufa_bugs_env_n=(len([x for x in got.split(",") if x]) if got is not None else None))
            ok = (exe == want_sha and exe_path == exe_want and cwd == cwd_want and got == want_env)
            row["ok"] = bool(ok)
        else:
            row.update(ok=False, why="no linux pid")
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

    CUA.CubeAdapter.launch = launch_checked
    CUA.CubeAdapter.reset = reset_checked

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
