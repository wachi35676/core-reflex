"""AssaultCube under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.assaultcube.adapter, which stays unedited).

``AssaultCube14Adapter`` subclasses the shipped ``AssaultCubeAdapter``. Under the fix group ``contract_1_4`` (launch config
``adapter_fixes: ["contract_1_4"]``) it adds the contract 1.4 fields from signals the shipped hook (hook/ufa_hook.cpp) ALREADY sends.
With the group off it is the shipped adapter, byte for byte in what it publishes. Nothing is rebuilt in Python from positions and
nothing is counted in Python (contract_1_4.py ruling 1).

What the game has, and where each value comes from:

* ``extra.move_state.on_ground``: the engine's own ``physent.onfloor``, which the hook sends as ``p.onfloor`` (ufa_hook.cpp line 273,
  already published by the shipped adapter as ``extra.onfloor``). AssaultCube keeps no wall contact or ladder state and the hook sends
  no water flag, so ``wall_contact`` and ``on_ladder`` are null and ``mode`` is left out (the contract lets it be absent).
* ``extra.objective``: NOT CLAIMED. The adapter plays the game's own Bot Deathmatch (mode 8), a pure frag match with no objective rows.
* ``episode.outcome``: NOT CLAIMED (as for Xonotic). The hook sends ``intermission`` and the frags of every player, but no winner, and
  naming one from frags would be a value computed in Python.
* ``extra.zone``, ``extra.streak``, buys, ``dropped_by``: not in the game or not sent. zoom False: the hook sends no zoom input and
  ``fov_deg`` never narrows live (ruling 6). drop False: no drop input is mapped.
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapter_fixes import fix_on
from ufa.adapters.assaultcube import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"

CLAIMS = {
    "extra.move_state": ("on_ground from the engine's physent.onfloor (hook p.onfloor, ufa_hook.cpp:273), wall_contact and on_ladder "
                         "null (not kept by the game), mode left out (no water flag is sent)"),
}


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False,
                         notes="AssaultCube: move_state only. No objective (frag match), no outcome (no winner sent), no zoom, no drop.")


def post_obs(raw: Mapping[str, Any], obs: dict[str, Any]) -> dict[str, Any]:
    p = raw.get("p") or {}
    obs["extra"]["move_state"] = {"on_ground": bool(p["onfloor"]) if "onfloor" in p else None,
                                  "wall_contact": None, "on_ladder": None}
    return obs


class AssaultCube14Adapter(_base.AssaultCubeAdapter):
    """The shipped adapter plus the 1.4 fields, behind the fix group ``contract_1_4``."""

    def _to_canonical(self, raw: dict[str, Any]) -> dict[str, Any]:
        obs = super()._to_canonical(raw)
        if on(self):
            post_obs(raw, obs)
        return obs

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = AssaultCube14Adapter
