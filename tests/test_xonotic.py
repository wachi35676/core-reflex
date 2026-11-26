"""Tests of the Xonotic block (games-dev, 2026-11-26): config, lane, seed blocks, plan registration, hashes. No game process."""
import math
import os

import pytest

from core_reflex import arms as core_arms
from core_reflex import games as G
from core_reflex import run as R
from core_reflex.config_games import RED_ECLIPSE as RED_ECLIPSE_CFG
from core_reflex.config_games import (CUBE2, DUST_CORRIDOR, GAME_CONFIGS_V3, XONOTIC, WORLD_OF_PADMAN, param_hash_cube,
                                      param_hash_dust, param_hash_xonotic, param_hash_wop)
from core_reflex.config_v3 import param_hash_v3
from core_reflex.reflex_v3 import ProgrammedReflexV3

HERE = os.path.dirname(os.path.dirname(__file__))
XO_CAPS = {"actions": {"move": True, "turn": True, "pitch": True, "fire": True, "jump": True, "crouch": True, "reload": True,
                       "use": True, "next_weapon": True}, "look": True}


def test_frozen_hashes_unchanged_and_xonotic_hash_separate():
    assert param_hash_v3().startswith("bfc4cf9d")
    assert param_hash_dust().startswith("bb1dc3ff")
    assert param_hash_cube().startswith("90213bfb")
    assert param_hash_wop().startswith("0f7e45b9")
    h = param_hash_xonotic()
    assert len(h) == 64 and h not in (param_hash_v3(), param_hash_dust(), param_hash_cube(), param_hash_wop())
    assert GAME_CONFIGS_V3["xonotic"] is XONOTIC


def test_config_values_from_the_adapter_and_the_game_source():
    c = XONOTIC
    assert c.eye_height_default == 35.0 and c.aim_height == 10.5                      # adapter eye_height and TARGET_HEIGHT
    assert c.units_per_m == pytest.approx(69 / 1.8, abs=0.001)                        # the box -24..45 is 69 units, read as 1.8 m
    assert c.target_halfwidth_m == pytest.approx(16 / c.units_per_m, abs=0.001)       # half width 16 units, in human metres
    assert c.move_speed_u_s == 360.0 and c.mag_size == 0.0 and c.next_weapon_on_empty
    assert {"mortar", "devastator", "minelayer"} <= set(c.skip_weapons)
    assert not {"shotgun", "machinegun", "vortex", "blaster", "rifle"} & set(c.skip_weapons) and c.melee_weapons == ()


def test_unseen_tick_lag_is_the_frozen_eighth():
    assert XONOTIC.ticks_per_step == 8.0                                              # measured on the smoke: 0.8750 x this look + 0.1250 x the last look
    assert ProgrammedReflexV3(XONOTIC, XO_CAPS).tick_lag_eff == pytest.approx(0.125, abs=1e-6)


def test_fire_tolerance_by_distance():
    r = ProgrammedReflexV3(XONOTIC, XO_CAPS)
    hw = XONOTIC.target_halfwidth_m
    assert r._tol(2.0) == 3.0                                            # capped
    assert r._tol(20.0) == pytest.approx(1.5 * math.degrees(math.atan(hw / 20.0)))
    assert r._tol(500.0) == 0.8


def test_arm_binds_the_xonotic_config():
    a = core_arms.make_arm("reflex_v3", 4708209, "xonotic")
    a.bind(None, XO_CAPS)
    assert a.reflex.cfg is XONOTIC
    assert core_arms.make_arm("random", 4708209, "xonotic").name == "random"


def test_games_entry_lane_and_seed_blocks():
    s = G.GAMES["xonotic"]
    assert list(s["dev"]) == list(range(470800, 470820)) and list(s["test_block"]) == list(range(470820, 470826))
    assert s["lane"] == {"USERDIR": "/tmp/core-xonotic-home", "PORT_BLOCK": (45040, 45058), "GAME_UDP_PORT": 45059, "XVFB_DISPLAY": 401}
    assert not s["blind"] and not s.get("restart")
    taken = [spec["lane"].get("PORT_BLOCK") or (spec["lane"].get("PORT_LO"), spec["lane"].get("PORT_HI"))
             for g, spec in G.GAMES.items() if g != "xonotic"]
    for lo, hi in [t for t in taken if t[0]]:
        assert hi <= 45040 or lo >= 45060
    assert s["lane"]["XVFB_DISPLAY"] not in [sp["lane"].get("XVFB_DISPLAY") for g, sp in G.GAMES.items() if g != "xonotic"]
    assert G.default_launch_seed("xonotic", [470801]) == 4708019


