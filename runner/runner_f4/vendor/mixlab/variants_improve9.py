"""handover v9 (arms handover9a_v3, handover9s_v3, handover9n_v3 and their noise controls, coach6_v3), arm v4 work of 2026-12-10,
decision D88. New file, registered by name; every earlier file and everything frozen stay as they are.
Design and evidence: ARM-V4-DIAGNOSIS-2026-12-10.md (phase A), amended by D88 (three fight triggers, stall only is the default unless
the alternation beats it on the bars).

Base: Handover6 with rule R off (as handover8), coach v6 (coach v5 skill L plus G, goal resume) instead of coach v5 L. Rules:

  H1 FIGHT TRIGGER, one of three (class attribute ``trigger``):
     "alt"   fights are counted per life from the coach's engage onsets (an engage step, not travel_aiming, after at least
             HANDOVER_HOLD steps without one). Odd fights: the reflex takes over on the onset, as handover_v3. Even fights: coach first.
     "stall" every fight is coach first.
     "off"   every fight is reflex first (handover8's trigger).
     Coach first: the coach keeps the fight and hands over only when its own fight stalls: STALL_STEPS consecutive coach owned alive
     steps with a perceived enemy, a loaded weapon (magazine above zero) and no hit of its own. Fists or an uncounted weapon never
     count toward a stall. The stall is measured only on coach owned steps, where the mix and its noise control run the same coach,
     so no condition reads the reflex seat.
  H2 WEAPON ECONOMY (replaces W). On a reflex owned step the weapon keys never come from the seat: next_weapon is the coach's only
     when the coach's rule of the step is an in fight weapon rule (R1_EMPTY_IN_FIGHT, the dry weapon search R2_EVADE_LOW_HEALTH),
     otherwise none (the coach's idle weapon reviews and restores are not carried); use and reload are the coach's. So a noise control
     keeps exactly the mix's weapon state (amended 2026-12-11 before any scored reading, after the sandstorm control defect). With bare hands no handover starts or continues (as W).
  H3 SURVIVAL. S0 (legs to the coach when it steps back) is OFF. S1 (legs to the coach at health share HURT_FRAC or less) and S2 (the
     coach's low_health belief ends or blocks a handover) stay.
  H4 PLAN STEP WITH A HOLD. A step decided by the plan rung (R6_SHOP..., R6_OBJ...) ends a handover at once (P1). After such an end no
     handover starts for HOLD_STEPS steps while the coach still holds a plan intention (sh_it or ob_it), unless the body lost health
     on the step (it is being hit).
  H5 GOAL RESUME is coach v6's rule G (mixlab/coach_v6.py); the lone coach6_v3 arm has it too.

RULE (binding): no rule reads a game id, map, bug id, gate, oracle, seed, weapon NAME or an adapter specific observation key. The
arbitration reads the coach (rule, trace, beliefs) and the observation, never the reflex seat's state, so each noise control (the
uniform random actor in the reflex seat) mirrors its mix exactly.

  handover9a_v3 / noisehandover9a_v3   H1 alt, H2 to H5
  handover9s_v3 / noisehandover9s_v3   H1 stall, H2 to H5
  handover9n_v3 / noisehandover9n_v3   H1 off, H2 to H5
  coach6_v3                            coach v6 alone
"""
from __future__ import annotations

from core_reflex import arms as A

from . import coach_v6
from .arms_ext import REGISTRY
from .variants_improve5 import HURT_FRAC, PLAN_ATTRS, PLAN_RULES
from .variants_improve6 import Handover6, _mk

STALL_STEPS = 25                      # calibrated on lone coach5l traces before any run (diagnosis H1)
HOLD_STEPS = 15                       # H4, fixed before any run
FIGHT_WEAPON_RULES = ("R1_EMPTY_IN_FIGHT", "R2_EVADE_LOW_HEALTH")


def _contact(obs) -> bool:
    from ufa.r1f.reward_f import visible_ids
    return bool(visible_ids(obs))


