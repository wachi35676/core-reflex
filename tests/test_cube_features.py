"""Tests of the Cube 2 block features of the cube-dev branch: weapon preference in a lull, the empty-gun end state (no round trip
fist, launcher, fist), the fire window and the stuck rule values, and that the Open Quartz and Dust Corridor code paths take no part.
No game process."""
import json
import math
import os

import pytest

from core_reflex.config_games import (CUBE2, DUST_CORRIDOR, GameConfigV3C, GameConfigV3G, param_hash_cube, param_hash_dust,
                                      param_hash_v3_games)
from core_reflex.config_v3 import OPEN_QUARTZ_V3, param_hash_v3
from core_reflex.reflex_v3 import ProgrammedReflexV3

HERE = os.path.dirname(os.path.dirname(__file__))
CUBE_CAPS = {"actions": {"move": True, "turn": True, "pitch": True, "fire": True, "jump": True, "next_weapon": True}, "look": True}
SLOTS = CUBE2.weapon_slots            # fist shotgun chaingun rocketlauncher rifle grenadelauncher pistol


def ammo_list(**have):
    a = [0] * len(SLOTS)
    a[SLOTS.index("fist")] = 1
    a[SLOTS.index("grenadelauncher")] = 1
    for k, v in have.items():
        a[SLOTS.index(k)] = v
    return a


def obs(weapon="pistol", ammo=None, enemy=False, dist_m=10.0, mag=None):
    cfg = CUBE2
    eye = cfg.eye_height_default
    ped = {"id": 7, "kind": "bot", "team": None, "pos": [dist_m * cfg.units_per_m, 0.0, eye - cfg.aim_height], "hp": 100,
           "alive": True, "hostile": True, "los": True}
    ex = {"eye_height_now": eye}
    if ammo is not None:
        ex["ammo_all"] = ammo
    ammo_sel = None if ammo is None else ammo[SLOTS.index(weapon)]
    return {"tick": 0, "self": {"pos": [0.0, 0.0, 0.0], "yaw_deg": 0.0, "pitch_deg": 0.0, "hp": 100, "alive": True,
                                "ammo_mag": mag if mag is not None else ammo_sel, "ammo_reserve": None, "weapon": weapon,
                                "vel": [0.0, 0.0, 0.0]},
            "actors": [ped] if enemy else [], "perceived": [ped] if enemy else [], "events": [], "extra": ex}


def presses(weapon, ammo, steps=40, enemy=False, seed=1):
    r = ProgrammedReflexV3(CUBE2, CUBE_CAPS)
    r.reset(seed)
    return [r.step(obs(weapon, ammo, enemy=enemy), owns=True).next_weapon for _ in range(steps)]


# ---------------------------------------------------------------- the block
def test_cube_block_values_and_hashes():
    assert type(CUBE2) is GameConfigV3C and isinstance(CUBE2, GameConfigV3G)
    assert (CUBE2.fire_tol_k, CUBE2.fire_tol_min_deg, CUBE2.fire_tol_deg, CUBE2.target_halfwidth_m) == (1.5, 0.8, 3.0, 0.49)
    assert (CUBE2.far_stop_p, CUBE2.stuck_fast_steps, CUBE2.stuck_turn_min_deg, CUBE2.recoil_comp_gain) == (0.5, 3, 90.0, 0.0)
    assert CUBE2.weapon_pref == ("chaingun", "rifle", "pistol") and set(CUBE2.skip_weapons) == {"rocketlauncher", "grenadelauncher"}
    assert len(param_hash_cube()) == 64
    assert param_hash_cube() not in (param_hash_dust(), param_hash_v3_games(), param_hash_v3())
    assert param_hash_dust() == json.load(open(os.path.join(HERE, "tests", "fixtures", "FREEZE-DUST.json"), encoding="utf-8"))["param_hash_dust"]
    assert param_hash_v3() == json.load(open(os.path.join(HERE, "tests", "fixtures", "FREEZE-V3.json"), encoding="utf-8"))["param_hash_v3"]


def test_cube_only_features_are_not_in_the_dust_or_open_quartz_classes():
    for cfg in (OPEN_QUARTZ_V3, DUST_CORRIDOR):
        for name in ("weapon_slots", "weapon_pref", "weapon_ammo_key"):
            assert not hasattr(cfg, name)
        r = ProgrammedReflexV3(cfg, CUBE_CAPS)
        assert r._w_slots == () and r._w_pref == ()
        assert r._prefers_other_weapon({"ammo_all": [1, 5, 5, 5, 5, 5, 5]}, "pistol") is False
        assert r._usable_gun_owned({"ammo_all": [1, 5, 5, 5, 5, 5, 5]}) is None


