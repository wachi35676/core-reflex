"""ProgrammedReflex: a hand written, human limited reflex (CORE-OQ-RULE-2026-11-25.md sections 2 and 3). No training.

Perception: ONLY obs["perceived"] (layer 1.1 list: field of view, occlusion, two step delay). obs["actors"] is never read.
Output: contract 1.4 Action with look=(dyaw, dpitch) (+ is left and up), move, fire, jump, next_weapon. aim is always 0.
Signs: yaw is CCW from +x, a left turn increases it (contract), so the look toward a bearing is wrap(bearing - yaw) and
toward a pitch is bearing_pitch - pitch, exactly as ufa.aim.AimMacro.resolve builds its raw look.
"""
from __future__ import annotations

import math
import random
from collections import deque
from typing import Any, Mapping

from ufa.aim import cap_look, direction, look_to_discrete
from ufa.contract import MOVE_BACK, MOVE_FORWARD, MOVE_LEFT, MOVE_NONE, MOVE_RIGHT, Action, wrap_deg

from .config import CONFIGS, PARAMS, GameConfig, ReflexParams, actions_from_caps

STRAFE = (MOVE_LEFT, MOVE_RIGHT)


def _num(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


class ProgrammedReflex:
    def __init__(self, cfg: GameConfig | str = "open_quartz", caps: Mapping[str, Any] | None = None,
                 params: ReflexParams = PARAMS) -> None:
        self.cfg = CONFIGS[cfg] if isinstance(cfg, str) else cfg
        self.p = params
        self.caps = caps or {}
        self.can = actions_from_caps(caps)
        hl = self.caps.get("humanlike") or {}
        self.turn_deg = dict(hl["turn_deg"]) if hl.get("turn_deg") else None
        self.info: dict[str, Any] = {}
        # v2 diagnosis hooks. Both are inert by default: flags {} and dg None leave every v1 action unchanged.
        self.flags: dict[str, Any] = {}
        self.dg: dict[str, Any] | None = None
        self.shadow_look: tuple[float, float] | None = None   # set by the diag arm before step(), flag "macro"
        self.reset(0)

    # ---------------------------------------------------------------- lifecycle
    def reset(self, seed: int) -> None:
        self.rng = random.Random(f"core-reflex-{seed}")
        self.t = 0
        self.target_id: Any = None
        self.prev_bearing: tuple[float, float] | None = None
        self.ang = (0.0, 0.0)
        self.burst_left = 0
        self.in_burst = False
        self.pause_left = 0
        self.last_nw = -10 ** 6
        self.seg_left = 0
        self.seg_move = MOVE_NONE
        self.seg_id = 0
        self.seg_started = False
        self.strafe_dir = self.rng.choice(STRAFE)
        self.pos_hist: deque = deque(maxlen=self.p.stuck_steps + 1)
        self.held_hist: deque = deque(maxlen=self.p.stuck_steps)
        self.prev_hp: float | None = None
        self.mem_left = 0
        self.mem_point: tuple[float, float, float] | None = None
        self.last_seen: tuple[float, float] | None = None
        self.last_seen_t = -10 ** 6
        self.hit_left = 0.0
        self.hit_sign = 1.0
        self.heading: float | None = None
        self.heading_timer = 0
        self.info = {"mode": "none"}
        self._ang_t = (0.0, 0.0)
        self._prev_eye = None
        self._prev_tpt = None
        self._stop_why = None

    def dead_step(self) -> None:
        """Advance bookkeeping on a dead step: tracking memory and bursts end."""
        self.t += 1
        self.target_id = None
        self.prev_bearing = None
        self.ang = (0.0, 0.0)
        self.burst_left = 0
        self.in_burst = False
        self.pause_left = 0
        self.seg_left = 0
        self.pos_hist.clear()
        self.held_hist.clear()
        self.prev_hp = None
        self.mem_left = 0
        self.hit_left = 0.0
        self.heading = None
        self._ang_t = (0.0, 0.0)
        self._prev_eye = None
        self._prev_tpt = None
        self.info = {"mode": "dead"}

    # ---------------------------------------------------------------- perception (perceived only)
    @staticmethod
    def perceived(obs: Mapping[str, Any]) -> list[dict[str, Any]]:
        """Enemies the agent may act on: obs["perceived"] filtered alive, los True, hostile not False.
        A missing or None perceived list means no enemy. obs["actors"] is never read."""
        pool = obs.get("perceived")
        if not isinstance(pool, (list, tuple)):
            return []
        out = []
        for a in pool:
            if not isinstance(a, dict) or a.get("pos") is None:
                continue
            if a.get("alive") is not True or a.get("los") is not True or a.get("hostile") is False:
                continue
            out.append(a)
        return out

    # ---------------------------------------------------------------- look with motor noise
    def _look(self, cmd_yaw: float, cmd_pitch: float, tracking: bool = False) -> tuple[float, float]:
        """Gaussian noise on each axis, then the layer's cap. Tracking looks (fight mode) use sd
        max(1.0, 0.08 * commanded size). Other looks (memory, turn_hit, wander) use only 0.08 * size
        (Amendment 1a), so a zero commanded look gives exactly zero look."""
        size = math.hypot(cmd_yaw, cmd_pitch)
        sd = self.p.noise_rel * size
        if tracking:
            sd = max(self.p.noise_floor_deg, sd)
        if self.flags.get("nonoise") and tracking:
            sd = 0.0
        ny = self.rng.gauss(0.0, sd)
        nz = self.rng.gauss(0.0, sd)
        ly = cmd_yaw + ny
        lp = cmd_pitch + nz
        look, capped = cap_look((ly, lp), self.p.cap_deg_step)
        if self.dg is not None:
            self.dg["noise"] = (ny, nz)
            self.dg["capped"] = bool(capped)
            self.dg["noise_sd"] = sd
        return look

    def _clamp_pitch_cmd(self, pitch: float, cmd_pitch: float) -> float:
        lim = self.p.pitch_limit
        return max(-lim - pitch, min(lim - pitch, cmd_pitch))

    # ---------------------------------------------------------------- the step
    def step(self, obs: Mapping[str, Any], owns: bool = True) -> Action:
        """One control step. Called on every step, also when the reflex does not own the action
        (owns False only changes whether its own held keys count toward the stuck rule)."""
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

        # stuck: moved < 0.3 m over 6 steps while a move key was held on every one of them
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
            if a.get("id") == self.target_id:          # stickiness: keep the current target while perceived
                chosen = (-1.0, str(a.get("id")), a, by, bp, dist)
                break
            key = (math.hypot(wrap_deg(by - yaw), bp - pitch), str(a.get("id")))
            if chosen is None or key < chosen[:2]:
                chosen = (key[0], key[1], a, by, bp, dist)

        fire = jump = nw = 0
        err_deg = None
        info: dict[str, Any] = {}

        if self.dg is not None:
            self.dg.clear()
        fl = self.flags
        if chosen is not None:
            mode = "fight"
            _, _, a, by, bp, dist = chosen
            switched = a.get("id") != self.target_id
            if switched:
                self.target_id = a.get("id")
                self.prev_bearing = None
                self.ang = (0.0, 0.0)
                self._ang_t = (0.0, 0.0)
            tpt = (a["pos"][0], a["pos"][1], a["pos"][2] + cfg.aim_height)
            own_rate = (0.0, 0.0)
            tgt_rate = (0.0, 0.0)
            if self.prev_bearing is not None:
                dy, dp = wrap_deg(by - self.prev_bearing[0]), bp - self.prev_bearing[1]
                al = p.lead_alpha
                self.ang = (al * dy + (1 - al) * self.ang[0], al * dp + (1 - al) * self.ang[1])
                if self._prev_eye is not None and self._prev_tpt is not None:
                    # own motion alone: the same target point seen from the previous eye and from this eye
                    oy0, op0, _ = direction(self._prev_eye, tpt)
                    own_rate = (wrap_deg(by - oy0), bp - op0)
                    # target motion alone: the previous target point and this one, both seen from this eye
                    ty0, tp0, _ = direction(eye, self._prev_tpt)
                    tgt_rate = (wrap_deg(by - ty0), bp - tp0)
                    self._ang_t = (al * tgt_rate[0] + (1 - al) * self._ang_t[0],
                                   al * tgt_rate[1] + (1 - al) * self._ang_t[1])
            self.prev_bearing = (by, bp)
            self._prev_tpt = tpt
            g = fl.get("gain", p.gain)
            ls = fl.get("lead_steps", p.lead_steps)
            if fl.get("nolead"):
                lead = (0.0, 0.0)
            elif fl.get("ownlead"):
                lead = (ls * self._ang_t[0] + own_rate[0], ls * self._ang_t[1] + own_rate[1])
            else:
                lead = (ls * self.ang[0], ls * self.ang[1])
            e_y = wrap_deg(by + lead[0] - yaw)
            e_p = (bp + lead[1]) - pitch
            if fl.get("ffown"):
                # feed forward: the full step of own plus target bearing motion is NOT scaled by the gain
                ff = (own_rate[0] + self._ang_t[0], own_rate[1] + self._ang_t[1])
                cmd = (g * wrap_deg(by - yaw) + ff[0], self._clamp_pitch_cmd(pitch, g * (bp - pitch) + ff[1]))
            else:
                cmd = (g * e_y, self._clamp_pitch_cmd(pitch, g * e_p))
            look = self._look(cmd[0], cmd[1], tracking=True)
            if fl.get("macro") and self.shadow_look is not None:
                look = (float(self.shadow_look[0]), float(self.shadow_look[1]))
            # start of step error to the TRUE aim point (no lead): the macro's own gate quantity
            err_deg = math.hypot(wrap_deg(by - yaw), bp - pitch)
            fire = self._fire(err_deg)
            move = self._fight_move(dist / cfg.units_per_m, stuck)
            if fl.get("still"):
                move = MOVE_NONE
            if self.dg is not None:
                self.dg.update(target=a.get("id"), switched=bool(switched), dist_m=dist / cfg.units_per_m,
                               by=by, bp=bp, ey=wrap_deg(by - yaw), ep=bp - pitch, err=err_deg,
                               cmd=cmd, look=look, lead=lead, ang=self.ang, own_rate=own_rate,
                               tgt_rate=tgt_rate, eye_h=eye_h, eye_h_obs=eh, tpt=tpt, eye=eye,
                               in_burst=self.in_burst, burst_left=self.burst_left, pause_left=self.pause_left,
                               fire=int(fire), stop=self._stop_why)
            if self.can["jump"] and self.rng.random() < p.jump_p:
                jump = 1
            self.mem_left = p.memory_steps
            self.mem_point = (a["pos"][0], a["pos"][1], a["pos"][2] + cfg.aim_height)
            self.last_seen = (float(a["pos"][0]), float(a["pos"][1]))
            self.last_seen_t = self.t
            self.hit_left = 0.0
            self.heading = None
            info["target"] = a.get("id")
            info["dist_m"] = round(dist / cfg.units_per_m, 2)
        else:
            self.target_id = None
            self.prev_bearing = None
            self.ang = (0.0, 0.0)
            self.burst_left = 0
            self.in_burst = False
            self.pause_left = 0
            self.seg_left = 0
            if hp_dropped and self.hit_left <= 0.0:
                self.hit_left = p.hit_turn_deg
                self.hit_sign = self.rng.choice((-1.0, 1.0))
            if self.hit_left > 0.0:
                mode = "turn_hit"
                d = min(p.hit_turn_max, self.hit_left)
                self.hit_left -= d
                look = self._look(self.hit_sign * d, 0.0)
                move = MOVE_NONE
                self.heading = None
            elif self.mem_left > 0 and self.mem_point is not None:
                mode = "memory"
                self.mem_left -= 1
                by, bp, _ = direction(eye, self.mem_point)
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

        # weapon: press next_weapon on an empty weapon, at most every next_weapon_gap steps
        if self.can["next_weapon"] and self._empty(s) and self.t - self.last_nw >= p.next_weapon_gap:
            nw = 1
            self.last_nw = self.t

        self._prev_eye = eye
        if chosen is None:
            self._prev_tpt = None
        self.held_hist.append(bool(owns and move != MOVE_NONE))
        act = Action(move=move if self.can["move"] else 0, look=look, fire=fire if self.can["fire"] else 0,
                     jump=jump, next_weapon=nw)
        if not self.can["look"]:
            act = look_to_discrete(act, turn_deg=self.turn_deg, cap_deg=p.cap_deg_step)
        self.info = {"mode": mode, "err": None if err_deg is None else round(err_deg, 3), "fire": int(fire),
                     "seg": self.seg_id, **info}
        return act

    # ---------------------------------------------------------------- pieces
    @staticmethod
    def _empty(s: Mapping[str, Any]) -> bool:
        mag, res = s.get("ammo_mag"), s.get("ammo_reserve")
        if _num(mag):
            return float(mag) <= 0
        return _num(res) and float(res) <= 0

    def _fire(self, err: float) -> int:
        """Bursts of 3 to 7 fire steps, pauses of 1 to 3, gate on the start of step error, stop past 6 deg."""
        p, tol = self.p, self.cfg.fire_tol_deg
        self._stop_why = None
        if self.pause_left > 0:
            self.pause_left -= 1
            self._stop_why = "pause"
            return 0
        if self.in_burst and err > p.fire_stop_deg and not self.flags.get("noburststop"):
            self._stop_why = "err_over_stop"
            self.in_burst = False
            self.burst_left = 0
            self.pause_left = self.rng.randint(*p.pause)
            return 0
        if err > tol:
            self._stop_why = "err_over_tol"
            return 0
        if not self.in_burst:
            self.in_burst = True
            self.burst_left = self.rng.randint(*p.burst)
        self.burst_left -= 1
        if self.burst_left <= 0:
            self._stop_why = "burst_end"
            self.in_burst = False
            self.pause_left = self.rng.randint(*p.pause)
        return 1

    def _flip(self) -> None:
        self.strafe_dir = MOVE_RIGHT if self.strafe_dir == MOVE_LEFT else MOVE_LEFT

    def _fight_move(self, dist_m: float, stuck: bool) -> int:
        p = self.p
        if stuck:
            self.seg_left = 0
        elif self.seg_left <= 0 and self.seg_started and self.rng.random() < p.switch_p:
            self._flip()
        if self.seg_left <= 0:
            self.seg_started = True
            self.seg_id += 1
            lo, hi = self.cfg.band_m
            if self.rng.random() < p.pause_seg_p:
                self.seg_move = MOVE_NONE
                self.seg_left = self.rng.randint(*p.pause_seg)
            else:
                self.seg_left = self.rng.randint(*p.seg)
                if dist_m > hi:
                    self.seg_move = MOVE_FORWARD if self.rng.random() < p.band_move_p else self.strafe_dir
                elif dist_m < lo:
                    self.seg_move = MOVE_BACK if self.rng.random() < p.band_move_p else self.strafe_dir
                else:
                    self.seg_move = self.strafe_dir
        self.seg_left -= 1
        return self.seg_move

    def _new_heading(self, px: float, py: float, yaw: float) -> None:
        p = self.p
        self.heading_timer = self.rng.randint(*p.wander_period)
        if (self.last_seen is not None and self.t - self.last_seen_t <= p.wander_seen_window_steps
                and self.rng.random() < p.wander_seen_p):
            lx, ly = self.last_seen
            self.heading = wrap_deg(math.degrees(math.atan2(ly - py, lx - px)))
        else:
            off = self.rng.uniform(*p.wander_offset) * self.rng.choice((-1.0, 1.0))
            self.heading = wrap_deg(yaw + off)
