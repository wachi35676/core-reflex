"""Coach v5 (arm improvement round 2, 2026-12-08). New file; coach_v4.py and everything frozen stay as they are.

Coach v5 = coach v4 (skill L, bare hands look for a weapon) with two corrections that the round 1 clean runs on a loot game asked for
(arm-improve-2026-12-08/DESIGN-ARM-IMPROVE-2026-12-08.md, section 9):

  L-fix  "This uncounted weapon is a gun" is believed only after ``ranged_hits`` separate steps on which a hit of the body's own
         arrived while the enemy stood beyond arm's reach AND the same weapon had been in hand for at least ``ranged_hold`` steps.
         In v4 one late hit event of a gun that had just run dry and been put away was booked on the fists, and skill L was then off
         for the rest of the episode.
  E      An EMPTY gun is no gun. In an episode in which the body has been bare handed (it lives off what it finds), a counted weapon
         with nothing in the magazine and nothing in reserve gets the same ``use`` presses as bare hands (L1): pick up what is in
         reach. The movement stays the coach's own (its no ammunition rule already breaks contact).
  B      BREAK CONTACT AT LOW HEALTH (decision D9 (b)). While the coach's own ``low_health`` belief holds and an enemy is perceived, on
         a step decided by the engage rung or the in fight reload (rules R3_ENGAGE, R1_EMPTY_IN_FIGHT, not bare handed melee), the legs
         move straight away from the enemy when the coach's own safety checks allow it (``_back_ok`` of the away bearing and not
         ``_back_blocked``). Aim, view, trigger, crouch and the rule name stay as the coach decided. The frozen coach holds still at
         any range above ``backoff_m`` however low its health; on the clean runs of a range game the hurt body died standing.

With no skill on it changes no output. No rule reads a game id, a map, a weapon NAME, a bug id, a gate, an oracle or a seed.
"""
from __future__ import annotations

from typing import Any, Mapping

from . import coach_v4

COACH_V5 = "v5"
SKILLS_V5: tuple[str, ...] = ("L", "B")
B_RULES = ("R3_ENGAGE", "R1_EMPTY_IN_FIGHT")
PARAMS_V5: dict[str, float] = {**coach_v4.PARAMS_V4, "ranged_hold": 5, "ranged_hits": 2}
_CLS: dict[type, type] = {}


