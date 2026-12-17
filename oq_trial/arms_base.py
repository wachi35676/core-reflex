"""The arm interface of the Open Quartz trial (exploration 2026-11-25). Keep EXACTLY: the mix arms are written
against it. ``arm.launch_seed`` (default 3881309) is set by the runner before ``bind``."""
from __future__ import annotations

from typing import Any, Mapping

from .frozen_coach import make_coach  # noqa: F401  re-export

LAUNCH_SEED = 3881309


def make_reflex_body(caps: Mapping[str, Any], seed_net: int, ckpt: Any, launch_seed: int):
    """The R-1f path: the trained network body, greedy, named e_s<k>."""
    from ufa.r1f import bodies_f
    return bodies_f.make_body(f"e_s{int(seed_net) - 4400}", "net", caps, launch_seed, ckpt=ckpt, greedy=True)


class TrialArm:
    name: str = "arm"
    aim_version: str = "1.0"

    def __init__(self) -> None:
        self.info: dict[str, Any] = {}
        self.counters: dict[str, Any] = {}
        self.launch_seed = LAUNCH_SEED

    def bind(self, env: Any, caps: Mapping[str, Any]) -> None:
        raise NotImplementedError

    def reset(self, seed: int) -> None:
        raise NotImplementedError

    def dead_step(self) -> None:
        raise NotImplementedError

    def step(self, obs: Mapping[str, Any]):
        raise NotImplementedError


class PassHarness:
    """Wraps one TrialArm. The arm does its own movement, so this harness only passes through."""

    def __init__(self, arm: TrialArm) -> None:
        self.arm = arm

    def reset(self, seed: int) -> None:
        pass

    @property
    def counters(self) -> dict[str, Any]:
        return self.arm.counters

    @property
    def last(self) -> dict[str, Any]:
        return self.arm.info

    def act(self, obs: Mapping[str, Any], arm: Any):
        return arm.step(obs)


class ReflexArm(TrialArm):
    aim_version = "1.0"

    def __init__(self, seed_net: int, ckpt: Any) -> None:
        super().__init__()
        self.seed_net, self.ckpt = int(seed_net), ckpt
        self.name = f"reflex_s{self.seed_net - 4400}"
        self.body = None
        self.harness = None

    def bind(self, env: Any, caps: Mapping[str, Any]) -> None:
        from ufa.r1f.harness import Harness
        self.env = env
        self.body = make_reflex_body(caps, self.seed_net, self.ckpt, self.launch_seed)
        self.harness = Harness(self.launch_seed)

    def reset(self, seed: int) -> None:
        self.body.reset(seed)
        self.harness.reset(seed)

    def dead_step(self) -> None:
        self.body.dead_step()

    def step(self, obs: Mapping[str, Any]):
        a = self.harness.act(obs, self.body)
        self.info = {**self.body.info, "owner": "net", "h": dict(self.harness.last)}
        self.counters = dict(self.harness.counters)
        return a


class CoachArm(TrialArm):
    name = "coach"
    aim_version = "1.0"

    def __init__(self) -> None:
        super().__init__()
        self.coach = None

    def bind(self, env: Any, caps: Mapping[str, Any]) -> None:
        self.env = env
        self.coach = make_coach(caps, self.launch_seed)

    def reset(self, seed: int) -> None:
        self.coach.reset(seed)

    def dead_step(self) -> None:
        pass

    def step(self, obs: Mapping[str, Any]):
        a = self.coach.act(obs)
        self.info = {"owner": "coach"}
        return a