# ---------------------------------------------------------------- weapon preference
def test_a_picked_up_chaingun_is_equipped_in_a_lull_and_kept():
    p = presses("pistol", ammo_list(pistol=30, chaingun=40))
    assert p[0] == 1 and sum(p) == 10                                  # one press per next_weapon_gap (4) steps while the pistol is held
    assert sum(presses("chaingun", ammo_list(pistol=30, chaingun=40))) == 0
    assert sum(presses("pistol", ammo_list(pistol=30))) == 0           # nothing better owned
    assert sum(presses("rifle", ammo_list(pistol=30, chaingun=40, rifle=5))) > 0    # holds the rifle, owns the better chaingun
    assert sum(presses("rifle", ammo_list(pistol=30, rifle=5))) == 0   # rifle beats pistol: kept


def test_no_weapon_change_in_a_fight():
    assert sum(presses("pistol", ammo_list(pistol=30, chaingun=40), enemy=True)) == 0
    # the shotgun, rocket launcher and grenade launcher are not preferred guns
    assert sum(presses("pistol", ammo_list(pistol=30, shotgun=10, rocketlauncher=5))) == 0


def test_the_way_round_the_cycle_is_passed_without_firing_a_skip_gun():
    r = ProgrammedReflexV3(CUBE2, CUBE_CAPS)
    r.reset(3)
    a = r.step(obs("grenadelauncher", ammo_list(pistol=30, chaingun=40), enemy=True, dist_m=8.0), owns=True)
    assert a.fire == 0 and a.next_weapon == 1                          # a skip gun is never fired and is left
    r.reset(4)
    a = r.step(obs("rocketlauncher", ammo_list(pistol=30, chaingun=40, rocketlauncher=5), enemy=True, dist_m=8.0), owns=True)
    assert a.fire == 0 and a.next_weapon == 1


def test_fist_with_nothing_else_usable_is_kept_no_round_trip_fist_launcher_fist():
    ammo = ammo_list()                                                 # pistol empty, only the fist and the one grenade round
    assert sum(presses("fist", ammo, steps=60)) == 0                   # stays on the fist
    r = ProgrammedReflexV3(CUBE2, CUBE_CAPS)
    r.reset(5)
    a = r.step(obs("pistol", ammo, mag=0), owns=True)                  # an empty pistol is left once (the game's cycle lands on the fist)
    assert a.next_weapon == 1
    assert sum(presses("grenadelauncher", ammo, steps=40)) > 0         # the launcher is left for the fist


def test_fist_is_left_when_a_usable_gun_is_owned():
    assert presses("fist", ammo_list(pistol=30), steps=12)[0] == 1
    assert presses("fist", ammo_list(shotgun=10), steps=12)[0] == 1    # not preferred but usable: leave the fist as before


def test_the_fist_is_still_only_fired_in_melee_range():
    r = ProgrammedReflexV3(CUBE2, CUBE_CAPS)
    r.reset(6)
    fires = [r.step(obs("fist", ammo_list(), enemy=True, dist_m=10.0), owns=True).fire for _ in range(30)]
    assert sum(fires) == 0


# ---------------------------------------------------------------- the stuck rule and the fire window
def test_cube_fire_window_and_stuck_rule_are_active():
    r = ProgrammedReflexV3(CUBE2, CUBE_CAPS)
    r.reset(1)
    assert r._stuck_n == 3 and r._stuck_turn == 90.0 and r._far_stop_p == 0.5 and r._rc_gain == 0.0 and r._ext_log
    assert r._tol(3.0) == 3.0 and r._tol(200.0) == 0.8
    assert r._tol(20.0) == pytest.approx(1.5 * math.degrees(math.atan(0.49 / 20.0)))
    assert r._tol(6.0) <= 3.0


def test_no_fire_without_an_enemy_and_a_turn_never_exceeds_the_layer_cap_in_the_command():
    r = ProgrammedReflexV3(CUBE2, CUBE_CAPS)
    r.reset(2)
    for _ in range(60):
        a = r.step(obs("pistol", ammo_list(pistol=30), enemy=False), owns=True)
        assert a.fire == 0
        assert a.look is None or math.hypot(*a.look) <= 400.0 / 7.5 + 1e-6
