"""Tests of the Red Eclipse block (games-dev, 2026-11-26): config, lane, seed blocks, plan registration, hashes. No game process."""
import math
import os

import pytest

from core_reflex import arms as core_arms
from core_reflex import games as G
from core_reflex import run as R
from core_reflex.config_games import (CUBE2, DUST_CORRIDOR, GAME_CONFIGS_V3, RED_ECLIPSE, WORLD_OF_PADMAN, param_hash_cube,
                                      param_hash_dust, param_hash_red_eclipse, param_hash_wop)
from core_reflex.config_v3 import param_hash_v3
from core_reflex.reflex_v3 import ProgrammedReflexV3

HERE = os.path.dirname(os.path.dirname(__file__))
RE_CAPS = {"actions": {"move": True, "turn": True, "pitch": True, "fire": True, "jump": True, "crouch": True, "reload": True,
                       "use": True, "next_weapon": True}, "look": True}


def test_frozen_hashes_unchanged_and_red_eclipse_hash_separate():
    assert param_hash_v3().startswith("bfc4cf9d")
    assert param_hash_dust().startswith("bb1dc3ff")
    assert param_hash_cube().startswith("90213bfb")
    assert param_hash_wop().startswith("0f7e45b9")
    h = param_hash_red_eclipse()
    assert len(h) == 64 and h not in (param_hash_v3(), param_hash_dust(), param_hash_cube(), param_hash_wop())
    assert GAME_CONFIGS_V3["red_eclipse"] is RED_ECLIPSE


def test_config_values_from_the_adapter_and_the_game_source():
    c = RED_ECLIPSE
    assert c.eye_height_default == pytest.approx(27 / 8) and c.aim_height == pytest.approx(0.55 * 27 / 8, abs=0.001)
    assert c.units_per_m == pytest.approx((27 / 8) / 1.8, abs=0.001)                  # 27 unit body read as 1.8 m
    assert c.target_halfwidth_m == pytest.approx((5.5 / 8) / c.units_per_m, abs=0.001)  # radius 5.5 units, in human metres
    assert c.move_speed_u_s == pytest.approx(95 / 8, abs=0.05) and c.mag_size == 30 and c.next_weapon_on_empty
    assert "rocket" in c.skip_weapons and "smg" not in c.skip_weapons and "rifle" not in c.skip_weapons
    assert "sword" in c.melee_weapons and "smg" not in c.melee_weapons


def test_no_unseen_tick_lag():
    assert ProgrammedReflexV3(RED_ECLIPSE, RE_CAPS).tick_lag_eff == pytest.approx(0.0, abs=1e-6)


def test_fire_tolerance_by_distance():
    r = ProgrammedReflexV3(RED_ECLIPSE, RE_CAPS)
    hw = RED_ECLIPSE.target_halfwidth_m
    assert r._tol(2.0) == 3.0                                            # capped
    assert r._tol(20.0) == pytest.approx(1.5 * math.degrees(math.atan(hw / 20.0)))
    assert r._tol(500.0) == 0.8


def test_arm_binds_the_red_eclipse_config():
    a = core_arms.make_arm("reflex_v3", 4707209, "red_eclipse")
    a.bind(None, RE_CAPS)
    assert a.reflex.cfg is RED_ECLIPSE
    assert core_arms.make_arm("random", 4707209, "red_eclipse").name == "random"


def test_games_entry_lane_and_seed_blocks():
    s = G.GAMES["red_eclipse"]
    assert list(s["dev"]) == list(range(470700, 470720)) and list(s["test_block"]) == list(range(470720, 470726))
    assert s["lane"] == {"PORT_BLOCK": (44980, 45000), "XVFB_DISPLAY": 399} and not s["blind"] and not s.get("restart")
    taken = [spec["lane"].get("PORT_BLOCK") or (spec["lane"].get("PORT_LO"), spec["lane"].get("PORT_HI"))
             for g, spec in G.GAMES.items() if g != "red_eclipse"]
    for lo, hi in [t for t in taken if t[0]]:
        assert hi <= 44980 or lo >= 45000
    assert G.default_launch_seed("red_eclipse", [470701]) == 4707019


def test_the_run_guard_opens_the_red_eclipse_test_block_only_for_its_token(monkeypatch):
    g = ",".join(map(str, range(470720, 470726)))
    monkeypatch.delenv("CORE_TEST_RUN", raising=False)
    with pytest.raises(SystemExit):
        R.guard_groups(g, "", "", "red_eclipse")
    monkeypatch.setenv("CORE_TEST_RUN", "games-world_of_padman")
    with pytest.raises(SystemExit):
        R.guard_groups(g, "", "", "red_eclipse")
    monkeypatch.setenv("CORE_TEST_RUN", "games-red_eclipse")
    R.guard_groups(g, "", "", "red_eclipse")
    with pytest.raises(SystemExit):
        R.guard_groups("470701", "", "", "red_eclipse")                 # a development group under the test token
    with pytest.raises(SystemExit):
        R.guard_groups("470620", "", "", "red_eclipse")                 # the World of Padman test block
    monkeypatch.delenv("CORE_TEST_RUN")
    R.guard_groups("470701,470702", "", "", "red_eclipse")              # development groups need no token
    with pytest.raises(SystemExit):
        R.guard_groups("470720", "", "", "world_of_padman")             # nor may another game open the Red Eclipse block


def test_plan_registration_is_contract_1_4_on_the_c14_tree_without_bug_or_layer_keys():
    pytest.importorskip("ufa")
    from ufa.r1f import plan_f as P
    from ufa.r1f import launch_f as L
    G.register_plan("red_eclipse")
    e = P.GAMES["red_eclipse"]
    lc = e["launch_config"]
    assert lc["adapter_fixes"] == ["contract_1_4"] and lc["max_steps"] == 0
    assert lc["game_dir"] == "/mnt/d/wt/c14-build/red_eclipse/c14/game" and "/fps-slr/adapters/work" not in lc["game_dir"]
    assert e["per_launch_home"] and "layer_inputs" not in lc and "layer_inputs" in e["refuse_config_keys"]
    assert "ufa_bugs" not in lc and "ufa_bugs" in e["refuse_config_keys"]
    assert "dust_corridor" in P.GAMES and "cube_2_sauerbraten" in P.GAMES            # the plan's own games are untouched
    with pytest.raises(Exception):
        L.check_launch_config("red_eclipse", {**lc, "layer_inputs": True, P.LOG_KEY: "x"}, lc, ".")
