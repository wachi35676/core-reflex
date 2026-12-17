"""Astra Floor adapter, CORE wrapper (worker, 2026-11-26). Labels only, no game or hook change.

The shipped adapter (ufa/adapters/astra_floor/adapter.py, read only) puts the enemy kind of the target into every damage event as
detail["kind"], an integer 0..8 (Clot .. Siren). The shared credit rule ufa.env.agent_credit_excluded treats any detail["kind"] that is
neither None nor "enemy" as a friendly or self event and drops it, so with the shipped labels every hit, damage_dealt and kill of the
agent is excluded from visible_hits, hits, kills and damage (measured on the 2026-11-26 smoke: 45 hit events, 14 kills, episode record
hits 0, kills 0). This wrapper renames detail["kind"] to detail["enemy_kind"] on every event, so the value is kept and the rule no
longer reads it as a team marker. Nothing else changes: same hook, same game files, same observation, same pinned tree.
"""
from __future__ import annotations

from typing import Any

from ufa.adapters.astra_floor.adapter import AstraFloorAdapter


class AstraFloorCore(AstraFloorAdapter):
    def _to_canonical(self, raw: dict[str, Any]) -> dict[str, Any]:
        obs = super()._to_canonical(raw)
        for ev in obs.get("events") or []:
            d = ev.get("detail")
            if isinstance(d, dict) and "kind" in d:
                ev["detail"] = {("enemy_kind" if k == "kind" else k): v for k, v in d.items()}
        return obs


ADAPTER_CLASS = AstraFloorCore
