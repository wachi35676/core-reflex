"""Run one arm of the exploration trial on any of the three games. One launch, then the episodes (resumable by
episode). Same behaviour as trialrun.py (which stays untouched for Open Quartz). Visible hits use R-1f's own code
unchanged (episode_f.classify_hits with reward_f.is_visible), so on dust_corridor (hits carry no target id) a hit is
visible when the perceivable list before the step is not empty (H446 item 3 fallback)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from pathlib import Path

GIB = 1 << 30
ARMS = ("reflex_s1", "reflex_s2", "coach", "split_s1", "split_s2", "mix025_s1", "mix025_s2", "mix050_s1",
        "mix050_s2", "mix075_s1", "mix075_s2")


def sha256_file(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def make_arm(name: str, ckpts: dict, launch_seed: int):
    from . import arms_base as A
    from . import arms_mix as M
    if name == "coach":
        return A.CoachArm()
    kind, _, s = name.rpartition("_s")
    if kind == "" or not s.isdigit():
        raise ValueError(name)
    seed_net = 4400 + int(s)
    if seed_net not in ckpts or ckpts[seed_net] is None:
        raise SystemExit(f"arm {name} needs --ckpt{seed_net}")
    ck = str(ckpts[seed_net])
    if kind == "reflex":
        return A.ReflexArm(seed_net, ck)
    if kind == "split":
        return M.SplitArm(seed_net, ck, launch_seed)
    if kind.startswith("mix") and kind[3:].isdigit():
        return M.ProbMixArm(seed_net, ck, int(kind[3:]) / 100.0, launch_seed)
    raise ValueError(name)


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


def host_pids(env):
    """Windows side processes of the adapter's ProcessGroup (dust_corridor: node), for the leftover report."""
    inner = getattr(getattr(env, "layer", None), "inner", None)
    pg = getattr(inner, "_procs", None)
    out = []
    for e in getattr(pg, "_entries", []) or []:
        for key in ("pid", "win_pid"):
            if e.get(key):
                out.append(int(e[key]))
    return out


