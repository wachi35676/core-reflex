"""split v3 (arms split_v3, noisesplit_v3, noisesplitna_v3): a division of labour mix with NO handover, arm v4 work, D142 of
2026-12-13. Plan: armv4/PLAN-SPLIT-2026-12-13.md. New file, registered by name; variants_improve10.py and everything earlier or frozen
stay as they are.

Why (D142, from D105 to D141): every earlier mix arm is a handover, one body controls the whole agent at a time. The losses come from
that (the reflex takes the coach's legs, route, weapon and trigger budget with the fight); the wins come from the two bodies working at
once on different jobs (the coach walks to the pickup, the reflex fires the gun).

Base: Handover10's bind only (coach v7 = coach v5 skill L plus K, keep a picked weapon; reflex_v3; a shadow reflex_v3 in the control).
The handover arbitration of Handover10 is not used: step() below replaces it.

On EVERY alive step the coach is stepped (its beliefs, desires and intentions run every step) and so is the reflex.
  COACH   legs (move, strafe), route and goals, stance (crouch), weapon choice (next_weapon), reload and use, on every step; the
          view and the trigger on every step on which the reflex does not have them.
  REFLEX  view (turn, pitch, look, aim) and trigger (fire) on every step on which an enemy is in view (the authoritative
          perceivable target list is non empty: alive, los True, hostile not False; the same predicate the reflex itself fights on).
  JUMP    on a reflex view step: the coach's jump OR the reflex's jump. Jump is both a leg key (the coach's route over ledges and
          obstacles, which must not be dropped) and a fight key (the airborne hits and kills that only the mixes and the reflex reached:
          OA8-RP03 D112, W9-RP03 D118, quest_for_nothing D132). Otherwise the coach's.
  U       USABLE WEAPON GUARD (D123, D129: the reflex refuses to fire some weapons, so a reflex trigger on such a weapon is a deadlock).
          On an enemy in view step the view and trigger stay the coach's when the weapon in hand is one the seat logic will not fire
          (a member of the frozen reflex game config's skip_weapons), a melee weapon (the config's melee_weapons; melee fighting needs
          the legs, which are the coach's), or the coach holds bare hands (coach skill L, v4_bare). Weapons are compared only as
          members of the frozen config's own lists; no name is read here. The guard reads the observation and the config, never the
          seat's state, so the mix and its control apply it identically.

NOISE CONTROLS. noisesplit_v3: the uniform random actor stands where the reflex stands: on every reflex view step its turn, pitch, aim,
look and fire are used (exactly the view fields the mix takes from the reflex; its aim bit is passed through, as in every earlier
control, v10 included). The jump side key comes from a SHADOW reflex_v3 (built from the same config and capabilities, reset with the
same seed, told the same ownership, stepped on the same observation), as the v10 control does. noisesplitna_v3 (explaining control,
not used by any bar): the same with the random actor's aim bit cleared, so the core aim macro can never turn the view or decide the
trigger for it. The count of reflex view steps on which the random aim bit was set is logged (counter n_aim_seat).

RULE (binding): no rule reads a game id, map, bug id, gate, oracle, seed, weapon NAME or an adapter specific observation key.
"""
from __future__ import annotations

from core_reflex import arms as A

from .arms_ext import REGISTRY
from .variants_improve6 import _mk
from .variants_improve9 import _contact
from .variants_improve10 import Handover10

VIEW_FIELDS = ("turn", "pitch", "aim", "look", "fire")


