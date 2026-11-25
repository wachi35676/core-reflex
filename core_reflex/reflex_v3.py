"""ProgrammedReflexV3: the CORE reflex, version 3 (analysis/DIAGNOSIS-V3.md, analysis/V3-ITERATIONS.md). No training.

It is a subclass of the frozen v2 class and keeps its perception, noise model, fire gate (3 deg at the start of the
step, bursts of 3 to 7), efference copy of own motion, two phase gain (0.6 acquisition, 0.95 pursuit) and search modes.
Only obs["perceived"] is read, aim is always 0, the layer reaction delay and turn cap are untouched.

Why v3. The student watched v2: the crosshair left the target by itself, and a person would hold the aim and track the
target for a while. The diagnosis measured that 20.7 percent of on target steps end off target, mostly because the
target moves faster than the lead predicts at close range, and that the body retreats at close range (back key on 47
percent of the fight steps under 6 m). The five changes, each a plausible human habit:

  1. Lead from the LAST measured angular rate of the target plus half of its latest change, times lead_target. A person
     extrapolates the motion they just saw (smooth pursuit follows the velocity of the last 100 to 150 ms), they do not
     average it over many steps. The estimate is kept only on consecutive steps on the same target id.
  2. Close range demand. A target under 12 m crosses 1.6 to 3.1 deg per step, so with the crosshair off target the
     strafe key is released with chance 0.5 per step, and strafe segments under 12 m last 2 to 6 steps. Arena players
     stop jinking to line up a close shot.
  3. Back off rule. A person backs off only when an enemy is in their face: a back segment may start only under 3 m, with
     chance 0.3, never while on target, and is cancelled once the enemy is over 4 m away.
  4. Hold latch. After 2 consecutive on target steps, for the next 3 steps no new strafe reversal, back segment, stop
     or plant is started and a strafe or forward key is kept: a person holds aim and movement steady while a shot is
     lined up. A latched body never keeps a back key or a stand (review P1-1): a strafe segment is drawn instead.
  5. Tremor while holding the aim is about 0.3 to 1 deg: tracking noise floor 0.5 deg (v2: 1.0), signal part still 0.08.
"""
from __future__ import annotations

import math
from typing import Any, Mapping

from ufa.aim import direction, look_to_discrete
from ufa.contract import MOVE_BACK, MOVE_FORWARD, MOVE_NONE, Action, wrap_deg

from .config_v3 import CONFIGS_V3, PARAMS_V3, GameConfigV3, ReflexParamsV3
from .reflex_v1 import STRAFE, _num
from .reflex_v2 import ProgrammedReflexV2


