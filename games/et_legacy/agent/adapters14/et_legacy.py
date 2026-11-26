"""ET: Legacy under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.et_legacy.adapter, which stays unedited and has no c14.py).

``EtLegacy14Adapter`` subclasses the shipped ``EtLegacyAdapter``. Under the fix group ``contract_1_4`` (launch config ``adapter_fixes: ["contract_1_4"]``)
it adds the contract 1.4 fields from signals the shipped hook (hook/thesis_ctl.c) ALREADY sends. With the group off it publishes exactly what the shipped
adapter publishes. Nothing is rebuilt in Python from positions and nothing is counted in Python (contract_1_4.py ruling 1).

The shipped adapter keeps its fix groups in ``self._fix`` (a frozenset set in ``launch`` by ``enabled_groups``), the same shape as AudioQuake and Cube.

What the game has, and where each value comes from:

* ``extra.move_state.on_ground``: the engine's own ``ps->groundEntityNum != ENTITYNUM_NONE``, sent as ``onground`` (thesis_ctl.c:816). The shipped adapter
  already publishes it as ``extra.onground``. Null while the agent has no live body (dead, in limbo, not spawned), because the shipped adapter keeps the last
  live values for those steps.
* ``extra.move_state.on_ladder``: bit PMF_LADDER (4) of the player state's own ``pm_flags``, which the hook sends raw as ``pmf`` (thesis_ctl.c:851,
  bg_public.h:532). The same field already feeds ``self.crouched`` (PMF_DUCKED, bit 1). Null when ``pmf`` is absent.
* ``extra.move_state.wall_contact``: null. The game keeps no wall contact flag and the hook sends none.
* ``extra.move_state.mode``: left out. The hook sends no water level.
* ``extra.objective``: NOT CLAIMED. The hook sends the map's trigger volumes (``objectives``, positions and team) and the raw ``obj_cs`` configstring
  (keys x1.. and a1.., values 0, 1, 2) but nothing ties a configstring key to a trigger volume, so a row with a state would have to be built in Python.
* ``episode.outcome``: NOT CLAIMED. The hook sends ``gamestate`` (intermission) but no winner, and the launched game has ``timelimit 0``, so an episode
  ends at ``max_steps`` unless the objective ends the map.
* ``extra.zone``, ``extra.streak``, buys, ``dropped_by``: not in the game or not sent.
* zoom False: ``self.fov_deg`` is the constant 73.74 degrees vertical. A live value exists behind the separate layer input switch ``layer_inputs`` (weapon and
  eflags to CG_Zoom and CG_CalcFov) but it is off by default, ignores the 150 ms binocular transition, and is refused by the plan entry, so zoom is not declared
  (ruling 6 needs a live value). The default medic carries no scoped weapon. drop False: no drop input is mapped.
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapter_fixes import fix_on
from ufa.adapters.et_legacy import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"
PMF_LADDER = 4            # bg_public.h:532, "player is on a ladder"

CLAIMS = {
    "extra.move_state": ("on_ground from ps.groundEntityNum != ENTITYNUM_NONE (hook onground, thesis_ctl.c:816), on_ladder from bit PMF_LADDER (4) of "
                         "ps.pm_flags (hook pmf, thesis_ctl.c:851, bg_public.h:532), null while the body is not alive, wall_contact null "
                         "(not kept by the game), mode left out (no water level is sent)"),
}

NOTES = ("ET Legacy: move_state only. No objective (the configstring keys are not tied to the trigger volumes the hook sends), no outcome (no winner sent), "
         "no zoom (fov_deg is constant unless the separate layer_inputs switch is on), no drop.")


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False, notes=NOTES)


def move_state(ag: Mapping[str, Any]) -> dict[str, Any]:
    """The 1.4 move_state of the agent's own record of this step (``st["agents"][0]``)."""
    live = bool(ag.get("alive")) and "pos" in ag
    return {"on_ground": bool(ag["onground"]) if live and "onground" in ag else None,
            "wall_contact": None,
            "on_ladder": bool(int(ag["pmf"]) & PMF_LADDER) if live and "pmf" in ag else None}


class EtLegacy14Adapter(_base.EtLegacyAdapter):
    """The shipped adapter plus the 1.4 fields, behind the fix group ``contract_1_4``."""

    def _to_canonical(self, st: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
        obs = super()._to_canonical(st, events)
        if on(self):
            obs["extra"]["move_state"] = move_state((st.get("agents") or [{}])[0])
        return obs

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = EtLegacy14Adapter
