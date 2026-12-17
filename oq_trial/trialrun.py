"""Run one arm of the Open Quartz exploration trial. One launch, then the episodes (resumable by episode)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

LANE = {"USERDIR": "/tmp/oq-trial-home", "PORT_BLOCK": (44600, 44618), "GAME_UDP_PORT": 44619, "XVFB_DISPLAY": 391}
NETS = {1: Path(r"D:\fps-slr\reflex-r1f\lane1\train\open_quartz.rung04.pt"),
        2: Path(r"D:\fps-slr\reflex-r1f\lane2\train\open_quartz.rung04.pt")}
ROOT = Path(r"D:\fps-slr\oq-trial-2026-11-25")
GAME = "open_quartz"
GROUPS = list(range(388130, 388136))
LAUNCH_SEED = 3881309
GIB = 1 << 30


def sha256_file(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def make_arm(name: str, launch_seed: int):
    from . import arms_base as A
    if name in ("reflex_s1", "reflex_s2"):
        k = int(name[-1])
        return A.ReflexArm(4400 + k, NETS[k])
    if name == "coach":
        return A.CoachArm()
    from . import arms_mix  # the second worker's module
    return arms_mix.make_arm(name, launch_seed)


def apply_lane(adapter) -> dict:
    done = {}
    for cls in type(adapter).__mro__:
        mod = sys.modules.get(cls.__module__)
        if mod is None:
            continue
        for k, v in LANE.items():
            if hasattr(mod, k):
                setattr(mod, k, v)
                done[f"{cls.__module__}.{k}"] = v
    miss = [k for k in LANE if not any(x.endswith("." + k) for x in done)]
    if miss:
        raise SystemExit(f"adapter defines no {miss}")
    for cls in type(adapter).__mro__:
        mod = sys.modules.get(cls.__module__)
        for k, v in LANE.items():
            if mod is not None and hasattr(mod, k):
                assert getattr(mod, k) == v, (cls.__module__, k)
    return done


def wait_memory(log, limit_s=1800) -> dict:
    from ufa.reflex.machine import memory
    t0 = time.time()
    while True:
        v, p = memory()
        if v is not None and p is not None and p >= 10 * GIB and v >= 15 * GIB:
            return {"free_virtual_gib": round(v / GIB, 2), "free_physical_gib": round(p / GIB, 2)}
        log(f"memory low: virtual {v and round(v / GIB, 2)} physical {p and round(p / GIB, 2)}; waiting")
        if time.time() - t0 > limit_s:
            raise SystemExit("memory stayed low for 30 minutes; stopping")
        time.sleep(60)


def linux_pid(env):
    inner = getattr(getattr(env, "layer", None), "inner", None)
    ents = []
    for attr in ("_procs", "_game", "_server"):
        pg = getattr(inner, attr, None)
        ents += [e for e in getattr(pg, "_entries", []) if e.get("linux_pid")
                 and "xvfb" not in " ".join(map(str, e.get("argv") or [])).lower()]
    return int(ents[-1]["linux_pid"]) if ents else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--groups", default=None, help="comma list, default the six trial groups")
    ap.add_argument("--k", type=int, default=6)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--launch-seed", type=int, default=LAUNCH_SEED)
    a = ap.parse_args(argv)
    for k in list(os.environ):
        if k.startswith("UFA_BUG") or k == "UFA_ADAPTER_FIXES":
            del os.environ[k]
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from ufa.r1f.actionlog import RecordingEnv
    from ufa.r1f.episode_f import EpisodeCrashed, play_episode
    from ufa.r1f.pidkill import identity, kill_checked
    from ufa.registry import load_adapter_class
    from .arms_base import PassHarness
    from .meter import MeterEnv
    from . import frozen_coach

    out = Path(a.root) / a.arm
    out.mkdir(parents=True, exist_ok=True)
    logf = open(out / "run.log", "a", encoding="utf-8")

    def log(m):
        s = time.strftime("%H:%M:%S ") + m
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()

    groups = [int(x) for x in a.groups.split(",")] if a.groups else GROUPS
    jl = out / "episodes.jsonl"
    done = set()
    if jl.exists():
        for ln in jl.read_text(encoding="utf-8").splitlines():
            r = json.loads(ln)
            done.add((r["group"], r["episode"]))
    todo = [(g, k) for g in groups for k in range(a.k) if (g, k) not in done]
    log(f"arm {a.arm}: {len(done)} done, {len(todo)} to do")
    arm_rec = {"arm": a.arm, "launches": [], "lane": LANE, "frozen_coach": frozen_coach.hashes(),
               "nets": {str(k): sha256_file(v) for k, v in NETS.items()}, "started": time.strftime("%F %T"),
               "obsguard": "not used (GuardedEnv skipped)", "relaunches": 0}
    if (out / "arm.json").exists():
        old = json.loads((out / "arm.json").read_text(encoding="utf-8"))
        arm_rec["launches"] = old.get("launches", [])
        arm_rec["relaunches"] = old.get("relaunches", 0)
        arm_rec["started"] = old.get("started", arm_rec["started"])
    arm = make_arm(a.arm, a.launch_seed)
    arm.launch_seed = a.launch_seed

    def save():
        (out / "arm.json").write_text(json.dumps(arm_rec, indent=1, default=str), encoding="utf-8")

    st = {"env": None, "lrec": None, "ident": None, "meter": None}

    def close():
        if st["env"] is not None:
            try:
                L.close_launch(st["env"], st["lrec"])
            except Exception as e:                                      # noqa: BLE001
                log(f"close error {e!r}")
            st["env"] = None

    def fresh():
        close()
        mem = wait_memory(log)
        adapter = load_adapter_class(P.GAMES[GAME]["adapter_module"])()
        res = apply_lane(adapter)
        log(f"launch with {res}; memory {mem}")
        t0 = time.time()
        env, lrec = L.make_env(GAME, arm.aim_version, a.launch_seed, out, adapter=adapter)
        st.update(env=env, lrec=lrec)
        pid = linux_pid(env)
        st["ident"] = identity(pid) if pid else None
        caps = env.capabilities()
        arm.bind(env, caps)
        arm_rec["launches"].append({"n": lrec["n"], "at": time.strftime("%F %T"), "memory": mem,
                                    "adapter_resources": res, "launch_s": round(time.time() - t0, 1),
                                    "linux_pid_identity": st["ident"], "contract": lrec.get("contract"),
                                    "server_log": lrec.get("server_log")})
        save()
        meter = MeterEnv(RecordingEnv(env))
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
                    r = play_episode(st["meter"], arm, PassHarness(arm), GAME, f"oqtrial:{a.arm}", g, k, seed, a.steps,
                                     sp, ap_, "exploration", kill_own_game=lambda: kill_checked(st["ident"]),
                                     meta_extra={"launch_seed": a.launch_seed, "attempt": attempt})
                except EpisodeCrashed as e:
                    log(f"g{g} e{k} attempt {attempt} crashed: {e}")
                    kill_checked(st["ident"])
                    close()
                    arm_rec["relaunches"] += 1
                    save()
                    continue
                r.update(st["meter"].extra())
                r["arm"] = a.arm
                with open(jl, "a", encoding="utf-8") as f:
                    f.write(json.dumps(r, default=str) + "\n")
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
