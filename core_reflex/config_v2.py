"""Frozen parameter block of the CORE reflex v2 (Open Quartz). v1's config.py and param_hash() are untouched, so the v1
hash 291933a9... and the config.py sha256 8f4fd0f6... stay valid. Nothing here is added to config.CONFIGS.

Every value is chosen for human plausibility (reason in the comment), never tuned on hits or kills. Iterations on
development groups may change a value only to fix a measured problem and each change is logged in
analysis/V2-ITERATIONS.md. The final block is frozen by param_hash_v2().
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
from dataclasses import dataclass

from .config import GameConfig, ReflexParams


@dataclass(frozen=True)
class GameConfigV2(GameConfig):
    move_speed_u_s: float = 320.0      # Open Quartz player speed, 10 m per second at 32 units per metre (DIAGNOSIS-V2)


@dataclass(frozen=True)
class ReflexParamsV2(ReflexParams):
    # tracking, two phase. The view command is  gain * raw_error + own_ff + lead_target * smoothed_target_rate
    gain_acq: float = 0.6              # eased ballistic swing toward a new or far target (still far under the layer cap)
    gain_pur: float = 0.95             # per step POSITION error gain of a mouse hand, chosen on development aim error (it4) to keep an
                                       # eased pursuit (the realised look closes 0.75 of a 3-8 deg error per step, not all of it). NOT the
                                       # eye pursuit velocity gain of 0.8-0.95 from the literature, which is a different quantity
    acq_deg: float = 8.0               # error above this is acquisition, at or below is pursuit
    lead_target: float = 0.6           # people under-lead moving targets: 0.6 of one step of the smoothed target rate
    own_blend: float = 0.3             # on a step where the move key changed, velocity moves 0.3 of the way to the
                                       # new key's velocity within the step (fitted on the diagnosis logs, see notes)
    tick_lag: float = 0.125            # the observed view lags the engine view by the last of the 8 ticks of the previous look
                                       # (DIAGNOSIS-V2 a): a person feels their own hand movement, so add that part back
    burst_hold_dir: float = 0.0        # 1.0: do not reverse the strafe direction while a burst is on (people hold the
                                       # strafe while they shoot, a reversal mid burst throws the aim)
    # stop and shoot
    stop_err_deg: float = 3.0          # the fire tolerance: people slow down to line up a shot
    stop_p: float = 0.15               # chance per step to release the strafe key while error is over the tolerance
    plant_p: float = 0.15              # chance per burst to plant (no move key for the whole burst)
    # search pitch (fixes the 80+ degree pitch of v1 memory mode)
    mem_pitch_limit: float = 30.0      # people do not stare at the ceiling or floor while looking for a lost enemy
    hit_level_gain: float = 0.3        # ease the pitch back to level while turning toward damage


PARAMS_V2 = ReflexParamsV2()

OPEN_QUARTZ_V2 = GameConfigV2(name="open_quartz", units_per_m=32.0, eye_height_default=22.0, aim_height=4.0)

CONFIGS_V2: dict[str, GameConfigV2] = {"open_quartz": OPEN_QUARTZ_V2}


def param_hash_v2(params: ReflexParamsV2 | None = None) -> str:
    """sha256 of every v2 reflex parameter and every v2 game config, canonical JSON (default: the frozen PARAMS_V2)."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V2),
                       "games": {k: dataclasses.asdict(v) for k, v in sorted(CONFIGS_V2.items())}},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()
