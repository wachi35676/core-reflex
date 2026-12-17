"""handover v6 (arm handover6_v3), arm improvement round 2 of 2026-12-08. New file, registered by name; variants_improve5.py and
everything frozen stay as they are. Design and evidence: arm-improve-2026-12-08/DESIGN-ARM-IMPROVE-2026-12-08.md, section 9.

handover6 = handover5 (rules W, S, P1) on coach v5 (mixlab/coach_v5.py, skills L and B), with P2 off, plus one rule:

  P  PLAN FIRST is narrowed to P1 (a step decided by the coach's plan rung ends a handover at once). P2 (no handover while a plan
     intention is merely committed) is OFF: the coach's own shop rung already waits while an enemy is near ("the fight first"), so P2
     took from the reflex exactly the fights the coach itself had put before the purchase. Round 1 ablation on nazi_zombies: P alone
     cost 0.83 kills per episode against handover_v3 (1 win, 9 ties, 8 losses) and gained no purchases.
  S  with coach v5, the end of a handover at low health (S2) gives the body to a coach that breaks contact (skill B) instead of one
     that holds still.

  R  RANGE UNDER FIRE IS THE COACH'S CALL. On a reflex owned step on which the reflex's own legs would walk FORWARD while the body
     is under fire, the legs are the coach's legs of that step (the view, the trigger, crouch and jump stay the reflex's; the reflex
     still strafes and stops as it likes). "Under fire" = the body's health share fell by at least FIRE_DROP inside the last
     FIRE_WINDOW steps (read from the coach's own health belief; small steady losses stay under it).
     Why: on the clean runs the mix took the same damage per step as the lone coach at the SAME range, but spent three times as many
     steps at short range, because the reflex walks in while the coach holds its ground.

Arms (all on coach v5):
  handover6_v3        rules W, S, P, R
  noisehandover6_v3   CONTROL: the same arbitration and the same ownership filters, the uniform random actor in the reflex seat
  handover6u_v3       explaining arm: R without the under fire condition (the reflex never walks forward on its own)
  handover6n_v3       explaining arm: handover5's rules on coach v5, R off
  coach5_v3           coach v5 alone (skills L and B), with rule name logging
  handover6id_v3      identity arm (R off, P2 on, coach L only): equals handover5_v3 where L never fires
  coach5id_v3         identity arm (coach v5 with L only): equals coach where L never fires
The filter R reads the reflex seat's OUTPUT of the step (its move), never its inner state, so it applies to the random actor too.
"""
from __future__ import annotations

from collections import deque

from core_reflex import arms as A

from . import coach_v5
from .arms_ext import REGISTRY, RandomReflex
from .variants_improve5 import Handover5

FIRE_DROP = 0.05                      # share of full health lost inside the window that counts as "under fire"
FIRE_WINDOW = 20                      # steps
MOVE_FORWARD = 1                      # ufa.contract.MOVE_FORWARD (asserted at bind)


class Handover6(Handover5):
    name = "handover6"
    rule_r = True
    rule_p2 = False
    r_needs_fire = True
    coach_skills: tuple[str, ...] = coach_v5.SKILLS_V5

    def _fresh(self) -> dict:
        d = super()._fresh()
        d.update(r_steps=0, fire_steps=0)
        return d

    def bind(self, env, caps) -> None:
        A.HandoverArm.bind(self, env, caps)                       # Handover5.bind would install coach v4
        from ufa.contract import MOVE_BACK, MOVE_FORWARD as MF
        assert MF == MOVE_FORWARD and MOVE_BACK == 2
        coach_v5.upgrade(self.coach, self.coach_skills)
        self._c_last = None
        orig = self.coach.act

        def act(obs):
            a = orig(obs)
            self._c_last = a
            return a
        self.coach.act = act
        self._hp: deque = deque(maxlen=FIRE_WINDOW + 1)

    def _plan_held(self) -> bool:
        return self.rule_p2 and super()._plan_held()

    def reset(self, seed) -> None:
        super().reset(seed)
        if hasattr(self, "_hp"):
            self._hp.clear()

    def dead_step(self) -> None:
        super().dead_step()
        if hasattr(self, "_hp"):
            self._hp.clear()

    def step(self, obs):
        if A.is_dead(obs):
            self._hp.clear()
            return super().step(obs)
        self._c_last = None
        out = super().step(obs)
        hf = (getattr(self.coach, "b", None) or {}).get("hp_frac")
        fire = False
        if isinstance(hf, (int, float)):
            self._hp.append(float(hf))
            fire = (max(self._hp) - float(hf)) >= FIRE_DROP
        if fire:
            self.counters["fire_steps"] += 1
            self.info["xfire"] = 1
        c = self._c_last
        if (self.rule_r and c is not None and self.info.get("owner") == "reflex" and not self.info.get("xS")
                and out.move == MOVE_FORWARD and c.move != MOVE_FORWARD and (fire or not self.r_needs_fire)):
            out = out.replace(move=c.move)
            self.counters["r_steps"] += 1
            self.info["xR"] = 1
            if hasattr(self.reflex, "own_prev_move"):
                self.reflex.own_prev_move = False                 # the key that went out on this step was not the reflex's
        return out


class Handover6U(Handover6):
    name = "handover6u"
    r_needs_fire = False


class Handover6N(Handover6):
    name = "handover6n"
    rule_r = False


class Handover6Id(Handover6):
    """Identity arm for the offline proof: rule R off, P2 on, coach v5 with skill L only. On a game where L never fires it must
    replay recorded handover5_v3 streams step for step (proves the bind bypass and the act wrapper change nothing)."""
    name = "handover6id"
    rule_r = False
    rule_p2 = True
    coach_skills = ("L",)


def _mk(cls, noise=False):
    def mk(launch_seed, game):
        arm = A.with_version(cls(game), "v3")
        if noise:
            arm.reflex_cls = RandomReflex
            arm.name = "noise" + arm.name
        arm.launch_seed = launch_seed
        return arm
    return mk


def _mk_coach(name, skills):
    def mk(launch_seed, game):
        return coach_v5.coach_arm(name, launch_seed, game, skills)
    return mk


REGISTRY["handover6_v3"] = _mk(Handover6)
REGISTRY["noisehandover6_v3"] = _mk(Handover6, noise=True)
REGISTRY["handover6u_v3"] = _mk(Handover6U)
REGISTRY["handover6n_v3"] = _mk(Handover6N)
REGISTRY["coach5_v3"] = _mk_coach("coach5_v3", coach_v5.SKILLS_V5)
REGISTRY["handover6id_v3"] = _mk(Handover6Id)
REGISTRY["coach5id_v3"] = _mk_coach("coach5id_v3", ("L",))
