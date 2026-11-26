"""Tests of the original Cube (2005, slug cube) block (games-dev, 2026-11-26): config, lane, seed blocks, plan registration, hashes. No game process.
Named cube1 in files and hashes because the Cube 2 Sauerbraten block already owns the names cube, param_hash_cube and FREEZE-CUBE.json."""
import math
import os

import pytest

from core_reflex import arms as core_arms
from core_reflex import games as G
from core_reflex import run as R
from core_reflex.config_games import (CUBE1, CUBE2, GAME_CONFIGS_V3, param_hash_cube, param_hash_cube1, param_hash_dust, param_hash_red_eclipse,
                                      param_hash_wop, param_hash_xonotic)
from core_reflex.config_v3 import param_hash_v3
from core_reflex.reflex_v3 import ProgrammedReflexV3

HERE = os.path.dirname(os.path.dirname(__file__))
CUBE_CAPS = {"actions": {"move": True, "turn": True, "pitch": True, "fire": True, "jump": True, "crouch": False, "reload": False,
                         "use": False, "next_weapon": True}, "look": True}


def test_frozen_hashes_unchanged_and_cube1_hash_separate():
    assert param_hash_v3().startswith("bfc4cf9d")
    assert param_hash_dust().startswith("bb1dc3ff")
    assert param_hash_cube().startswith("90213bfb")                      # the Cube 2 Sauerbraten hash, untouched
    assert param_hash_wop().startswith("0f7e45b9")
    assert param_hash_red_eclipse().startswith("ce6ec1a4")
    assert param_hash_xonotic().startswith("fc5071be")
    h = param_hash_cube1()
    assert len(h) == 64 and h not in (param_hash_v3(), param_hash_dust(), param_hash_cube(), param_hash_wop(), param_hash_red_eclipse(), param_hash_xonotic())
    assert GAME_CONFIGS_V3["cube"] is CUBE1 and GAME_CONFIGS_V3["cube_2_sauerbraten"] is CUBE2


def test_config_values_from_the_adapter_and_the_game_source():
    c = CUBE1
    assert c.eye_height_default == 3.2 and c.aim_height == 1.95                      # adapter EYE_HEIGHT and TARGET_HEIGHT
    assert c.units_per_m == pytest.approx(3.9 / 1.8, abs=0.001)                      # eyeheight 3.2 + aboveeye 0.7 = 3.9 units, read as 1.8 m
    assert c.target_halfwidth_m == pytest.approx(1.1 / c.units_per_m, abs=0.001)     # box half width radius 1.1 units (clientgame.cpp, weapon.cpp intersect)
    assert c.move_speed_u_s == 22.0 and c.mag_size == 0.0 and c.next_weapon_on_empty
    assert "rocketlauncher" in c.skip_weapons and not {"shotgun", "chaingun", "rifle"} & set(c.skip_weapons)
    assert c.melee_weapons == ("fist",)


def test_fire_tolerance_by_distance():
    r = ProgrammedReflexV3(CUBE1, CUBE_CAPS)
    hw = CUBE1.target_halfwidth_m
    assert r._tol(1.0) == 3.0                                            # capped
    assert r._tol(20.0) == pytest.approx(1.5 * math.degrees(math.atan(hw / 20.0)))
    assert r._tol(500.0) == 0.8


def test_arm_binds_the_cube1_config():
    a = core_arms.make_arm("reflex_v3", 4709209, "cube")
    a.bind(None, CUBE_CAPS)
    assert a.reflex.cfg is CUBE1
    assert core_arms.make_arm("random", 4709209, "cube").name == "random"


def test_games_entry_lane_and_seed_blocks():
    s = G.GAMES["cube"]
    assert list(s["dev"]) == list(range(470900, 470920)) and list(s["test_block"]) == list(range(470920, 470926))
    assert s["lane"] == {"PORT_BLOCK": (45060, 45080), "XVFB_DISPLAY": 402}
    assert not s["blind"] and not s.get("restart")
    taken = [spec["lane"].get("PORT_BLOCK") or (spec["lane"].get("PORT_LO"), spec["lane"].get("PORT_HI"))
             for g, spec in G.GAMES.items() if g != "cube"]
    for lo, hi in [t for t in taken if t[0]]:
        assert hi <= 45060 or lo >= 45080
    udp = [spec["lane"].get("GAME_UDP_PORT") for g, spec in G.GAMES.items() if g != "cube" and spec["lane"].get("GAME_UDP_PORT")]
    assert all(not (45060 <= u < 45080) for u in udp)
    assert s["lane"]["XVFB_DISPLAY"] not in [sp["lane"].get("XVFB_DISPLAY") for g, sp in G.GAMES.items() if g != "cube"]
    for g, sp in G.GAMES.items():
        if g != "cube":
            assert not set(sp["dev"]) & set(s["dev"]) and not set(sp["test_block"]) & set(s["dev"] + s["test_block"]) and not set(sp["dev"]) & set(s["test_block"])
    assert G.default_launch_seed("cube", [470901]) == 4709019