class ProgrammedReflexV3(ProgrammedReflexV2):
    def __init__(self, cfg: GameConfigV3 | str = "open_quartz", caps: Mapping[str, Any] | None = None,
                 params: ReflexParamsV3 = PARAMS_V3) -> None:
        cfg = CONFIGS_V3[cfg] if isinstance(cfg, str) else cfg
        super().__init__(cfg, caps, params)
        self.can_reload = bool(((caps or {}).get("actions") or {}).get("reload", False))   # the game declares reload

    # ---------------------------------------------------------------- generic game features (config driven)
    def _tol(self, dist_m: float) -> float:
        """Fire tolerance in degrees: min(fire_tol_deg, k * atan(target_halfwidth_m / dist)). Plain fire_tol_deg when k or
        the halfwidth is not positive. On Open Quartz the halfwidth is huge, so this is exactly fire_tol_deg."""
        c = self.cfg
        if c.fire_tol_k <= 0.0 or c.target_halfwidth_m <= 0.0:
            return c.fire_tol_deg
        return min(c.fire_tol_deg, c.fire_tol_k * math.degrees(math.atan(c.target_halfwidth_m / max(dist_m, 1e-6))))

    @property
    def tick_lag_eff(self) -> float:
        """The unseen last tick of the previous look as a share of a look: 1 / ticks_per_step from the config."""
        t = self.cfg.ticks_per_step
        return 1.0 / t if t > 0 else self.p.tick_lag

    # ---------------------------------------------------------------- lifecycle
    def _clear2(self) -> None:
        super()._clear2()
        self._rate: tuple[float, float] | None = None        # last measured target angular rate, deg per step
        self._rate_prev: tuple[float, float] | None = None   # the rate one step earlier
        self._on_streak = 0                                  # consecutive on target steps on the current target
        self._latch_left = 0                                 # steps still latched after the on target steps ended
        self.latched = False
        self._lead = (0.0, 0.0)
        self._last_rl = -10 ** 6

    def _drop_track(self) -> None:
        self._rate = self._rate_prev = None
        self._on_streak = 0
        self._latch_left = 0
        self.latched = False
        self._lead = (0.0, 0.0)

    # ---------------------------------------------------------------- hold latch
    def _update_latch(self, err_deg: float, tol: float | None = None) -> bool:
        """Advance the latch with this step's start of step error. Latched while at least latch_on_steps consecutive
        on target steps are running, and for latch_hold_steps steps after they end."""
        p = self.p
        if err_deg <= (self.cfg.fire_tol_deg if tol is None else tol):
            self._on_streak += 1
        else:
            self._on_streak = 0
        if self._on_streak >= int(p.latch_on_steps):
            self._latch_left = int(p.latch_hold_steps)
            return True
        if self._latch_left > 0:
            self._latch_left -= 1
            return True
        return False

    # ---------------------------------------------------------------- fire (v2 burst logic, plant only when not latched)
    def _fire3(self, err: float, latched: bool, tol: float | None = None) -> tuple[int, bool]:
        p = self.p
        tol = self.cfg.fire_tol_deg if tol is None else tol
        self._stop_why = None
        planted = self._plant
        if self.pause_left > 0:
            self.pause_left -= 1
            self._stop_why = "pause"
            return 0, False
        if self.in_burst and err > p.fire_stop_deg:
            self._stop_why = "err_over_stop"
            self.in_burst = False
            self.burst_left = 0
            self._plant = False
            self.pause_left = self.rng.randint(*p.pause)
            return 0, False
        if err > tol:
            self._stop_why = "err_over_tol"
            return 0, planted
        if not self.in_burst:
            self.in_burst = True
            self.burst_left = self.rng.randint(*p.burst)
            self._plant = (not latched) and self.rng.random() < p.plant_p      # no new plant while the latch holds
            planted = self._plant
        self.burst_left -= 1
        if self.burst_left <= 0:
            self._stop_why = "burst_end"
            self.in_burst = False
            self._plant = False
            self.pause_left = self.rng.randint(*p.pause)
        return 1, planted

    # ---------------------------------------------------------------- fight movement
    def _fight_move3(self, dist_m: float, stuck: bool, err_deg: float, latched: bool, tol: float | None = None) -> int:
        p, cfg = self.p, self.cfg
        tol = cfg.fire_tol_deg if tol is None else tol
        if self.seg_move == MOVE_BACK and dist_m > p.back_cancel_m and not stuck:
            self.seg_left = 0                                  # the enemy is no longer in your face: stop backing off
        if stuck:
            self.seg_left = 0
        elif self.seg_left <= 0 and self.seg_started and not latched and self.rng.random() < p.switch_p:
            self._flip()
        if self.seg_left <= 0:
            self.seg_started = True
            self.seg_id += 1
            lo_len, hi_len = ((int(p.close_seg_lo), int(p.close_seg_hi)) if dist_m < p.close_m else p.seg)
            if latched and not stuck:
                # latched: keep only a strafe or forward key. A back key, a stand or a pause is never kept or started,
                # a strafe segment is drawn instead (no new back segment, stop or plant while the aim is held).
                self.seg_left = self.rng.randint(lo_len, hi_len)
                if self.seg_move in (MOVE_NONE, MOVE_BACK):
                    self.seg_move = self.strafe_dir
            elif self.rng.random() < p.pause_seg_p:
                self.seg_move = MOVE_NONE
                self.seg_left = self.rng.randint(*p.pause_seg)
            else:
                self.seg_left = self.rng.randint(lo_len, hi_len)
                if dist_m > cfg.band_m[1]:
                    self.seg_move = MOVE_FORWARD if self.rng.random() < p.band_move_p else self.strafe_dir
                elif dist_m < p.back_edge_m and err_deg > tol:
                    self.seg_move = MOVE_BACK if self.rng.random() < p.back_p else self.strafe_dir
                else:
                    self.seg_move = self.strafe_dir
        self.seg_left -= 1
        return self.seg_move

    # ---------------------------------------------------------------- the step
    def step(self, obs: Mapping[str, Any], owns: bool = True) -> Action:
        s = obs.get("self") or {}
        if s.get("alive") is False or s.get("pos") is None:
            self.dead_step()
            return Action.noop()
        p, cfg = self.p, self.cfg
        self.t += 1
        px, py, pz = (float(v) for v in s["pos"])
        yaw, pitch = float(s["yaw_deg"]), float(s["pitch_deg"])
        extra = obs.get("extra") or {}
        eh = extra.get(cfg.eye_height_key)
        eye_h = float(eh) if _num(eh) else cfg.eye_height_default
        eye = (px, py, pz + eye_h)
        hp = s.get("hp")
        hp_dropped = _num(hp) and self.prev_hp is not None and float(hp) < self.prev_hp - 1e-9
        self.prev_hp = float(hp) if _num(hp) else None

        self.pos_hist.append((px, py))
        stuck = False
        if (len(self.held_hist) == p.stuck_steps and all(self.held_hist)
                and len(self.pos_hist) == p.stuck_steps + 1):
            x0, y0 = self.pos_hist[0]
            if math.hypot(px - x0, py - y0) < p.stuck_m * cfg.units_per_m:
                stuck = True
                self.pos_hist.clear()
                self.pos_hist.append((px, py))
                self.held_hist.clear()
                self._flip()

        chosen = None
        for a in self.perceived(obs):
            by, bp, dist = direction(eye, (a["pos"][0], a["pos"][1], a["pos"][2] + cfg.aim_height))
            if a.get("id") == self.target_id:
                chosen = (-1.0, str(a.get("id")), a, by, bp, dist)
                break
            key = (math.hypot(wrap_deg(by - yaw), bp - pitch), str(a.get("id")))
            if chosen is None or key < chosen[:2]:
                chosen = (key[0], key[1], a, by, bp, dist)

        fire = jump = nw = 0
        err_deg = None
        info: dict[str, Any] = {}
        tags: dict[str, Any] = {}
        if self.dg is not None:
            self.dg.clear()

        if chosen is not None:
            mode = "fight"
            _, _, a, by, bp, dist = chosen
            switched = a.get("id") != self.target_id
            if switched:
                self.target_id = a.get("id")
                self.prev_bearing = None
                self._drop_track()
                self._plant = False
            tpt = (a["pos"][0], a["pos"][1], a["pos"][2] + cfg.aim_height)
            own_fb = (0.0, 0.0)
            if self.prev_bearing is not None and self._prev_eye is not None and self._prev_tpt is not None:
                oy0, op0, _ = direction(self._prev_eye, tpt)                  # own motion alone, last step (fallback)
                own_fb = (wrap_deg(by - oy0), bp - op0)
                ty0, tp0, _ = direction(eye, self._prev_tpt)                  # target motion alone, last step
                tgt = (wrap_deg(by - ty0), bp - tp0)
                self._rate_prev, self._rate = self._rate, tgt                 # the LAST measured rate, no smoothing
            if self._rate is not None:
                r0 = self._rate
                r1 = self._rate_prev if self._rate_prev is not None else r0
                self._lead = (p.lead_target * (r0[0] + p.lead_accel * (r0[0] - r1[0])),
                              p.lead_target * (r0[1] + p.lead_accel * (r0[1] - r1[1])))
            else:
                self._lead = (0.0, 0.0)
            self.prev_bearing = (by, bp)
            self._prev_tpt = tpt
            dist_m = dist / cfg.units_per_m
            ey, ep = wrap_deg(by - yaw), bp - pitch
            tl = self.tick_lag_eff if self.own_prev_view else 0.0
            cy_, cp_ = ey - tl * self._last_look[0], ep - tl * self._last_look[1]
            err_deg = math.hypot(ey, ep)                    # start of step error to the true aim point, no lead

            tol = self._tol(dist_m)
            latched = self._update_latch(err_deg, tol)
            self.latched = latched
            fire, plant_now = self._fire3(err_deg, latched, tol)
            move = self._fight_move3(dist_m, stuck, err_deg, latched, tol)
            why = None
            if plant_now:
                move, why = MOVE_NONE, "plant"
            elif move in STRAFE and not latched and err_deg > p.stop_err_deg:
                sp = (p.close_stop_p if dist_m < p.close_m
                      else (p.stop_p if cfg.band_m[0] <= dist_m <= cfg.band_m[1] else 0.0))
                if sp > 0.0 and self.rng.random() < sp:
                    move, why = MOVE_NONE, "stop"
            tags["rel"] = why
            tags["lt"] = int(latched)

            ff = self._own_ff(s, move, yaw, eye, tpt, by, own_fb)
            phase = "acq" if err_deg > p.acq_deg else "pur"
            g = p.gain_acq if phase == "acq" else p.gain_pur
            cmd = (g * cy_ + ff[0] + self._lead[0],
                   self._clamp_pitch_cmd(pitch, g * cp_ + ff[1] + self._lead[1]))
            look = self._look(cmd[0], cmd[1], tracking=True)
            tags["ph"] = phase
            if self.dg is not None:
                self.dg.update(target=a.get("id"), switched=bool(switched), dist_m=dist_m, by=by, bp=bp, ey=ey, ep=ep,
                               err=err_deg, cmd=cmd, look=look, ff=ff, ang_t=self._lead, phase=phase,
                               in_burst=self.in_burst, plant=plant_now, fire=int(fire), rel=why, latched=latched)
            if self.can["jump"] and self.rng.random() < p.jump_p:
                jump = 1
            self.mem_left = p.memory_steps
            self.mem_point = tpt
            self.last_seen = (float(a["pos"][0]), float(a["pos"][1]))
            self.last_seen_t = self.t
            self.hit_left = 0.0
            self.heading = None
            info["target"] = a.get("id")
            info["dist_m"] = round(dist_m, 2)
        else:
            self.target_id = None
            self.prev_bearing = None
            self._drop_track()
            self.burst_left = 0
            self.in_burst = False
            self.pause_left = 0
            self.seg_left = 0
            self._plant = False
            if hp_dropped and self.hit_left <= 0.0:
                self.hit_left = p.hit_turn_deg
                self.hit_sign = self.rng.choice((-1.0, 1.0))
            if self.hit_left > 0.0:
                mode = "turn_hit"
                d = min(p.hit_turn_max, self.hit_left)
                self.hit_left -= d
                look = self._look(self.hit_sign * d, self._clamp_pitch_cmd(pitch, p.hit_level_gain * (0.0 - pitch)))
                move = MOVE_NONE
                self.heading = None
            elif self.mem_left > 0 and self.mem_point is not None:
                mode = "memory"
                self.mem_left -= 1
                by, bp, _ = direction(eye, self.mem_point)
                bp = max(-p.mem_pitch_limit, min(p.mem_pitch_limit, bp))
                look = self._look(p.memory_gain * wrap_deg(by - yaw),
                                  self._clamp_pitch_cmd(pitch, p.memory_gain * (bp - pitch)))
                move = MOVE_FORWARD
                self.heading = None
            else:
                mode = "wander"
                if self.heading is None or self.heading_timer <= 0 or stuck:
                    self._new_heading(px, py, yaw)
                self.heading_timer -= 1
                cy = max(-p.wander_max, min(p.wander_max, p.wander_gain * wrap_deg(self.heading - yaw)))
                look = self._look(cy, p.level_gain * (0.0 - pitch))
                move = MOVE_FORWARD

        rl = 0
        weapon = s.get("weapon")
        reloading = bool(extra.get(cfg.reload_key) or extra.get(cfg.reload_key_fallback))
        mag, res = s.get("ammo_mag"), s.get("ammo_reserve")
        holding_melee = weapon in cfg.melee_weapons
        holding_skip = weapon in cfg.skip_weapons
        if (self.can_reload and not reloading and _num(mag) and _num(res) and float(res) > 0
                and self.t - self._last_rl >= cfg.reload_gap):
            low = (chosen is None and cfg.mag_size > 0 and cfg.reload_frac > 0
                   and float(mag) < cfg.reload_frac * cfg.mag_size)
            if float(mag) <= 0 or low:
                rl = 1
                self._last_rl = self.t
        if fire and (reloading or holding_skip
                     or (holding_melee and info.get("dist_m", 1e9) >= cfg.melee_range_m)):
            fire = 0                       # not while reloading, never a skip weapon, a melee weapon only close
        if self.can["next_weapon"] and cfg.next_weapon_on_empty:
            gap = cfg.melee_leave_gap if holding_melee else p.next_weapon_gap
            want = holding_skip or holding_melee or (self._empty(s) and not rl and not reloading)
            if want and self.t - self.last_nw >= gap:
                nw = 1
                self.last_nw = self.t

        self._prev_eye = eye
        if chosen is None:
            self._prev_tpt = None
        self._last_move = move
        self._last_look = tuple(look)
        self.own_prev_move, self.own_prev_view = self.own_now_move, self.own_now_view
        self.held_hist.append(bool(owns and move != MOVE_NONE))
        act = Action(move=move if self.can["move"] else 0, look=look, fire=fire if self.can["fire"] else 0,
                     jump=jump, next_weapon=nw, reload=rl)
        if not self.can["look"]:
            act = look_to_discrete(act, turn_deg=self.turn_deg, cap_deg=p.cap_deg_step)
        self.info = {"mode": mode, "err": None if err_deg is None else round(err_deg, 3), "fire": int(fire),
                     "seg": self.seg_id, **tags, **info}
        return act
