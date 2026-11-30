"""Tests for GameConfigV3R.respawn_jump (generic dead-step jump press in ReflexArm)."""
from __future__ import annotations

from core_reflex.arms import ReflexArm
from core_reflex.config_games import GameConfigV3R
from core_reflex.reflex_v3 import ProgrammedReflexV3


def _cfg(rj: bool) -> GameConfigV3R:
    return GameConfigV3R(
        name="test_rj", units_per_m=40.0, eye_height_default=40.0, aim_height=20.0,
        band_m=(3.0, 18.0), fire_tol_deg=3.0, move_speed_u_s=260.0, fire_tol_k=0.0,
        target_halfwidth_m=0.45, ticks_per_step=1e9, next_weapon_on_empty=False,
        mag_size=30.0, reload_frac=0.4, reload_gap=4, skip_weapons=(), melee_weapons=(),
        respawn_jump=rj,
    )


def _arm(rj: bool) -> ReflexArm:
    arm = ReflexArm("test_rj")
    arm.reflex = ProgrammedReflexV3(_cfg(rj), {"actions": {"move": True, "look": True, "fire": True, "jump": True}})
    arm.counters = arm._fresh()
    arm.reset(7)
    return arm


def test_respawn_jump_alternates_on_dead_steps_when_enabled():
    arm = _arm(True)
    dead_obs = {"self": {"alive": False}, "actors": [], "perceived": [], "events": [], "extra": {}}
    acts = [arm.step(dead_obs) for _ in range(4)]
    assert [(a.fire, a.jump) for a in acts] == [(1, 1), (0, 0), (1, 1), (0, 0)]


def test_respawn_jump_off_by_default_keeps_jump_zero():
    arm = _arm(False)
    dead_obs = {"self": {"alive": False}, "actors": [], "perceived": [], "events": [], "extra": {}}
    acts = [arm.step(dead_obs) for _ in range(4)]
    assert [(a.fire, a.jump) for a in acts] == [(1, 0), (0, 0), (1, 0), (0, 0)]
