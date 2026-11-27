"""Tests for GameConfigV3M.melee_close (generic melee closing when holding a melee weapon)."""
from __future__ import annotations

from core_reflex.config_games import GameConfigV3M
from core_reflex.reflex_v3 import ProgrammedReflexV3
from ufa.contract import MOVE_BACK, MOVE_FORWARD


def _obs(weapon: str, dist_x: float):
    return {
        "self": {"pos": [0.0, 0.0, 0.0], "vel": [0.0, 0.0, 0.0], "yaw_deg": 0.0, "pitch_deg": 0.0,
                 "hp": 100.0, "hp_max": 100.0, "alive": True, "weapon": weapon, "ammo_mag": None, "ammo_reserve": None},
        "actors": [{"id": "e1", "pos": [dist_x, 0.0, 1.6], "alive": True, "hostile": True, "los": True}],
        "perceived": [{"id": "e1", "pos": [dist_x, 0.0, 1.6], "alive": True, "hostile": True, "los": True}],
        "events": [],
        "extra": {},
    }


def _cfg(melee_close: bool) -> GameConfigV3M:
    return GameConfigV3M(
        name="test_melee", units_per_m=1.0, eye_height_default=1.6, aim_height=0.0,
        band_m=(3.0, 18.0), fire_tol_deg=3.0, move_speed_u_s=6.0, fire_tol_k=0.0,
        target_halfwidth_m=0.4, ticks_per_step=1e9, next_weapon_on_empty=False,
        mag_size=0.0, reload_frac=0.0, reload_gap=4, skip_weapons=(), melee_weapons=("fists",),
        melee_range_m=2.8, melee_close=melee_close,
    )


def test_melee_close_advances_when_holding_melee_outside_reach():
    caps = {"actions": {"move": True, "look": True, "fire": True, "jump": False, "next_weapon": False, "reload": False},
            "units_per_m": 1.0, "eye_height": 1.6, "target_height": 0.0}
    r = ProgrammedReflexV3(_cfg(True), caps)
    r.reset(42)
    moves = [r.step(_obs("fists", 10.0), owns=True).move for _ in range(10)]
    assert all(m == MOVE_FORWARD for m in moves), f"expected MOVE_FORWARD closing in with fists, got {moves}"


def test_melee_close_never_backs_off_inside_reach():
    caps = {"actions": {"move": True, "look": True, "fire": True, "jump": False, "next_weapon": False, "reload": False},
            "units_per_m": 1.0, "eye_height": 1.6, "target_height": 0.0}
    r = ProgrammedReflexV3(_cfg(True), caps)
    r.reset(42)
    moves = [r.step(_obs("fists", 1.5), owns=True).move for _ in range(20)]
    assert MOVE_BACK not in moves, f"should not back off while inside melee reach: {moves}"


def test_melee_close_does_not_affect_ranged_weapons():
    caps = {"actions": {"move": True, "look": True, "fire": True, "jump": False, "next_weapon": False, "reload": False},
            "units_per_m": 1.0, "eye_height": 1.6, "target_height": 0.0}
    r_on = ProgrammedReflexV3(_cfg(True), caps)
    r_off = ProgrammedReflexV3(_cfg(False), caps)
    r_on.reset(42)
    r_off.reset(42)
    for _ in range(15):
        assert r_on.step(_obs("pistol", 10.0), owns=True) == r_off.step(_obs("pistol", 10.0), owns=True)
