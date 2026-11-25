"""Per game configuration and the fixed reflex parameters (CORE-OQ-RULE-2026-11-25.md sections 2 and 3).

Adding a new game needs only a new GameConfig entry in CONFIGS. Every numeric value in ReflexParams is the value
written in the rule, chosen for human plausibility and never tuned on hits or kills.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True)
class GameConfig:
    name: str
    units_per_m: float                 # game units per metre; Open Quartz: caps["units_per_m"] = 32.0, the same
                                       # conversion the frozen coach uses (coach_v2.py L228 self.upm, dist_m = d / upm)
    eye_height_default: float          # standing eye above pos, used when obs extra has no live eye height
    aim_height: float                  # aim point above the actor position (torso centre); OQ TARGET_HEIGHT = 4.0
                                       # (ufa/adapters/open_quartz/adapter.py L47)
    eye_height_key: str = "eye_height_now"   # key in obs["extra"]
    band_m: tuple = (6.0, 18.0)        # preferred fight distance band in metres
    fire_tol_deg: float = 3.0          # weapon fire tolerance, the macro's own gate


@dataclass(frozen=True)
class ReflexParams:
    step_s: float = 1.0 / 7.5
    cap_deg_step: float = 400.0 / 7.5  # the layer's cap, 53.33 deg per step
    # tracking
    gain: float = 0.55
    lead_alpha: float = 0.5
    lead_steps: float = 0.5
    noise_floor_deg: float = 1.0
    noise_rel: float = 0.08
    # fire
    fire_stop_deg: float = 6.0
    burst: tuple = (3, 7)
    pause: tuple = (1, 3)
    next_weapon_gap: int = 4
    # fight movement
    seg: tuple = (3, 10)
    switch_p: float = 0.7
    pause_seg_p: float = 0.15
    pause_seg: tuple = (1, 3)
    band_move_p: float = 0.75
    jump_p: float = 0.02
    # stuck
    stuck_m: float = 0.3
    stuck_steps: int = 6
    # search
    memory_steps: int = 22
    memory_gain: float = 0.35
    hit_turn_deg: float = 180.0
    hit_turn_max: float = 35.0
    wander_period: tuple = (15, 40)
    wander_offset: tuple = (30.0, 150.0)
    wander_seen_p: float = 0.5
    wander_seen_window_steps: int = 225    # 30 s at 7.5 Hz
    wander_gain: float = 0.25
    wander_max: float = 25.0
    level_gain: float = 0.3
    pitch_limit: float = 89.0


PARAMS = ReflexParams()

OPEN_QUARTZ = GameConfig(name="open_quartz", units_per_m=32.0, eye_height_default=22.0, aim_height=4.0)

CONFIGS: dict[str, GameConfig] = {"open_quartz": OPEN_QUARTZ}


def actions_from_caps(caps: Mapping[str, Any] | None) -> dict[str, bool]:
    """Which actions the reflex may use, from caps["actions"] and caps["look"] (defaults: the Open Quartz set)."""
    caps = caps or {}
    a = caps.get("actions") or {"move": True, "turn": True, "pitch": True, "fire": True, "jump": True,
                                "next_weapon": True}
    return {"move": bool(a.get("move", True)), "fire": bool(a.get("fire", True)), "jump": bool(a.get("jump", False)),
            "next_weapon": bool(a.get("next_weapon", False)),
            "look": bool(caps.get("look", True)),
            "turn": bool(a.get("turn", False)), "pitch": bool(a.get("pitch", False))}


def param_hash() -> str:
    """sha256 of every reflex parameter and every game config, canonical JSON."""
    blob = json.dumps({"params": dataclasses.asdict(PARAMS),
                       "games": {k: dataclasses.asdict(v) for k, v in sorted(CONFIGS.items())}},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()