def test_the_run_guard_opens_the_cube1_test_block_only_for_its_token(monkeypatch):
    g = ",".join(map(str, range(470920, 470926)))
    monkeypatch.delenv("CORE_TEST_RUN", raising=False)
    with pytest.raises(SystemExit):
        R.guard_groups(g, "", "", "cube")
    monkeypatch.setenv("CORE_TEST_RUN", "games-xonotic")
    with pytest.raises(SystemExit):
        R.guard_groups(g, "", "", "cube")
    monkeypatch.setenv("CORE_TEST_RUN", "games-cube_2_sauerbraten")
    with pytest.raises(SystemExit):
        R.guard_groups(g, "", "", "cube")
    monkeypatch.setenv("CORE_TEST_RUN", "games-cube")
    R.guard_groups(g, "", "", "cube")
    with pytest.raises(SystemExit):
        R.guard_groups("470901", "", "", "cube")                    # a development group under the test token
    with pytest.raises(SystemExit):
        R.guard_groups("470820", "", "", "cube")                    # the Xonotic test block
    monkeypatch.delenv("CORE_TEST_RUN")
    R.guard_groups("470901,470902", "", "", "cube")                 # development groups need no token
    with pytest.raises(SystemExit):
        R.guard_groups("470920", "", "", "xonotic")                 # nor may another game open the Cube block


def test_plan_registration_is_contract_1_4_on_the_clean_client_without_bug_or_layer_keys():
    pytest.importorskip("ufa")
    from ufa.r1f import plan_f as P
    from ufa.r1f import launch_f as L
    G.register_plan("cube")
    e = P.GAMES["cube"]
    lc = e["launch_config"]
    assert lc == {"adapter_fixes": ["contract_1_4"], "max_steps": 0}
    assert e["adapter_module"] == "ufa.adapters.cube.adapter"                         # the 2005 game, not ufa.adapters.cube_2_sauerbraten
    win = e["clean_files"]["windows"]
    assert list(win.values()) == ["127734175100028f5657231ba9d95680052dea1b685a99f38830966fcbc41ffe"]
    assert not e.get("per_launch_home") and len(e["refuse_hashes"]) == 3
    assert list(win.values())[0] not in e["refuse_hashes"]
    for k in ("layer_inputs", "ufa_bugs", "binary", "claim_items"):
        assert k in e["refuse_config_keys"] and k not in lc
    assert "dust_corridor" in P.GAMES and "cube_2_sauerbraten" in P.GAMES            # the plan's own games are untouched
    with pytest.raises(Exception):
        L.check_launch_config("cube", {**lc, "layer_inputs": True, P.LOG_KEY: "x"}, lc, ".")
    with pytest.raises(Exception):
        L.check_launch_config("cube", {**lc, "binary": "./bin_unix/other", P.LOG_KEY: "x"}, lc, ".")


def test_the_random_arm_and_hit_threshold_are_frozen_defaults():
    assert not hasattr(CUBE1, "hit_drop_min")                                         # Cube has no health rot: the frozen any-drop rule applies


def test_vel_scale_is_the_player_maxspeed_and_is_off_for_every_other_game():
    from core_reflex.config_games import ALL_CONFIGS_V3
    assert CUBE1.vel_scale == 22.0 == CUBE1.move_speed_u_s                       # the obs vel is dimensionless (1.0 is full maxspeed 22 units per second)
    earlier = ("open_quartz", "dust_corridor", "cube_2_sauerbraten", "world_of_padman", "red_eclipse", "xonotic")
    assert not any(hasattr(ALL_CONFIGS_V3[n], "vel_scale") for n in earlier)        # no earlier config class carries the field, so no earlier hash moved
    dimensionless = ("cube", "assaultcube")                                         # games whose obs vel is dimensionless (H485 and the workers' measurements)
    assert all(float(getattr(ALL_CONFIGS_V3[n], "vel_scale", 1.0)) == 1.0 for n in ALL_CONFIGS_V3 if n not in dimensionless)


def test_own_motion_term_reads_the_scaled_velocity_only_when_the_config_says_so():
    import dataclasses
    from core_reflex.config_games import GameConfigV3V

    def own_ff(cfg, vx):
        r = ProgrammedReflexV3(cfg, CUBE_CAPS)
        r.own_prev_move = r.own_now_move = False
        s = {"vel": [vx, 0.0, 0.0]}
        return r._own_ff(s, 0, 0.0, (0.0, 0.0, 0.0), (10.0, 0.0, 0.0), 90.0, (0.0, 0.0))[0]
    one = dataclasses.replace(CUBE1, vel_scale=1.0)
    full = own_ff(CUBE1, 1.0)
    assert full == pytest.approx(own_ff(one, 22.0))                                # vel 1.0 under scale 22 equals vel 22 units per second under scale 1
    assert abs(full) > 1.0 and abs(own_ff(one, 1.0)) < abs(full) / 20.0            # without the scale the term would be 22 times too small
    assert isinstance(CUBE1, GameConfigV3V)