def test_the_run_guard_opens_the_xonotic_test_block_only_for_its_token(monkeypatch):
    g = ",".join(map(str, range(470820, 470826)))
    monkeypatch.delenv("CORE_TEST_RUN", raising=False)
    with pytest.raises(SystemExit):
        R.guard_groups(g, "", "", "xonotic")
    monkeypatch.setenv("CORE_TEST_RUN", "games-world_of_padman")
    with pytest.raises(SystemExit):
        R.guard_groups(g, "", "", "xonotic")
    monkeypatch.setenv("CORE_TEST_RUN", "games-xonotic")
    R.guard_groups(g, "", "", "xonotic")
    with pytest.raises(SystemExit):
        R.guard_groups("470801", "", "", "xonotic")                 # a development group under the test token
    with pytest.raises(SystemExit):
        R.guard_groups("470620", "", "", "xonotic")                 # the World of Padman test block
    monkeypatch.delenv("CORE_TEST_RUN")
    R.guard_groups("470801,470802", "", "", "xonotic")              # development groups need no token
    with pytest.raises(SystemExit):
        R.guard_groups("470820", "", "", "world_of_padman")             # nor may another game open the Xonotic block


def test_plan_registration_is_contract_1_4_on_the_shipped_progs_without_bug_or_layer_keys():
    pytest.importorskip("ufa")
    from ufa.r1f import plan_f as P
    from ufa.r1f import launch_f as L
    G.register_plan("xonotic")
    e = P.GAMES["xonotic"]
    lc = e["launch_config"]
    assert lc == {"adapter_fixes": ["contract_1_4"], "max_steps": 0}
    assert e["clean_files"]["wsl"]["/root/ufa-N0317/game/xonotic-ufa-glx"].startswith("31a6f708") and e["progs_sha256_must_be_none"]
    assert not e.get("per_launch_home") and len(e["refuse_hashes"]) == 3
    for k in ("layer_inputs", "ufa_bugs", "progs_dir", "engine", "item_list"):
        assert k in e["refuse_config_keys"] and k not in lc
    assert "dust_corridor" in P.GAMES and "cube_2_sauerbraten" in P.GAMES            # the plan's own games are untouched
    with pytest.raises(Exception):
        L.check_launch_config("xonotic", {**lc, "layer_inputs": True, P.LOG_KEY: "x"}, lc, ".")


def test_hit_threshold_ignores_health_rot_but_not_a_blow():
    assert XONOTIC.hit_drop_min == 1.0
    assert not hasattr(CUBE2, "hit_drop_min") and not hasattr(RED_ECLIPSE_CFG, "hit_drop_min")       # the earlier game configs are untouched

    def spin(cfg, hp_before, hp_after):
        r = ProgrammedReflexV3(cfg, XO_CAPS)
        r.reset(1)
        o = lambda hp: {"self": {"pos": [0, 0, 0], "yaw_deg": 0.0, "pitch_deg": 0.0, "hp": hp, "alive": True, "weapon": "shotgun", "ammo_mag": None,
                                 "ammo_reserve": 15}, "actors": [], "perceived": [], "extra": {"eye_height_now": 35.0}, "events": []}
        r.step(o(hp_before), owns=True)
        r.step(o(hp_after), owns=True)
        return r.hit_left > 0.0 or r.info.get("mode") == "turn_hit"
    assert not spin(XONOTIC, 120.0, 119.87)             # rot: no turn
    assert spin(XONOTIC, 120.0, 110.0)                  # a blow: the turn toward it
    assert spin(CUBE2, 100.0, 99.9)                     # the frozen rule on another game: any drop is a hit
