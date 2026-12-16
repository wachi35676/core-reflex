"""Coach v7 (arm v4 iteration, 2026-12-13, plan armv4/PLAN-V4-ITERATION-2026-12-13.md section 2). New file; coach_v5.py, coach_v6.py
and everything frozen stay as they are.

Coach v7 = coach v5 with skill L only (the coach of coach5l_v3, handover_v3's successors and handover8_v3), goal resume G of coach v6
dropped (it never fired), plus one rule:

  K  KEEP A PICKED WEAPON. When the weapon in hand was first taken into the hand after a pickup event in the current life, differs
     from the weapon the life started with, and still has ammunition by the coach's own reckoning (its weapon_state belief is ok or
     dry), it becomes the coach's preferred weapon. The pickup must be the agent's own (source or target "self"). The coach's restore
     rule (R6S_RESTORE_WEAPON) then has no reason to throw it back to the starting gun, and the coach's own logic still moves on when
     the weapon has no ammunition or does no damage, or when the game refuses it. (Defect fixed before any v10 number: the first
     version read the coach's weapon value, a damage rate that is None until evaluated, and crashed; it also took any player's
     pickup.) Evidence: D106 (audioquake), D118 (world_of_padman): the coach's weapon review threw picked weapons back.

Weapons are compared only as strings for equality (the same weapon as at the life start or not); no weapon NAME is read. No rule reads
a game id, map, bug id, gate, oracle or seed. On a coach without a preferred weapon (coach versions before v3) K does nothing.
"""
from __future__ import annotations

from typing import Any

from . import coach_v5

COACH_V7 = "v7"
SKILLS_V7: tuple[str, ...] = ("L", "K")
_CLS: dict[type, type] = {}


def v7_class(base: type) -> type:
    if base in _CLS:
        return _CLS[base]

    class CoachV7(base):                                          # type: ignore[misc, valid-type]
        def v7_setup(self, on: bool = True) -> None:
            self.v7_on = bool(on)
            self.v7_life_w = None
            self.v7_alive = False
            self.v7_pickup = False
            self.v7_picked = None
            self.v7_keeps = 0
            self.v7_flag = None

        def _v4_episode(self) -> None:
            super()._v4_episode()
            self.v7_life_w = None
            self.v7_alive = False
            self.v7_pickup = False
            self.v7_picked = None
            self.v7_flag = None

        def perceive(self, obs):
            r = super().perceive(obs)
            self.v7_flag = None
            if not getattr(self, "v7_on", False) or not hasattr(self, "preferred"):
                return r
            b = getattr(self, "b", None) or {}
            alive = bool(b.get("alive"))
            w = b.get("weapon")
            if not alive:
                self.v7_alive, self.v7_life_w, self.v7_pickup, self.v7_picked = False, None, False, None
                return r
            if not self.v7_alive:                                 # first alive step of a life
                self.v7_alive, self.v7_life_w, self.v7_pickup, self.v7_picked = True, w, False, None
            if any(isinstance(e, dict) and e.get("type") == "pickup" and "self" in (e.get("source"), e.get("target"))
                   for e in (obs or {}).get("events") or []):
                self.v7_pickup = True
            if w is not None and w != self.v7_life_w and self.v7_pickup and self.v7_picked is None:
                self.v7_picked = w                                # first new weapon in hand after a pickup in this life
            if (w is not None and w == self.v7_picked and self.preferred != w
                    and b.get("weapon_state") in ("ok", "dry")):
                self.preferred = w
                b["preferred_weapon"] = w
                self.v7_keeps += 1
                self.v7_flag = "K"
            return r

    CoachV7.__name__ = CoachV7.__qualname__ = f"CoachV7_on_{base.__name__}"
    _CLS[base] = CoachV7
    return CoachV7


def upgrade(coach: Any, keep_picked: bool = True) -> Any:
    """coach v5 with skill L, then the v7 layer."""
    coach_v5.upgrade(coach, ("L",))
    coach.__class__ = v7_class(type(coach))
    coach.v7_setup(keep_picked)
    return coach


def coach_arm(name: str, launch_seed: int, game: str, keep_picked: bool = True):
    """The game's coach arm with coach v7 and the same rule name logging as coach v5's arm."""
    arm = coach_v5.coach_arm(name, launch_seed, game, ("L",))
    base = type(arm)

    class Coach7Arm(base):                                        # type: ignore[misc, valid-type]
        def bind(self, env, caps) -> None:
            super().bind(env, caps)
            self.coach.__class__ = v7_class(type(self.coach))
            self.coach.v7_setup(keep_picked)

        def step(self, obs):
            a = super().step(obs)
            self.info = {**(self.info or {}), "xK": getattr(self.coach, "v7_flag", None)}
            return a
    Coach7Arm.__name__ = Coach7Arm.__qualname__ = "Coach7Arm"
    arm.__class__ = Coach7Arm
    return arm
