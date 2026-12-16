"""Coach v6 (arm v4 work, 2026-12-10, decision D88). New file; coach_v5.py and everything frozen stay as they are.

Coach v6 = coach v5 with skill L only (the coach of coach5l_v3 and handover8_v3) plus one rule:

  G  GOAL RESUME. When the coach drops an intention because an enemy appeared (reason ``preempted_by_enemy``), the intention is kept
     aside. On the first later step of the same life on which the coach perceives no enemy and holds no intention, the kept intention
     is taken up again (its clock restarted), unless more than ``resume_max`` steps have passed. The coach's own status checks then
     decide as before whether it is still worth following (reached, blocked, timed out). Explore intentions are never kept (the coach
     does not drop them for an enemy).

Evidence and design: ARM-V4-DIAGNOSIS-2026-12-10.md, H5. With G off it changes no output. No rule reads a game id, a map, a weapon NAME,
a bug id, a gate, an oracle or a seed.
"""
from __future__ import annotations

from typing import Any

from . import coach_v5

COACH_V6 = "v6"
SKILLS_V6: tuple[str, ...] = ("L", "G")
RESUME_MAX = 200                       # steps; fixed before any run
_CLS: dict[type, type] = {}


def v6_class(base: type) -> type:
    if base in _CLS:
        return _CLS[base]

    class CoachV6(base):                                          # type: ignore[misc, valid-type]
        def v6_setup(self, on: bool = True) -> None:
            self.v6_on = bool(on)
            self.v6_kept = None
            self.v6_kept_t = None
            self.v6_resumed = 0
            self.v6_flag = None

        def _v4_episode(self) -> None:
            super()._v4_episode()
            self.v6_kept = None
            self.v6_kept_t = None
            self.v6_flag = None

        def _drop(self, reason: str) -> None:
            it = getattr(self, "intention", None)
            if (getattr(self, "v6_on", False) and reason == "preempted_by_enemy" and isinstance(it, dict)
                    and it.get("kind") != "explore"):
                self.v6_kept = dict(it)
                self.v6_kept_t = getattr(self, "t", 0)
            super()._drop(reason)

        def perceive(self, obs):
            r = super().perceive(obs)
            self.v6_flag = None
            if getattr(self, "v6_on", False):
                b = self.b
                if not b.get("alive"):
                    self.v6_kept = None
                elif (self.v6_kept is not None and b.get("enemy") is None and getattr(self, "intention", None) is None):
                    t = getattr(self, "t", 0)
                    if self.v6_kept_t is not None and t - self.v6_kept_t <= RESUME_MAX:
                        it = dict(self.v6_kept)
                        if "since" in it:
                            it["since"] = t
                        self.intention = it
                        self.v6_resumed += 1
                        self.v6_flag = "G"
                    self.v6_kept = None
            return r

    CoachV6.__name__ = CoachV6.__qualname__ = f"CoachV6_on_{base.__name__}"
    _CLS[base] = CoachV6
    return CoachV6


def upgrade(coach: Any, goal_resume: bool = True) -> Any:
    """coach v5 with skill L, then the v6 layer."""
    coach_v5.upgrade(coach, ("L",))
    coach.__class__ = v6_class(type(coach))
    coach.v6_setup(goal_resume)
    return coach


def coach_arm(name: str, launch_seed: int, game: str, goal_resume: bool = True):
    """The game's coach arm with coach v6 and the same rule name logging as coach v5's arm."""
    arm = coach_v5.coach_arm(name, launch_seed, game, ("L",))
    base = type(arm)

    class Coach6Arm(base):                                        # type: ignore[misc, valid-type]
        def bind(self, env, caps) -> None:
            super().bind(env, caps)
            self.coach.__class__ = v6_class(type(self.coach))
            self.coach.v6_setup(goal_resume)

        def step(self, obs):
            a = super().step(obs)
            self.info = {**(self.info or {}), "xG": getattr(self.coach, "v6_flag", None)}
            return a
    Coach6Arm.__name__ = Coach6Arm.__qualname__ = "Coach6Arm"
    arm.__class__ = Coach6Arm
    return arm
