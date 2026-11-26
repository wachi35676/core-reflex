"""irr chung (FreeBASIC plus Irrlicht, native Windows) under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.irr_chung.adapter, which stays unedited).

``IrrChung14Adapter`` subclasses the shipped ``IrrChungAdapter``. Under the fix group ``contract_1_4`` (launch config ``adapter_fixes: ["contract_1_4"]``)
it publishes the contract 1.4 capabilities record. With the group off it is the shipped adapter, byte for byte in what it publishes. Nothing is rebuilt in
Python from positions and nothing is counted in Python (contract_1_4.py ruling 1). The shipped adapter keeps its groups in ``self._fix`` (a frozenset set in
``launch``), the same name the c14.py of the Cube adapter reads, so this wrapper uses it as is.

What the game has, and what the shipped hook (hook/hook.c reply_state, lines 382 to 396) already sends: weap, p, d, vie, mun, modal, dlg, narr, the sound
counters and the 20 monsters as [x, y, z, hp, los]. Nothing else.

* ``extra.move_state``: NOT CLAIMED. The hook sends no on ground, wall or ladder flag. The game's own ground state (its ``y > ysol`` test, irr_chung.bas 2381)
  and vertical speed ``vy`` are never sent. Ground contact from the observed height would be a value computed in Python, not the game's signal (ruling 1).
  The one derived number the shipped adapter keeps is a fall rate for hurt attribution, and it is not a contract field.
* ``extra.objective``: NOT CLAIMED. The game has no goal, no round and no score (ADAPTER.md section 6). The only candidate is the Chest of Sight modal, which
  the hook reports as a counter (``modal``) and the shipped adapter turns into an ``objective`` EVENT. It has never been exercised in a run (ADAPTER.md
  section 6), so no ``extra.objective`` row is claimed.
* ``episode.outcome``: NOT CLAIMED. The episode never ends on its own, a death shows as a death and respawn pair in place (ADAPTER.md section 6), and the
  only ends are the harness step cap and a game crash (reason ``game_crash``, which the shipped adapter already sets).
* ``extra.zone``, ``extra.streak``, buys, ``dropped_by``: not in the game. zoom False: the camera never narrows, ``fov_deg`` is constant 72 (ADAPTER.md
  section 3). drop False: no drop input exists.

So the 1.4 support is the capabilities record, the zero claim contract and the strict per step check, and the observation is the shipped one.
"""
from __future__ import annotations

from typing import Any

from ufa.adapter_fixes import fix_on
from ufa.adapters.irr_chung import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"

CLAIMS: dict[str, str] = {}      # nothing claimed: no field of contract 1.4 can come from a signal the hook sends (see the module note)

NOTES = ("irr_chung: no 1.4 observation field claimed (the hook sends no ground, ladder, objective or winner signal, and the game has no goal or end), "
         "no zoom (the camera never narrows), no drop. The observation is the shipped 1.3 one.")


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False, notes=NOTES)


class IrrChung14Adapter(_base.IrrChungAdapter):
    """The shipped adapter plus the 1.4 capabilities record, behind the fix group ``contract_1_4``."""

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = IrrChung14Adapter
