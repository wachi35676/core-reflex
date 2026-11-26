"""Tests of the generic Dust Corridor features of the games-dev branch: fire window floor, recoil control, fast stuck check and
escape heading, stop and shoot at long range. Every feature must be off (and byte identical) on Open Quartz and Cube 2.
No game process."""
import dataclasses
import json
import math
import os

import pytest

from core_reflex import run as R
from core_reflex.config_games import (CUBE2, DUST_CORRIDOR, GameConfigV3G, param_hash_dust, param_hash_v3_games)
from core_reflex.config_v3 import OPEN_QUARTZ_V3, param_hash_v3
from core_reflex.reflex_v3 import ProgrammedReflexV3

HERE = os.path.dirname(os.path.dirname(__file__))
FROZEN_V3 = json.load(open(os.path.join(HERE, "tests", "fixtures", "FREEZE-V3.json"), encoding="utf-8"))["param_hash_v3"]
CAPS = {"actions": {"move": True, "turn": True, "pitch": True, "fire": True, "jump": True, "crouch": True, "reload": True,
                    "next_weapon": True}, "look": True}


def mk(cfg=DUST_CORRIDOR, seed=1):
    r = ProgrammedReflexV3(cfg, CAPS)
    r.reset(seed)
    return r


def obs(dist_m=30.0, bearing_deg=0.0, pitch=0.0, yaw=0.0, weapon="MK18 CARBINE", pos=(0.0, 0.0, 0.0), enemy=True, mag=30):
    c = DUST_CORRIDOR
    eye = c.eye_height_default
    b = math.radians(bearing_deg)
    ped = {"id": "7", "kind": "enemy_ai", "team": None,
           "pos": [pos[0] + dist_m * math.cos(b), pos[1] + dist_m * math.sin(b), pos[2] + eye - c.aim_height],
           "hp": 100, "alive": True, "hostile": True, "los": True}
    return {"tick": 0, "self": {"pos": list(pos), "yaw_deg": yaw, "pitch_deg": pitch, "hp": 100, "alive": True, "ammo_mag": mag,
                                "ammo_reserve": 100, "weapon": weapon, "vel": [0.0, 0.0, 0.0]},
            "actors": [ped] if enemy else [], "perceived": [ped] if enemy else [], "events": [],
            "extra": {"eye_height_now": eye}}


# ---------------------------------------------------------------- frozen things stay frozen
def test_open_quartz_and_cube_stay_plain_v3_configs_and_the_frozen_hash_holds():
    assert param_hash_v3() == FROZEN_V3
    assert type(OPEN_QUARTZ_V3).__name__ == "GameConfigV3" and type(CUBE2).__name__ == "GameConfigV3C"   # cube-dev: Cube 2 has its own subclass
    assert isinstance(DUST_CORRIDOR, GameConfigV3G) and type(DUST_CORRIDOR).__name__ == "GameConfigV3G"
    for name in ("fire_tol_min_deg", "recoil_comp_gain", "stuck_fast_steps", "stuck_turn_min_deg", "far_stop_p"):
        assert not hasattr(OPEN_QUARTZ_V3, name)
    for name in ("weapon_slots", "weapon_pref", "weapon_ammo_key"):         # the Cube only fields are not in the Dust class, so param_hash_dust() is unmoved
        assert not hasattr(OPEN_QUARTZ_V3, name) and not hasattr(DUST_CORRIDOR, name)
    assert param_hash_dust() == json.load(open(os.path.join(HERE, "tests", "fixtures", "FREEZE-DUST.json"), encoding="utf-8"))["param_hash_dust"]
    assert len(param_hash_dust()) == 64 and param_hash_dust() != param_hash_v3_games()


def test_every_new_feature_is_off_in_the_plain_neutral_config():
    n = GameConfigV3G(name="x", units_per_m=1.0, eye_height_default=1.6, aim_height=1.0)
    assert (n.fire_tol_min_deg, n.recoil_comp_gain, n.stuck_fast_steps, n.stuck_turn_min_deg, n.far_stop_p) == (0.0, 0.0, 0, 0.0, 0.0)
    r = mk(OPEN_QUARTZ_V3)
    assert r._rc_gain == 0.0 and r._stuck_n == r.p.stuck_steps and r._stuck_turn == 0.0 and r._far_stop_p == 0.0 and not r._ext_log


def test_open_quartz_fire_tolerance_is_the_frozen_formula_over_a_grid():
    r_oq = mk(OPEN_QUARTZ_V3)
    for d in (0.3, 1.0, 3.0, 6.0, 10.0, 18.0, 30.0, 60.0, 200.0):
        assert r_oq._tol(d) == min(3.0, 1.0 * math.degrees(math.atan(1000.0 / max(d, 1e-6)))) == 3.0


def test_cube_fire_tolerance_is_the_cube_it2_window_over_a_grid():
    r_cu = mk(CUBE2)
    for d in (0.3, 1.0, 3.0, 6.0, 10.0, 18.0, 30.0, 60.0, 200.0):
        assert r_cu._tol(d) == min(3.0, max(0.8, 1.5 * math.degrees(math.atan(0.49 / max(d, 1e-6)))))


