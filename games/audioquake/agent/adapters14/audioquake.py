"""AudioQuake under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.audioquake.adapter, which stays unedited).

``AudioQuake14Adapter`` subclasses the shipped ``AudioQuakeAdapter``. Under the fix group ``contract_1_4`` (launch config
``adapter_fixes: ["contract_1_4"]``) it adds the contract 1.4 fields from signals the shipped hook (hook/ufa_hook.c) ALREADY sends.
With the group off it is the shipped adapter, byte for byte in what it publishes. Nothing is rebuilt in Python from positions and
nothing is counted in Python (contract_1_4.py ruling 1).

What the game has, and where each value comes from:

* ``extra.move_state.on_ground``: bit FL_ONGROUND (512) of the player edict's own ``flags``, which the hook sends raw as
  ``self.flags`` (ufa_hook.c line 347, ``(int)self->v.flags``). The bit is the game engine's own: ``#define FL_ONGROUND 512``
  (zquake source/server.h:336), set and cleared on the walking player by the server's player move in source/sv_user.c lines 2053 to 2058
  (``pmove.onground`` copied into ``sv_player->v.flags``), and read by the engine itself at sv_user.c:1995 and :2022. Null when the hook
  sends ``self`` null (no spawned body). Quake keeps no wall contact or ladder state and the hook sends no water flag, so ``wall_contact``
  and ``on_ladder`` are null and ``mode`` is left out (the contract allows it).
* ``extra.objective``: NOT CLAIMED. The adapter plays the game's own free for all deathmatch, a pure frag match with no objective rows.
* ``episode.outcome``: NOT CLAIMED (as for Xonotic and AssaultCube). The hook sends ``intermission`` and the player's frags, but no winner,
  and the launched mode has no frag or time limit, so no intermission is reached in an episode. Naming a winner from frags would be a
  value computed in Python.
* ``extra.zone``, ``extra.streak``, buys, ``dropped_by``: not in the game or not sent. zoom False: Quake has no zoom and ``fov_deg`` never
  narrows. drop False: no drop input is mapped.
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapter_fixes import fix_on
from ufa.adapters.audioquake import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"
FL_ONGROUND = 512          # zquake source/server.h:336

CLAIMS = {
    "extra.move_state": ("on_ground from bit FL_ONGROUND (512) of the player edict's flags (hook self.flags, ufa_hook.c:347), "
                         "wall_contact and on_ladder null (not kept by the game), mode left out (no water flag is sent)"),
}


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False,
                         notes="AudioQuake: move_state only. No objective (frag match), no outcome (no winner sent), no zoom, no drop.")


def post_obs(raw: Mapping[str, Any], obs: dict[str, Any]) -> dict[str, Any]:
    s = raw.get("self")
    on_ground = bool(int(s["flags"]) & FL_ONGROUND) if isinstance(s, Mapping) and "flags" in s else None
    obs["extra"]["move_state"] = {"on_ground": on_ground, "wall_contact": None, "on_ladder": None}
    return obs


class AudioQuake14Adapter(_base.AudioQuakeAdapter):
    """The shipped adapter plus the 1.4 fields, behind the fix group ``contract_1_4``."""

    def _to_canonical(self, raw: dict[str, Any]) -> dict[str, Any]:
        obs = super()._to_canonical(raw)
        if on(self):
            post_obs(raw, obs)
        return obs

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = AudioQuake14Adapter
