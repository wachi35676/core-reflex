"""Vortex Arena (Godot 4.6 .NET) under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.vortex_arena.adapter, which stays unedited).

``VortexArena14Adapter`` subclasses the shipped ``VortexArenaAdapter``. Under the fix group ``contract_1_4`` (launch config
``adapter_fixes: ["contract_1_4"]``) it adds the contract 1.4 fields from signals the shipped hook (hook/NetGame.Ufa.cs) ALREADY sends. With the
group off it publishes exactly what the shipped adapter publishes. Nothing is rebuilt in Python from positions and nothing is counted in Python.

* ``extra.move_state.on_ground``: the hook sends ``extra.on_ground`` = ``me.OnGround`` (NetGame.Ufa.cs line 374), the game's own player flag.
  ``wall_contact`` and ``on_ladder`` are null (the hook sends neither), ``mode`` is left out.
* ``extra.objective``: NOT CLAIMED. The launched mode is plain deathmatch (frag and time limit), no objective rows.
* ``episode.outcome``: NOT CLAIMED. The hook sends ``match_ended`` but no winner.
* ``extra.zone``, ``extra.streak``, buys, ``dropped_by``: not sent. zoom False: ``fov_deg`` is a constant derived from the cvar. drop False: no drop input.
"""
from __future__ import annotations

from typing import Any

from ufa.adapter_fixes import fix_on
from ufa.adapters.vortex_arena import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"

CLAIMS = {
    "extra.move_state": ("on_ground from extra.on_ground = me.OnGround (hook NetGame.Ufa.cs line 374), wall_contact and on_ladder null "
                         "(not sent), mode left out"),
}


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False,
                         notes="Vortex Arena: move_state.on_ground only. No objective (deathmatch), no outcome (no winner sent), no zoom, no drop.")


def post_obs(raw: Any, obs: dict[str, Any]) -> dict[str, Any]:
    og = raw.get("extra", {}).get("on_ground") if isinstance(raw, dict) else None
    obs["extra"]["move_state"] = {"on_ground": og if isinstance(og, bool) else None, "wall_contact": None, "on_ladder": None}
    return obs


class VortexArena14Adapter(_base.VortexArenaAdapter):
    """The shipped adapter plus the 1.4 fields, behind the fix group ``contract_1_4``."""

    def _to_canonical(self, raw: dict[str, Any], reset: bool = False) -> dict[str, Any]:
        obs = super()._to_canonical(raw, reset)
        if on(self):
            post_obs(raw, obs)
        return obs

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = VortexArena14Adapter