# ---------------------------------------------------------------- 1. fire window
def test_dust_fire_window_is_clamped_between_the_floor_and_the_cap():
    r = mk()
    assert r._tol(2.0) == 3.0                                                       # close: the cap
    assert r._tol(10.0) == pytest.approx(1.5 * math.degrees(math.atan(0.20 / 10.0)))
    assert r._tol(20.0) == pytest.approx(1.5 * math.degrees(math.atan(0.20 / 20.0)))   # 0.86 deg
    assert r._tol(40.0) == 0.8 and r._tol(90.0) == 0.8                             # the floor
    assert r._tol(90.0) <= r._tol(20.0) <= r._tol(10.0) <= 3.0
    wide = mk(dataclasses.replace(DUST_CORRIDOR, fire_tol_min_deg=0.0))
    assert wide._tol(90.0) < 0.8


def test_the_gate_uses_the_floor_beyond_the_distance_where_the_chest_is_narrower():
    on, off = mk(seed=3), mk(seed=3)
    assert on.step(obs(dist_m=45.0, bearing_deg=0.7)).fire == 1                    # 0.7 deg off at 45 m, floor 0.8: fires
    assert off.step(obs(dist_m=45.0, bearing_deg=0.9)).fire == 0                   # 0.9 deg off: over the floor


# ---------------------------------------------------------------- 2. recoil control
def test_recoil_sample_is_the_realised_view_change_minus_the_commanded_look_on_applied_fire_steps_only():
    r = mk()
    r._rc_weapon = "MK18 CARBINE"
    r._rc_pose, r.own_prev_view, r._last_look = (0.0, 0.0, 1), True, (0.1, 0.2)
    r._recoil_sample(yaw=0.4, pitch=1.2, weapon="MK18 CARBINE")
    assert r._rc_ema == pytest.approx((0.3, 1.0))
    r._rc_pose, r._last_look = (0.0, 1.0, 1), (0.0, 0.0)
    r._recoil_sample(yaw=0.0, pitch=2.0, weapon="MK18 CARBINE")                    # second sample 1.0, EMA alpha 0.3
    assert r._rc_ema == pytest.approx((0.7 * 0.3, 1.0))
    ema = r._rc_ema
    for pose, own in (((0.0, 0.0, 0), True), ((0.0, 0.0, 1), False), (None, True)):  # no fire, not the reflex's view, no pose
        r._rc_pose, r.own_prev_view = pose, own
        r._recoil_sample(yaw=5.0, pitch=5.0, weapon="MK18 CARBINE")
        assert r._rc_ema == ema


def test_recoil_sample_resets_on_a_weapon_change_and_drops_respawn_jumps():
    r = mk()
    r._rc_weapon = "MK18 CARBINE"
    r._rc_pose, r.own_prev_view, r._last_look = (0.0, 0.0, 1), True, (0.0, 0.0)
    r._recoil_sample(0.0, 0.5, "MK18 CARBINE")
    assert r._rc_ema is not None
    r._rc_pose = (0.0, 0.0, 1)
    r._recoil_sample(0.0, 0.5, "grenade")                                           # weapon changed: estimate and pose dropped
    assert r._rc_ema is None and r._rc_pose is None
    r._rc_pose = (0.0, 0.0, 1)
    r._recoil_sample(0.0, 0.5, "grenade")
    r._rc_pose = (0.0, 0.0, 1)
    r._recoil_sample(0.0, 40.0, "grenade")                                           # a respawn, not recoil
    assert r._rc_ema == pytest.approx((0.0, 0.5))


def test_recoil_term_is_gain_times_the_kick_never_a_full_cancel_and_yaw_only_over_the_floor():
    r = mk()
    assert r._recoil_term() == (0.0, 0.0)
    r._rc_ema = (0.1, 1.0)
    assert r._recoil_term() == pytest.approx((0.0, -0.7))                          # yaw EMA under 0.2: no yaw term
    r._rc_ema = (0.3, 1.0)
    assert r._recoil_term() == pytest.approx((-0.21, -0.7))
    assert DUST_CORRIDOR.recoil_comp_gain == 0.7 and 0.0 < DUST_CORRIDOR.recoil_comp_gain <= 0.8
    assert abs(r._recoil_term()[1]) < abs(r._rc_ema[1])


def test_the_pull_down_is_part_of_the_commanded_look_on_firing_steps_only():
    on = mk(seed=5)
    off = mk(dataclasses.replace(DUST_CORRIDOR, recoil_comp_gain=0.0), seed=5)
    on._rc_ema, on._rc_weapon = (0.0, 1.0), "MK18 CARBINE"
    o = obs(dist_m=12.0, bearing_deg=0.2)
    a_on, a_off = on.step(o), off.step(o)
    assert a_on.fire == a_off.fire == 1
    assert a_on.look[1] - a_off.look[1] == pytest.approx(-0.7, abs=1e-9)             # same noise draws, only the term differs
    assert a_on.look[0] == pytest.approx(a_off.look[0], abs=1e-9)
    assert on.info["rc"][1] == pytest.approx(-0.7)
    on2, off2 = mk(seed=6), mk(dataclasses.replace(DUST_CORRIDOR, recoil_comp_gain=0.0), seed=6)
    on2._rc_ema, on2._rc_weapon = (0.0, 1.0), "MK18 CARBINE"
    o2 = obs(dist_m=12.0, bearing_deg=2.5)                                           # off the fire window: no fire, no pull down
    b_on, b_off = on2.step(o2), off2.step(o2)
    assert b_on.fire == 0 and b_on.look == pytest.approx(b_off.look, abs=1e-9)


