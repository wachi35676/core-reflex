"""Supplementary arm `random` (added after the rules, 2026-11-26): a uniform random actor over the contract 1.4 actions,
fire included, built from ufa.random_body_1_4.RandomBody14 and seeded from the episode seed on every reset. It passes
through layer 1.1 and the contract like every other arm (the runner and the env do that, not the arm)."""
from __future__ import annotations

from typing import Any, Mapping

from oq_trial.arms_base import TrialArm


class RandomArm(TrialArm):
    name = "random"
    aim_version = "1.0"
    supplementary = "added after the rule, 2026-11-26"

    def __init__(self, game: str = "open_quartz") -> None:
        super().__init__()
        self.game = game
        self.body = None
        self.counters = {"steps": 0, "random_owned": 0}

    def bind(self, env: Any, caps: Mapping[str, Any]) -> None:
        from ufa.random_body_1_4 import RandomBody14
        self.env = env
        self.body = RandomBody14(caps, 0)
        self.counters = {"steps": 0, "random_owned": 0}

    def reset(self, seed: int) -> None:
        self.body.reset(int(seed))
        self.info = {}

    def dead_step(self) -> None:
        pass

    def step(self, obs: Mapping[str, Any]):
        self.counters["steps"] += 1
        self.counters["random_owned"] += 1
        self.info = {"owner": "random"}
        return self.body(obs)
