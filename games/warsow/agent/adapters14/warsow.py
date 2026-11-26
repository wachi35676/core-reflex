"""Warsow 2.1.2 under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.warsow.adapter, which stays unedited).

``Warsow14Adapter`` subclasses the shipped ``WarsowAdapter``. Under the fix group ``contract_1_4`` (launch config ``adapter_fixes: ["contract_1_4"]``)
it publishes the contract 1.4 capabilities record. With the group off it is the shipped adapter, byte for byte in what it publishes. Nothing is
rebuilt in Python from positions and nothing is counted in Python (contract_1_4.py ruling 1).

What the shipped hook (hook/ufa_hook.cpp, state_json) sends: frame, time_ms, match, done, why, and for the agent p, v, yaw, pitch, hp, maxhp, armor,
weapon, ammo, alive, duck, vh, score, team, plus every other client and the events. So:

* ``extra.move_state``: NOT CLAIMED. The hook sends no on ground flag, wall or ladder state (velocity and duck only). Naming ground contact from
  the vertical velocity would be a value computed in Python.
* ``extra.objective``: NOT CLAIMED. The launched mode is free for all deathmatch, a pure frag match with no objective.
* ``episode.outcome``: NOT CLAIMED. The hook sends ``done`` and ``why`` ("level_exit") and only the agent's own score, no winner.
* ``extra.zone``, ``extra.streak``, buys, ``dropped_by``: not sent or not in the game. zoom False: Warsow has no zoom and ``fov_deg`` never narrows.
  drop False: no drop input is mapped.

So the 1.4 support is the capabilities record, and the observation is the shipped one. The shipped adapter has no ``_fix`` attribute, so the fix
groups live in ``_fixes14``, set in ``launch`` from the launch config.

Preload and module trap: the shipped adapter loads /root/ufa-N0036/ufa_preload.so (module constant PRELOAD) with LD_PRELOAD, and the game module from
rt/basewsw/modules_21.pk3 under the config key ``rt``. Both are hash pinned in the plan entry (core_reflex/games.py) and ``rt``, ``home``, ``logs``,
``ufa_bugs``, ``argv_prefix`` and ``client_prefix`` are refused as config keys.
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapter_fixes import enabled_groups, fix_on
from ufa.adapters.warsow import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"

CLAIMS: dict[str, str] = {}      # nothing claimed: no 1.4 observation field can come from a signal the hook sends (see the module note)

NOTES = ("warsow: no 1.4 observation field claimed (the hook sends no ground, objective or winner signal), no zoom (no zoom in the game, fov_deg is "
         "constant), no drop. The observation is the shipped 1.3 one.")


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fixes14", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False, notes=NOTES)


_NORM_TYPES = ("hit", "damage_dealt")


def _norm_event(e: Any) -> Any:
    """``client<n>`` target of a hit or damage_dealt event to the integer n; every other event is returned as is."""
    if isinstance(e, dict) and e.get("type") in _NORM_TYPES:
        t = e.get("target")
        if isinstance(t, str) and t.startswith("client") and t[6:].isdigit():
            e = dict(e)
            e["target"] = int(t[6:])
    return e


class Warsow14Adapter(_base.WarsowAdapter):
    """The shipped adapter plus the 1.4 capabilities record, behind the fix group ``contract_1_4``."""

    def __init__(self) -> None:
        super().__init__()
        self._fixes14: frozenset[str] = frozenset()

    def launch(self, seed: int, config: Mapping[str, Any] | None = None) -> None:
        self._fixes14 = enabled_groups(config)
        super().launch(seed, config)

    def _to_canonical(self, st: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
        # ISSUES-WARSOW I1 (engineer ruling 2026-11-26): the hook names event targets "client<n>", the actors carry the integer id n.
        # Hit and damage targets become the integer id so the shared visible hit rule can match them. Nothing else is touched.
        return super()._to_canonical(st, [_norm_event(e) for e in events])

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = Warsow14Adapter
