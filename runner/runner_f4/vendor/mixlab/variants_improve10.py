"""handover v10 (arms handover10_v3, handover10s_v3, their noise controls, coach7_v3): the one logged design iteration of the arm v4
work, 2026-12-13. Plan: armv4/PLAN-V4-ITERATION-2026-12-13.md section 2. New file, registered by name; variants_improve9.py and
everything earlier or frozen stay as they are.

Base: Handover6 with rule R (range) off, as handover8 and handover9, on coach v7 (coach v5 skill L plus K, keep a picked weapon).

  T  FIGHT TRIGGER. handover10: reflex first in every fight, from the coach's engage onset (an engage step, not travel_aiming, after
     at least HANDOVER_HOLD quiet steps), as handover_v3. handover10s (explaining arm): coach first in every fight, handover after
     STALL_STEPS loaded contact steps without an own hit, read on coach owned steps only (v9's stall, unchanged).
  R  RESOURCE CHAIN STARTED. No handover starts, and a running one ends, while the coach holds an item intention (an item or a supply
     it walks to) or its weapon state says it has no usable ammunition (no_ammo, unarmed, fallback). A magazine that only needs a
     reload ("dry") is not included; the reload is handled by W. When R or S ends a handover inside a fight, the handover may start
     again in the same fight once the condition has cleared (reflex first fights only).
  W  WEAPON. On a seat step next_weapon is the coach's when the coach's rule of the step is an in fight weapon rule (R1_EMPTY_IN_FIGHT,
     R2_EVADE_LOW_HEALTH), otherwise the seat logic's own choice; reload is the coach's or the seat logic's; use is the coach's.
     reflex_v3 leaves a weapon it will not fire by itself, so the seat never stands on a weapon it refuses (D123, D129).
  P  POSTURE. On a seat step crouch is the coach's crouch of the step (D122); jump is the seat logic's.
  S  SURVIVAL. S1 off. The coach's low_health belief ends a handover only on a step with no enemy in view, and never blocks a start
     (D98, D108, D112, D135 against D107, D113).
  H4 the plan step hold of v9 is kept (P1 end, then no start for HOLD_STEPS while the coach holds a plan intention, unless it is hit).
  K  coach v7 (mixlab/coach_v7.py); the lone coach7_v3 arm has it too.

NOISE CONTROL. The uniform random actor stands in the reflex seat for move, turn, pitch, look and fire. The seat's side keys
(next_weapon, reload, jump) come from the same W and P functions with a SHADOW reflex_v3 as the seat logic: an instance built from the
same game config and capabilities, reset with the same seed, told the same ownership, stepped on the same observation. The mix and its
control therefore share the weapon, reload and posture logic, and differ in aim, movement and trigger only.

RULE (binding): no rule reads a game id, map, bug id, gate, oracle, seed, weapon NAME or an adapter specific observation key. The
arbitration reads the coach (rule, trace, beliefs, intention) and the observation, never the reflex seat's state.

  handover10_v3  / noisehandover10_v3    T reflex first, R, W, P, S, H4, coach v7
  handover10s_v3 / noisehandover10s_v3   T coach first with stall, the rest identical
  coach7_v3                              coach v7 alone
"""
from __future__ import annotations

from core_reflex import arms as A

from . import coach_v7
from .arms_ext import REGISTRY, RandomReflex
from .variants_improve5 import PLAN_ATTRS, PLAN_RULES
from .variants_improve6 import Handover6, _mk
from .variants_improve9 import FIGHT_WEAPON_RULES, HOLD_STEPS, STALL_STEPS, _contact, _loaded, _own_hit

NO_AMMO_STATES = ("no_ammo", "unarmed", "fallback")


