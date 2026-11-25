"""CORE reflex v3 game configs for Dust Corridor and Cube 2 (config only, no per game code).

The frozen v3 block (config_v3.py: PARAMS_V3 and CONFIGS_V3 with Open Quartz alone) is untouched, so param_hash_v3()
keeps its frozen value. These two entries live in their own dict and have their own hash, param_hash_v3_games().
Every value comes from SURVEY-CUBE2-DUST.md (adapter source) and a human plausibility reason, never from hits.
The reflex parameters (gains, noise, bursts, latch) are the frozen PARAMS_V3 for every game.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json

from .config_v3 import CONFIGS_V3, GameConfigV3, ReflexParamsV3, PARAMS_V3

DUST_CORRIDOR = GameConfigV3(
    name="dust_corridor",
    units_per_m=1.0,                    # adapter: metres
    eye_height_default=1.62,            # standing; the obs sends eye_height_now every step (it moves with the stance spring)
    aim_height=1.30,                    # measured chest joint above the actor position (ADAPTER.md sec 9)
    band_m=(5.0, 20.0),                 # one carbine whose damage falls off from 34 m, short corridors: a person closes up
                                        # beyond 20 m (spread and recoil make long shots poor) and only ever backs off inside 3 m
    fire_tol_deg=3.0,                   # cap, the same as Open Quartz
    move_speed_u_s=5.7,                 # the walk speed, the forward key is the walk key (Player.js SPEED table)
    fire_tol_k=1.0,                     # fire when the crosshair is inside the chest: tol = atan(halfwidth / dist)
    target_halfwidth_m=0.20,            # chest capsule radius 0.20 m (Character.js). 1.15 deg at 10 m, 0.57 at 20 m
    ticks_per_step=16.0,                # 16 ticks of 120 Hz per 7.5 Hz step: the unseen last tick is 1/16 of the last look
    next_weapon_on_empty=False,         # next_weapon is the grenade key here (B): there is no second gun to change to
    mag_size=30.0, reload_frac=0.4,     # a person tops up in a lull when the magazine is under 40 percent (12 rounds)
    reload_gap=4,
    skip_weapons=("grenade",),          # never fired by the reflex; it is never taken because next_weapon is off
    melee_weapons=(),
    reload_key="reload_active", reload_key_fallback="reloading",
)

CUBE2 = GameConfigV3(
    name="cube_2_sauerbraten",
    units_per_m=8.33,                   # adapter units per metre (a 15 unit body taken as 1.8 m, approximate)
    eye_height_default=14.0,            # player eyeheight, constant (no crouch)
    aim_height=7.5,                     # middle of the collision box (adapter TARGET_HEIGHT)
    band_m=(3.0, 12.0),                 # tight map, pistol at spawn: close to 12 m, back off only inside 3 m (same lower edge as v3)
    fire_tol_deg=3.0,
    move_speed_u_s=110.0,               # nominal maxspeed 100; observed 2D speed in the smoke: p75 107, p90 126 units/s (includes jumps)
    fire_tol_k=1.0,
    target_halfwidth_m=0.49,            # body radius 4.1 units = 0.49 m. 4.7 deg at 6 m, 2.8 deg at 10 m
    ticks_per_step=8.0,                 # 8 engine frames per step
    next_weapon_on_empty=True,          # nextweapon skips empty guns, so the reflex can leave an empty gun
    mag_size=0.0, reload_frac=0.0,      # no magazines, no reload action
    skip_weapons=(),
    melee_weapons=("fist",),            # the fist reports ammo 1 forever, so it is named, and fired only inside melee_range_m
    melee_range_m=1.5,                  # fist reach is 14 units = 1.7 m
)

GAME_CONFIGS_V3: dict[str, GameConfigV3] = {"dust_corridor": DUST_CORRIDOR, "cube_2_sauerbraten": CUBE2}
ALL_CONFIGS_V3: dict[str, GameConfigV3] = {**CONFIGS_V3, **GAME_CONFIGS_V3}


def param_hash_v3_games(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and every v3 game config including the two added games, canonical JSON."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3),
                       "games": {k: dataclasses.asdict(v) for k, v in sorted(ALL_CONFIGS_V3.items())}},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()
