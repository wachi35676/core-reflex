"""handover v5 (arm handover5_v3), arm improvement of 2026-12-08 (decisions D8, D9 (a) (b) (e) (f); rulings 6 and 7; development seeds
only). New file, registered by name. Nothing frozen is edited: the frozen HandoverArm arbitration, the frozen reflex_v3 and its game
config and the game's own coach are used unchanged; the coach half is coach v4 (mixlab/coach_v4.py) built on the game's coach.
Design and evidence: arm-improve-2026-12-08/DESIGN-ARM-IMPROVE-2026-12-08.md.

Base: core_reflex.arms.HandoverArm (not Handover4). Rules, each with a switch, counters and a per step flag:

  W  WEAPON KEYS BELONG TO THE COACH. On a reflex owned step next_weapon and use are the coach's output of that step (the reflex's own
     presses are dropped); reload is pressed when either side presses it. So the reflex fights with the weapon the coach holds and the
     coach's reload, dry search and restore presses really happen. With bare hands (coach v4 skill L) no handover starts or continues.
  S  SURVIVAL. S0: break contact is the coach's call: on a reflex owned step where the coach's own engage decision is to step back
     from the enemy, the legs and stance (move, crouch, jump) are the coach's, the view and trigger stay the reflex's. S1: the same
     whenever the coach's health share is at or under HURT_FRAC. S2: while the coach's own low_health belief holds, a handover ends at
     once and none starts.
  P  PLAN FIRST. Capability: the coach has a plan rung (a committed purchase or objective intention, attribute sh_it or ob_it, rule
     names beginning R6_SHOP or R6_OBJ). P1: a step decided by the plan rung ends a handover at once. P2: while a plan intention is
     committed, no handover starts and a running one ends.

RULE (binding): no rule reads a game id, map, bug id, gate, oracle, seed, weapon NAME or an adapter specific observation key. The
arbitration reads only the coach (its rule, trace and beliefs) and never the reflex, so the control arm needs no shadow reflex. The
ownership filters are part of the arbitration and apply to the random actor of the control too.

  handover5_v3        coach v4 (skill L) + reflex_v3, rules W, S, P
  handover5off_v3     IDENTITY ARM: every rule off and coach skills off; must reproduce handover_v3 step for step
  noisehandover5_v3   CONTROL: the same arbitration and filters, the uniform random actor (the body of the random arm) in the reflex seat
  handover5w_v3, handover5s_v3, handover5p_v3     one rule each (coach v4 in all), for attribution only
  coach4_v3           coach v4 alone, with rule name logging (D9 d)
  coach4off_v3        IDENTITY ARM: the game's coach with rule name logging only; must reproduce coach step for step
"""
from __future__ import annotations

from core_reflex import arms as A

from . import coach_v4
from .arms_ext import REGISTRY, RandomReflex

HURT_FRAC = 0.6                       # S1, fixed in the design note before any run
PLAN_RULES = ("R6_SHOP", "R6_OBJ")
PLAN_ATTRS = ("sh_it", "ob_it")
MOVE_BACK = 2                         # ufa.contract.MOVE_BACK (asserted at bind)