class Split3(Handover10):
    name = "split"
    clear_aim = False                     # noisesplitna only

    def _fresh(self) -> dict:
        d = super()._fresh()
        d.update(view_steps=0, seat_steps=0, seat_segments=0, u_skip=0, u_melee=0, u_bare=0, seat_fire=0, seat_fire_coach_wanted=0,
                 seat_fire_dropped=0, seat_fire_added=0, seat_jump_seat=0, seat_jump_coach=0, seat_coach_aim_dropped=0, n_aim_seat=0,
                 coach_fire_free=0, k_keeps=0)
        return d

    def _life(self) -> None:
        super()._life()
        self.seat_prev = False

    def _guard(self, obs, b) -> str | None:
        """U: the reason the coach keeps view and trigger on an enemy in view step, or None."""
        if bool(getattr(self.coach, "v4_bare", False)):
            return "bare"
        cfg = getattr(self._logic(), "cfg", None)
        w = (obs.get("self") or {}).get("weapon")
        if cfg is None or w is None:
            return None
        if w in (getattr(cfg, "skip_weapons", None) or ()):
            return "skip"
        if w in (getattr(cfg, "melee_weapons", None) or ()):
            return "melee"
        return None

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
        c = self.coach.act(obs)                                  # the coach's BDI cycle runs on every alive step
        trace = getattr(self.coach, "last_trace", None) or {}
        rule = trace.get("rule")
        b = getattr(self.coach, "b", None) or {}
        if getattr(self.coach, "v7_flag", None) == "K":
            self.counters["k_keeps"] += 1
        view = _contact(obs)
        why = self._guard(obs, b) if view else None
        seat = view and why is None
        flags: dict = {}
        if view:
            self.counters["view_steps"] += 1
        if why:
            self.counters["u_" + why] += 1
            flags["xU"] = why
        self._own(move=False, view=seat)
        r = self.reflex.step(obs, owns=False)
        if self.shadow is not None:
            self.shadow.own_now_move, self.shadow.own_now_view = False, bool(seat)
            lr = self.shadow.step(obs, owns=False)
        else:
            lr = r
        started = False
        ended = None
        if seat:
            if not self.active:
                self.active, started = True, True
                self.counters["seat_segments"] += 1
                self.counters["handovers"] += 1
            self.cur_len += 1
            self.counters["seat_steps"] += 1
            self.counters["reflex_owned"] += 1
            self.counters["handover_steps"] += 1
            v = {k: getattr(r, k) for k in VIEW_FIELDS}
            if v["aim"]:
                self.counters["n_aim_seat"] += 1
                if self.clear_aim:
                    v["aim"] = 0
            jump = 1 if (c.jump or lr.jump) else 0
            out = c.replace(jump=jump, **v)
            self.counters["seat_fire"] += int(bool(out.fire))
            self.counters["seat_fire_coach_wanted"] += int(bool(c.fire))
            self.counters["seat_fire_dropped"] += int(bool(c.fire) and not out.fire)
            self.counters["seat_fire_added"] += int(bool(out.fire) and not c.fire)
            self.counters["seat_jump_seat"] += int(bool(lr.jump))
            self.counters["seat_jump_coach"] += int(bool(c.jump))
            self.counters["seat_coach_aim_dropped"] += int(bool(c.aim) and not out.aim)
            owner = "reflex"
        else:
            if self.active:
                ended = self._end()
            self.counters["coach_owned"] += 1
            self.counters["coach_fire_free"] += int(bool(c.fire))
            out, owner = c, "coach"
        self.info = {"owner": owner, "rule": rule, "ho": int(seat), "ho_start": int(started), "tr": 0,
                     **(self.reflex.info or {}), **flags,
                     "xL": getattr(self.coach, "v4_flag", None), "xK": getattr(self.coach, "v7_flag", None),
                     "xint": trace.get("intention"), "xcon": int(view)}
        if ended is not None:
            self.info["ho_len"] = ended
        self.info["ho_open"] = self.cur_len if self.active else 0
        return out


class Split3NA(Split3):
    name = "splitna"
    clear_aim = True


REGISTRY["split_v3"] = _mk(Split3)
REGISTRY["noisesplit_v3"] = _mk(Split3, noise=True)
REGISTRY["noisesplitna_v3"] = _mk(Split3NA, noise=True)
