"""New arms, registered by name. Every name ends in _v3 (the frozen reflex_v3 and its game config are what each one mixes).

Controls ("one" style: is a mix's gain only extra undirected action mass?):
  noisefix025/050/075_v3      the frozen FixedArm coin, but a uniform random actor owns the view and trigger group on the reflex's coin side
  noisefixall025/050/075_v3   the same coin gives the WHOLE action to the random actor
  noisehandover_v3            the frozen handover arbitration, but the random actor gets full control during a handover
The random actor is ufa.random_body_1_4.RandomBody14, the body of the supplementary random arm.
"""
from __future__ import annotations

from typing import Any, Callable

from core_reflex import arms as A

REGISTRY: dict[str, Callable[[int, str], Any]] = {}


def register(name: str):
    def deco(fn):
        REGISTRY[name] = fn
        return fn
    return deco


class RandomReflex:
    """Stands where the reflex stands in a mix arm, and plays the uniform random actor."""

    def __init__(self, cfg, caps, params=None) -> None:
        from ufa.random_body_1_4 import RandomBody14
        self.cfg = cfg
        self.body = RandomBody14(caps, 0)
        self.info: dict = {}
        self.own_now_move = self.own_now_view = False

    def reset(self, seed: int) -> None:
        self.body.reset(int(seed) + 7919)
        self.info = {}

    def dead_step(self) -> None:
        pass

    def step(self, obs, owns: bool = True):
        self.info = {"mode": "noise"}
        return self.body(obs)


def _noise(arm, name):
    arm = A.with_version(arm, "v3")
    arm.reflex_cls = RandomReflex
    arm.name = name
    return arm


class NoiseFixedArm(A.FixedArm):
    """FixedArm whose view only side copies every view and trigger field of the random actor (it may turn by turn/pitch, not look)."""

    def step(self, obs):
        if A.is_dead(obs):
            return self._dead(obs)
        self.counters["steps"] += 1
        coin = self.coin.random()
        self.counters["coin_draws"] += 1
        c = self.coach.act(obs)
        coach_wins = coin < self.w
        r = self.reflex.step(obs, owns=(not coach_wins and self.whole))
        if coach_wins:
            self.counters["coach_owned"] += 1
            out, owner = c, "coach"
        else:
            self.counters["reflex_owned"] += 1
            out = r if self.whole else c.replace(turn=r.turn, pitch=r.pitch, aim=r.aim, look=r.look, fire=r.fire)
            owner = "noise"
        self.info = {"owner": owner, "coin": round(coin, 4), "rule": (getattr(self.coach, "last_trace", None) or {}).get("rule")}
        return out


for _w in (25, 50, 75):
    for _whole in (False, True):
        _n = f"noise{'fixall' if _whole else 'fix'}{_w:03d}_v3"

        def _mk(launch_seed, game, _w=_w, _whole=_whole, _n=_n):
            arm = _noise(NoiseFixedArm(_w / 100.0, _whole, game), _n)
            arm.launch_seed = launch_seed
            return arm
        REGISTRY[_n] = _mk


@register("noisehandover_v3")
def _noisehandover(launch_seed, game):
    arm = _noise(A.HandoverArm(game), "noisehandover_v3")
    arm.launch_seed = launch_seed
    return arm


def install() -> None:
    """Make core_reflex.arms.make_arm know the registered names (in memory only; the frozen file is not edited)."""
    if getattr(A.make_arm, "_mixlab", False):
        return
    orig = A.make_arm

    def make_arm(name, launch_seed=A.LAUNCH_SEED, game="open_quartz"):
        if name in REGISTRY:
            return REGISTRY[name](launch_seed, game)
        return orig(name, launch_seed, game)
    make_arm._mixlab = True
    A.make_arm = make_arm
