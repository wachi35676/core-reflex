"""Coach v4 (arm improvement, 2026-12-08; decisions D8, D9 (c) and (d); design arm-improve-2026-12-08/DESIGN-ARM-IMPROVE-2026-12-08.md).

New file. Nothing frozen is edited. Coach v4 is built ON whatever coach the frozen code builds for the game (s2.8, s2.9-shop, an
objective skill coach): ``upgrade(coach, skills)`` gives the already built coach object a subclass of its own class. With no skill on,
that subclass changes no output (identity arm coach4off_v3, proved by replay).

Skill L, "bare hands look for a weapon" (general, switched by capability):
  capability   the game declares the ``use`` action.
  bare hands   the weapon in hand has no ammunition count at all (magazine and reserve both absent), or there is no weapon, AND that
               weapon has not landed a hit from beyond arm's reach (reach_m) in this episode (an uncounted gun is not taken for fists).
  L1           while bare handed and alive, ``use`` is pressed on every ``use_every``th step together with that step's movement (pick up
               or open what is in reach). Never on a step where the coach's own rule already sends a verb (reload, use, next weapon).
  L2           while bare handed, an enemy farther than reach_m is no reason to stand and fight: the step is the coach's own explore (or
               stuck escape) step, rule R8W_SEEK_WEAPON. Within reach it fights: aim on, step in. Rule R3_ENGAGE, intention "melee".
Taking a carried gun in hand is the frozen coach's own business (adopted switch, pickup review, restore, equip when unarmed).

No rule reads a game id, a map, a weapon NAME, a bug id, a gate, an oracle or a seed. Inputs: the coach's own beliefs (self.b), its
declared capabilities (self.can), and the contract events ``hit`` / ``damage_dealt`` with source "self".
"""
from __future__ import annotations

from typing import Any, Mapping

COACH_V4 = "v4"
SKILLS_V4: tuple[str, ...] = ("L",)
#: constants fixed in the design note before any run, the same for every game
PARAMS_V4: dict[str, float] = {
    "reach_m": 3.0,          # arm's reach: a melee tool lands inside it; a hit from farther away proves a ranged weapon
    "close_m": 1.2,          # inside reach: step in while farther than this
    "use_every": 2,          # L1: use on every second step (a fresh press edge each time)
}
SEEK = "R8W_SEEK_WEAPON"
_CLS: dict[type, type] = {}