def run_arm(game, arm_name, ckpts, groups, launch_seed, root, k=range(6), steps=1000, before_episode=None) -> Path:
    for key in list(os.environ):
        if key.startswith("UFA_BUG") or key == "UFA_ADAPTER_FIXES":
            del os.environ[key]
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from ufa.r1f.actionlog import RecordingEnv
    from ufa.r1f.episode_f import EpisodeCrashed, play_episode
    from ufa.r1f.pidkill import identity, kill_checked
    from ufa.registry import load_adapter_class
    from . import frozen_coach, isolation
    from .arms_base import PassHarness
    from .meter import MeterEnv

    ckpts = {int(a): (None if b is None else Path(b)) for a, b in (ckpts or {}).items()}
    out = Path(root) / arm_name
    out.mkdir(parents=True, exist_ok=True)
    logf = open(out / "run.log", "a", encoding="utf-8")

    def log(m):
        s = time.strftime("%H:%M:%S ") + m
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()

    k = list(k)
    jl = out / "episodes.jsonl"
    done = set()
    if jl.exists():
        for ln in jl.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                r = json.loads(ln)
                done.add((r["group"], r["episode"]))
    todo = [(g, kk) for g in groups for kk in k if (g, kk) not in done]
    log(f"{game} arm {arm_name}: {len(done)} done, {len(todo)} to do")
    arm_rec = {"game": game, "arm": arm_name, "launches": [], "frozen_coach": frozen_coach.hashes(),
               "ckpts": {str(a): {"path": str(b), "sha256": sha256_file(b)} for a, b in ckpts.items() if b},
               "groups": list(groups), "launch_seed": launch_seed, "steps": steps,
               "started": time.strftime("%F %T"), "relaunches": 0,
               "visible_hits_rule": "R-1f episode_f.classify_hits with reward_f.is_visible, unchanged"}
    if (out / "arm.json").exists():
        old = json.loads((out / "arm.json").read_text(encoding="utf-8"))
        arm_rec["launches"] = old.get("launches", [])
        arm_rec["relaunches"] = old.get("relaunches", 0)
        arm_rec["started"] = old.get("started", arm_rec["started"])
    arm = make_arm(arm_name, ckpts, launch_seed)
    arm.launch_seed = launch_seed

    def save():
        (out / "arm.json").write_text(json.dumps(arm_rec, indent=1, default=str), encoding="utf-8")

    st = {"env": None, "lrec": None, "ident": None, "meter": None, "hostpids": []}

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
        adapter = load_adapter_class(P.GAMES[game]["adapter_module"])()
        res = isolation.apply(game, "trial", adapter)
        log(f"launch with {res}; memory {mem}")
        t0 = time.time()
        env, lrec = L.make_env(game, arm.aim_version, launch_seed, out, adapter=adapter)
        st.update(env=env, lrec=lrec)
        pid = linux_pid(env)
        st["ident"] = identity(pid) if pid else None
        st["hostpids"] = host_pids(env)
        caps = env.capabilities()
        arm.bind(env, caps)
        arm_rec["launches"].append({"n": lrec["n"], "at": time.strftime("%F %T"), "memory": mem,
                                    "adapter_resources": res, "launch_s": round(time.time() - t0, 1),
                                    "linux_pid_identity": st["ident"], "host_pids": st["hostpids"],
                                    "contract": lrec.get("contract"), "server_log": lrec.get("server_log"),
                                    "home_dir": lrec.get("home_dir")})
        save()
        meter = MeterEnv(RecordingEnv(env))
        meter.arm = arm
        st["meter"] = meter

    rc = 0
    try:
        for g, kk in todo:
            if before_episode is not None:
                before_episode(g, kk)
            seed = P.episode_seed(g, kk)
            for attempt in range(3):
                if st["env"] is None:
                    fresh()
                sp = out / "streams" / f"{arm_name}_g{g}_e{kk}.a{attempt}.jsonl.gz"
                ap_ = out / "actions" / f"{arm_name}_g{g}_e{kk}.a{attempt}.jsonl"
                try:
                    r = play_episode(st["meter"], arm, PassHarness(arm), game, f"trial:{arm_name}", g, kk, seed, steps,
                                     sp, ap_, "exploration", kill_own_game=lambda: kill_checked(st["ident"]),
                                     meta_extra={"launch_seed": launch_seed, "attempt": attempt})
                except EpisodeCrashed as e:
                    log(f"g{g} e{kk} attempt {attempt} crashed: {e}")
                    if st["ident"]:
                        kill_checked(st["ident"])
                    close()
                    arm_rec["relaunches"] += 1
                    save()
                    continue
                r.update(st["meter"].extra())
                r["arm"] = arm_name
                r["game"] = game
                with open(jl, "a", encoding="utf-8") as f:
                    f.write(json.dumps(r, default=str) + "\n")
                log(f"g{g} e{kk}: visible_hits {r.get('visible_hits')} hits {r.get('hits')} kills {r.get('kills')} "
                    f"deaths {r.get('deaths')} null_target_hits {r.get('null_target_hits')} wall {r.get('wall_s')}s")
                break
            else:
                log(f"g{g} e{kk}: gave up after 3 attempts")
                rc = 2
                break
    finally:
        close()
        arm_rec["ended"] = time.strftime("%F %T")
        save()
        if st["ident"]:
            log(f"leftover game check: {kill_checked(st['ident'])}")
    if rc:
        raise SystemExit(rc)
    return jl


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--groups", required=True, help="comma list")
    ap.add_argument("--launch-seed", type=int, required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--ckpt4401", default=None)
    ap.add_argument("--ckpt4402", default=None)
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--k", type=int, default=6)
    ap.add_argument("--throttle-log", default=None, help="pause between episodes while R-1f runs slow; off when absent")
    a = ap.parse_args(argv)
    before = None
    if a.throttle_log:
        from .throttle import make_throttle
        before = make_throttle(a.throttle_log)
    groups = [int(x) for x in a.groups.split(",")]
    run_arm(a.game, a.arm, {4401: a.ckpt4401, 4402: a.ckpt4402}, groups, a.launch_seed, a.root,
            k=range(a.k), steps=a.steps, before_episode=before)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
