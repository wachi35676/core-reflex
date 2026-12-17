"""Ballpoint Breach event credit fix, built BESIDE the shipped adapter (ufa.adapters.ballpoint_breach.adapter, which stays unedited, and which already carries
its contract 1.4 code in its c14.py).

Why this exists. The shipped hook puts the ENEMY TYPE of a damage_dealt and a kill event in ``detail.kind`` (grunt, rusher, heavy, marksman, boss: hook.js
handleEnemyEvent). The shared credit rule ``ufa.env.agent_credit_excluded`` reads ``detail.kind`` as the kind of the CREDIT and excludes anything that is
not None or "enemy", so every own kill and every own damage_dealt of this game is dropped from the episode meter (measured in the connection smoke:
20 own kill events and 61 own damage_dealt events in a stream, the episode record said kills 0 and damage 0.0, hits 61 because the hit event carries no kind).

What it does. ``BallpointBreach14Adapter`` is the shipped adapter plus one change: on an event whose ``detail`` holds an enemy type under ``kind``, the key is
renamed ``enemy_kind`` (same value). Nothing else in the observation moves, no value is computed, nothing is added. The ``damage_taken`` event keeps its
``kind`` (its target is "self", so the credit rule already excludes it, and it is never credited to the agent).
"""
from __future__ import annotations

from typing import Any

from ufa.adapters.ballpoint_breach import adapter as _base

ENEMY_TYPES = ("grunt", "rusher", "heavy", "marksman", "boss")


def rename_enemy_kind(obs: dict[str, Any]) -> dict[str, Any]:
    for e in obs.get("events") or ():
        d = e.get("detail")
        if isinstance(d, dict) and e.get("type") in ("damage_dealt", "kill") and d.get("kind") in ENEMY_TYPES:
            d["enemy_kind"] = d.pop("kind")
    return obs


class BallpointBreach14Adapter(_base.BallpointBreachAdapter):
    """The shipped adapter with the enemy type moved out of ``detail.kind`` of own kill and damage_dealt events."""

    def _to_canonical(self, raw: dict[str, Any]) -> dict[str, Any]:
        return rename_enemy_kind(super()._to_canonical(raw))


ADAPTER_CLASS = BallpointBreach14Adapter