def v5_class(base: type) -> type:
    if base in _CLS:
        return _CLS[base]
    V4 = coach_v4.v4_class(base)

    class CoachV5(V4):                                            # type: ignore[misc, valid-type]
        def v4_setup(self, skills=SKILLS_V5, params: Mapping[str, float] | None = None) -> None:
            bad = [s for s in skills if s not in SKILLS_V5]
            if bad:
                raise ValueError(f"unknown coach v5 skills {bad}, known {SKILLS_V5}")
            super().v4_setup(tuple(s for s in skills if s in coach_v4.SKILLS_V4), {**PARAMS_V5, **(params or {})})
            self.v4_on = frozenset(skills)

        def _v4_episode(self) -> None:
            super()._v4_episode()
            self.v4_counts.update(E_use=0, empty_steps=0, B_steps=0, B_refused=0)
            self.v5_same = 0                                      # steps the weapon in hand has stayed the same
            self.v5_far: dict = {}                                # weapon -> steps with a far hit of its own
            self.v5_empty = False

        def perceive(self, obs):
            r = super(V4, self).perceive(obs)                     # the base coach's perceive; v4's marking is replaced below
            if getattr(self, "v4_on", None):
                b = self.b
                pw, pd = self._v4_prev
                w = (b.get("weapon") or "?") if b.get("alive") else None
                if (pd is not None and pd > self.v4p["reach_m"] and pw is not None and pw not in self.v4_ranged
                        and self.v5_same >= int(self.v4p["ranged_hold"])):
                    if any(e.get("type") in ("hit", "damage_dealt") and e.get("source") == "self" for e in ((obs or {}).get("events") or [])):
                        self.v5_far[pw] = self.v5_far.get(pw, 0) + 1
                        if self.v5_far[pw] >= int(self.v4p["ranged_hits"]):
                            self.v4_ranged.add(pw)
                            self.v4_counts["ranged_marked"] += 1
                self.v5_same = self.v5_same + 1 if (w is not None and w == pw) else 0
                en = b.get("enemy")
                self._v4_prev = (w, None if en is None else en.get("dist_m"))
            return r

        def act(self, obs):
            a = super().act(obs)
            if not hasattr(self, "v4_on"):
                return a
            b = self.b
            self.v5_brk = False
            tr = getattr(self, "last_trace", None)
            tr = tr if isinstance(tr, dict) else {}
            en = b.get("enemy")
            if ("B" in self.v4_on and b.get("alive") and b.get("low_health") and en is not None and en.get("pos") is not None
                    and tr.get("rule") in B_RULES and tr.get("intention") != "melee" and not self.v4_bare):
                from ufa.coach.coach_v2 import bearing
                away = bearing(tuple(en["pos"]), tuple(b["pos"]))
                key = self._move_key(away)
                if a.move != key:
                    if self._back_ok(away) and not self._back_blocked():
                        a = a.replace(move=key)
                        self.v5_brk = True
                        self.v4_counts["B_steps"] += 1
                        self.v4_flag = (self.v4_flag or "") + "+B"
                        tr["action"] = a.to_dict()
                    else:
                        self.v4_counts["B_refused"] += 1
            self.v5_empty = bool("L" in self.v4_on and self.can.get("use") and b.get("alive") and not self.v4_bare
                                 and self.v4_counts["bare_steps"] > 0
                                 and (b.get("mag") is not None or b.get("reserve") is not None)
                                 and not b.get("mag") and not b.get("reserve"))
            if self.v5_empty:
                self.v4_counts["empty_steps"] += 1
                if not (a.reload or a.use or a.next_weapon) and self.t % int(self.v4p["use_every"]) == 0:
                    a = a.replace(use=1)
                    self.v4_counts["E_use"] += 1
                    self.v4_flag = (self.v4_flag or "") + "+E"
                    if isinstance(getattr(self, "last_trace", None), dict):
                        self.last_trace["action"] = a.to_dict()
            if isinstance(getattr(self, "last_trace", None), dict) and isinstance(self.last_trace.get("v4"), dict):
                self.last_trace["v4"].update(flag=self.v4_flag, empty=bool(self.v5_empty), version=COACH_V5)
            return a

    CoachV5.__name__ = CoachV5.__qualname__ = f"CoachV5_on_{base.__name__}"
    _CLS[base] = CoachV5
    return CoachV5


def upgrade(coach: Any, skills: tuple[str, ...] = SKILLS_V5, params: Mapping[str, float] | None = None) -> Any:
    coach.__class__ = v5_class(type(coach))
    coach.v4_setup(tuple(skills), params)
    return coach


def coach_arm(name: str, launch_seed: int, game: str, skills: tuple[str, ...] = SKILLS_V5):
    """The game's coach arm with coach v5 and rule name logging (owner, rule, mode = intention, skill flags) in info."""
    from core_reflex import arms as A
    arm = A.make_arm("coach", launch_seed, game)
    base = type(arm)

    class Coach5Arm(base):                                        # type: ignore[misc, valid-type]
        def bind(self, env, caps) -> None:
            super().bind(env, caps)
            upgrade(self.coach, skills)

        def step(self, obs):
            a = super().step(obs)
            tr = getattr(self.coach, "last_trace", None) or {}
            self.info = {**(self.info or {}), "owner": "coach", "rule": tr.get("rule"), "mode": tr.get("intention"),
                         "xL": getattr(self.coach, "v4_flag", None), "xbare": int(bool(getattr(self.coach, "v4_bare", False))),
                         "xempty": int(bool(getattr(self.coach, "v5_empty", False))),
                         "xB": int(bool(getattr(self.coach, "v5_brk", False)))}
            return a
    Coach5Arm.__name__ = Coach5Arm.__qualname__ = "Coach5Arm"
    arm.__class__ = Coach5Arm
    arm.name = name
    arm.launch_seed = launch_seed
    return arm
