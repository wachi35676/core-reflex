"""ProgrammedReflexV2: the CORE reflex, version 2 (analysis/DIAGNOSIS-V2.md, analysis/V2-ITERATIONS.md). No training.

Same perception and same limits as v1 (it IS a subclass of the frozen v1 class and reuses its perception, noise,
stuck rule, wander and segment timers): only obs["perceived"] is read, aim is always 0, fire only with a perceived
target and a start of step error within the weapon tolerance, bursts of 3 to 7, the layer reaction delay and turn
cap untouched. What changes is the tracking loop and the fight movement, because the diagnosis found that full speed
strafing swings the bearing a median 3.7 degrees per step and a gain 0.55 loop without an own motion term trails it.

  look = gain * raw_error + own_ff + lead_target * smoothed_target_rate           (own_ff is NOT scaled by the gain)
    gain = gain_acq when |error| > acq_deg (eased ballistic swing), else gain_pur (smooth pursuit)
    own_ff   the bearing change that the player's OWN velocity puts on the target during this step. A person knows
             how they are moving (efference copy and proprioception), so this reads obs["self"]["vel"] and the key
             being sent now. The enemy is read only through obs["perceived"].
    lead     0.6 of one step of the smoothed target angular rate, people under-lead moving targets.
  stop and shoot: strafe key released with chance stop_p per step while error > 3 deg inside the distance band, and a
    burst is planted (no move key for the whole burst) with chance plant_p. The release is an override of the
    OUTPUT only: the strafe segment timers and the direction switch rule run exactly as in v1, so strafing stays
    irregular and non periodic.
  search: memory pitch target clamped to +-mem_pitch_limit and eased to level, hit turn eases the pitch to level.
"""
from __future__ import annotations

import math
from typing import Any, Mapping

from ufa.aim import direction, look_to_discrete
from ufa.contract import MOVE_BACK, MOVE_FORWARD, MOVE_LEFT, MOVE_NONE, MOVE_RIGHT, Action, wrap_deg

from .config_v2 import CONFIGS_V2, PARAMS_V2, GameConfigV2, ReflexParamsV2
from .reflex_v1 import STRAFE, ProgrammedReflex as _V1, _num


def key_dir(move: int, yaw_deg: float) -> tuple[float, float]:
    """Unit horizontal direction a move key drives the body, from the facing yaw (left = +90 deg from forward)."""
    c, s = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    fwd, left = (c, s), (-s, c)
    return {MOVE_FORWARD: fwd, MOVE_BACK: (-fwd[0], -fwd[1]), MOVE_LEFT: left,
            MOVE_RIGHT: (-left[0], -left[1])}.get(move, (0.0, 0.0))