def test_the_term_stays_under_the_layer_cap_and_the_pitch_clamp():
    r = mk(seed=7)
    r._rc_ema, r._rc_weapon = (0.0, 50.0), "MK18 CARBINE"                          # absurd kick, term -35
    a = r.step(obs(dist_m=12.0, bearing_deg=0.2))
    assert math.hypot(*a.look) <= r.p.cap_deg_step + 1e-9
    r2 = mk(seed=7)
    r2._rc_ema, r2._rc_weapon = (0.0, 1.0), "MK18 CARBINE"
    r2.step(obs(dist_m=12.0, bearing_deg=0.2, pitch=-88.9))
    assert r2._clamp_pitch_cmd(-88.9, -5.0) == pytest.approx(-89.0 - (-88.9))        # the pitch clamp is the frozen one


def test_a_step_where_the_reflex_did_not_own_the_view_gives_no_sample():
    r = mk(seed=8)
    r.own_now_view = False
    r.step(obs(dist_m=12.0, bearing_deg=0.2))                                        # fires, but the coach owned the view
    r.own_now_view = True
    r.step(obs(dist_m=12.0, bearing_deg=0.2, pitch=3.0))
    assert r._rc_ema is None


# ---------------------------------------------------------------- 3. stuck bodies
def _walk_in_place(r, n):
    heads = []
    for _ in range(n):
        r.step(obs(enemy=False))
        heads.append(r.heading)
    return heads


def test_a_dust_body_is_declared_stuck_after_three_steps_and_turns_90_to_180_degrees_away():
    r = mk(seed=11)
    heads = _walk_in_place(r, 3)
    assert len(set(heads)) == 1                                                       # still the first heading
    h0 = heads[-1]
    r.step(obs(enemy=False))                                                          # 4th step: 3 held steps, no movement
    off = abs((r.heading - 0.0 + 180.0) % 360.0 - 180.0)
    assert r.heading != h0 and 90.0 - 1e-9 <= off <= 180.0 + 1e-9
    assert r.info["stk"] == 1 and r._stuck_n == 3


def test_the_frozen_stuck_rule_needs_seven_steps():
    r = mk(OPEN_QUARTZ_V3, seed=11)
    h = []
    for _ in range(6):
        r.step({"tick": 0, "self": {"pos": [0.0, 0.0, 0.0], "yaw_deg": 0.0, "pitch_deg": 0.0, "hp": 100, "alive": True,
                                    "ammo_mag": None, "ammo_reserve": 50, "weapon": "x", "vel": [0, 0, 0]},
                "actors": [], "perceived": [], "events": [], "extra": {"eye_height_now": 22.0}})
        h.append(r.heading)
    assert len(set(h)) == 1                                                           # no new heading in the first six steps


def test_stuck_gives_up_a_blocked_walk_to_the_last_seen_point():
    r = mk(seed=12)
    r.step(obs(dist_m=20.0, bearing_deg=0.0))                                         # sees the enemy, memory armed
    assert r.mem_left > 0
    for _ in range(3):
        r.step(obs(enemy=False))
    r.step(obs(enemy=False))
    assert r.mem_left == 0


# ---------------------------------------------------------------- 4. stop and shoot at long range
def _stops(cfg, n=200, dist=35.0, bearing=2.0):
    k = 0
    for s in range(n):
        r = mk(cfg, seed=s)
        a = r.step(obs(dist_m=dist, bearing_deg=bearing))
        k += int(a.move == 0 and r.info.get("rel") == "far_stop")
    return k


def test_far_stop_releases_the_move_key_beyond_the_band_when_off_the_window_and_only_then():
    assert _stops(dataclasses.replace(DUST_CORRIDOR, far_stop_p=0.0)) == 0
    n = _stops(DUST_CORRIDOR)
    assert 70 <= n <= 130                                                             # chance 0.5 of 200 seeds
    assert _stops(DUST_CORRIDOR, dist=15.0) == 0                                      # inside the band: the frozen rule decides
    assert _stops(DUST_CORRIDOR, bearing=0.1) == 0                                    # on the window: keep moving, shoot


def test_a_test_run_refuses_parameter_overrides_for_dust(monkeypatch):
    monkeypatch.setenv("CORE_TEST_RUN", "games-dust_corridor")
    with pytest.raises(SystemExit):
        R.guard_groups("470420", "", "x=1", "dust_corridor")
    R.guard_groups("470420,470421", "", "", "dust_corridor")
