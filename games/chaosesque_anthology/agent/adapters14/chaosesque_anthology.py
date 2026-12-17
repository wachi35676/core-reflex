"""ChaosEsque Anthology under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.chaosesque_anthology.adapter, which has no c14.py and stays unedited).

``ChaosEsque14Adapter`` subclasses the shipped ``ChaosEsqueAdapter``. Under the fix group ``contract_1_4`` (launch config
``adapter_fixes: ["contract_1_4"]``) it adds the contract 1.4 fields from signals the shipped hook (hook/ufa_hook.c) ALREADY sends.
With the group off it is the shipped adapter, byte for byte in what it publishes. Nothing is rebuilt in Python from positions and
nothing is counted in Python (contract_1_4.py ruling 1).

The shipped adapter never reads the launch config's ``adapter_fixes``, so this subclass reads it in ``launch`` (the same call the
Xonotic adapter makes, ``enabled_groups(config)``) and then runs the shipped launch unchanged.

What the game has, and where each value comes from:

* ``extra.move_state.on_ground``: bit FL_ONGROUND (512) of the player edict's own ``flags``, which the hook sends raw as ``self.flags``
  (hook/ufa_hook.c line 425 format string and line 436, ``(int)PRVM_serveredictfloat(s, flags)``). The bit is the engine's own:
  ``#define FL_ONGROUND 512`` in the working copy of the shipped engine source, src/darkplaces/server.h:369 (the Xonotic 2012 base this game
  forks, the same value Xonotic's c14.py cites). Null when the hook sends ``self`` null (no spawned body). The hook sends no wall contact,
  ladder or water state, so ``wall_contact`` and ``on_ladder`` are null and ``mode`` is left out (the contract allows it).
* ``extra.objective``: NOT CLAIMED. The adapter plays the game's own deathmatch, a pure frag match with no objective rows.
* ``episode.outcome``: NOT CLAIMED. The hook sends ``intermission`` and the player's frags but no winner, and the launched mode has no frag
  or time limit. Naming a winner from frags would be a value computed in Python.
* ``extra.zone``, ``extra.streak``, buys, ``dropped_by``: not in the game or not sent. zoom False: the contract presses no zoom and
  ``fov_deg`` never narrows (ADAPTER.md section 9). drop False: no drop input is mapped.
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapter_fixes import enabled_groups, fix_on
from ufa.adapters.chaosesque_anthology import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"
FL_ONGROUND = 512          # darkplaces server.h:369 (working copy of the shipped engine source)
SPAWN_HEALTH = 100.0       # the shipped spawn health: g_balance_health_start 100 (Xonotic default, read as hp 100.0 on the first obs of every smoke stream, adapt-smoke 2026-11-26)

CLAIMS = {
    "extra.move_state": ("on_ground from bit FL_ONGROUND (512) of the player edict's flags (hook self.flags), "
                         "wall_contact and on_ladder null (not sent), mode left out"),
}


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False,
                         notes="ChaosEsque Anthology: move_state only. No objective (frag match), no outcome (no winner sent), no zoom, no drop.")


def post_obs(raw: Mapping[str, Any], obs: dict[str, Any]) -> dict[str, Any]:
    s = raw.get("self")
    on_ground = bool(int(s["flags"]) & FL_ONGROUND) if isinstance(s, Mapping) and "flags" in s else None
    obs["extra"]["move_state"] = {"on_ground": on_ground, "wall_contact": None, "on_ladder": None}
    # H497: the shipped adapter sends hp_max = health_limit (999, the cap for health pickups and rot), so the frozen coach's hp / hp_max read 0.1 at full health.
    # The scale a coach should use is the spawn health.
    me = obs.get("self")
    if isinstance(me, dict) and me.get("hp_max") is not None:
        me["hp_max"] = SPAWN_HEALTH
    return obs


class ChaosEsque14Adapter(_base.ChaosEsqueAdapter):
    """The shipped adapter plus the 1.4 fields, behind the fix group ``contract_1_4``."""

    def __init__(self) -> None:
        super().__init__()
        self._fix: frozenset[str] = frozenset()

    def launch(self, seed: int, config: Mapping[str, Any] | None = None) -> None:
        self._fix = enabled_groups(config)
        super().launch(seed, config)

    def _to_canonical(self, raw: dict[str, Any]) -> dict[str, Any]:
        obs = super()._to_canonical(raw)
        if on(self):
            post_obs(raw, obs)
        return obs

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = ChaosEsque14Adapter
