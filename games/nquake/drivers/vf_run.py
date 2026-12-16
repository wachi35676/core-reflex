# VIEW FIX COPY (2026-12-16) made by make_vf_drivers.py; every change is in drivers.diff
# REFILL ROUND 2 COPY (2026-12-16) made by make_rf2_drivers.py; every change is in drivers.diff
r"""EIGHT ARM check on nquake freeze2 (2026-12-12, D25, D27, D86 and D87 of DECISIONS-LOG-2026-12-08.md): a port of mix_wpm8_run.py
and mix_aqx8_run.py to nQuake, on the game path the runner F3 registry plays (D:\wt\core-reflex-runner, branch runner-f3 at 5032610,
runner_f3/registry_f3.py entry "nquake") and the bug job's own harness (D:\wt\bugs-nquake\bugs-work\more9\nq9_harness.py at tag
bugs-nquake-freeze2): the frozen archive CORE runner core_reflex.run.main of D:\wt\core-verify-arch\nquake, r1c-prep's ufa, the archive's
own CORE lane (PORT_BLOCK 45720..45740, hook port 45720, mvdsv UDP 45721), and nq9_harness.install_runner() (pinned by LF sha256
5604a7c8... and blob equality at tag bugs-nquake-freeze2).

install_runner() installs BOTH:
  - install_channel() on ufa.adapters.nquake.adapter.NQuakeAdapter._to_canonical, copying the raw "uc" list into obs extra.ufa_chan
    ([] when absent), recorder only, in every mode (armed, disarmed, clean); no arm reads extra.ufa_chan;
  - adapters14.nquake.NQuake14Adapter.launch passthrough for data_root starting with "/root/bugs-nquake/nq9/" (armed and disarmed);
    on --mode clean, no data_root is added so adapters14.nquake serves its private checked copy of the CORE clean data
    (/root/ufa-R63090-lane45720/data, qwprogs.so 25095721..., mvdsv 8e77bcec...).

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of the arm improvement tree at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
     mixlab must resolve into vendor_d25 (asserted). Import set: mixlab.arms_ext.install(), then variants_improve5, 6, 7, 8.
  2. THE CHANNEL AND DATA_ROOT HOOK: nq9_harness.install_runner(), pinned by LF sha256 and freeze2 tag blob, installed in all modes.
  3. ARMING PROOF PER BOOT. nQuake boots a fresh mvdsv process for every episode (reset relaunches mvdsv), so the proof wraps
     ufa.adapters.nquake.adapter.NQuakeAdapter._start_server, covering launches, episode boots and crash relaunches.
     Before every boot: self.data equals the asked data folder (/root/bugs-nquake/nq9/nq9-patched-A/data for armed/disarmed;
     /root/ufa-R63090-lane45720/data for clean), qw/qwprogs.so hashes to 14679a5a (armed, disarmed) or 25095721 (clean), and mvdsv to
     8e77bcec (every mode). After the boot, from the server process itself: /proc/<pid>/exe hashes to 8e77bcec and resolves where
     <data>/mvdsv resolves, /proc/<pid>/cwd resolves to <data>, /proc/<pid>/cmdline carries "-basedir <data>", /proc/<pid>/maps loads
     <data>/qw/qwprogs.so, and /proc/<pid>/environ holds UFA_BUGS equal to the 30 armed ids in spec order (armed), "" (disarmed), or
     absent (clean). One "boot" row per boot in <arm>/arming.jsonl (with the boot seed); any failure stops the server and refuses.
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

GAME = "nquake"
ARCH = Path(r"D:\wt\core-verify-arch\nquake")
BUGS_WT = Path(r"D:\wt\bugs-nquake-viewfix")
SPEC_REL = "ufa/adapters/nquake/bugs/armed_set-viewfix-2026-12-16.json"
HARNESS_REL = "bugs-work/more9/nq9_harness.py"
HARNESS_LF_SHA = "5604a7c821a2b5c49f90422818b71afbe47f47298dcdff7c3591bdf7ea851f6c"
TAG = "85f9c829fe0ee92a7995340fa47146216f743744"   # VIEW FIX build commit; before: the refill round 2 build commit (tagged bugs-nquake-refill-v2-2026-12-15 at the end)
TAG_COMMIT = "85f9c829fe0ee92a7995340fa47146216f743744"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
MOD_SHA = _TAGSPEC["builds"]["patched"]["sha256"]
PATCHED_DATA = _TAGSPEC["builds"]["patched"]["data_roots"][0]
CLEAN_MOD_SHA = _TAGSPEC["builds"]["hook_only"]["sha256"]
SERVER_SHA = _TAGSPEC["builds"]["server"]["sha256"]
assert MOD_SHA == "4281a18d65f9786e8c343ea99c5598af3860e0cfbf3b1a268e104d4180c05ef0", MOD_SHA
assert PATCHED_DATA == "/root/bugs-nquake/nq9/nq9-vfpatched-A/data", PATCHED_DATA
assert CLEAN_MOD_SHA == "ea38bb86ff38fe22f4814e25ec70f0b825e46262a84b85a7cfecf973da96ee01", CLEAN_MOD_SHA
assert SERVER_SHA == "8e77bcecf9a8ffc49afc5ed998ba39191d882c2c3f4bed8b8265afb6558dcb5f", SERVER_SHA
CLEAN_DATA = "/root/bugs-nquake/nq9/nq9-vfhook-A/data"
TEST_BUILDS = {"testold": ("359a965ba32d2fd8311c439d3f55f07ba3abd8291d63455770a8e4418af7f83d", "/root/bugs-nquake/nq9/nq9-vftestold-A/data"),
               "testnew": ("afc28619cd3a88a8bce55d3c377d49ae53397ce3207a4868a51282e088c7cbec", "/root/bugs-nquake/nq9/nq9-vftestnew-A/data")}
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\nquake\viewfix-2026-12-16")
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block NQM8 = 534460..534465 (launch 5344609) in the free development
# tier B+60000..B+60069 (B = 474400); proofs replay the SPENT unit 534440 e0..e2 (launch 5344409, block L9 of the bug job)
ALLOWED = [range(564418, 564420), range(564438, 564456)]   # VIEW FIX: spent 564418, 564419 (frame test), then the blocks named in the ledger   # REFILL ROUND 2: RL3 564418..564423 and RLP3 564424..564429 only (D174)   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(534460, 534466), range(534440, 534441)]
DRIVER_VERSION = "VIEW FIX COPY 2026-12-16 of REFILL ROUND 2 COPY of BUGFIX RL COPY of mix_nqm8_run v1 (2026-12-12, nquake freeze2)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-nquake-8arms") / "vendor_d25"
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
        import defs_vf
        defs_vf.check_worktree()
    finally:
        sys.path.remove(str(Path(__file__).resolve().parent))
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])                         # spec order, as the bug job armed them (30 ids)
    cls = {c["id"]: c["class"] for c in spec["causes"]}
    assert len(kept) == 49 and len(set(kept)) == 49 and [sum(cls[b] == k for b in kept) for k in ("R", "P", "RP")] == [17, 22, 10], kept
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
    spec = importlib.util.spec_from_file_location("mix_nqm8_nq9_harness", str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.install_runner()
    return lf


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    mode = argv[argv.index("--mode") + 1]
    del argv[argv.index("--mode"):argv.index("--mode") + 2]
    assert mode in ("armed", "disarmed", "clean", *TEST_BUILDS), mode
    if mode in TEST_BUILDS and "--groups" in argv:
        assert set(argv[argv.index("--groups") + 1].split(",")) <= {"564418", "564419"}, "test builds play the spent groups only"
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
    from ufa.adapters.nquake import adapter as NQA
    G.register_plan(GAME)
    hook_lf = load_channel_hook()
    cls = load_adapter_class(P.GAMES[GAME]["adapter_module"])
    if not issubclass(cls, NQA.NQuakeAdapter) or not getattr(NQA.NQuakeAdapter, "_nq9_runner", False) or not getattr(NQA.NQuakeAdapter, "_nq9_chan", False):
        raise SystemExit(f"refused: the plan's adapter {cls} does not carry the installed nq9 channel/runner hook")
    lane = dict(G.GAMES[GAME]["lane"])
    assert lane == {"PORT_BLOCK": (45720, 45740)}, lane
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
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-nquake-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    trialrun.wait_memory = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    for k in ("data_root", "ufa_bugs"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []
        want_data = PATCHED_DATA
        added = {"data_root": want_data, "ufa_bugs": list(want_bugs)}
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
        want_mod = MOD_SHA
        want_env = ",".join(want_bugs)
        rec.update(bugs=want_bugs, build_mod_sha256=MOD_SHA, data_root=want_data,
                   lock_lifted="data_root and ufa_bugs taken out of check_launch_config after their values are asserted (registry_f3 narrowing)")
    else:
        assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("data_root")
        want_bugs = []
        want_mod, want_data = {"clean": (CLEAN_MOD_SHA, CLEAN_DATA), **TEST_BUILDS}[mode]      # VIEW FIX: the new hook only build, or a frame logging test build
        added = {"data_root": want_data}
        P.GAMES[GAME] = {**base, "launch_config": {**base["launch_config"], **added}}
        orig = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            assert config.get("data_root") == want_data and plan_config.get("data_root") == want_data, config.get("data_root")
            assert "ufa_bugs" not in config and not config.get("bug_obs") and not config.get("claim_items") and not config.get("item_list")
            return orig(game, {k_: v for k_, v in config.items() if k_ not in added}, {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
        L.check_launch_config = narrow
        want_env = None                                  # clean: ufa_bugs absent, so UFA_BUGS must not be set in /proc/<pid>/environ
        rec.update(bugs=[], data_root=want_data, build_mod_sha256=CLEAN_MOD_SHA)

    # ---- per boot proof that the server process got what was asked (launch boots, episode boots, crash relaunches)
    state = {"boot": 0}
    orig_start, orig_stop = NQA.NQuakeAdapter._start_server, NQA.NQuakeAdapter._stop_server

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def fail(adapter, row):
        try:
            orig_stop(adapter)
        finally:
            raise SystemExit(f"refused: the game process does not run what was asked: {row}")

    def start_checked(self, seed):
        served = str(getattr(self, "data", ""))
        if served != want_data:
            raise SystemExit(f"refused: adapter data_root {served!r}, asked {want_data!r}")
        mod = sha_wsl(f"{want_data}/qw/qwprogs.so")
        srv = sha_wsl(f"{want_data}/mvdsv")
        if mod != want_mod or srv != SERVER_SHA:
            raise SystemExit(f"refused: served module {mod} (asked {want_mod}) or server {srv} (asked {SERVER_SHA})")
        orig_start(self, seed)
        state["boot"] += 1
        bn = state["boot"]
        ents = [e for e in getattr(self.group, "_entries", []) if e.get("linux_pid")]
        pid = int(ents[-1]["linux_pid"]) if ents else None
        row = {"kind": "boot", "boot": bn, "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode, "linux_pid": pid,
               "data_root": served, "mod_sha256_checked": mod, "server_sha256_checked": srv, "want_bugs_n": len(want_bugs)}
        if pid:
            exe = sha_wsl(f"/proc/{pid}/exe")
            exe_path = wsl(f"readlink -f /proc/{pid}/exe")
            exe_want = wsl(f"readlink -f {want_data}/mvdsv")
            cwd = wsl(f"readlink -f /proc/{pid}/cwd")
            cwd_want = wsl(f"readlink -f {want_data}")
            cmd = wsl(f"tr '\\0' ' ' < /proc/{pid}/cmdline 2>/dev/null")
            basedir_ok = f"-basedir {want_data} " in cmd + " "
            maps_so = wsl(f"grep -o '/[^ ]*qwprogs\\.so' /proc/{pid}/maps 2>/dev/null | sort -u")
            want_so = wsl(f"readlink -f {want_data}/qw/qwprogs.so")
            envs = wsl(f"tr '\\0' '\\n' < /proc/{pid}/environ 2>/dev/null | grep '^UFA_BUGS=' ; echo '|'")
            env_lines = [x for x in envs.split("|")[0].strip().split("\n") if x.strip()]
            got = env_lines[0][len("UFA_BUGS="):] if env_lines else None
            row.update(exe_sha256=exe, exe_path=exe_path, exe_path_want=exe_want, cwd=cwd, cwd_want=cwd_want,
                       cmdline_basedir_ok=basedir_ok, maps_so=maps_so, want_so=want_so,
                       ufa_bugs_env=got, ufa_bugs_env_n=(len([x for x in got.split(",") if x]) if got is not None else None))
            ok = (exe == SERVER_SHA and exe_path == exe_want and cwd == cwd_want and basedir_ok
                  and maps_so == want_so and got == want_env)
            row["ok"] = bool(ok)
        else:
            row.update(ok=False, why="no linux pid")
        write(row)
        if not row["ok"]:
            fail(self, row)
    NQA.NQuakeAdapter._start_server = start_checked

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
