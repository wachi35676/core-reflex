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

from dataclasses import dataclass

from .config_v3 import CONFIGS_V3, GameConfigV3, ReflexParamsV3, PARAMS_V3


@dataclass(frozen=True)
class GameConfigV3G(GameConfigV3):
    """GameConfigV3 plus the generic features of the games-dev branch. They live in a subclass so that GameConfigV3, the Open
    Quartz config and param_hash_v3() (hashes asdict of the frozen v3 classes) stay exactly as frozen. reflex_v3.py reads each
    field with getattr(cfg, name, neutral), so a plain GameConfigV3 (Open Quartz, Cube 2) takes the unchanged code path."""
    fire_tol_min_deg: float = 0.0          # floor of the fire window: tol = clamp(fire_tol_k * atan(halfwidth / dist), fire_tol_min_deg, fire_tol_deg). 0 = no floor
    recoil_comp_gain: float = 0.0          # share of the learned view kick that is pulled down on firing steps. 0 = off. A perfect cancel (1.0) is never allowed (hard limit 0.8)
    recoil_comp_alpha: float = 0.3         # EMA weight of the newest kick sample (per firing step)
    recoil_comp_yaw_min_deg: float = 0.2   # the yaw kick is compensated only while its EMA magnitude is over this
    recoil_outlier_deg: float = 8.0        # a kick sample over this is a respawn or teleport, not recoil, and is dropped
    far_stop_p: float = 0.0                # beyond band_m[1], with the crosshair outside the fire window and no latch, a move key is released with this chance per step (0 = off)
    stuck_fast_steps: int = 0              # steps holding a move key without moving that make the body stuck (0 = the frozen PARAMS_V3 stuck_steps, 6)
    stuck_turn_min_deg: float = 0.0        # a stuck body picks a new heading this many degrees (to 180) off its current one and drops a blocked walk to the last seen point. 0 = off


DUST_CORRIDOR = GameConfigV3G(
    name="dust_corridor",
    units_per_m=1.0,                    # adapter: metres
    eye_height_default=1.62,            # standing; the obs sends eye_height_now every step (it moves with the stance spring)
    aim_height=1.30,                    # measured chest joint above the actor position (ADAPTER.md sec 9)
    band_m=(5.0, 20.0),                 # one carbine whose damage falls off from 34 m, short corridors: a person closes up
                                        # beyond 20 m (spread and recoil make long shots poor) and only ever backs off inside 3 m
    fire_tol_deg=3.0,                   # cap, the same as Open Quartz
    move_speed_u_s=5.7,                 # the walk speed, the forward key is the walk key (Player.js SPEED table)
    fire_tol_k=1.5,                     # it1: a person fires when the crosshair is roughly over the target, within about a crosshair's
                                        # width, not only on the exact chest centreline: tol = clamp(1.5 * atan(halfwidth / dist), min, 3.0)
    fire_tol_min_deg=0.8,               # it1: floor of the fire window (it0: none). 0.86 deg at 20 m, 0.8 beyond 21.5 m
    target_halfwidth_m=0.20,            # chest capsule radius 0.20 m (Character.js). 1.15 deg at 10 m, 0.57 at 20 m (before k)
    far_stop_p=0.5,                     # it3: beyond 20 m 76 to 78 percent of the long shots were fired at 1 m/s or faster and hit half as often as standing ones;
                                        # a person stops to take a long shot (same chance as the close range release, close_stop_p 0.5)
    stuck_fast_steps=3,                 # it2: a person notices within about half a second that the body is not moving (the frozen rule needs 7 steps, 0.9 s)
    stuck_turn_min_deg=90.0,            # it2: and turns away from the wall or corner (90 to 180 degrees) instead of 30 to 150 or back toward the last seen enemy
    recoil_comp_gain=0.7,               # it1: view recoil is real (about 0.95 deg of pitch per firing step). A person learns the pattern
                                        # and pulls down most but not all of it: 0.7 of the learned kick, never a perfect cancel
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


def param_hash_dust(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and the Dust Corridor block alone, canonical JSON. Unlike param_hash_v3_games() it does
    not move when the Cube 2 block is developed, so it is the hash FREEZE-DUST.json pins."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3), "dust_corridor": dataclasses.asdict(DUST_CORRIDOR)},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()