class Handover10(Handover6):
    name = "handover10"
    trigger = "reflex"
    rule_r = False
    rule_p2 = False
    coach_skills = ("L",)

    def _fresh(self) -> dict:
        d = super()._fresh()
        d.update(fights=0, fights_reflex_first=0, fights_coach_first=0, stall_handovers=0, restarts=0, h4_blocked=0,
                 r_ends=0, r_blocked=0, s_low_out_ends=0, low_in_contact_kept=0, p1_ends=0, w_bare_blocked=0, w_bare_ends=0,
                 w_coach_nw=0, w_seat_nw=0, w_reload_coach=0, w_reload_seat=0, p_crouch_steps=0, k_keeps=0)
        return d

    def bind(self, env, caps) -> None:
        super().bind(env, caps)                                  # Handover6.bind: coach v5 (L) and the act wrapper
        self.coach.__class__ = coach_v7.v7_class(type(self.coach))
        self.coach.v7_setup(True)
        self.shadow = None
        if isinstance(self.reflex, RandomReflex):                # noise control: the seat logic is a shadow reflex_v3
            self.shadow = A.ProgrammedReflexV3(self.reflex.cfg, caps)
        self._life()

    def _logic(self):
        return self.shadow if self.shadow is not None else self.reflex

    def _life(self) -> None:
        self.fight_n = 0
        self.quiet = A.HANDOVER_HOLD
        self.coach_first = False
        self.stall = 0
        self.hold_left = 0
        self.prev_hf = None
        self.in_fight = False
        self.restart_ok = False
        self.onset = False

    def reset(self, seed) -> None:
        super().reset(seed)
        if getattr(self, "shadow", None) is not None:
            self.shadow.reset(seed)
        self._life()

    def dead_step(self) -> None:
        super().dead_step()
        if getattr(self, "shadow", None) is not None:
            self.shadow.dead_step()
        self._life()

    def _plan_held_raw(self) -> bool:
        return any(getattr(self.coach, k, None) is not None for k in PLAN_ATTRS)

    def _resource(self, b) -> bool:
        it = getattr(self.coach, "intention", None)
        if isinstance(it, dict) and it.get("kind") in ("item", "supply"):
            return True
        return b.get("weapon_state") in NO_AMMO_STATES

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
        if getattr(self.coach, "v7_flag", None) == "K":
            self.counters["k_keeps"] += 1
        flags: dict = {}
        contact = _contact(obs)

        if engage:
            if self.quiet >= A.HANDOVER_HOLD and not self.active:
                self.fight_n += 1
                self.counters["fights"] += 1
                self.in_fight = True
                self.restart_ok = False
                self.coach_first = self.trigger == "stall"
                self.counters["fights_coach_first" if self.coach_first else "fights_reflex_first"] += 1
                self.stall = 0
                self.onset = True
            self.quiet = 0
        else:
            self.quiet += 1
            if self.quiet >= A.HANDOVER_HOLD:
                self.in_fight = False
                self.restart_ok = False

        low = bool(b.get("low_health"))
        plan_step = isinstance(rule, str) and rule.startswith(PLAN_RULES)
        bare = bool(getattr(self.coach, "v4_bare", False))
        resource = self._resource(b)
        if self.hold_left > 0:
            if not self._plan_held_raw() or hurt_now:
                self.hold_left = 0
            else:
                self.hold_left -= 1
        hold = self.hold_left > 0
        block = plan_step or bare or resource
        started = False
        ended = None
        if rule in A.END_AT_ONCE or block:
            why = "plan_step" if plan_step else "bare" if bare else "resource" if resource else None
            if self.active:
                ended = self._end()
                if why == "plan_step":
                    self.counters["p1_ends"] += 1
                    self.hold_left = HOLD_STEPS
                elif why == "bare":
                    self.counters["w_bare_ends"] += 1
                elif why == "resource":
                    self.counters["r_ends"] += 1
                    self.restart_ok = self.in_fight
                if why:
                    flags["xend"] = why
            elif why and engage:
                key = {"bare": "w_bare_blocked", "resource": "r_blocked"}.get(why, "p_blocked")
                self.counters[key] += 1
                flags["xblk"] = why
                if why == "resource" and not self.coach_first:
                    self.restart_ok = self.in_fight          # the fight may go to the reflex once the chain is done
        elif self.active and low and not contact:
            ended = self._end()
            self.counters["s_low_out_ends"] += 1
            self.restart_ok = self.in_fight
            flags["xend"] = "low_out"
        elif engage:
            if self.active and low:
                self.counters["low_in_contact_kept"] += 1
            if not self.active:
                want = False
                if self.coach_first:
                    if _contact(obs) and _loaded(obs) and not _own_hit(obs):
                        self.stall += 1
                    else:
                        self.stall = 0
                    if self.stall >= STALL_STEPS:
                        want = True
                        self.counters["stall_handovers"] += 1
                        flags["xstall"] = 1
                elif getattr(self, "onset", False) or self.restart_ok:
                    want = True
                    if not getattr(self, "onset", False):
                        self.counters["restarts"] += 1
                        flags["xrestart"] = 1
                if want and hold:
                    self.counters["h4_blocked"] += 1
                    flags["xblk"] = "hold"
                elif want and low and not contact:
                    flags["xblk"] = "low_out"
                    self.restart_ok = self.in_fight and not self.coach_first
                elif want:
                    self.active, started = True, True
                    self.counters["handovers"] += 1
                    self.stall = 0
                    self.restart_ok = False
            self.calm = 0
        elif self.active:
            self.calm += 1
        if not engage and not self.active and self.coach_first and self.quiet < A.HANDOVER_HOLD:
            if _contact(obs) and _loaded(obs) and not _own_hit(obs):
                self.stall += 1
            else:
                self.stall = 0
        self.onset = False

        owns = self.active
        self._own(move=owns, view=owns)
        r = self.reflex.step(obs, owns=owns)
        if self.shadow is not None:
            self.shadow.own_now_move, self.shadow.own_now_view = bool(owns), bool(owns)
            lr = self.shadow.step(obs, owns=owns)
        else:
            lr = r
        if owns:
            self.cur_len += 1
            self.counters["reflex_owned"] += 1
            self.counters["handover_steps"] += 1
            owner = "reflex"
            if (rule not in (A.ENGAGE,) + A.END_AT_ONCE or travel) and self.calm >= A.HANDOVER_HOLD:
                ended = self._end()
            if rule in FIGHT_WEAPON_RULES:
                nw = c.next_weapon
                self.counters["w_coach_nw"] += int(bool(nw))
            else:
                nw = lr.next_weapon
                self.counters["w_seat_nw"] += int(bool(nw))
            rl = 1 if (c.reload or lr.reload) else 0
            self.counters["w_reload_coach"] += int(bool(c.reload))
            self.counters["w_reload_seat"] += int(bool(lr.reload) and not c.reload)
            self.counters["p_crouch_steps"] += int(bool(c.crouch))
            out = r.replace(next_weapon=nw, reload=rl, use=c.use, crouch=c.crouch, jump=lr.jump)
            if (out.next_weapon, out.reload, out.use, out.crouch, out.jump) != (r.next_weapon, r.reload, r.use, r.crouch, r.jump):
                flags["xW"] = 1
        else:
            self.counters["coach_owned"] += 1
            out, owner = c, "coach"
        self.info = {"owner": owner, "rule": rule, "ho": int(owns), "ho_start": int(started), "tr": int(travel),
                     **(self.reflex.info or {}), **flags,
                     "xL": getattr(self.coach, "v4_flag", None), "xK": getattr(self.coach, "v7_flag", None),
                     "xint": trace.get("intention"), "xfight": self.fight_n, "xcf": int(self.coach_first),
                     "xstl": self.stall, "xlow": int(low), "xres": int(resource), "xcon": int(contact)}
        if ended is not None:
            self.info["ho_len"] = ended
        self.info["ho_open"] = self.cur_len if self.active else 0
        return out


class Handover10S(Handover10):
    name = "handover10s"
    trigger = "stall"


def _mk_coach7(name):
    def mk(launch_seed, game):
        return coach_v7.coach_arm(name, launch_seed, game, True)
    return mk


REGISTRY["handover10_v3"] = _mk(Handover10)
REGISTRY["noisehandover10_v3"] = _mk(Handover10, noise=True)
REGISTRY["handover10s_v3"] = _mk(Handover10S)
REGISTRY["noisehandover10s_v3"] = _mk(Handover10S, noise=True)
REGISTRY["coach7_v3"] = _mk_coach7("coach7_v3")
