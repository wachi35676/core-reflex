"""Mix arms for the Open Quartz exploration trial.

Reading of "probability mix on the shared action parts": the view (look) and the trigger (fire) are the
parts both halves produce. The group {look, fire, and the aim/turn/pitch fields that go with the view} is taken
WHOLE from one half, never field by field, because ``look`` may not be set together with ``turn`` or ``pitch``
(contract: Action.__post_init__). The reflex network has no learned movement of its own (its trained movement
was a random wander), so movement, jump, crouch, reload, use and weapon keys are ALWAYS the coach's.
Both halves are called on every alive step (the coach every step, dead or alive), so each keeps its own memory
right whoever owns the action.

  SplitArm      the network owns view and trigger exactly on alive steps where a target is present
  ProbMixArm    a coin per step (drawn on every step, dead or alive) gives the coach the whole action with
                probability w, else the network owns view and trigger
"""
from __future__ import annotations

import random

try:
    from .arms_base import TrialArm, make_coach, make_reflex_body
except ImportError:                                   # pragma: no cover
    try:
        from oq_trial.arms_base import TrialArm, make_coach, make_reflex_body
    except ImportError:
        TrialArm = None                               # type: ignore

        def make_coach(caps, seed):                   # type: ignore
            raise RuntimeError("arms_base not importable")

        def make_reflex_body(caps, seed_net, ckpt, launch_seed):  # type: ignore
            raise RuntimeError("arms_base not importable")

if TrialArm is None:                                  # compatible fallback base
    class TrialArm:                                   # type: ignore
        name = "arm"
        aim_version = "1.0"

        def __init__(self):
            self.info = {}
            self.counters = {}

        def bind(self, env, caps): ...
        def reset(self, seed): ...
        def dead_step(self): ...
        def step(self, obs): ...

CKPTS = {
    4401: r"D:\fps-slr\reflex-r1f\lane1\train\open_quartz.rung04.pt",
    4402: r"D:\fps-slr\reflex-r1f\lane2\train\open_quartz.rung04.pt",
}


def _net_group(c, n):
    """The network's whole view and trigger group on top of the coach's other fields."""
    return c.replace(turn=0, pitch=0, aim=0, look=n.look, fire=n.fire)


class _MixBase(TrialArm):
    aim_version = "1.0"

    def __init__(self, seed_net: int, ckpt: str, launch_seed: int = 3881309):
        self.seed_net, self.ckpt, self.launch_seed = int(seed_net), ckpt, int(launch_seed)
        self.env = None
        self.coach = None
        self.body = None
        self.info = {}
        self._prev_alive = False
        self.counters = self._fresh_counters()

    def _fresh_counters(self) -> dict:
        return {"steps": 0, "dead_steps": 0, "net_owned": 0, "coach_owned": 0,
                "coach_aim_overridden": 0, "coach_fire_overridden": 0}

    def bind(self, env, caps) -> None:
        self.env = env
        self.coach = make_coach(caps, self.launch_seed)
        self.body = make_reflex_body(caps, self.seed_net, self.ckpt, self.launch_seed)
        self._prev_alive = False

    def reset(self, seed: int) -> None:
        self.coach.reset(seed)
        self.body.reset(seed)
        self._prev_alive = False
        self.info = {}

    def dead_step(self) -> None:
        self.body.dead_step()

    def _correct_fired_last(self) -> None:
        la = getattr(self.env, "last_applied", None)
        if self._prev_alive and la is not None:
            self.body.view.fired_last = bool(la.fire)

    def _count_net(self, c) -> None:
        self.counters["net_owned"] += 1
        if c.aim == 1:
            self.counters["coach_aim_overridden"] += 1
        if c.fire == 1:
            self.counters["coach_fire_overridden"] += 1

    def _dead(self, c):
        self.counters["dead_steps"] += 1
        self._prev_alive = False
        self.info = {"owner": "coach_dead", "coach_aim": c.aim}
        return c


class SplitArm(_MixBase):
    def __init__(self, seed_net: int, ckpt: str, launch_seed: int = 3881309):
        super().__init__(seed_net, ckpt, launch_seed)
        self.name = f"split_s{int(seed_net) - 4400}"

    def step(self, obs):
        self.counters["steps"] += 1
        c = self.coach.act(obs)
        if (obs.get("self") or {}).get("alive") is False:
            return self._dead(c)
        self._correct_fired_last()
        n = self.body(obs)
        self._prev_alive = True
        if self.body.view.target_present(obs):
            self._count_net(c)
            self.info = {"owner": "net", "coach_aim": c.aim, "net_fire": n.fire}
            return _net_group(c, n)
        self.counters["coach_owned"] += 1
        self.info = {"owner": "coach", "coach_aim": c.aim, "net_fire": n.fire}
        return c


class ProbMixArm(_MixBase):
    def __init__(self, seed_net: int, ckpt: str, w: float, launch_seed: int = 3881309):
        super().__init__(seed_net, ckpt, launch_seed)
        self.w = float(w)
        self.name = f"mix{int(round(self.w * 100)):03d}_s{int(seed_net) - 4400}"
        self.coin = random.Random("oq-trial-coin-0")

    def _fresh_counters(self) -> dict:
        d = super()._fresh_counters()
        d["coin_draws"] = 0
        return d

    def reset(self, seed: int) -> None:
        super().reset(seed)
        self.coin = random.Random(f"oq-trial-coin-{seed}")

    def step(self, obs):
        self.counters["steps"] += 1
        coin = self.coin.random()                      # exactly one draw per step, dead or alive
        self.counters["coin_draws"] += 1
        c = self.coach.act(obs)
        if (obs.get("self") or {}).get("alive") is False:
            return self._dead(c)
        self._correct_fired_last()
        n = self.body(obs)
        self._prev_alive = True
        if coin < self.w:
            self.counters["coach_owned"] += 1
            self.info = {"owner": "coach", "coach_aim": c.aim, "net_fire": n.fire, "coin": coin}
            return c
        self._count_net(c)
        self.info = {"owner": "net", "coach_aim": c.aim, "net_fire": n.fire, "coin": coin}
        return _net_group(c, n)


def make_arm(name: str, launch_seed: int = 3881309):
    kind, _, s = name.rpartition("_s")
    seed_net = 4400 + int(s)
    if seed_net not in CKPTS:
        raise ValueError(name)
    ckpt = CKPTS[seed_net]
    if kind == "split":
        return SplitArm(seed_net, ckpt, launch_seed)
    if kind.startswith("mix") and kind[3:].isdigit():
        return ProbMixArm(seed_net, ckpt, int(kind[3:]) / 100.0, launch_seed)
    raise ValueError(name)
