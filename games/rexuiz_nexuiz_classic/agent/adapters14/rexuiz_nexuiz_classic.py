"""Rexuiz (Nexuiz Classic) under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.rexuiz_nexuiz_classic.adapter, which stays unedited).

``Rexuiz14Adapter`` subclasses the shipped ``RexuizAdapter``. Under the fix group ``contract_1_4`` (launch config
``adapter_fixes: ["contract_1_4"]``) it adds the contract 1.4 fields from signals the shipped hook (hook/ufa_hook.c) ALREADY sends.
With the group off it is the shipped adapter, byte for byte in what it publishes. Nothing is rebuilt in Python from positions and
nothing is counted in Python (contract_1_4.py ruling 1).

The shipped Rexuiz adapter has no fix switch of its own (no ``_fix``, no ``adapter_fixes`` key), so this class reads the switch in
``launch`` with ``ufa.adapter_fixes.enabled_groups`` and nothing else about the launch changes.

What the game has, and where each value comes from:

* ``extra.move_state.on_ground``: bit FL_ONGROUND (512) of the player edict's own ``flags``, which the hook sends raw as ``self.flags``
  (hook/ufa_hook.c lines 377 and 388, ``(int)PRVM_serveredictfloat(s, flags)``). The bit is the engine's own: ``#define FL_ONGROUND 512``
  (DarkPlacesRM server.h:386), set on the walking player by the engine (sv_phys.c:1337) and cleared when it leaves
  the ground. Null when the hook sends ``self`` null (no spawned body). No wall contact or ladder state is sent, so both are null and
  ``mode`` is left out (the contract allows it).
* ``extra.objective``: NOT CLAIMED. The adapter plays the shipped free for all deathmatch, a pure frag match with no objective rows.
* ``episode.outcome``: NOT CLAIMED. The hook sends ``intermission`` and the player's frags but no winner, and the launched mode sets
  g_timelimit 0 and g_scorelimit 0, so the match has no frag or time limit end. Naming a winner from frags would be a value
  computed in Python.
* ``extra.zone``, ``extra.streak``, buys, ``dropped_by``: not in the game or not sent. zoom False: the nex and the camping rifle zoom only on
  a separate zoom button the adapter never sends (ADAPTER.md section 5), so ``fov_deg`` never narrows. drop False: no drop input is mapped.
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapter_fixes import enabled_groups, fix_on
from ufa.adapters.rexuiz_nexuiz_classic import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"
FL_ONGROUND = 512          # DarkPlacesRM server.h:386 (work/R64445/src/engine)
SPAWN_HEALTH = 150.0      # g_balance_health_start 150 (rexuiz-extra.cfg line 3913 in rexuiz.pk3). The shipped adapter reports hp_max = g_balance_health_limit 999 (the pickup cap), which
                          # makes the frozen coach read hp / hp_max as always low (coach_v2.py line 313), so the wrapper reports the spawn health as hp_max (engineer ruling H497, 2026-11-26)

CLAIMS = {
    "extra.move_state": ("on_ground from bit FL_ONGROUND (512) of the player edict's flags (hook self.flags, ufa_hook.c:377,388), "
                         "wall_contact and on_ladder null (not sent), mode left out (no water flag is sent)"),
}


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False,
                         notes="Rexuiz: move_state only. No objective (frag match), no outcome (no winner sent), no zoom, no drop.")


def post_obs(raw: Mapping[str, Any], obs: dict[str, Any]) -> dict[str, Any]:
    s = raw.get("self")
    on_ground = bool(int(s["flags"]) & FL_ONGROUND) if isinstance(s, Mapping) and "flags" in s else None
    obs["extra"]["move_state"] = {"on_ground": on_ground, "wall_contact": None, "on_ladder": None}
    return obs


class Rexuiz14Adapter(_base.RexuizAdapter):
    """The shipped adapter plus the 1.4 fields, behind the fix group ``contract_1_4``."""

    def __init__(self) -> None:
        super().__init__()
        self._fix: frozenset[str] = frozenset()

    def launch(self, seed: int, config: Mapping[str, Any] | None = None) -> None:
        self._fix = enabled_groups(config)
        super().launch(seed, config)

    def _to_canonical(self, raw: dict[str, Any]) -> dict[str, Any]:
        obs = super()._to_canonical(raw)
        s = obs.get("self")
        if isinstance(s, dict) and s.get("hp_max") is not None:
            s["hp_max"] = SPAWN_HEALTH
        if on(self):
            post_obs(raw, obs)
        return obs

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = Rexuiz14Adapter