def v4_class(base: type) -> type:
    """``CoachV4`` on ``base`` (the class of the coach the frozen code built), built once per base class."""
    if base in _CLS:
        return _CLS[base]
    from ufa.contract import MOVE_FORWARD, MOVE_NONE

    class CoachV4(base):                                          # type: ignore[misc, valid-type]
        def v4_setup(self, skills: tuple[str, ...] = SKILLS_V4, params: Mapping[str, float] | None = None) -> None:
            bad = [s for s in skills if s not in SKILLS_V4]
            if bad:
                raise ValueError(f"unknown coach v4 skills {bad}, known {SKILLS_V4}")
            self.v4_on = frozenset(skills)
            self.v4p = {**PARAMS_V4, **(params or {})}
            self.v4_base_version = getattr(self, "COACH_VERSION", None)
            self._v4_episode()

        def _v4_episode(self) -> None:
            self.v4_counts = {"bare_steps": 0, "L1_use": 0, "L2_seek": 0, "L2_melee": 0, "ranged_marked": 0}
            self.v4_ranged: set = set()
            self.v4_flag: str | None = None
            self.v4_bare = False
            self._v4_prev = (None, None)                          # (weapon key, enemy distance in m) on the previous step

        def reset(self, seed=None) -> None:
            super().reset(seed)
            if hasattr(self, "v4_on"):
                self._v4_episode()

        # ------------------------------------------------------------ beliefs
        def perceive(self, obs):
            r = super().perceive(obs)
            if getattr(self, "v4_on", None):
                b = self.b
                pw, pd = self._v4_prev
                if pd is not None and pd > self.v4p["reach_m"] and pw is not None:
                    for e in ((obs or {}).get("events") or []):
                        if e.get("type") in ("hit", "damage_dealt") and e.get("source") == "self":
                            if pw not in self.v4_ranged:
                                self.v4_ranged.add(pw)
                                self.v4_counts["ranged_marked"] += 1
                            break
                en = b.get("enemy")
                self._v4_prev = ((b.get("weapon") or "?") if b.get("alive") else None, None if en is None else en.get("dist_m"))
            return r

        def _v4_is_bare(self) -> bool:
            if "L" not in self.v4_on or not self.can.get("use"):
                return False
            b = self.b
            if not b.get("alive"):
                return False
            if b.get("mag") is not None or b.get("reserve") is not None:
                return False
            return (b.get("weapon") or "?") not in self.v4_ranged

        # ------------------------------------------------------------ L2 (after the coach's own ladder has decided)
        def _decide_v3(self):
            rule, intention, kw = super()._decide_v3()
            if not getattr(self, "v4_on", None):
                return rule, intention, kw
            self.v4_flag = None
            self.v4_bare = self._v4_is_bare()
            if not self.v4_bare:
                return rule, intention, kw
            self.v4_counts["bare_steps"] += 1
            enemy = self.b.get("enemy")
            if rule == "R3_ENGAGE" and intention != "travel_aiming" and enemy is not None:
                if enemy["dist_m"] > self.v4p["reach_m"]:
                    if self.b.get("stuck") and self.slide_left <= 0:
                        self._on_blocked()
                    act = self._escape() or self._explore_action()
                    self.v4_flag = "L2"
                    self.v4_counts["L2_seek"] += 1
                    self.why = "bare hands and the enemy is out of reach, looking for a weapon"
                    return SEEK, "seek_weapon", dict(act)
                self.v4_flag = "L2m"
                self.v4_counts["L2_melee"] += 1
                self.why = "bare hands and the enemy is within reach, fighting"
                return "R3_ENGAGE", "melee", {"aim": 1, "move": MOVE_FORWARD if enemy["dist_m"] > self.v4p["close_m"] else MOVE_NONE}
            return rule, intention, kw

        # ------------------------------------------------------------ L1 (on the finished action) and the trace
        def act(self, obs):
            a = super().act(obs)
            if not hasattr(self, "v4_on"):
                return a
            if (self.v4_bare and self.b.get("alive") and not (a.reload or a.use or a.next_weapon)
                    and self.t % int(self.v4p["use_every"]) == 0):
                a = a.replace(use=1)
                self.v4_counts["L1_use"] += 1
                self.v4_flag = (self.v4_flag or "") + "+L1"
                if isinstance(getattr(self, "last_trace", None), dict):
                    self.last_trace["action"] = a.to_dict()
            if isinstance(getattr(self, "last_trace", None), dict):
                self.last_trace["v4"] = {"on": sorted(self.v4_on), "bare": bool(self.v4_bare), "flag": self.v4_flag}
            return a

    CoachV4.__name__ = CoachV4.__qualname__ = f"CoachV4_on_{base.__name__}"
    _CLS[base] = CoachV4
    return CoachV4


def upgrade(coach: Any, skills: tuple[str, ...] = SKILLS_V4, params: Mapping[str, float] | None = None) -> Any:
    """Turn an already built coach object into coach v4 of its own class (same memory, same parameters)."""
    coach.__class__ = v4_class(type(coach))
    coach.v4_setup(tuple(skills), params)
    return coach


def coach_arm(name: str, launch_seed: int, game: str, skills: tuple[str, ...] = SKILLS_V4):
    """The coach arm of the game (whatever the frozen code builds for the name "coach"), with coach v4 and rule name logging (D9 d):
    info carries owner, rule, mode (= the intention) and the skill flag of every step."""
    from core_reflex import arms as A
    arm = A.make_arm("coach", launch_seed, game)
    base = type(arm)

    class Coach4Arm(base):                                        # type: ignore[misc, valid-type]
        def bind(self, env, caps) -> None:
            super().bind(env, caps)
            upgrade(self.coach, skills)

        def step(self, obs):
            a = super().step(obs)
            tr = getattr(self.coach, "last_trace", None) or {}
            self.info = {**(self.info or {}), "owner": "coach", "rule": tr.get("rule"), "mode": tr.get("intention"),
                         "xL": getattr(self.coach, "v4_flag", None), "xbare": int(bool(getattr(self.coach, "v4_bare", False)))}
            return a
    Coach4Arm.__name__ = Coach4Arm.__qualname__ = "Coach4Arm"
    arm.__class__ = Coach4Arm
    arm.name = name
    arm.launch_seed = launch_seed
    return arm
