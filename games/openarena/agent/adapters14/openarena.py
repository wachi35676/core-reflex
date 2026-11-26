"""OpenArena 0.8.8 (ioquake3 engine, native qagame hook) under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.openarena.adapter, which stays unedited).

``OpenArena14Adapter`` subclasses the shipped ``OpenArenaAdapter``. Under the fix group ``contract_1_4`` (launch config ``adapter_fixes: ["contract_1_4"]``) it
adds the contract 1.4 fields from signals the shipped hook (hook/thesis_ctl.c) ALREADY sends. With the group off it is the shipped adapter, byte for byte in what
it publishes. Nothing is rebuilt in Python from positions and nothing is counted in Python (contract_1_4.py ruling 1).

The shipped adapter has no ``_fix`` attribute and never reads ``adapter_fixes``, so the group is read in ``launch`` into ``_fixes14`` (the way
``ufa.adapter_fixes.enabled_groups`` reads it).

What the game has, and where each value comes from:

* ``extra.move_state.on_ground``: the game's own ``playerState_t.groundEntityNum``, which pmove sets to the entity under the feet (code/game/bg_pmove.c:1236,
  PM_GroundTrace) or to ENTITYNUM_NONE in the air (bg_pmove.c:414, :1096, :1140, :1192, :1205). The hook sends ``groundEntityNum != ENTITYNUM_NONE`` as
  ``agent.ground`` (hook/thesis_ctl.c:415, field written at :398). It is read from the CURRENT step's agent record, so it is null while the hook reports no
  spawned agent (``{"spawned":0,"alive":0}``), unlike the shipped ``extra.onground``, which repeats the last record. The game keeps no wall contact or ladder
  state in the player state (pm_flags has no such bit), so ``wall_contact`` and ``on_ladder`` are null. ``mode`` is left out: the hook sends no water level.
* ``extra.objective``: NOT CLAIMED. The adapter plays free for all (g_gametype 0), a pure frag match with fraglimit 0 and timelimit 0: no objective rows.
* ``episode.outcome``: NOT CLAIMED. With fraglimit 0 and timelimit 0 the game never reaches intermission in an episode, and where it does (another config) the
  hook sends only the intermission flag (thesis_ctl.c:380) and no winner, so naming one would be a value computed in Python.
* ``extra.streak``: NOT CLAIMED. The default runtime sends whole episode kills and deaths and the score, no streak counter. The excellent award count ``exc``
  exists only on a measurement build, and a streak rebuilt from kill events is forbidden (ruling 1).
* ``log_path``: the plan driver gives every launch its own server log (``log_path``, logs/launch-N-server.log) and seals it by hash. The shipped adapter ignores
  the key and writes one fixed log (``server.log`` of the last boot only, in its work folder). Under the group ``close`` copies that file to ``log_path`` after the
  server has stopped, so the launch record carries the log of the LAST boot of the launch (a reset is a relaunch and truncates the file). No observation changes.
* ``extra.zone``, buys, ``dropped_by``: not in the game or not sent.
* zoom False: the zoom key is client side (cgame ``cg.zoomed``, code/cgame/cg_view.c:569 to :580) and the adapter drives a server slot with a constant
  ``fov_deg``. drop False: free for all has no drop input.
"""
from __future__ import annotations

import os
import shutil
from typing import Any, Mapping

from ufa.adapter_fixes import enabled_groups, fix_on
from ufa.adapters.openarena import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"

CLAIMS = {
    "extra.move_state": ("on_ground from playerState groundEntityNum != ENTITYNUM_NONE (hook agent.ground, thesis_ctl.c:415), "
                         "wall_contact and on_ladder null (not kept by the game), mode left out (no water level is sent)"),
}


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fixes14", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False,
                         notes="OpenArena: move_state only. No objective (frag match), no outcome (no winner sent), no streak, no zoom (client side), no drop.")


def post_obs(st: Mapping[str, Any], obs: dict[str, Any]) -> dict[str, Any]:
    ag = st.get("agent") or {}
    obs["extra"]["move_state"] = {"on_ground": bool(ag["ground"]) if "ground" in ag else None, "wall_contact": None, "on_ladder": None}
    return obs


class OpenArena14Adapter(_base.OpenArenaAdapter):
    """The shipped adapter plus the 1.4 fields, behind the fix group ``contract_1_4``."""

    def __init__(self) -> None:
        super().__init__()
        self._fixes14: frozenset[str] = frozenset()

    def launch(self, seed: int, config: Mapping[str, Any] | None = None) -> None:
        self._fixes14 = enabled_groups(config)
        super().launch(seed, config)

    def _to_canonical(self, st: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
        obs = super()._to_canonical(st, events)
        if on(self):
            post_obs(st, obs)
        return obs

    def close(self) -> None:
        super().close()
        dst = (self.cfg or {}).get("log_path")
        if on(self) and dst and self._log and os.path.exists(self._log):
            try:
                shutil.copyfile(self._log, str(dst))
            except OSError:
                pass

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = OpenArena14Adapter
