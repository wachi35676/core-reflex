"""Inexor under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.inexor.adapter, which stays unedited).

``Inexor14Adapter`` subclasses the shipped ``InexorAdapter``. Under the fix group ``contract_1_4`` (launch config
``adapter_fixes: ["contract_1_4"]``) it adds the contract 1.4 fields from signals the shipped hook (hook/ufa_hook.cpp) ALREADY sends.
With the group off it is the shipped adapter, byte for byte in what it publishes. Nothing is rebuilt in Python from positions and
nothing is counted in Python (contract_1_4.py ruling 1). Modelled on ufa/adapters/cube_2_sauerbraten/c14.py (Inexor is a fork of Cube 2).

What the game has, and where each value comes from:

* ``extra.move_state.on_ground``: the game's own floor test ``physstate >= PHYS_SLOPE`` on the player's own ``physstate``, which the
  hook sends as ``p.physstate`` (hook/ufa_hook.cpp lines 289 and 294). The enum is the engine's own (src/inexor/shared/ents.hpp:122,
  PHYS_FLOAT 0, PHYS_FALL 1, PHYS_SLIDE 2, PHYS_SLOPE 3, PHYS_FLOOR 4, PHYS_STEP_UP 5, PHYS_STEP_DOWN 6, PHYS_BOUNCE 7), and
  ``>= PHYS_SLOPE`` is the term the engine itself uses for "on a floor" (src/inexor/physics/physics.cpp 1215, 1325, 1602, 1622, 1642,
  and fpsgame/fps.cpp:76 for the jump). Null when the hook sends no ``physstate``. The hook sends no wall contact, ladder or liquid
  flag, so ``wall_contact`` and ``on_ladder`` are null and no ``mode`` is given.
* NOT CLAIMED, each with its reason:
    - ``episode.outcome``: the launched mode is a free for all and the hook sends only the ``intermission`` flag, never a winner.
    - ``extra.objective``: free for all has no objective. ``timeleft_ms`` is ``maplimit - lastmillis`` (ufa_hook.cpp:286) and a
      negative value cannot be told from an expired clock, so no clock row is built.
    - ``extra.items``: the shipped hook never sends ``items`` (the word does not occur in hook/ufa_hook.cpp), so nothing is declared.
      The static refusal of cube 2 is kept: a reply that carries ``items`` is refused (``C14ItemsRefused``), because then the build
      is not the clean one. The adapter key ``claim_items`` is refused by the plan entry.
    - zone, streak, buys, dropped_by: not in the game or not sent. zoom and drop are False (no zoom input, no drop input).
* The self state, the perceived enemies (``actors`` with ``los``), health, ``fov_deg`` and the 1.3 action verbs already come from the
  shipped adapter (adapter.py 240 to 290, 197 to 235) and are left untouched.
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapter_fixes import fix_on
from ufa.adapters.inexor import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"
PHYS_SLOPE = 3               # src/inexor/shared/ents.hpp:122, the engine's own enum
#: the shipped hook (hook/ufa_hook.cpp) sends no items field. Asserted on the file by the offline test
SHIPPED_HOOK_SENDS_ITEMS = False

CLAIMS = {
    "extra.move_state": ("on_ground from the game's own floor test physstate >= PHYS_SLOPE (ents.hpp:122, physics.cpp 1215, 1325, 1602, 1622) "
                         "on the player's physstate (hook p.physstate, ufa_hook.cpp 289 and 294); wall_contact and on_ladder null (not sent)"),
}


class C14ItemsRefused(RuntimeError):
    """A game reply carries items although the launch declares none (fail closed)."""


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    out = mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False,
                        notes=("Inexor: move_state only. No outcome (no winner sent), no objective (free for all), no items "
                               "(the shipped hook sends none), no zoom, no drop."))
    ob = out.get("obs")
    if isinstance(ob, dict):
        ob.pop("extra.items", None)     # never declared under contract 1.4: the shipped hook does not send it
    return out


def post_obs(raw: Mapping[str, Any], obs: dict[str, Any]) -> dict[str, Any]:
    if "items" in raw:
        raise C14ItemsRefused("contract_1_4: the game reply carries items but this launch declares none, refused "
                              "(the clean hook sends none, this is not the clean build)")
    p = raw.get("p") if isinstance(raw.get("p"), Mapping) else {}
    ps = p.get("physstate")
    ok = isinstance(ps, int) and not isinstance(ps, bool)
    obs["extra"]["move_state"] = {"on_ground": (ps >= PHYS_SLOPE) if ok else None, "wall_contact": None, "on_ladder": None}
    return obs


class Inexor14Adapter(_base.InexorAdapter):
    """The shipped adapter plus the 1.4 fields, behind the fix group ``contract_1_4``."""

    def _to_canonical(self, raw: dict[str, Any]) -> dict[str, Any]:
        obs = super()._to_canonical(raw)
        if on(self):
            post_obs(raw, obs)
        return obs

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = Inexor14Adapter
