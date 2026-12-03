"""Run one CORE arm: same path as ``python -m oq_trial.trialrun`` (same env, layer 1.1, contract 1.4, same episode seeds
10*g+k, same launch seed rule), with core_reflex's arms, a configurable lane, and a per step log for the human-likeness
readings.

    python -m core_reflex.run --arm reflex --root D:\\fps-slr\\core-reflex-smoke-2026-11-25 --groups 388150 --k 2 --steps 1000
Run it with PYTHONPATH=D:\\wt\\core-reflex;D:\\wt\\oq-trial;D:\\wt\\r1c-prep.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

GAME = "open_quartz"
GROUPS = list(range(388130, 388136))
LAUNCH_SEED = 3881309
ROOT = Path(r"D:\fps-slr\core-reflex-2026-11-25")
DEFAULT_LANE = {"USERDIR": "/tmp/core-reflex-home", "PORT_BLOCK": (44800, 44818), "GAME_UDP_PORT": 44819,
                "XVFB_DISPLAY": 395}
DEFAULT_TMP = r"D:\tmp-corereflex"
PKG = Path(__file__).resolve().parent


TEST_GROUPS = range(470200, 470206)          # the held-out v2 test block (SEED-LEDGER-CORE.md), token CORE_TEST_RUN=1
TEST_GROUPS_V3 = range(470210, 470216)       # the held-out v3 test block, token CORE_TEST_RUN=v3 (set by drivers/test_v3.py)


def guard_groups(groups_arg: str | None, v2set: str, v3set: str = "", game: str = "open_quartz") -> None:
    """The held-out test groups may only be run by the test drivers, which set CORE_TEST_RUN after they have checked the
    freeze manifest: drivers/test_v2.py sets 1 (block 470200..470205), drivers/test_v3.py sets v3 (block 470210..470215).
    Under a token --v2set and --v3set are refused. Without the matching token any test group is refused, and a token
    opens only its own block (plus group 388130 for the coach path proof)."""
    gs = [int(x) for x in groups_arg.split(",")] if groups_arg else GROUPS
    tok = os.environ.get("CORE_TEST_RUN")
    if game != "open_quartz":
        # the held-out blocks of the two added games (SEED-LEDGER-CORE.md): only a token naming the game opens its own block
        from .games import GAMES as GG
        gs = [int(x) for x in groups_arg.split(",")] if groups_arg else list(GG[game]["dev"][:6])
        blk = GG[game]["test_block"]
        want = f"games-{game}"
        if any(g in blk for g in gs) and tok != want:
            raise SystemExit(f"groups {gs} include the held-out test block of {game}: only its test driver may run them")
        if tok == want and not all(g in blk for g in gs):
            raise SystemExit("a test run may only use its own test groups")
        if tok == want and (v2set or v3set):
            raise SystemExit("--v2set and --v3set are refused in a test run")
        for other, spec in GG.items():
            if other != game and any(g in spec["test_block"] for g in gs):
                raise SystemExit(f"groups {gs} include the held-out test block of {other}")
        return
    for blk, name, want in ((TEST_GROUPS, "470200..470205", "1"), (TEST_GROUPS_V3, "470210..470215", "v3")):
        if any(g in blk for g in gs) and tok != want:
            raise SystemExit(f"groups {gs} include held-out test groups {name}: only the matching test driver may run them")
    if tok in ("1", "v3"):
        if v2set or v3set:
            raise SystemExit("--v2set and --v3set are refused in a test run")
        blk = TEST_GROUPS if tok == "1" else TEST_GROUPS_V3
        if not all(g in blk or g == 388130 for g in gs):
            raise SystemExit("a test run may only use its own test groups (and group 388130 for the coach path proof)")


def code_hashes() -> dict:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(PKG.glob("*.py"))}


def _build_meter(upm: float = 32.0, vel_scale: float = 1.0, log_look: bool = False):
    from oq_trial.meter import MeterEnv
    from ufa.contract import wrap_deg
    from ufa.r1f.reward_f import own_credited, visible_ids

    from .measures import crosshair_target

    class CoreMeter(MeterEnv):
        """MeterEnv plus one compact row per control step, for the human-likeness readings."""

        def _clear(self) -> None:
            super()._clear()
            self.rows: list[dict] = []
            self._geo = None

        def step(self, action: Any):
            before = self._obs
            s0 = (before or {}).get("self") or {}
            alive0 = s0.get("alive") is not False
            pe = int(bool(visible_ids(before))) if alive0 and before is not None else 0
            obs, events = super().step(action)
            s1 = (obs or {}).get("self") or {}
            ap = self._inner.last_applied
            d = ap.to_dict() if ap is not None else {}
            info = getattr(self.arm, "info", None) or {}
            ce = None
            ct = None
            if alive0 and before is not None:
                if self._geo is None:
                    from ufa.aim import AimMacro
                    self._geo = AimMacro(0, sigma_deg=0.0).configure(self.capabilities())
                ct = crosshair_target(self._geo, before, upm, vel_scale)     # vel_scale: obs vel to units per second (1.0 except the original Cube). upm: game units per metre (Open Quartz 32, the old default)
                ce = None if ct is None else ct["ce"]
            vel0 = s0.get("vel")
            sp = None if not (alive0 and isinstance(vel0, (list, tuple)) and len(vel0) >= 2) else round(math.hypot(float(vel0[0]), float(vel0[1])), 1)
            if sp is not None and vel_scale != 1.0:
                sp = round(math.hypot(float(vel0[0]), float(vel0[1])) * vel_scale, 1)       # units per second for a game whose obs vel is dimensionless (the original Cube)
            hh = sum(1 for e in own_credited(events) if e.get("type") == "hit")
            row = {"sp": sp, "h": hh, "a": int(alive0), "a1": int(s1.get("alive") is not False), "pe": pe,
                   "mv": int(d.get("move", 0)), "f": int(d.get("fire", 0)),
                   "ow": info.get("owner"), "md": info.get("mode"), "er": info.get("err"),
                   "ho": info.get("ho"), "hs": info.get("ho_start"), "hl": info.get("ho_len"),
                   "ho_open": info.get("ho_open"), "tr": info.get("tr"),
                   "ce": None if ce is None else round(ce, 4), "rule": info.get("rule")}
            if log_look and isinstance(d.get("look"), (list, tuple)):    # the applied (capped) look, so the turn cap check can tell the agent's turn
                row["lk"] = [round(float(d["look"][0]), 4), round(float(d["look"][1]), 4)]   # from a view kick the game adds (games on GameConfigV3V and later)
            for k_ in ("tol", "rc", "rk", "stk"):        # games-dev readings: only present when the reflex's game config logs them (never on Open Quartz)
                if k_ in info:
                    row[k_] = info[k_]
            if ct is not None:        # v3 readings: nearest to the crosshair enemy, signed errors, distance, own radial speed
                row.update(tid=ct["tid"], ey=round(ct["ey"], 3), ep=round(ct["ep"], 3), dm=round(ct["dm"], 2),
                           rv=None if ct["rv"] is None else round(ct["rv"], 2))
            if alive0 and s0.get("yaw_deg") is not None and s1.get("yaw_deg") is not None:
                row.update(y0=round(float(s0["yaw_deg"]), 4), p0=round(float(s0["pitch_deg"]), 4),
                           y1=round(float(s1["yaw_deg"]), 4), p1=round(float(s1["pitch_deg"]), 4),
                           dy=round(wrap_deg(float(s1["yaw_deg"]) - float(s0["yaw_deg"])), 4),
                           dp=round(float(s1["pitch_deg"]) - float(s0["pitch_deg"]), 4))
            self.rows.append(row)
            return obs, events

        def extra(self) -> dict:
            out = super().extra()
            rs = getattr(self._inner, "restart_summary", None)      # only a RestartEnv has it: with restart off nothing is added
            if rs is not None:
                out.update(rs())
            return out

        def flush(self, path: Path) -> None:
            ranges = getattr(self._inner, "ranges", None)           # restart step ranges (RestartEnv), None with restart off
            if ranges is not None:
                for i, r in enumerate(self.rows, 1):
                    r["rs"] = int(any(a <= i <= b for a, b in ranges))
            path.parent.mkdir(parents=True, exist_ok=True)
            with gzip.open(path, "wt", encoding="utf-8") as f:
                for r in self.rows:
                    f.write(json.dumps(r) + "\n")

    return CoreMeter


def mem_floor_gib() -> float:
    """Free physical memory floor in GiB before a launch: env CORE_MEM_FLOOR_GIB, default 10 (coordinator ruling 2026-11-26 03:31 allows 8 tonight)."""
    return float(os.environ.get("CORE_MEM_FLOOR_GIB", "10"))


_GATE_MOD = None
SHARED_GATE = r"D:\wt\core-reflex\core_reflex\launch_gate.py"


def shared_gate():
    """The ONE shared launch gate module for every worktree (H481): loaded by file path from the engineer's live tree (env CORE_GATE_MODULE
    overrides), so every worker's run.py uses the same gate version. The local copy is used only when that file is missing. The gate decides
    only when a unit starts, never what it plays."""
    global _GATE_MOD
    if _GATE_MOD is None:
        import importlib.util
        f = Path(os.environ.get("CORE_GATE_MODULE", SHARED_GATE))
        if f.exists():
            spec = importlib.util.spec_from_file_location("core_shared_launch_gate", f)
            _GATE_MOD = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(_GATE_MOD)
        else:
            from . import launch_gate as _GATE_MOD
    return _GATE_MOD


def gate_config_hash(game: str) -> str:
    """The hash the GAME-MEMORY ledger keys a game's measured peak on: the game's own block hash, param_hash_v3 for Open Quartz."""
    from .config_games import game_param_hash
    from .config_v3 import param_hash_v3
    gh = game_param_hash(game)
    return param_hash_v3() if gh is None else gh[1]


def wait_memory_floor(log, limit_s=1800, game: str = GAME) -> dict:
    """Take a slot of the shared launch gate (core_reflex/launch_gate.py, H481 and H482): per game memory check, the game's measured peak plus
    3 GiB free physical, plus 4 GiB commit, CPU under 85 percent over 30 s, no fixed cap on games at once. Held until this process exits.
    CORE_GATE_EXCLUSIVE=1 (memory measurement only) holds the machine alone. Replaces the earlier per process wait (CORE_MEM_FLOOR_GIB)."""
    launch_gate = shared_gate()
    g = launch_gate.acquire(log, game=game, config_hash=gate_config_hash(game), tag=f"{os.environ.get('CORE_GATE_TAG', '')} pid {os.getpid()}",
                            limit_s=limit_s, exclusive=os.environ.get("CORE_GATE_EXCLUSIVE") == "1")
    return {"free_virtual_gib": g["free_virtual_gib"], "free_physical_gib": g["free_physical_gib"], "gate_version": launch_gate.GATE_VERSION,
            "peak_gib": g["peak_gib"], "peak_source": g["peak_source"], "others": g["others"], "cpu_load": g["cpu_load"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    from . import games as _games
    ap.add_argument("--game", default="open_quartz", choices=tuple(_games.GAMES))
    ap.add_argument("--root", default=None, help="default per game; Cube 2 must be under the blind wall folders")
    ap.add_argument("--groups", default=None, help="comma list, default the six measured groups")
    ap.add_argument("--k", type=int, default=6)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--launch-seed", type=int, default=None, help="default 3881309 (Open Quartz) or 10 x first group + 9")
    ap.add_argument("--tcp-lo", type=int, default=None)
    ap.add_argument("--tcp-hi", type=int, default=None)
    ap.add_argument("--udp", type=int, default=None)
    ap.add_argument("--display", type=int, default=None)
    ap.add_argument("--home", default=None)
    ap.add_argument("--tmp", default=DEFAULT_TMP)
    ap.add_argument("--v2set", default="", help="iteration override of v2 params, k=v,k=v (development only)")
    ap.add_argument("--supplementary", action="store_true", help="required for the random arm (added after the rules)")
    ap.add_argument("--coach", default=None, help="coach version: s2.8 (the frozen coach), s2.9-shop (a game in "
                    "coach_shop.SHOP_GAMES) or the game's own coach_obj version (a game in coach_obj.OBJ_GAMES); default "
                    "the declared version, else s2.8")
    ap.add_argument("--v3set", default="", help="iteration override of v3 params, k=v,k=v (development only)")
    a = ap.parse_args(argv)
    from . import games as G
    GAME = a.game
    spec = G.GAMES[GAME]
    from .restart import config_from_spec as _restart_cfg
    _restart_cfg(spec)                    # validate the restart config before any launch (raises RestartError)
    guard_groups(a.groups, a.v2set, a.v3set, GAME)
    if a.arm == "random" and not a.supplementary:
        raise SystemExit("the random arm is supplementary (added after the rules): pass --supplementary")
    if GAME != "open_quartz":
        if not (a.arm in ("coach", "random") or a.arm.endswith("_v3")):
            raise SystemExit(f"{GAME}: only the coach and the _v3 arms (and the supplementary random arm) are configured for this game")
        if a.v2set:
            raise SystemExit("--v2set is for Open Quartz only")
    a.root = a.root if a.root is not None else str(spec["root"])
    if spec["blind"] and not G.is_blind_root(a.root):
        raise SystemExit(f"{GAME} is behind the blind wall: --root must be under {[str(b) for b in G.BLIND_ROOTS]}")
    groups = [int(x) for x in a.groups.split(",")] if a.groups else list(spec["dev"][:6] if GAME != "open_quartz" else GROUPS)
    if a.launch_seed is None:
        a.launch_seed = G.default_launch_seed(GAME, groups)
    lane_spec = {**spec["lane"]}
    if GAME == "open_quartz":
        lane_spec = {"USERDIR": a.home if a.home is not None else DEFAULT_LANE["USERDIR"],
                     "PORT_BLOCK": (a.tcp_lo if a.tcp_lo is not None else DEFAULT_LANE["PORT_BLOCK"][0],
                                    a.tcp_hi if a.tcp_hi is not None else DEFAULT_LANE["PORT_BLOCK"][1]),
                     "GAME_UDP_PORT": a.udp if a.udp is not None else DEFAULT_LANE["GAME_UDP_PORT"],
                     "XVFB_DISPLAY": a.display if a.display is not None else DEFAULT_LANE["XVFB_DISPLAY"]}
    else:
        if (a.tcp_lo is not None or a.tcp_hi is not None) and "PORT_BLOCK" in lane_spec:
            lane_spec["PORT_BLOCK"] = (a.tcp_lo if a.tcp_lo is not None else lane_spec["PORT_BLOCK"][0],
                                       a.tcp_hi if a.tcp_hi is not None else lane_spec["PORT_BLOCK"][1])
        if a.display is not None and "XVFB_DISPLAY" in lane_spec:
            lane_spec["XVFB_DISPLAY"] = a.display
    blind = bool(spec["blind"])
    if GAME != "open_quartz" and a.tmp == DEFAULT_TMP:
        a.tmp = DEFAULT_TMP + "-games"      # own scratch folder, never the Open Quartz runs' one
    os.makedirs(a.tmp, exist_ok=True)
    os.environ["TMP"] = os.environ["TEMP"] = a.tmp
    for k in list(os.environ):
        if k.startswith("UFA_BUG") or k == "UFA_ADAPTER_FIXES":
            del os.environ[k]
    lane = lane_spec

    # Take the shared gate slot BEFORE the heavy imports (H490 follow up, 2026-11-26 13:20): a waiting run.py then holds about 15 MB
    # instead of about 380 MB, so waiters no longer eat the memory they wait for. The slot is held to process exit and the later call in
    # fresh() reuses it (acquire is idempotent). Scheduling only, nothing a unit plays changes.
    _out0 = Path(a.root) / a.arm
    _out0.mkdir(parents=True, exist_ok=True)

    def _early_log(m):
        s = time.strftime("%H:%M:%S ") + m
        print(s, flush=True)
        with open(_out0 / "run.log", "a", encoding="utf-8") as f:
            f.write(s + "\n")

    wait_memory_floor(_early_log, game=GAME)

    from oq_trial import frozen_coach, trialrun
    from oq_trial.arms_base import PassHarness
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from ufa.r1f.actionlog import RecordingEnv
    from ufa.r1f.episode_f import EpisodeCrashed, play_episode
    from ufa.r1f.pidkill import identity, kill_checked
    from ufa.registry import load_adapter_class

    from . import arms as core_arms
    from .config import param_hash
    from .config_v2 import param_hash_v2
    from .config_v3 import param_hash_v3

    G.register_plan(GAME)
    # Clean build check at launch (H496): every served file or tree must be the game's clean pin and none may be on its refusal list.
    # Before this, the pins in PLAN_ENTRIES were checked only by the r1f drivers, never by run.py.
    from ufa.r1f.launch_f import build_hashes as _build_hashes, build_problem as _build_problem
    _builds = _build_hashes(GAME)
    _why = _build_problem(GAME, _builds)
    if _why:
        raise SystemExit(f"refused, not the clean build: {_why}")
    trialrun.LANE.clear()
    trialrun.LANE.update(lane)
    from .config_games import ALL_CONFIGS_V3
    CoreMeter = _build_meter(ALL_CONFIGS_V3[GAME].units_per_m, float(getattr(ALL_CONFIGS_V3[GAME], "vel_scale", 1.0)),
                             log_look=hasattr(ALL_CONFIGS_V3[GAME], "own_ff_gain_yaw"))      # only games added on GameConfigV3V or later: every earlier log stays byte identical

    out = Path(a.root) / a.arm
    out.mkdir(parents=True, exist_ok=True)
    logf = open(out / "run.log", "a", encoding="utf-8")

    def log(m):
        s = time.strftime("%H:%M:%S ") + m
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()

    jl = out / "episodes.jsonl"
    done = set()
    if jl.exists():
        for ln in jl.read_text(encoding="utf-8").splitlines():
            r = json.loads(ln)
            done.add((r["group"], r["episode"]))
    todo = [(g, k) for g in groups for k in range(a.k) if (g, k) not in done]
    log(f"arm {a.arm}: {len(done)} done, {len(todo)} to do")
    arm_rec = {"arm": a.arm, "launches": [], "lane": lane, "contract": "1.4", "build_hashes": _builds, "build_check": "clean (H496)",
               "frozen_coach": frozen_coach.hashes(),
               "param_hash": param_hash(), "param_hash_v2": param_hash_v2(), "param_hash_v3": param_hash_v3(),
               "reflex_version": a.arm.rsplit("_", 1)[-1] if a.arm.endswith(("_v1", "_v2", "_v3")) else "v1", "code_hashes": code_hashes(), "started": time.strftime("%F %T"),
               "obsguard": "not used", "mem_floor_gib": "launch gate (H481, H482)", "relaunches": 0, "launch_seed": a.launch_seed, "tmp": a.tmp}
    from . import render
    arm_rec["render"] = render.install(render.mode_for(spec))       # browser games only: swiftshader (default, the adapter's own flags) or gpu (H487)
    log(f"render {arm_rec['render']}")
    if (out / "arm.json").exists():
        old = json.loads((out / "arm.json").read_text(encoding="utf-8"))
        arm_rec["launches"] = old.get("launches", [])
        arm_rec["relaunches"] = old.get("relaunches", 0)
        arm_rec["started"] = old.get("started", arm_rec["started"])
    if GAME != "open_quartz":
        from .config_games import param_hash_v3_games
        arm_rec.update(game=GAME, param_hash_v3_games=param_hash_v3_games(), groups=groups, blind_wall=blind,
                       disclosure=spec["disclosure"])
        from .config_games import game_param_hash
        _gh = game_param_hash(GAME)
        if _gh is not None:
            arm_rec[_gh[0]] = _gh[1]            # param_hash_dust, param_hash_cube, param_hash_wop, param_hash_red_eclipse: the game's own frozen block
        if spec["disclosure"]:
            log("NOTE: " + spec["disclosure"])
        if _restart_cfg(spec) is not None:
            arm_rec["restart"] = {"config": spec["restart"] if spec["restart"] is not True else "default"}
            log("NOTE: in-episode restart is ON for this game (one life); restart steps are flagged and excluded")
    if a.arm == "random":
        arm_rec["supplementary"] = "added after the rule, 2026-11-26"
    from . import coach_shop, coach_versions
    arm_rec["coach_version"] = coach_versions.select(GAME, a.coach)
    if GAME in coach_shop.SHOP_GAMES:
        log(f"coach version {arm_rec['coach_version']} (shop declared for {GAME})")
    elif coach_versions.declared(GAME):
        log(f"coach version {arm_rec['coach_version']} (objective skill declared for {GAME})")
    arm = core_arms.make_arm(a.arm, a.launch_seed, GAME)
    arm.launch_seed = a.launch_seed
    if a.v2set:
        import dataclasses as _dc
        from .config_v2 import PARAMS_V2
        assert arm.reflex_version == "v2", "--v2set needs a _v2 arm"
        arm.reflex_params = _dc.replace(PARAMS_V2, **{k: float(v) for k, v in (x.split("=") for x in a.v2set.split(","))})
        arm_rec["v2set"] = a.v2set
        arm_rec["param_hash_v2_run"] = param_hash_v2(arm.reflex_params)
    if a.v3set:
        import dataclasses as _dc
        from .config_v3 import PARAMS_V3
        assert arm.reflex_version == "v3", "--v3set needs a _v3 arm"
        arm.reflex_params = _dc.replace(PARAMS_V3, **{k: float(v) for k, v in (x.split("=") for x in a.v3set.split(","))})
        arm_rec["v3set"] = a.v3set
        arm_rec["param_hash_v3_run"] = param_hash_v3(arm.reflex_params)

    def save():
        (out / "arm.json").write_text(json.dumps(arm_rec, indent=1, default=str), encoding="utf-8")

    st = {"env": None, "lrec": None, "ident": None, "meter": None, "hostpids": []}

    def kill_own():
        if st["ident"]:
            kill_checked(st["ident"])

    def close():
        if st["env"] is not None:
            try:
                L.close_launch(st["env"], st["lrec"])
            except Exception as e:                                      # noqa: BLE001
                log(f"close error {e!r}")
            st["env"] = None

    def fresh():
        close()
        mem = wait_memory_floor(log, game=GAME)
        adapter = load_adapter_class(P.GAMES[GAME]["adapter_module"])()
        if GAME == "open_quartz":
            res = trialrun.apply_lane(adapter)
        else:
            from oq_trial import isolation
            isolation.VALUES[(GAME, "core")] = dict(lane)
            res = isolation.apply(GAME, "core", adapter)
        log(f"launch with {res}; memory {mem}")
        t0 = time.time()
        env, lrec = L.make_env(GAME, arm.aim_version, a.launch_seed, out, adapter=adapter)
        st.update(env=env, lrec=lrec)
        pid = trialrun.linux_pid(env)
        st["ident"] = identity(pid) if pid else None
        if GAME != "open_quartz":
            from oq_trial.gamerun import host_pids
            st["hostpids"] = host_pids(env)
        arm.bind(env, env.capabilities())
        arm_rec["launches"].append({"n": lrec["n"], "at": time.strftime("%F %T"), "memory": mem,
                                    "adapter_resources": res, "launch_s": round(time.time() - t0, 1),
                                    "linux_pid_identity": st["ident"], **({"host_pids": st["hostpids"]} if GAME != "open_quartz" else {}),
                                    "contract": lrec.get("contract"),
                                    "server_log": lrec.get("server_log")})
        save()
        from .restart import RestartEnv, config_from_spec
        rcfg = config_from_spec(spec)         # None unless the game's games.py entry says restart (one life games only)
        meter = CoreMeter(RecordingEnv(env if rcfg is None else RestartEnv(env, rcfg)))
        meter.arm = arm
        st["meter"] = meter

    rc = 0
    try:
        for g, k in todo:
            seed = P.episode_seed(g, k)
            for attempt in range(3):
                if st["env"] is None:
                    fresh()
                sp = out / "streams" / f"{a.arm}_g{g}_e{k}.a{attempt}.jsonl.gz"
                ap_ = out / "actions" / f"{a.arm}_g{g}_e{k}.a{attempt}.jsonl"
                try:
                    r = play_episode(st["meter"], arm, PassHarness(arm), GAME, f"corereflex:{a.arm}", g, k, seed,
                                     a.steps, sp, ap_, "exploration", kill_own_game=kill_own,
                                     meta_extra={"launch_seed": a.launch_seed, "attempt": attempt})
                except EpisodeCrashed as e:
                    log(f"g{g} e{k} attempt {attempt} crashed: {e}")
                    kill_own()
                    close()
                    arm_rec["relaunches"] += 1
                    save()
                    continue
                r.update(st["meter"].extra())
                r["arm"] = a.arm
                r["coach_version"] = arm_rec["coach_version"]
                _sh = getattr(getattr(arm, "coach", None), "sh_log", None)
                if _sh is not None:
                    r["shop_log"] = list(_sh)
                    _sh.clear()
                _ob = getattr(getattr(arm, "coach", None), "ob_log", None)
                if _ob is not None:
                    r["obj_log"] = list(_ob)
                    _ob.clear()
                    r["obj_counts"] = {**arm.coach.ob_counts, **arm.coach.skill.counts()}
                if GAME != "open_quartz":
                    r["game"] = GAME
                    if spec["disclosure"]:
                        r["visible_hits_rule"] = "h446_item3_fallback"
                st["meter"].flush(out / "core" / f"{a.arm}_g{g}_e{k}.jsonl.gz")
                with open(jl, "a", encoding="utf-8") as f:
                    f.write(json.dumps(r, default=str) + "\n")
                try:
                    launch_gate = shared_gate()
                    launch_gate.report_speed(GAME, int(r.get("steps") or 0), float(r.get("wall_s") or 0), log)
                except Exception as e:                                  # noqa: BLE001 (the speed ledger never stops a unit)
                    log(f"gate speed report failed {e!r}")
                if blind:      # blind wall: no hit, kill, death or damage number reaches any console or log line
                    log(f"g{g} e{k}: steps {r.get('steps')} wall {r['wall_s']}s (blind wall, counts in episodes.jsonl only)")
                else:
                    log(f"g{g} e{k}: visible_hits {r['visible_hits']} hits {r['hits']} kills {r['kills']} "
                        f"deaths {r['deaths']} wall {r['wall_s']}s")
                break
            else:
                log(f"g{g} e{k}: gave up after 3 attempts")
                rc = 2
                break
    finally:
        close()
        arm_rec["ended"] = time.strftime("%F %T")
        save()
        if st["ident"]:
            log(f"leftover game check: {kill_checked(st['ident'])}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