def _own_hit(obs) -> bool:
    from ufa.r1f.reward_f import own_credited
    return any(e.get("type") == "hit" for e in own_credited((obs or {}).get("events")))


def _loaded(obs) -> bool:
    m = (obs.get("self") or {}).get("ammo_mag")
    return isinstance(m, (int, float)) and not isinstance(m, bool) and m > 0


class Handover9(Handover6):
    name = "handover9"
    trigger = "stall"
    rule_r = False
    rule_p2 = False
    coach_skills = ("L",)

    def _fresh(self) -> dict:
        d = super()._fresh()
        d.update(fights=0, fights_reflex_first=0, fights_coach_first=0, stall_handovers=0, h4_blocked=0, h2_coach_nw=0,
                 h2_reflex_nw=0, s1_steps=0, s2_ends=0, s2_blocked=0, p1_ends=0, w_bare_blocked=0, w_bare_ends=0)
        return d

    def bind(self, env, caps) -> None:
        super().bind(env, caps)                                  # Handover6.bind: coach v5 (L) and the act wrapper
        self.coach.__class__ = coach_v6.v6_class(type(self.coach))
        self.coach.v6_setup(True)
        self._life()

    def _life(self) -> None:
        self.fight_n = 0
        self.quiet = A.HANDOVER_HOLD                              # steps since the last engage step
        self.coach_first = False
        self.stall = 0
        self.hold_left = 0
        self.prev_hf = None

    def reset(self, seed) -> None:
        super().reset(seed)
        self._life()

    def dead_step(self) -> None:
        super().dead_step()
        self._life()

    def _plan_held_raw(self) -> bool:
        return any(getattr(self.coach, k, None) is not None for k in PLAN_ATTRS)

    def step(self, obs):
        if A.is_dead(obs):
            self._life()
            self._hp.clear()
            ended = self._end() if self.active else None
            out = self._dead(obs)
            if ended is not None:
                self.info["ho_len"] = ended
            return out
        self.counters["steps"] += 1
        self._c_last = None
        c = self.coach.act(obs)
        trace = getattr(self.coach, "last_trace", None) or {}
        rule = trace.get("rule")
        travel = rule == A.ENGAGE and A.is_travel_engage(trace)
        if travel:
            self.counters["travel_engage_steps"] += 1
        engage = rule == A.ENGAGE and not travel
        b = getattr(self.coach, "b", None) or {}
        hf = b.get("hp_frac")
        hurt_now = isinstance(hf, (int, float)) and isinstance(self.prev_hf, (int, float)) and hf < self.prev_hf
        self.prev_hf = hf if isinstance(hf, (int, float)) else None
        flags: dict = {}

        onset = False
        if engage:
            if self.quiet >= A.HANDOVER_HOLD and not self.active:
                onset = True
                self.fight_n += 1
                self.counters["fights"] += 1
                if self.trigger == "off" or (self.trigger == "alt" and self.fight_n % 2 == 1):
                    self.coach_first = False
                    self.counters["fights_reflex_first"] += 1
                else:
                    self.coach_first = True
                    self.counters["fights_coach_first"] += 1
                self.stall = 0
            self.quiet = 0
        else:
            self.quiet += 1

        low = bool(b.get("low_health"))
        plan_step = isinstance(rule, str) and rule.startswith(PLAN_RULES)
        bare = bool(getattr(self.coach, "v4_bare", False))
        if self.hold_left > 0:
            if not self._plan_held_raw() or hurt_now:
                self.hold_left = 0
            else:
                self.hold_left -= 1
        hold = self.hold_left > 0
        block = low or plan_step or bare
        started = False
        ended = None
        if rule in A.END_AT_ONCE or block:
            why = "low" if low else "plan_step" if plan_step else "bare" if bare else None
            if self.active:
                ended = self._end()
                if why == "low":
                    self.counters["s2_ends"] += 1
                elif why == "plan_step":
                    self.counters["p1_ends"] += 1
                    self.hold_left = HOLD_STEPS
                elif why == "bare":
                    self.counters["w_bare_ends"] += 1
                if why:
                    flags["xend"] = why
            elif why and engage:
                self.counters["s2_blocked" if why == "low" else "w_bare_blocked" if why == "bare" else "p_blocked"] += 1
                flags["xblk"] = why
        elif engage:
            if not self.active:
                want = False
                if not self.coach_first:
                    want = True                                   # reflex first fight: from its onset on
                else:
                    if _contact(obs) and _loaded(obs) and not _own_hit(obs):
                        self.stall += 1
                    else:
                        self.stall = 0
                    if self.stall >= STALL_STEPS:
                        want = True
                        self.counters["stall_handovers"] += 1
                        flags["xstall"] = 1
                if want and hold:
                    self.counters["h4_blocked"] += 1
                    flags["xblk"] = "hold"
                elif want:
                    self.active, started = True, True
                    self.counters["handovers"] += 1
                    self.stall = 0
            self.calm = 0
        elif self.active:
            self.calm += 1
        if not engage and not self.active and self.coach_first:
            # a coach owned step of a coach first fight that the coach did not decide by engaging (reload, dry search) still counts
            # toward the stall only through contact with a loaded gun and no hit, as on engage steps
            if self.quiet < A.HANDOVER_HOLD and _contact(obs) and _loaded(obs) and not _own_hit(obs):
                self.stall += 1
            elif self.quiet < A.HANDOVER_HOLD:
                self.stall = 0

        owns = self.active
        legs_coach = False
        if owns and isinstance(hf, (int, float)) and hf <= HURT_FRAC:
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
            # weapon keys never come from the seat, so the mix and its noise control keep the same weapon logic (D88 amendment of
            # 2026-12-11 after the sandstorm control defect): next_weapon is the coach's on an in fight weapon rule, else none
            if rule in FIGHT_WEAPON_RULES:
                nw = c.next_weapon
                self.counters["h2_coach_nw"] += int(bool(c.next_weapon))
            else:
                nw = 0
                self.counters["h2_reflex_nw"] += int(bool(r.next_weapon))       # seat presses dropped (count)
            new = (nw, c.use, 1 if c.reload else 0)
            if (out.next_weapon, out.use, out.reload) != new:
                flags["xW"] = 1
            out = out.replace(next_weapon=new[0], use=new[1], reload=new[2])
        else:
            self.counters["coach_owned"] += 1
            out, owner = c, "coach"
        self.info = {"owner": owner, "rule": rule, "ho": int(owns), "ho_start": int(started), "tr": int(travel),
                     **(self.reflex.info or {}), **flags,
                     "xL": getattr(self.coach, "v4_flag", None), "xG": getattr(self.coach, "v6_flag", None),
                     "xint": trace.get("intention"), "xfight": self.fight_n, "xcf": int(self.coach_first),
                     "xstl": self.stall}
        if ended is not None:
            self.info["ho_len"] = ended
        self.info["ho_open"] = self.cur_len if self.active else 0
        return out


class Handover9A(Handover9):
    name = "handover9a"
    trigger = "alt"


class Handover9S(Handover9):
    name = "handover9s"
    trigger = "stall"


class Handover9N(Handover9):
    name = "handover9n"
    trigger = "off"


def _mk_coach6(name):
    def mk(launch_seed, game):
        return coach_v6.coach_arm(name, launch_seed, game, True)
    return mk


REGISTRY["handover9a_v3"] = _mk(Handover9A)
REGISTRY["noisehandover9a_v3"] = _mk(Handover9A, noise=True)
REGISTRY["handover9s_v3"] = _mk(Handover9S)
REGISTRY["noisehandover9s_v3"] = _mk(Handover9S, noise=True)
REGISTRY["handover9n_v3"] = _mk(Handover9N)
REGISTRY["noisehandover9n_v3"] = _mk(Handover9N, noise=True)
REGISTRY["coach6_v3"] = _mk_coach6("coach6_v3")
