"""Tests for GameConfigV3S.fire_release_pulse (generic semi-auto trigger release pulsing)."""
from __future__ import annotations

from core_reflex.config_games import GameConfigV3S
from core_reflex.reflex_v3 import ProgrammedReflexV3


def _obs(fire_needs_release: bool):
    return {
        "self": {"pos": [0.0, 0.0, 0.0], "vel": [0.0, 0.0, 0.0], "yaw_deg": 0.0, "pitch_deg": 0.0,
                 "hp": 100.0, "hp_max": 100.0, "alive": True, "weapon": "usps", "ammo_mag": 12, "ammo_reserve": 24},
        "actors": [{"id": "e1", "pos": [10.0, 0.0, 1.6], "alive": True, "hostile": True, "los": True}],
        "perceived": [{"id": "e1", "pos": [10.0, 0.0, 1.6], "alive": True, "hostile": True, "los": True}],
        "events": [],
        "extra": {"fire_needs_release": fire_needs_release},
    }


def _cfg(pulse: bool) -> GameConfigV3S:
    return GameConfigV3S(
        name="test_semi", units_per_m=1.0, eye_height_default=1.6, aim_height=0.0,
        band_m=(3.0, 18.0), fire_tol_deg=10.0, move_speed_u_s=6.0, fire_tol_k=0.0,
        target_halfwidth_m=0.4, ticks_per_step=1e9, next_weapon_on_empty=False,
        mag_size=12.0, reload_frac=0.4, reload_gap=4, skip_weapons=(), melee_weapons=(),
        fire_release_pulse=pulse,
    )


def test_fire_release_pulse_alternates_when_enabled():
    caps = {"actions": {"move": True, "look": True, "fire": True, "jump": False, "next_weapon": False, "reload": True},
            "units_per_m": 1.0, "eye_height": 1.6, "target_height": 0.0}
    r = ProgrammedReflexV3(_cfg(True), caps)
    r.reset(123)
    fires = [r.step(_obs(True), owns=True).fire for _ in range(12)]
    assert sum(fires) >= 2, f"expected firing steps, got {fires}"
    # No two consecutive steps may both be 1 when fire_needs_release is True
    for a, b in zip(fires, fires[1:]):
        assert not (a == 1 and b == 1), f"consecutive fire=1 despite fire_release_pulse: {fires}"


def test_fire_release_pulse_off_by_default_allows_sustained_burst():
    caps = {"actions": {"move": True, "look": True, "fire": True, "jump": False, "next_weapon": False, "reload": True},
            "units_per_m": 1.0, "eye_height": 1.6, "target_height": 0.0}
    r = ProgrammedReflexV3(_cfg(False), caps)
    r.reset(123)
    fires = [r.step(_obs(True), owns=True).fire for _ in range(12)]
    assert any(a == 1 and b == 1 for a, b in zip(fires, fires[1:])), f"expected sustained burst when off: {fires}"


def test_fire_release_pulse_does_not_pulse_auto_weapon():
    caps = {"actions": {"move": True, "look": True, "fire": True, "jump": False, "next_weapon": False, "reload": True},
            "units_per_m": 1.0, "eye_height": 1.6, "target_height": 0.0}
    r = ProgrammedReflexV3(_cfg(True), caps)
    r.reset(123)
    fires = [r.step(_obs(False), owns=True).fire for _ in range(12)]
    assert any(a == 1 and b == 1 for a, b in zip(fires, fires[1:])), f"auto weapon should hold fire: {fires}"
