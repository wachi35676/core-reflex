"""Xo Beta (R64399, three.js and Rapier match simulation in Node, tier T1) under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.xo_beta.adapter, unedited).

``XoBeta14Adapter`` subclasses the shipped ``XoBetaAdapter``. Under the fix group ``contract_1_4`` (launch config ``adapter_fixes: ["contract_1_4"]``) it adds the 1.4 fields from signals the
shipped bridge (hook/ufa_bridge.ts state(), lines 285 to 302) ALREADY sends. With the group off it is the shipped adapter, byte for byte in what it publishes. Nothing is counted in Python.

* ``extra.move_state``: the shipped adapter already publishes ``extra.move_state`` as the actor state STRING (bridge ``move_state: a.state``). Contract 1.4 needs a dict there, so under the group the dict
  replaces the string and the string moves to ``mode`` (engineer ruling 2026-11-26, PER-GAME.md of c14_pilot_runs). ``on_ground`` is the game's own ``body.grounded`` (bridge ``grounded``,
  physics.ts 671 ``computedGrounded``), null while the agent is still aboard the transport (``deployed`` false, the body is not the one that moves). ``wall_contact`` and ``on_ladder`` null (not kept).
* ``episode.outcome``: from the game's own winner (match.ts 1454 and 1474 set ``finished`` and ``winner``, bridge ``finished`` and ``agent_won = m.winner === a``): "won" when finished and the agent is
  the winner, "lost" when finished and the game names another winner, "unknown" at every other end (the agent's death before the match is decided has no game named result, and the adapter's own
  ``time_limit`` end), null while running.
* ``extra.objective``: NOT CLAIMED (the stats, alive_count and placement are counters, the game has no objective row for the agent in solo). zone, streak, buys, dropped_by: not in the game or not sent.
  zoom False: aim down sights is never pressed (the bridge never sets adsHeld) so fov never narrows. drop False: no drop item input.
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapter_fixes import fix_on
from ufa.adapters.xo_beta import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"

CLAIMS = {
    "extra.move_state": ("on_ground from the game's body.grounded (bridge grounded, null aboard the transport), mode the game's own actor state string "
                         "(bridge move_state a.state), wall_contact and on_ladder null (not kept)"),
    "episode.outcome": ("won or lost from the game's own winner (match.ts finished and winner, bridge finished and agent_won); unknown at the agent's death before a decision "
                        "and at the adapter's time_limit"),
}

NOTES = ("xo_beta: move_state (on_ground, mode) and outcome claimed. No objective, zone, streak, zoom or drop. One life per episode. extra.move_state carried the actor state "
         "string in 1.3; under 1.4 that string is move_state.mode.")


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False, notes=NOTES)


def outcome_of(raw: Mapping[str, Any], done: bool) -> str | None:
    if not done:
        return None
    if raw.get("finished"):
        if raw.get("agent_won"):
            return "won"
        if raw.get("winner"):
            return "lost"
    return "unknown"


def post_obs(raw: Mapping[str, Any], obs: dict[str, Any]) -> dict[str, Any]:
    g = raw.get("grounded")
    obs["extra"]["move_state"] = {"on_ground": bool(g) if (g is not None and raw.get("deployed")) else None,
                                  "wall_contact": None, "on_ladder": None,
                                  "mode": raw.get("move_state") if isinstance(raw.get("move_state"), str) else None}
    obs["episode"]["outcome"] = outcome_of(raw, bool(obs["episode"]["done"]))
    return obs


class XoBeta14Adapter(_base.XoBetaAdapter):
    """The shipped adapter plus the 1.4 fields, behind the fix group ``contract_1_4``."""

    def _to_canonical(self, raw: dict[str, Any]) -> dict[str, Any]:
        obs = super()._to_canonical(raw)
        if on(self):
            post_obs(raw, obs)
        return obs

    def step(self, action: Any) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        obs, ev = super().step(action)
        if on(self):
            ep = obs["episode"]
            if ep.get("done") and ep.get("outcome") is None:      # the shipped step() turns the game's open state into time_limit after the canonical conversion
                ep["outcome"] = "unknown"
        return obs, ev

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = XoBeta14Adapter
