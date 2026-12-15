r"""REFILL COPY (2026-12-15, brief BRIEF-NEWCAUSES-2026-12-14.md) of mix_nz8_rl_run.py. Changes, nothing else:
  * ufa, nz_run.py and the spec are read from the REFILL worktree D:\wt\bugs-nazi_zombies_portable-refill at its commit c05b83b3c
    (the build commit; the check refuses any difference of ufa or bugs-work/nz_run.py from that commit, no known dirty file);
  * spec armed_set-refill-2026-12-14.json: key "armed" = the frozen 48 + NZRF-R01..R12 and NZRF-RP01..RP04 = 64 ids (R 28, P 16, RP 20);
  * armed and disarmed modes play the refill build patchedRF1214 (qwprogs.dat 06fa1d34..., manifest
    /root/ufa-N0305/bugs/refill1214/game/nzp_patchedRF1214.fmf), registered in nz_run.BUILDS IN THIS PROCESS ONLY (nz_run.py unchanged);
    the arming row's want_words are the masks of the 64 ids (ufa_bugs2 16777215, ufa_bugs3 1048575, ufa_bugs4 1048575, ufa_sab2..4 0);
  * groups refused outside RL2 and RLP (562606..562617); arms refused outside the four lone bodies coach, coach5l_v3, reflex_v3, random.
Clean mode is not used with this copy (the clean legs are played with the ORIGINAL batch and run driver). Original docstring follows.
EIGHT ARM mix check, 2026-12-10 (D25, D27 of DECISIONS-LOG-2026-12-08.md). New file: a copy of mix_nz4_run.py (the five arm check of
2026-12-08) with only the groups, the output root, the driver name and the ARM MODULES changed. ARM MODULES: mixlab is loaded from
D:\wt\core-reflex-mix-improve (branch mix-improve-2026-12-07, READ ONLY, arm code at 193ff01) exactly as its tools/ai_run.py loads it:
mixlab.arms_ext.install(), then import variants_improve5, 6, 7, 8 in that order (the old extra imports variants, variants_bb and
variants_improve are NOT made: handoverwr_v3 and handover4_v3 are not run here). Before any import and again after it, the LF
normalized sha256 of the eight mixlab files is checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 and recorded in arm.json;
a mismatch refuses the run. No agent code is changed. Text of the original docstring follows.

Run ONE arm on nazi_zombies_portable for the mix check of 2026-12-08 on the freeze4 bug set (tag bugs-nazi_zombies_portable-freeze4,
commit 045137d87 of D:\wt\bugs-nazi_zombies_portable, set NZE, spec ufa/adapters/nazi_zombies_portable/bugs/armed_set_2026-12-08.json,
key "armed" = 48 ids: R 16, P 16, RP 16). Modes: armed (the 48 on build patchedE, qwprogs.dat efaeed9a...), disarmed (patchedE, nothing
armed; proofs only) or clean (the shipped build, the CORE pin: qwprogs.dat 2863e890..., bridge 1f0e887b...).

New file, a PORT of the bug worker's live driver bugs-work/more/live/live_set_nz.py (the one the repair's live set test used; the core
runner run.py refuses this game at --game and the archive runner has no --bugs option, results file section 5). The play path is the live
driver's, unchanged: the archive D:\wt\core-verify-arch\nazi_zombies_portable (core_reflex.arms.make_arm, PassHarness, play_episode,
RestartEnv with the game's restart config, CoreMeter, RecordingEnv, 1000 steps, one launch per arm, episodes in order group then k, a crash
relaunches) and the env from the bug worker's path proven harness bugs-work/nz_run.py (make_env_nz: contract 1.4 behind human-like layer
1.1 with aim helper 1.0, the named build's manifest served by the adapter's own route, ufa_bugs with bugs_masks from the frozen spec).
ufa is the bug worktree's (as in the live driver); at start its ufa/ must equal the freeze4 tag except the one pre existing data file
armed_set_2026-12-03b.json (not used), with no untracked file. Coach: the archive's default for this game, s2.9-shop (ShopCoachArm),
the coach of the bug worker's live set test (live.json arm_class ShopCoachArm); every coach bearing arm's coach class is recorded at bind.
Differences from live_set_nz.py, in this process only, nothing frozen edited:
  * mixlab.arms_ext.install() and the mixlab variant modules add the mix arm names (handoverwr_v3 from variants_bb, noisehandover_v3, the
    exploratory handover4_v3 of mixlab/variants_improve.py, the same git blob 8d220256 as on branch mix-improve-2026-12-07).
  * one arm per process; the lane is this check's (--lane), not the bug worker's; groups refused unless named for this check.
  * one episode that fails three attempts goes to <arm>/lost.jsonl and the arm goes on; never replaced.
  * ARMING PROOF per launch (crash relaunches included), one row in <arm>/arming.jsonl, read from the game server's own command line
    (/proc/<pid>/cmdline in WSL) and the served files: armed: manifest nzp_patchedE.fmf, served qwprogs.dat efaeed9a..., the +set ufa_*
    words exactly ufa_bugs2..4 equal to the masks of the 48 ids and ufa_sab2..4 = 0; disarmed: manifest nzp_patchedE.fmf, served
    efaeed9a..., no ufa_* word; clean: manifest .../N0305/game/nzp.fmf, served qwprogs.dat 2863e890..., no ufa_* word. Every mode: the
    bridge binary 1f0e887b..., no UFA_BUG* in this process's environment. A failing row stops the arm.
  * before every launch no fteqw server may listen on this lane's ports (one game process per lane).

  mix_nz4_run.py --mode armed|disarmed|clean --arm A --root DIR --groups g1,.. --k 3 --launch-seed N [--steps 1000] [--lane lo,hi,display]
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

GAME = "nazi_zombies_portable"
ARCH = Path(r"D:\wt\core-verify-arch\nazi_zombies_portable")
BUGS_WT = Path(r"D:\wt\bugs-nazi_zombies_portable-refill")   # REFILL COPY
TAG = "c05b83b3c6b0e8bf6c2717eb8c2a723e9b43057e"   # REFILL COPY: the refill build commit
TAG_COMMIT = "c05b83b3c6b0e8bf6c2717eb8c2a723e9b43057e"
SPEC_REL = "ufa/adapters/nazi_zombies_portable/bugs/armed_set-refill-2026-12-14.json"
KNOWN_DIRTY = set()   # REFILL COPY
PATCHED_SHA = "06fa1d347589a612f19521bea3bf2debf1c2e8decdd86f8a48729bc5a326b57c"   # REFILL COPY: patchedRF1214
CLEAN_SHA = "2863e8901324d5321025540a8b44f69498e3deeb7ba8b8ebdcdda202b8481d56"
BRIDGE_SHA = "1f0e887b464bc9fb92a78fe2ebbd74f428afeda5f740e1a703b61f5527bfc4fb"
PATCHED_MANIFEST = "/root/ufa-N0305/bugs/refill1214/game/nzp_patchedRF1214.fmf"
CLEAN_MANIFEST = "/mnt/d/fps-slr/adapters/work/N0305/game/nzp.fmf"
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\nazi_zombies_portable\freeze4-8arms")
# named in SEED-LEDGER-CORE.md 2026-12-08 before any run: DEV block N4 = 472658..472663 (launch 4726589); proofs replay the spent units
# 502640 e0 (launch 5026409, the bug worker's live set test, disarmed twin recorded) and 502628 e0 (launch 5026289, the fresh block F4,
# clean CORE path recorded)
# EIGHT ARM CHECK (2026-12-10): named in SEED-LEDGER-CORE.md before any run: DEV block N8 = 532600..532605 (launch 5326009, the free
# development tier B+60000..B+60069 of this game, B = 472600); proofs replay the SPENT units 502640 e0 (launch 5026409) and 472658 e0
# (launch 4726589, the first group of the spent block N4, replayed by the arm improvement work's proof-final)
ALLOWED = [range(562606, 562618)]   # REFILL COPY: RL2 and RLP only   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(532600, 532606), range(502640, 502641), range(472658, 472659)]
DRIVER_VERSION = "REFILL RF COPY 2026-12-15 of BUGFIX RL COPY of mix_nz8_run v1 (2026-12-10, copy of mix_nz4_run v1 with the D25 arm modules)"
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
ARMS8 = ("coach", "reflex_v3", "random", "handover_v3", "noisehandover_v3", "coach5l_v3", "handover8_v3", "noisehandover8_v3")


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    if bad:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad}")
    return got


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def wsl(cmd: str) -> str:
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--", "bash", "-c", cmd], capture_output=True, text=True, env=env, timeout=120)
    return (r.stdout or "").strip()


def git(*a) -> str:
    return subprocess.run(["git", "-C", str(BUGS_WT), *a], capture_output=True, text=True, check=True).stdout


def check_tree() -> dict:
    tc = git("rev-parse", f"{TAG}^{{commit}}").strip()
    assert tc == TAG_COMMIT, tc
    dirty = {ln.split()[-1] for ln in git("diff", "--name-only", TAG, "--", "ufa", "bugs-work/nz_run.py").splitlines() if ln.strip()}
    if dirty - KNOWN_DIRTY:
        raise SystemExit(f"refused: the bug worktree differs from {TAG} in {sorted(dirty - KNOWN_DIRTY)}")
    untracked = [ln for ln in git("ls-files", "--others", "--exclude-standard", "--", "ufa", "bugs-work/nz_run.py").splitlines() if ln.strip()]
    if untracked:
        raise SystemExit(f"refused: untracked files in the bug worktree's ufa: {untracked[:5]}")
    t = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    spec = json.loads(t)
    ids = list(spec["armed"])
    C = {c["id"]: c for c in spec["causes"]}
    from collections import Counter
    assert len(ids) == 64 and len(set(ids)) == 64 and set(ids) == set(C)   # REFILL COPY
    assert Counter(C[b]["class"] for b in ids) == Counter({"R": 28, "P": 16, "RP": 20})
    assert spec["builds"]["patchedRF1214"]["sha256"] == PATCHED_SHA
    masks = spec["launch"]["config"]["bugs_masks"]
    want = {}
    for b in ids:
        w, bit = masks[b]
        want[w] = want.get(w, 0) | (1 << bit)
    return {"armed": ids, "spec_sha256": hashlib.sha256(t).hexdigest(), "want_words": want, "spec_bytes": t}


def cmd_words(cl: str) -> dict:
    return dict(re.findall(r"\+set (ufa_\w+) (\S+)", cl))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=("armed", "disarmed", "clean"))
    ap.add_argument("--arm", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--groups", required=True)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--launch-seed", type=int, required=True)
    ap.add_argument("--lane", default="45360,45370,417")
    a = ap.parse_args(argv)
    if a.arm not in ("coach", "coach5l_v3", "reflex_v3", "random"):   # REFILL COPY: lone bodies only
        raise SystemExit(f"refused: {a.arm} is not a lone body")
    if a.arm not in ARMS8:
        raise SystemExit(f"refused: {a.arm} is not one of the eight arms of this check")
    gs = [int(x) for x in a.groups.split(",") if x]
    if not gs or not all(any(g in r for r in ALLOWED) for g in gs):
        raise SystemExit("refused: only groups named for this work in the seed ledger")
    root = Path(a.root)
    if OUT_BASE.resolve() not in root.resolve().parents:
        raise SystemExit(f"refused: --root must be under {OUT_BASE}")
    lo, hi, disp = (int(x) for x in a.lane.split(","))
    assert 45360 <= lo < hi <= 45380 and disp in (417, 4171), a.lane      # the game's CORE block 45360..45379
    for k in [k for k in os.environ if k.startswith("UFA_BUG") or k in ("UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE")]:
        os.environ.pop(k)

    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == BUGS_WT.resolve(), ufa.__file__
    info = check_tree()
    os.environ["NZ_SPEC"] = str(BUGS_WT / SPEC_REL)
    sys.path.insert(0, str(BUGS_WT / "bugs-work"))
    import nz_run
    assert Path(nz_run.__file__).resolve() == (BUGS_WT / "bugs-work" / "nz_run.py").resolve()
    assert Path(nz_run.SPEC).resolve() == (BUGS_WT / SPEC_REL).resolve()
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
    from core_reflex import games as G
    from core_reflex import arms as core_arms
    from core_reflex import coach_shop
    from core_reflex.restart import RestartEnv, config_from_spec
    from core_reflex.run import _build_meter
    from core_reflex.config_games import ALL_CONFIGS_V3
    from oq_trial.arms_base import PassHarness
    from oq_trial import isolation
    from ufa.r1f import plan_f as P
    from ufa.r1f import launch_f as L
    from ufa.r1f.actionlog import RecordingEnv
    from ufa.r1f.episode_f import EpisodeCrashed, play_episode
    from ufa.r1f.pidkill import identity, kill_checked
    from ufa.registry import load_adapter_class

    G.register_plan(GAME)
    spec = G.GAMES[GAME]
    rcfg = config_from_spec(spec)
    base = P.GAMES[GAME]
    assert not ({"bug_obs", "ufa_bugs", "game_root", "manifest", "bugs_masks"} & set(base["launch_config"])), base["launch_config"]
    if a.mode == "clean":   # REFILL COPY
        raise SystemExit("refused: the clean legs are played with the original driver")
    nz_run.BUILDS["patchedRF1214"] = {"game_root": "/root/ufa-N0305/bugs/refill1214/game", "manifest": "nzp_patchedRF1214.fmf"}   # REFILL COPY, this process only
    build = {"armed": "patchedRF1214", "disarmed": "patchedRF1214", "clean": "shipped"}[a.mode]
    assert nz_run.BUILDS[build] == ({} if build == "shipped" else {"game_root": "/root/ufa-N0305/bugs/refill1214/game", "manifest": "nzp_patchedRF1214.fmf"})
    bugs = list(info["armed"]) if a.mode == "armed" else []
    want_manifest = CLEAN_MANIFEST if a.mode == "clean" else PATCHED_MANIFEST
    want_sha = CLEAN_SHA if a.mode == "clean" else PATCHED_SHA
    want_words = ({w: str(v) for w, v in info["want_words"].items()} | {w.replace("bugs", "sab"): "0" for w in info["want_words"]}) if bugs else {}
    nz_run.LANE = {"PORT_BLOCK": (lo, hi), "XVFB_DISPLAY": disp}

    gf = importlib.util.spec_from_file_location("core_launch_gate", r"D:\wt\core-reflex\core_reflex\launch_gate.py")
    gate = importlib.util.module_from_spec(gf)
    gf.loader.exec_module(gate)

    CoreMeter = _build_meter(ALL_CONFIGS_V3[GAME].units_per_m, float(getattr(ALL_CONFIGS_V3[GAME], "vel_scale", 1.0)),
                             log_look=hasattr(ALL_CONFIGS_V3[GAME], "own_ff_gain_yaw"))
    out = root / a.arm
    out.mkdir(parents=True, exist_ok=True)
    logf = open(out / "run.log", "a", encoding="utf-8")

    def log(m):
        s = time.strftime("%H:%M:%S ") + m
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()

    jl = out / "episodes.jsonl"
    lostf = out / "lost.jsonl"
    done = set()
    for f in (jl, lostf):
        if f.exists():
            for ln in f.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    r = json.loads(ln)
                    done.add((r["group"], r["episode"]))
    todo = [(g, k) for g in gs for k in range(a.k) if (g, k) not in done]
    cv = coach_shop._version(GAME)
    arm = core_arms.make_arm(a.arm, a.launch_seed, GAME)
    arm.launch_seed = a.launch_seed
    recf = out / "arm.json"
    rec = json.loads(recf.read_text(encoding="utf-8")) if recf.exists() else {"launches": [], "relaunches": 0}
    rec.update(driver=DRIVER_VERSION, driver_sha256=sha(__file__), nz_run_sha256=sha(nz_run.__file__), arm=a.arm, mode=a.mode,
               armed=bugs, build=build, want_manifest=want_manifest, want_qwprogs_sha256=want_sha, want_words=want_words,
               spec_sha256=info["spec_sha256"], freeze_tag=TAG, launch_seed=a.launch_seed, steps=a.steps, groups=gs, k=a.k,
               lane=[lo, hi, disp], restart=str(rcfg), coach_version=cv, arm_class=type(arm).__name__, aim_version=arm.aim_version,
               core_reflex=core_reflex.__file__, ufa=ufa.__file__, mixlab=mixlab.__file__,
               arm_module_sha256_lf=pins, arm_module_files={f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS},
               started=rec.get("started") or time.strftime("%F %T"))
    log(f"{DRIVER_VERSION} arm {a.arm} ({type(arm).__name__}) mode {a.mode} build {build} coach {cv} launch seed {a.launch_seed} "
        f"lane {lo}..{hi - 1} display {disp}: {len(done)} done or lost, {len(todo)} to do")
    st = {"env": None, "lrec": None, "ident": None, "meter": None}

    def save():
        recf.write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")

    def kill_own():
        if st["ident"]:
            kill_checked(st["ident"])

    def close():
        if st["env"] is not None:
            try:
                L.close_launch(st["env"], st["lrec"])
            except Exception as e:  # noqa: BLE001
                log(f"close error {e!r}")
            st["env"] = None
        if st["ident"]:
            try:
                kill_checked(st["ident"])
            except Exception:  # noqa: BLE001
                pass
            st["ident"] = None

    def lane_busy():
        s = wsl("ps -eo pid,args | grep -E 'fteqw' | grep -v grep || true")
        return [ln for ln in s.splitlines() if any(re.search(rf"sv_port {p}\b", ln) for p in range(lo, hi))]

    def fresh():
        close()
        busy = lane_busy()
        if busy:
            raise SystemExit(f"refused: an fteqw server already runs on this lane: {busy}")
        assert not any(k.startswith("UFA_BUG") for k in os.environ)
        slot = gate.acquire(log, game=GAME, tag=f"mix-nazi f4-8arms {a.arm} {os.getpid()}", limit_s=7 * 86400.0)
        adapter = load_adapter_class(P.GAMES[GAME]["adapter_module"])()
        isolation.VALUES[(GAME, "core")] = dict(nz_run.LANE)
        iso = isolation.apply(GAME, "core", adapter)
        t0 = time.time()
        env, lrec = nz_run.make_env_nz(adapter, build, bugs, a.launch_seed, out)
        pid = nz_run.linux_pid(env)
        st.update(env=env, lrec=lrec, ident=identity(pid) if pid else None)
        cl = wsl("tr '\\0' ' ' < /proc/%d/cmdline" % pid) if pid else ""
        parts = cl.split()
        man = parts[parts.index("-manifest") + 1] if "-manifest" in parts else None
        gdir = man[:-4] if man and man.endswith(".fmf") else None
        qsha = wsl(f"sha256sum {gdir}/qwprogs.dat | cut -d' ' -f1") if gdir else None
        bsha = wsl(f"sha256sum {parts[0]} | cut -d' ' -f1") if parts else None
        words = cmd_words(cl)
        row = {"at": time.strftime("%F %T"), "mode": a.mode, "arm": a.arm, "launch_seed": a.launch_seed, "linux_pid": pid,
               "linux_identity": st["ident"], "cmdline": cl, "manifest": man, "qwprogs_sha256": qsha, "bridge_sha256": bsha,
               "ufa_words": words, "want_words": want_words, "own_env_ufa_bugs": sorted(k for k in os.environ if k.startswith("UFA_BUG")),
               "server_log": str(lrec.get("server_log")), "contract": lrec.get("contract")}
        row["ok"] = bool(pid and man == want_manifest and qsha == want_sha and bsha == BRIDGE_SHA and words == want_words
                         and not row["own_env_ufa_bugs"])
        with open(out / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row, default=str) + "\n")
        if not row["ok"]:
            close()
            raise SystemExit(f"refused: the game does not run what was asked: {row}")
        arm.bind(env, env.capabilities())
        coach = getattr(arm, "coach", None)
        rec["coach_class"] = type(coach).__name__ if coach is not None else None
        rec["coach_class_module"] = type(coach).__module__ if coach is not None else None
        rec["coach_class_version"] = getattr(coach, "COACH_VERSION", None) if coach is not None else None
        rec["launches"].append({"n": lrec.get("n"), "at": time.strftime("%F %T"), "launch_s": round(time.time() - t0, 1),
                                "isolation": iso, "gate": {"version": getattr(gate, "GATE_VERSION", None),
                                                           "others_held": (slot or {}).get("others_held")},
                                "linux_pid_identity": st["ident"], "contract": lrec.get("contract"),
                                "server_log": str(lrec.get("server_log")), "coach_class": rec["coach_class"]})
        save()
        m = CoreMeter(RecordingEnv(RestartEnv(env, rcfg) if rcfg is not None else env))
        m.arm = arm
        st["meter"] = m

    rc = 0
    try:
        for g, k in todo:
            seed = P.episode_seed(g, k)
            errs = []
            for attempt in range(3):
                if st["env"] is None:
                    fresh()
                sp = out / "streams" / f"{a.arm}_g{g}_e{k}.a{attempt}.jsonl.gz"
                apth = out / "actions" / f"{a.arm}_g{g}_e{k}.a{attempt}.jsonl"
                try:
                    r = play_episode(st["meter"], arm, PassHarness(arm), GAME, f"mixnz8:{a.arm}", g, k, seed, a.steps, sp, apth,
                                     "exploration", kill_own_game=kill_own,
                                     meta_extra={"launch_seed": a.launch_seed, "attempt": attempt, "ufa_bugs": bugs, "mode": a.mode,
                                                 "build": build, "driver": DRIVER_VERSION})
                except EpisodeCrashed as e:
                    log(f"g{g} e{k} attempt {attempt} crashed: {e}")
                    errs.append(str(e)[:600])
                    kill_own()
                    close()
                    rec["relaunches"] += 1
                    save()
                    continue
                r.update(st["meter"].extra())
                r.update(arm=a.arm, mode=a.mode, armed=bugs, attempt=attempt, build=build, coach_version=cv, game=GAME, stream_file=str(sp))
                st["meter"].flush(out / "core" / f"{a.arm}_g{g}_e{k}.jsonl.gz")
                with open(jl, "a", encoding="utf-8") as f:
                    f.write(json.dumps(r, default=str) + "\n")
                log(f"g{g} e{k}: steps {r.get('steps')} hits {r.get('hits')} kills {r.get('kills')} deaths {r.get('deaths')} wall {r.get('wall_s')}s")
                break
            else:
                with open(lostf, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"group": g, "episode": k, "arm": a.arm, "mode": a.mode, "attempts": 3, "errors": errs,
                                        "at": time.strftime("%F %T")}) + "\n")
                log(f"g{g} e{k}: LOST after 3 attempts (recorded in lost.jsonl, not replaced)")
    finally:
        close()
        rec["ended"] = time.strftime("%F %T")
        save()
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
