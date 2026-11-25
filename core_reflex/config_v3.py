"""Frozen parameter block of the CORE reflex v3 (Open Quartz). v1 (config.py) and v2 (config_v2.py) are untouched, so
their hashes stay valid. Nothing here is added to config.CONFIGS or config_v2.CONFIGS_V2.

v3 = v2 plus the changes of analysis/DIAGNOSIS-V3.md, each justified by human plausibility (comment next to the value).
Iterations on development groups may change a value only to fix a measured problem and each change is logged in
analysis/V3-ITERATIONS.md. The final block is frozen by param_hash_v3().
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
from dataclasses import dataclass

from .config_v2 import GameConfigV2, ReflexParamsV2


@dataclass(frozen=True)
class GameConfigV3(GameConfigV2):
    band_m: tuple = (3.0, 18.0)        # lower edge 3 m (v2: 6 m): a person backs off only when an enemy is in their face
    # ---- generic game features. Each is config driven and a no op on Open Quartz (its values below keep v3 behaviour).
    fire_tol_k: float = 1.0            # fire tolerance tol = min(fire_tol_deg, k * atan(target_halfwidth_m / dist)); k <= 0 or halfwidth <= 0 turns it off
    target_halfwidth_m: float = 1000.0 # Open Quartz: the macro gate is distance independent, so the huge halfwidth keeps tol at fire_tol_deg 3.0
    ticks_per_step: float = 8.0        # engine ticks per control step: the unseen last tick is 1 / ticks_per_step of the last look (Open Quartz 8, 0.125)
    next_weapon_on_empty: bool = True  # may the reflex press next_weapon at all (empty weapon, skip weapon, melee)
    mag_size: float = 0.0              # magazine size, needed for the low magazine reload below (0 = unknown)
    reload_frac: float = 0.0           # reload when the magazine is under this fraction of mag_size and no enemy is perceived (0 = off)
    reload_gap: int = 4                # at least this many steps between reload presses
    skip_weapons: tuple = ()           # weapon names never kept in hand (a grenade): the reflex presses next_weapon to leave them and never fires them
    melee_weapons: tuple = ()          # weapon names of fist and melee weapons
    melee_range_m: float = 2.0         # holding a melee weapon the reflex fires only inside this distance
    reload_key: str = "reload_active"  # contract key of the game's own reload state (ufa contract extra.reload_active); P2 review fix
    reload_key_fallback: str = "reloading"  # older adapters
    melee_leave_gap: int = 8           # and tries next_weapon to leave the melee weapon at most once per this many steps


@dataclass(frozen=True)
class ReflexParamsV3(ReflexParamsV2):
    # 1. tracking lead: the last measured angular rate, no smoothing
    lead_target: float = 0.6           # people under-lead moving targets, 0.6 of the extrapolation (same value as v2)
    lead_accel: float = 0.5            # plus 0.5 of the latest change of the rate: a person extrapolates the motion they just saw
    # 5. tremor while holding aim is roughly 0.3 to 1 deg (v2 used 1.0, the top of that range); signal part stays 0.08
    noise_floor_deg: float = 0.5
    # 2. close range demand: a person stops jinking to line up a close shot
    close_m: float = 12.0              # under this distance the demand is high (target moves 1.6 to 3.1 deg per step)
    close_stop_p: float = 0.5          # chance per step to release the strafe key while off target (> stop_err_deg) and close
    close_seg_lo: float = 2            # strafe segments under close_m last 2 to 6 steps (v1 and v2: 3 to 10)
    close_seg_hi: float = 6
    # 3. back off rule: only with an enemy in your face
    back_edge_m: float = 3.0           # a back segment may start only under this distance (v2: 6 m)
    back_p: float = 0.3                # chance per segment of backing off under the edge (v2: 0.75)
    back_cancel_m: float = 4.0         # a back segment is cancelled once the distance is over this
    # 4. hold latch: hold the aim and the movement steady while a shot is lined up
    latch_on_steps: float = 2          # consecutive on target steps (error <= fire tolerance) that arm the latch
    latch_hold_steps: float = 3        # steps after them with no new strafe reversal, back segment, stop or plant
    latch_keep_stand: float = 0.0      # iteration 1 only (1: a latched stand was extended). Unused since review fix P1-1: a latch never keeps a stand or a back key


PARAMS_V3 = ReflexParamsV3()

OPEN_QUARTZ_V3 = GameConfigV3(name="open_quartz", units_per_m=32.0, eye_height_default=22.0, aim_height=4.0)

CONFIGS_V3: dict[str, GameConfigV3] = {"open_quartz": OPEN_QUARTZ_V3}


def param_hash_v3(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of every v3 reflex parameter and every v3 game config, canonical JSON (default: the frozen PARAMS_V3)."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3),
                       "games": {k: dataclasses.asdict(v) for k, v in sorted(CONFIGS_V3.items())}},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()
