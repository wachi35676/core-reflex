"""Tests of the World of Padman block (games-dev, 2026-11-26): config, lane, seed blocks, plan registration, hashes. No game process."""
import json
import math
import os

import pytest

from core_reflex import arms as core_arms
from core_reflex import games as G
from core_reflex import run as R
from core_reflex.config_games import (CUBE2, DUST_CORRIDOR, GAME_CONFIGS_V3, WORLD_OF_PADMAN, param_hash_cube, param_hash_dust,
                                      param_hash_wop)
from core_reflex.config_v3 import param_hash_v3
from core_reflex.reflex_v3 import ProgrammedReflexV3

HERE = os.path.dirname(os.path.dirname(__file__))
WOP_CAPS = {"actions": {"move": True, "turn": True, "pitch": True, "fire": True, "jump": True, "crouch": True,
                        "next_weapon": True}, "look": True}


def test_frozen_hashes_unchanged_and_wop_hash_separate():
    assert param_hash_v3().startswith("bfc4cf9d")
    assert param_hash_dust().startswith("bb1dc3ff")
    assert param_hash_cube().startswith("90213bfb")
    h = param_hash_wop()
    assert len(h) == 64 and h not in (param_hash_v3(), param_hash_dust(), param_hash_cube())
    assert GAME_CONFIGS_V3["world_of_padman"] is WORLD_OF_PADMAN


def test_config_values_from_the_adapter_and_the_game_source():
    c = WORLD_OF_PADMAN
    assert (c.units_per_m, c.eye_height_default, c.aim_height) == (32.0, 26.0, 4.0)
    assert c.target_halfwidth_m == pytest.approx(15 / 32, abs=0.01)          # player box half width 15 units
    assert c.move_speed_u_s == 280.0 and c.mag_size == 0 and c.next_weapon_on_empty
    assert c.melee_weapons == ("punchy",) and "imperius" in c.skip_weapons and "nipper" not in c.skip_weapons


def test_no_unseen_tick_lag():
    assert ProgrammedReflexV3(WORLD_OF_PADMAN, WOP_CAPS).tick_lag_eff == pytest.approx(0.0, abs=1e-6)


def test_fire_tolerance_by_distance():
    r = ProgrammedReflexV3(WORLD_OF_PADMAN, WOP_CAPS)
    assert r._tol(10.0) == 3.0                              # capped (4.0 deg before the cap)
    assert r._tol(20.0) == pytest.approx(1.5 * math.degrees(math.atan(WORLD_OF_PADMAN.target_halfwidth_m / 20.0)))
    assert r._tol(2.0) == 3.0 and r._tol(500.0) == 0.8


def test_arm_binds_the_wop_config():
    a = core_arms.make_arm("reflex_v3", 4706209, "world_of_padman")
    a.bind(None, WOP_CAPS)
    assert a.reflex.cfg is WORLD_OF_PADMAN
    assert core_arms.make_arm("random", 4706209, "world_of_padman").name == "random"


def test_games_entry_lane_and_seed_blocks():
    s = G.GAMES["world_of_padman"]
    assert list(s["dev"]) == list(range(470600, 470620)) and list(s["test_block"]) == list(range(470620, 470626))
    assert s["lane"] == {"PORT_LO": 44940, "PORT_HI": 44960} and not s["blind"]
    taken = {(spec["lane"].get("PORT_BLOCK") or (spec["lane"].get("PORT_LO"), spec["lane"].get("PORT_HI")))
             for g, spec in G.GAMES.items() if g != "world_of_padman" and spec["lane"].get("PORT_BLOCK")}
    for lo, hi in taken:
        assert hi <= 44940 or lo >= 44960
    assert G.default_launch_seed("world_of_padman", [470601]) == 4706019


def test_the_run_guard_opens_the_wop_test_block_only_for_its_token(monkeypatch):
    g = ",".join(map(str, range(470620, 470626)))
    monkeypatch.delenv("CORE_TEST_RUN", raising=False)
    with pytest.raises(SystemExit):
        R.guard_groups(g, "", "", "world_of_padman")
    monkeypatch.setenv("CORE_TEST_RUN", "games-dust_corridor")
    with pytest.raises(SystemExit):
        R.guard_groups(g, "", "", "world_of_padman")
    monkeypatch.setenv("CORE_TEST_RUN", "games-world_of_padman")
    R.guard_groups(g, "", "", "world_of_padman")
    with pytest.raises(SystemExit):
        R.guard_groups("470601", "", "", "world_of_padman")             # a development group under the test token
    with pytest.raises(SystemExit):
        R.guard_groups("470420", "", "", "world_of_padman")             # the Dust test block
    monkeypatch.delenv("CORE_TEST_RUN")
    R.guard_groups("470601,470602", "", "", "world_of_padman")          # development groups need no token
    with pytest.raises(SystemExit):
        R.guard_groups("470620", "", "", "dust_corridor")               # nor may the other games open the WoP block


def test_plan_registration_is_contract_1_4_without_layer_inputs_or_bug_keys():
    pytest.importorskip("ufa")
    from ufa.r1f import plan_f as P
    from ufa.r1f import launch_f as L
    G.register_plan("world_of_padman")
    e = P.GAMES["world_of_padman"]
    assert e["launch_config"] == {"adapter_fixes": ["contract_1_4"], "max_steps": 0}
    assert "layer_inputs" not in e["launch_config"] and "layer_inputs" in e["refuse_config_keys"]
    assert "dust_corridor" in P.GAMES and "cube_2_sauerbraten" in P.GAMES           # the plan's own games are untouched
    with pytest.raises(Exception):
        L.check_launch_config("world_of_padman", {**e["launch_config"], "layer_inputs": True, P.LOG_KEY: "x"}, e["launch_config"], ".")
