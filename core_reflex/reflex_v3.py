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

Generic game features added on the games-dev branch (Dust Corridor). Each one is read from the game config with getattr and a
neutral default, so Open Quartz and Cube 2 (plain GameConfigV3) take exactly the code path they took before:

  6. Fire window, tol = clamp(fire_tol_k * atan(halfwidth / dist), fire_tol_min_deg, fire_tol_deg). A person fires when the
     crosshair is roughly over the target, within about a crosshair's width, not only when it sits on the exact chest centreline,
     so the window is a little wider than the chest (k > 1) and never tighter than a floor a hand can hold (fire_tol_min_deg).
  7. Recoil control. The reflex measures its own view kick (realised view change minus the look it commanded, on steps where its
     own fire was applied, from its own state only) as an EMA, and on firing steps pulls the view down by recoil_comp_gain times
     the expected kick. A person learns a weapon's pattern and compensates most but never all of it (gain under 1). The term is
     part of the commanded look, so it stays under the layer's turn cap and gets the same motor noise. Yaw gets the same term while
     its EMA is over recoil_comp_yaw_min_deg. The estimate is reset when the weapon changes.
  8. Stop and shoot at long range (far_stop_p). The frozen stop rule only releases a strafe key inside the distance band, so a body
     that meets an enemy beyond the band fires on the run. A person stops to take a long shot: beyond the band, with the crosshair
     outside the fire window and no hold latch, any move key is released with chance far_stop_p per step.
  9. Stuck bodies (stuck_fast_steps, stuck_turn_min_deg). A person notices within about half a second that the body is not moving
     and turns away from the wall or corner: the stuck test runs over the last stuck_fast_steps steps instead of 6, the new heading
     is 90 to 180 degrees off (never the last seen enemy), and a blocked walk to the last seen point is given up.
  11. Hit threshold (hit_drop_min, Xonotic only). A person feels a blow, not the slow rotting of health above 100 (1 point a second, so under
      one point a step). Only a health drop of more than hit_drop_min in one step starts the turn toward a hit. 0 keeps the frozen rule (any drop).
  10. Weapon preference (cube-dev, weapon_slots and weapon_pref, only on the Cube 2 config). In a lull (no perceived enemy) a body that
      owns a gun it would rather hold than the one in hand (the game's per gun ammo list, extra.ammo_all) presses next_weapon every
      next_weapon_gap steps until it holds the best one. Pick-ups do not select the gun in Cube 2. Guns not on the list that the cycle
      passes (the fist, a skip weapon) are left again on the way.
  11. Empty-gun end state. A body holding the fist leaves it only when it owns a gun it would fire (not melee, not a skip weapon) with
      ammo; with only the fist and a skip gun it stays on the fist instead of cycling fist, launcher, fist for ever.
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
        c = self.cfg
        self._rc_gain = float(getattr(c, "recoil_comp_gain", 0.0))          # 0 = recoil control off (Open Quartz, Cube 2)
        self._rc_alpha = float(getattr(c, "recoil_comp_alpha", 0.3))
        self._rc_yaw_min = float(getattr(c, "recoil_comp_yaw_min_deg", 0.2))
        self._rc_outlier = float(getattr(c, "recoil_outlier_deg", 8.0))
        self._ext_log = hasattr(c, "recoil_comp_gain")                      # extra per step log keys only for the games-dev configs
        sf = int(getattr(c, "stuck_fast_steps", 0))
        self._stuck_n = min(sf, self.p.stuck_steps) if sf > 0 else self.p.stuck_steps    # steps without moving that make a body stuck
        self._stuck_turn = float(getattr(c, "stuck_turn_min_deg", 0.0))     # 0 = the frozen heading choice
        self._far_stop_p = float(getattr(c, "far_stop_p", 0.0))             # 0 = no stop and shoot beyond the band (the frozen rule)
        self._hit_min = float(getattr(c, "hit_drop_min", 0.0))              # 0 = any health drop is a hit (the frozen rule). Xonotic: health rot is not a hit
        self._hit_evade = bool(getattr(c, "hit_evade", False))              # False = stand still during the turn toward a hit (the frozen rule)
        self._hit_cue_sd = float(getattr(c, "hit_dir_cue_sd_deg", 0.0))     # 0 = turn a random way (the frozen rule). > 0: coarse damage direction cue
        self._hit_strafe = MOVE_NONE
        self._w_slots = tuple(getattr(c, "weapon_slots", ()))               # () = no weapon preference (Open Quartz, Dust Corridor)
        self._w_pref = tuple(getattr(c, "weapon_pref", ()))
        self._w_key = str(getattr(c, "weapon_ammo_key", "ammo_all"))
        self._fire_pulse = bool(getattr(c, "fire_release_pulse", False))    # False = hold fire during burst (frozen rule). True = release 1 step when obs extra.fire_needs_release is True
        self._melee_close = bool(getattr(c, "melee_close", False))          # False = frozen band_m movement. True = close in when holding a melee weapon outside melee_range_m

    def _own_ff(self, s: Mapping[str, Any], move: int, yaw: float, eye, tpt, by: float,
                fallback: tuple[float, float]) -> tuple[float, float]:
        """The frozen v2 own motion term, with the obs vel turned into units per second first when the game config says its vel is not (vel_scale, the
        original Cube reports the engine's dimensionless vel). vel_scale 1.0, the default of every other game, takes the unchanged v2 path."""
        vs = float(getattr(self.cfg, "vel_scale", 1.0))
        vel = s.get("vel")
        if vs != 1.0 and isinstance(vel, (list, tuple)):
            s = {**s, "vel": [float(v) * vs if _num(v) else v for v in vel]}
        ff = super()._own_ff(s, move, yaw, eye, tpt, by, fallback)
        gy = float(getattr(self.cfg, "own_ff_gain_yaw", 1.0))        # measured fraction of the predicted own motion bearing change that the body
        gp = float(getattr(self.cfg, "own_ff_gain_pitch", 1.0))      # really realises in one step (1.0 = the unchanged v2 term, every earlier game)
        if gy != 1.0 or gp != 1.0:
            ff = (ff[0] * gy, ff[1] * gp)
        return ff

    def _hit_source(self, obs: Mapping[str, Any]):
        """Aim point of the body that dealt this step's damage, from the game's own damage_taken event (source id) and that actor's position.
        Used ONLY by the hit cue (hit_dir_cue_sd_deg > 0), which a game config turns on only when the game itself tells a player where a blow
        came from (a HUD damage indicator, or the shot is heard), and only as a noisy bearing. None when the event or the actor is missing."""
        src = None
        for e in obs.get("events") or ():
            if e.get("type") == "damage_taken" and e.get("source") is not None:
                src = e.get("source")
        if src is None:
            return None
        for a in obs.get("actors") or ():
            if a.get("id") == src and isinstance(a.get("pos"), (list, tuple)) and len(a["pos"]) >= 3:
                return (float(a["pos"][0]), float(a["pos"][1]), float(a["pos"][2]) + self.cfg.aim_height)
        return None

    def _usable_gun_owned(self, extra: Mapping[str, Any]) -> bool | None:
        """Does the body own a gun it would fire (not a melee weapon, not a skip weapon) with ammo? None when the game gives no per gun
        ammo list (then the caller keeps its old behaviour). The fist reports ammo 1 forever and a launcher in skip_weapons is never
        fired, so without this check an empty pistol sends the body round fist, launcher, fist for ever."""
        if not self._w_slots:
            return None
        ammo = extra.get(self._w_key)
        if not isinstance(ammo, (list, tuple)) or len(ammo) < len(self._w_slots):
            return None
        skip, melee = self.cfg.skip_weapons, self.cfg.melee_weapons
        return any(w not in skip and w not in melee and _num(ammo[i]) and float(ammo[i]) > 0 for i, w in enumerate(self._w_slots))

    def _prefers_other_weapon(self, extra: Mapping[str, Any], weapon: Any) -> bool:
        """True when the body carries a gun it would rather hold (config weapon_pref, best first, with ammo in the game's per gun list)
        than the one in hand. A gun not in the list (the fist or a skip weapon passed on the way round the cycle) always makes it
        press on. False when there is no list, no ammo information or nothing better is owned."""
        if not self._w_slots or not self._w_pref:
            return False
        ammo = extra.get(self._w_key)
        if not isinstance(ammo, (list, tuple)) or len(ammo) < len(self._w_slots):
            return False
        owned = [w for w in self._w_pref if w in self._w_slots and _num(ammo[self._w_slots.index(w)])
                 and float(ammo[self._w_slots.index(w)]) > 0]
        if not owned:
            return False
        best = owned[0]
        if weapon == best:
            return False
        if weapon in self._w_pref and self._w_pref.index(weapon) < self._w_pref.index(best):
            return False
        return True

    # ---------------------------------------------------------------- generic game features (config driven)
    def _tol(self, dist_m: float) -> float:
        """Fire tolerance in degrees: clamp(k * atan(target_halfwidth_m / dist), fire_tol_min_deg, fire_tol_deg). Plain
        fire_tol_deg when k or the halfwidth is not positive. On Open Quartz the halfwidth is huge, so this is exactly
        fire_tol_deg (and fire_tol_min_deg does not exist there)."""
        c = self.cfg
        if c.fire_tol_k <= 0.0 or c.target_halfwidth_m <= 0.0:
            return c.fire_tol_deg
        raw = c.fire_tol_k * math.degrees(math.atan(c.target_halfwidth_m / max(dist_m, 1e-6)))
        lo = getattr(c, "fire_tol_min_deg", 0.0)
        if lo > 0.0:
            raw = max(lo, raw)                      # floor of the fire window (games-dev), off on Open Quartz and Cube 2
        return min(c.fire_tol_deg, raw)

    @property
    def tick_lag_eff(self) -> float:
        """The unseen last tick of the previous look as a share of a look: 1 / ticks_per_step from the config."""
        t = self.cfg.ticks_per_step
        return 1.0 / t if t > 0 else self.p.tick_lag

    # ---------------------------------------------------------------- lifecycle
    def reset(self, seed: int) -> None:
        super().reset(seed)
        self._rc_ema: tuple[float, float] | None = None      # EMA of the view kick per firing step (yaw, pitch), kept across deaths
        self._rc_weapon: Any = None

    def _clear2(self) -> None:
        super()._clear2()
        self._rc_pose: tuple[float, float, int] | None = None   # (yaw, pitch, fire applied) at the start of the last step
        self._rate: tuple[float, float] | None = None        # last measured target angular rate, deg per step
        self._rate_prev: tuple[float, float] | None = None   # the rate one step earlier
        self._on_streak = 0                                  # consecutive on target steps on the current target
        self._latch_left = 0                                 # steps still latched after the on target steps ended
        self.latched = False
        self._lead = (0.0, 0.0)
        self._last_rl = -10 ** 6
        self._prev_fire = 0

    def _drop_track(self) -> None:
        self._rate = self._rate_prev = None
        self._on_streak = 0
        self._latch_left = 0
        self.latched = False
        self._lead = (0.0, 0.0)

    # ---------------------------------------------------------------- recoil control
    def _recoil_sample(self, yaw: float, pitch: float, weapon: Any) -> None:
        """Own kick of the last step: realised view change minus the look the reflex commanded, taken only when the reflex
        owned the view and its fire was applied on that step. EMA with weight recoil_comp_alpha, reset on a weapon change."""
        if weapon != self._rc_weapon:
            self._rc_weapon = weapon
            self._rc_ema = None
            self._rc_pose = None
        pr = self._rc_pose
        if pr is None or not pr[2] or not self.own_prev_view:
            return
        ky = wrap_deg(yaw - pr[0]) - self._last_look[0]
        kp = pitch - pr[1] - self._last_look[1]
        if abs(ky) > self._rc_outlier or abs(kp) > self._rc_outlier:
            return                                                  # a respawn or teleport, not recoil
        e, a = self._rc_ema, self._rc_alpha
        self._rc_ema = (ky, kp) if e is None else (a * ky + (1.0 - a) * e[0], a * kp + (1.0 - a) * e[1])

    def _recoil_term(self) -> tuple[float, float]:
        """Pull down on a firing step: -gain times the expected kick (pitch always, yaw only while its EMA is over the floor)."""
        e = self._rc_ema
        if e is None:
            return 0.0, 0.0
        g = self._rc_gain
        return (-g * e[0] if abs(e[0]) > self._rc_yaw_min else 0.0), -g * e[1]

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

    def _escape_heading(self, yaw: float) -> None:
        """A stuck body turns away from what blocks it: a new heading 90 to 180 degrees off (stuck_turn_min_deg to 180), never
        the last seen enemy (that is usually through the wall). The frozen choice (30 to 150 degrees) stays blocked in a corner."""
        self.heading_timer = self.rng.randint(*self.p.wander_period)
        off = self.rng.uniform(self._stuck_turn, 180.0) * self.rng.choice((-1.0, 1.0))
        self.heading = wrap_deg(yaw + off)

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
        weapon = s.get("weapon")
        reloading = bool(extra.get(cfg.reload_key) or extra.get(cfg.reload_key_fallback))
        holding_melee = weapon in cfg.melee_weapons
        holding_skip = weapon in cfg.skip_weapons
        if self._rc_gain > 0.0:
            self._recoil_sample(yaw, pitch, weapon)
        eh = extra.get(cfg.eye_height_key)
        eye_h = float(eh) if _num(eh) else cfg.eye_height_default
        eye = (px, py, pz + eye_h)
        hp = s.get("hp")
        hp_dropped = _num(hp) and self.prev_hp is not None and float(hp) < self.prev_hp - max(1e-9, self._hit_min)
        self.prev_hp = float(hp) if _num(hp) else None

        self.pos_hist.append((px, py))
        stuck = False
        n_st = self._stuck_n          # p.stuck_steps unless the game config asks for a faster check (then the same test over the last n_st steps)
        if (len(self.held_hist) >= n_st and all(list(self.held_hist)[-n_st:])
                and len(self.pos_hist) >= n_st + 1):
            x0, y0 = self.pos_hist[-(n_st + 1)]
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
            if self._melee_close and holding_melee:
                if dist_m >= cfg.melee_range_m * 0.85:
                    move, plant_now = MOVE_FORWARD, False
                elif move == MOVE_BACK:
                    move = self.strafe_dir
            why = None
            if plant_now:
                move, why = MOVE_NONE, "plant"
            elif move in STRAFE and not latched and err_deg > p.stop_err_deg:
                sp = (p.close_stop_p if dist_m < p.close_m
                      else (p.stop_p if cfg.band_m[0] <= dist_m <= cfg.band_m[1] else 0.0))
                if sp > 0.0 and self.rng.random() < sp:
                    move, why = MOVE_NONE, "stop"
            if (why is None and self._far_stop_p > 0.0 and dist_m > cfg.band_m[1] and move != MOVE_NONE
                    and not latched and err_deg > tol and self.rng.random() < self._far_stop_p):
                move, why = MOVE_NONE, "far_stop"            # a long shot is taken from a standing body, not on the run
            tags["rel"] = why
            tags["lt"] = int(latched)
            if self._ext_log:
                tags["tol"] = round(tol, 4)

            ff = self._own_ff(s, move, yaw, eye, tpt, by, own_fb)
            phase = "acq" if err_deg > p.acq_deg else "pur"
            g = p.gain_acq if phase == "acq" else p.gain_pur
            cmd = (g * cy_ + ff[0] + self._lead[0],
                   self._clamp_pitch_cmd(pitch, g * cp_ + ff[1] + self._lead[1]))
            if self._rc_gain > 0.0:
                if fire and not (reloading or holding_skip or (holding_melee and dist_m >= cfg.melee_range_m)):
                    rcy, rcp = self._recoil_term()
                    cmd = (cmd[0] + rcy, self._clamp_pitch_cmd(pitch, cmd[1] + rcp))
                else:
                    rcy = rcp = 0.0
                tags["rc"] = (round(rcy, 4), round(rcp, 4))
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
                if self._hit_cue_sd > 0.0:                   # v3 hit cue (config, default off): the game shows where the blow came from (a HUD
                    src = self._hit_source(obs)              # damage indicator or the shot's sound), read coarsely, with a person's error
                    if src is not None:
                        by_s, _, _ = direction(eye, src)
                        e = wrap_deg(by_s - yaw) + self.rng.gauss(0.0, self._hit_cue_sd)
                        self.hit_sign = 1.0 if e >= 0.0 else -1.0
                        self.hit_left = min(180.0, abs(e))
                if self._hit_evade:                          # v3 hit evade (config, default off): a person hit by fire they cannot see sidesteps
                    self._hit_strafe = self.rng.choice(STRAFE)    # while turning, instead of standing still in the line of fire
            if stuck and self._stuck_turn > 0.0:
                self.mem_left = 0                                   # a blocked walk to the last seen point is given up
            if self.hit_left > 0.0:
                mode = "turn_hit"
                d = min(p.hit_turn_max, self.hit_left)
                self.hit_left -= d
                look = self._look(self.hit_sign * d, self._clamp_pitch_cmd(pitch, p.hit_level_gain * (0.0 - pitch)))
                move = self._hit_strafe if self._hit_evade else MOVE_NONE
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
                if stuck and self._stuck_turn > 0.0:
                    self._escape_heading(yaw)
                elif self.heading is None or self.heading_timer <= 0 or stuck:
                    self._new_heading(px, py, yaw)
                self.heading_timer -= 1
                cy = max(-p.wander_max, min(p.wander_max, p.wander_gain * wrap_deg(self.heading - yaw)))
                look = self._look(cy, p.level_gain * (0.0 - pitch))
                move = MOVE_FORWARD

        rl = 0
        mag, res = s.get("ammo_mag"), s.get("ammo_reserve")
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
        if self._fire_pulse and fire and self._prev_fire and bool(extra.get("fire_needs_release")):
            fire = 0                       # semi-auto weapon (fire_needs_release): release trigger for one step so the next press is a rising edge
        if self._fire_pulse:
            self._prev_fire = int(fire)
        if self.can["next_weapon"] and cfg.next_weapon_on_empty:
            gap = cfg.melee_leave_gap if holding_melee else p.next_weapon_gap
            want_pref = chosen is None and not reloading and self._prefers_other_weapon(extra, weapon)   # a person changes guns in a lull
            if want_pref:
                gap = min(gap, p.next_weapon_gap)
            leave_melee = holding_melee and self._usable_gun_owned(extra) is not False   # a body with nothing but the fist and a skip gun stays on the fist
            want = holding_skip or leave_melee or want_pref or (self._empty(s) and not rl and not reloading)
            if want and self.t - self.last_nw >= gap:
                nw = 1
                self.last_nw = self.t

        self._prev_eye = eye
        if chosen is None:
            self._prev_tpt = None
        if self._ext_log:
            tags["stk"] = int(stuck)
        if self._rc_gain > 0.0:
            self._rc_pose = (yaw, pitch, int(fire))
            if self._rc_ema is not None:
                tags["rk"] = (round(self._rc_ema[0], 4), round(self._rc_ema[1], 4))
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