class ProgrammedReflexV2(_V1):
    def __init__(self, cfg: GameConfigV2 | str = "open_quartz", caps: Mapping[str, Any] | None = None,
                 params: ReflexParamsV2 = PARAMS_V2) -> None:
        cfg = CONFIGS_V2[cfg] if isinstance(cfg, str) else cfg
        self.dg: dict[str, Any] | None = None      # optional per step diagnosis dict (None = off, never changes actions)
        super().__init__(cfg, caps, params)

    # ---------------------------------------------------------------- lifecycle
    def _clear2(self) -> None:
        self._plant = False
        self._last_move = MOVE_NONE
        self._ang_t = (0.0, 0.0)
        self._prev_eye = None
        self._prev_tpt = None
        self._stop_why = None
        self._last_look = (0.0, 0.0)
        # who actually drives the body. The arm sets own_now_* before each step (default: the reflex owns everything).
        # A term that models the reflex's own previous or current output is skipped when that output was not applied.
        self.own_now_move = self.own_now_view = True
        self.own_prev_move = self.own_prev_view = True

    def reset(self, seed: int) -> None:
        super().reset(seed)
        self._clear2()

    def dead_step(self) -> None:
        super().dead_step()
        self._clear2()

    # ---------------------------------------------------------------- fire (v1 gate, plus the plant draw)
    def _fire2(self, err: float) -> tuple[int, bool]:
        """v1 burst logic. Returns (fire, plant_now). plant_now is True on every step of a planted burst, including
        the burst's last shot, so the key stays released until the burst has been fired."""
        p, tol = self.p, self.cfg.fire_tol_deg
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
            self._plant = self.rng.random() < p.plant_p
            planted = self._plant
        self.burst_left -= 1
        if self.burst_left <= 0:
            self._stop_why = "burst_end"
            self.in_burst = False
            self._plant = False
            self.pause_left = self.rng.randint(*p.pause)
        return 1, planted

    # ---------------------------------------------------------------- own motion (efference copy)
    def _own_ff(self, s: Mapping[str, Any], move: int, yaw: float, eye, tpt, by: float,
                fallback: tuple[float, float]) -> tuple[float, float]:
        """Bearing change (yaw, pitch, degrees) that the player's own motion puts on the target during this step."""
        p, cfg = self.p, self.cfg
        vel = s.get("vel")
        if not (isinstance(vel, (list, tuple)) and len(vel) >= 2 and _num(vel[0]) and _num(vel[1])):
            return fallback                      # no velocity in the observation: the v1 position difference
        vx, vy = float(vel[0]), float(vel[1])
        vz = float(vel[2]) if len(vel) >= 3 and _num(vel[2]) else 0.0
        if move != self._last_move and self.own_prev_move and self.own_now_move:   # key just changed and both keys are the reflex's: velocity moves part way to the new key's within the step
            kx, ky = key_dir(move, yaw)
            vx += p.own_blend * (kx * cfg.move_speed_u_s - vx)
            vy += p.own_blend * (ky * cfg.move_speed_u_s - vy)
        rx, ry, rz = tpt[0] - eye[0], tpt[1] - eye[1], tpt[2] - eye[2]
        dh = max(1e-6, math.hypot(rx, ry))
        b = math.radians(by)
        vperp = -vx * math.sin(b) + vy * math.cos(b)          # + to the left of the line of sight
        vpar = vx * math.cos(b) + vy * math.sin(b)            # + toward the target
        dyaw = -math.degrees(vperp / dh) * p.step_s
        dpitch = math.degrees((dh * (-vz) + rz * vpar) / (dh * dh + rz * rz)) * p.step_s
        return dyaw, dpitch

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
                self._ang_t = (0.0, 0.0)
                self._plant = False
            tpt = (a["pos"][0], a["pos"][1], a["pos"][2] + cfg.aim_height)
            own_fb = (0.0, 0.0)
            if self.prev_bearing is not None and self._prev_eye is not None and self._prev_tpt is not None:
                al = p.lead_alpha
                oy0, op0, _ = direction(self._prev_eye, tpt)                  # own motion alone, last step (fallback)
                own_fb = (wrap_deg(by - oy0), bp - op0)
                ty0, tp0, _ = direction(eye, self._prev_tpt)                  # target motion alone, last step
                tgt = (wrap_deg(by - ty0), bp - tp0)
                self._ang_t = (al * tgt[0] + (1 - al) * self._ang_t[0], al * tgt[1] + (1 - al) * self._ang_t[1])
            self.prev_bearing = (by, bp)
            self._prev_tpt = tpt
            dist_m = dist / cfg.units_per_m
            ey, ep = wrap_deg(by - yaw), bp - pitch
            tl = p.tick_lag if self.own_prev_view else 0.0           # the unseen tick is the reflex's own only if it owned the view
            cy_, cp_ = ey - tl * self._last_look[0], ep - tl * self._last_look[1]   # corrected for the unseen tick
            err_deg = math.hypot(ey, ep)                    # start of step error to the true aim point, no lead

            fire, plant_now = self._fire2(err_deg)
            dir0 = self.strafe_dir
            move = self._fight_move(dist_m, stuck)            # segment timers advance exactly as in v1
            if p.burst_hold_dir >= 0.5 and self.in_burst and self.strafe_dir != dir0 and not stuck:
                self.strafe_dir = dir0                       # keep the direction through the burst (the move it chose
                if move in STRAFE:                           # this step is the held one too)
                    move = dir0
                if self.seg_move in STRAFE:
                    self.seg_move = dir0
            lo, hi = cfg.band_m
            why = None
            if plant_now:
                move, why = MOVE_NONE, "plant"
            elif move in STRAFE and err_deg > p.stop_err_deg and lo <= dist_m <= hi:
                if self.rng.random() < p.stop_p:
                    move, why = MOVE_NONE, "stop"
            tags["rel"] = why

            ff = self._own_ff(s, move, yaw, eye, tpt, by, own_fb)
            phase = "acq" if err_deg > p.acq_deg else "pur"
            g = p.gain_acq if phase == "acq" else p.gain_pur
            cmd = (g * cy_ + ff[0] + p.lead_target * self._ang_t[0],
                   self._clamp_pitch_cmd(pitch, g * cp_ + ff[1] + p.lead_target * self._ang_t[1]))
            look = self._look(cmd[0], cmd[1], tracking=True)
            tags["ph"] = phase
            if self.dg is not None:
                self.dg.update(target=a.get("id"), switched=bool(switched), dist_m=dist_m, by=by, bp=bp, ey=ey, ep=ep,
                               err=err_deg, cmd=cmd, look=look, ff=ff, ang_t=self._ang_t, phase=phase,
                               in_burst=self.in_burst, plant=plant_now, fire=int(fire), rel=why)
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
            self._ang_t = (0.0, 0.0)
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
                bp = max(-p.mem_pitch_limit, min(p.mem_pitch_limit, bp))       # never stare at the ceiling or floor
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

        if self.can["next_weapon"] and self._empty(s) and self.t - self.last_nw >= p.next_weapon_gap:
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
                     jump=jump, next_weapon=nw)
        if not self.can["look"]:
            act = look_to_discrete(act, turn_deg=self.turn_deg, cap_deg=p.cap_deg_step)
        self.info = {"mode": mode, "err": None if err_deg is None else round(err_deg, 3), "fire": int(fire),
                     "seg": self.seg_id, **tags, **info}
        return act
