"""Contract 1.4 wrapper for Unvanquished (core-unvanquished, 2026-11-27).

Lives outside core_reflex/ so no frozen core code hash moves, and never edits r1c-prep.
UnvanquishedAdapter._events() emits detail["kind"] as the target entity kind ("client" or
"buildable") and detail["rel"] as the team relation ("enemy" or "team") unless the separate
"events" fix group is enabled, and omits kind normalization on EV_KILL even when "events" is
enabled. That collides with ufa.env.agent_credit_excluded's check
`d.get("kind") not in (None, "enemy")`, which would drop 100 percent of enemy hits, damage,
and kills. In addition, armed buildable actors carry id "b<entity>" while hit/damage events
carry the bare integer entity number as target, breaking visible_ids matching.

When contract_1_4 is on:
- Moves detail["kind"] ("client" or "buildable") to detail["target_kind"] and sets
  detail["kind"] = detail["rel"] whenever rel is "enemy" or "team".
- Sets detail["friendly"] = True whenever detail["friendly_fire"] is truthy.
- Normalizes bare integer target ids on buildable events to "b<id>" to match obs["actors"].
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapters.unvanquished import adapter as _base
from ufa.adapters.unvanquished import c14 as _c14
from ufa.contract import Action

PORT_LO = _base.PORT_LO
PORT_HI = _base.PORT_HI
XVFB_DISPLAY = _base.XVFB_DISPLAY


def normalize_events_c14(events: list[dict[str, Any]] | None) -> None:
    """Normalize Unvanquished event detail.kind, friendly flag, and buildable target ids in place."""
    for e in events or ():
        d = e.get("detail")
        if not isinstance(d, dict):
            continue
        if d.get("friendly_fire"):
            d["friendly"] = True
        rel = d.get("rel")
        if rel in ("enemy", "team") and d.get("kind") in ("client", "buildable"):
            d["target_kind"] = d["kind"]
            d["kind"] = rel
        if d.get("target_kind") == "buildable" and isinstance(e.get("target"), int) and not isinstance(e.get("target"), bool):
            e["target"] = f"b{e['target']}"


class UnvanquishedAdapter14(_base.UnvanquishedAdapter):
    def launch(self, seed: int, config: Mapping[str, Any] | None = None) -> None:
        _base.PORT_LO = PORT_LO
        _base.PORT_HI = PORT_HI
        _base.XVFB_DISPLAY = XVFB_DISPLAY
        super().launch(seed, config)

    def reset(self, seed: int) -> dict[str, Any]:
        obs = super().reset(seed)
        if _c14.on(self):
            normalize_events_c14(obs.get("events"))
        return obs

    def step(self, action: Action) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        obs, events = super().step(action)
        if _c14.on(self):
            normalize_events_c14(obs.get("events"))
            if events is not obs.get("events"):
                normalize_events_c14(events)
        return obs, events


UnvanquishedAdapter = UnvanquishedAdapter14
ADAPTER_CLASS = UnvanquishedAdapter14