class Handover5(A.HandoverArm):
    name = "handover5"
    rule_w = rule_s = rule_p = True
    coach_skills: tuple[str, ...] = coach_v4.SKILLS_V4

    def _fresh(self) -> dict:
        d = super()._fresh()
        d.update(w_nw_dropped=0, w_use_dropped=0, w_coach_nw=0, w_coach_use=0, w_coach_reload=0, w_bare_blocked=0, w_bare_ends=0,
                 s0_steps=0, s1_steps=0, s2_ends=0, s2_blocked=0, p1_ends=0, p2_ends=0, p_blocked=0)
        return d

    def bind(self, env, caps) -> None:
        super().bind(env, caps)
        from ufa.contract import MOVE_BACK as MB
        assert MB == MOVE_BACK
        coach_v4.upgrade(self.coach, self.coach_skills)

    def _plan_held(self) -> bool:
        return any(getattr(self.coach, k, None) is not None for k in PLAN_ATTRS)

    def step(self, obs):
        if A.is_dead(obs):
            ended = self._end() if self.active else None
            out = self._dead(obs)
            if ended is not None:
                self.info["ho_len"] = ended
            return out
        self.counters["steps"] += 1
        c = self.coach.act(obs)
        trace = getattr(self.coach, "last_trace", None) or {}
        rule = trace.get("rule")
        travel = rule == A.ENGAGE and A.is_travel_engage(trace)
        if travel:
            self.counters["travel_engage_steps"] += 1
        b = getattr(self.coach, "b", None) or {}
        flags: dict = {}
        low = self.rule_s and bool(b.get("low_health"))
        plan_step = self.rule_p and isinstance(rule, str) and rule.startswith(PLAN_RULES)
        plan_held = self.rule_p and self._plan_held()
        bare = self.rule_w and bool(getattr(self.coach, "v4_bare", False))
        block = low or plan_step or plan_held or bare
        started = False
        ended = None
        if rule in A.END_AT_ONCE or block:
            why = "low" if low else "plan_step" if plan_step else "plan" if plan_held else "bare" if bare else None
            if self.active:
                ended = self._end()
                if why == "low":
                    self.counters["s2_ends"] += 1
                elif why == "plan_step":
                    self.counters["p1_ends"] += 1
                elif why == "plan":
                    self.counters["p2_ends"] += 1
                elif why == "bare":
                    self.counters["w_bare_ends"] += 1
                if why:
                    flags["xend"] = why
            elif why and rule == A.ENGAGE and not travel:
                self.counters["s2_blocked" if why == "low" else "w_bare_blocked" if why == "bare" else "p_blocked"] += 1
                flags["xblk"] = why
        elif rule == A.ENGAGE and not travel:
            if not self.active:
                self.active, started = True, True
                self.counters["handovers"] += 1
            self.calm = 0
        elif self.active:
            self.calm += 1
        owns = self.active
        legs_coach = False
        if owns and self.rule_s:
            hf = b.get("hp_frac")
            back = rule == A.ENGAGE and (trace.get("intention") == "step_back" or c.move == MOVE_BACK)
            if back:
                legs_coach = True
                self.counters["s0_steps"] += 1
                flags["xS"] = "S0"
            elif isinstance(hf, (int, float)) and hf <= HURT_FRAC:
                legs_coach = True
                self.counters["s1_steps"] += 1
                flags["xS"] = "S1"
        self._own(move=owns and not legs_coach, view=owns)
        r = self.reflex.step(obs, owns=owns and not legs_coach)
        if owns:
            self.cur_len += 1
            self.counters["reflex_owned"] += 1
            self.counters["handover_steps"] += 1
            owner = "reflex"
            if (rule not in (A.ENGAGE,) + A.END_AT_ONCE or travel) and self.calm >= A.HANDOVER_HOLD:
                ended = self._end()
            out = r
            if legs_coach:
                out = out.replace(move=c.move, crouch=c.crouch, jump=c.jump)
            if self.rule_w:
                if r.next_weapon and not c.next_weapon:
                    self.counters["w_nw_dropped"] += 1
                if r.use and not c.use:
                    self.counters["w_use_dropped"] += 1
                self.counters["w_coach_nw"] += int(bool(c.next_weapon))
                self.counters["w_coach_use"] += int(bool(c.use))
                self.counters["w_coach_reload"] += int(bool(c.reload and not r.reload))
                if (out.next_weapon, out.use, out.reload) != (c.next_weapon, c.use, int(bool(c.reload or r.reload))):
                    flags["xW"] = 1
                out = out.replace(next_weapon=c.next_weapon, use=c.use, reload=1 if (c.reload or r.reload) else 0)
        else:
            self.counters["coach_owned"] += 1
            out, owner = c, "coach"
        self.info = {"owner": owner, "rule": rule, "ho": int(owns), "ho_start": int(started), "tr": int(travel),
                     **(self.reflex.info or {}), **flags,
                     "xL": getattr(self.coach, "v4_flag", None), "xint": trace.get("intention")}
        if ended is not None:
            self.info["ho_len"] = ended
        self.info["ho_open"] = self.cur_len if self.active else 0
        return out


class Handover5Off(Handover5):
    name = "handover5off"
    rule_w = rule_s = rule_p = False
    coach_skills = ()


class Handover5W(Handover5):
    name = "handover5w"
    rule_s = rule_p = False


class Handover5S(Handover5):
    name = "handover5s"
    rule_w = rule_p = False


class Handover5P(Handover5):
    name = "handover5p"
    rule_w = rule_s = False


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
        return coach_v4.coach_arm(name, launch_seed, game, skills)
    return mk


REGISTRY["handover5_v3"] = _mk(Handover5)
REGISTRY["handover5off_v3"] = _mk(Handover5Off)
REGISTRY["noisehandover5_v3"] = _mk(Handover5, noise=True)
REGISTRY["handover5w_v3"] = _mk(Handover5W)
REGISTRY["handover5s_v3"] = _mk(Handover5S)
REGISTRY["handover5p_v3"] = _mk(Handover5P)
REGISTRY["coach4_v3"] = _mk_coach("coach4_v3", coach_v4.SKILLS_V4)
REGISTRY["coach4off_v3"] = _mk_coach("coach4off_v3", ())
