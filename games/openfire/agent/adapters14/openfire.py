"""OpenFire (Godot 4.6, Stage 3 arcade game) under contract 1.4, built BESIDE the shipped adapter (ufa.adapters.openfire.adapter, unedited).

Why a subclass that also rebinds two paths. The shipped adapter loads the Stage 3 bridge module from ``<repo root>/bridges/openfire/train/openfire_env.py``
and runs Godot from the module's own RUNTIME (thesis-env-eval/runtime/openfire). In the r1c-prep checkout that bridge path does not exist, and running
from the thesis-env-eval tree would let Godot write its import cache into the frozen Stage 3 tree. So this module binds, in this process only:

* ``BRIDGE_ENV`` to ``adapters14/openfire_env_frozen_copy.py``, a byte identical copy (sha256 054ad720...) of the frozen openfire_env.py, read only;
* the launch ``runtime`` key to OWN_RUNTIME, a local copy of thesis-env-eval/runtime/openfire (without .git) under the lane's own root, whose
  scripts and bridge are hash pinned in the plan entry. Nothing in thesis-env-eval or bridges/openfire is written.

The launch config must equal the plan's launch_config exactly, so ``runtime`` is injected here and is NOT a config key (the plan refuses it).

Contract 1.4 fields, from signals the shipped bridge ALREADY sends (of_bridge.gd state dict, self.on_floor = CharacterBody3D.is_on_floor(), line 632 of
the pinned bridge):

* ``extra.move_state.on_ground``: the engine's own ``is_on_floor()``. OpenFire has no wall contact or ladder state in the bridge, so both are null,
  ``mode`` is left out. Null when the bridge sends no on_floor.
* ``extra.objective`` name clash: the shipped adapter publishes the bridge's own ``objective`` value (the BR storm block, null in team deathmatch) under that SAME
  key. Contract 1.4 reserves ``extra.objective`` for its list of objective rows, and an unclaimed one is a validator problem, so with the group ON the value moves, unchanged,
  to ``extra.bridge_objective``. With the group off the shipped key is untouched.
* NOT claimed: ``extra.objective`` (the launched mode is team deathmatch, no objective rows), ``episode.outcome`` (the bridge sends no winner),
  zone, streak, buys, dropped_by. zoom False: the game has ADS (zoom_fov) but this adapter never toggles it and the canonical action has no zoom,
  so ``fov_deg`` is the 75 degree base. drop False: no drop input is mapped.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from ufa.adapter_fixes import fix_on
from ufa.adapters.openfire import adapter as _base
from ufa.contract_1_4 import mark_caps_1_4

GROUP = "contract_1_4"
HERE = Path(__file__).resolve().parent
BRIDGE_COPY = HERE / "openfire_env_frozen_copy.py"
OWN_RUNTIME = Path(r"D:\fps-slr\core-games-2026-11-26\openfire\runtime")

CLAIMS = {
    "extra.move_state": ("on_ground from the engine's CharacterBody3D.is_on_floor() (bridge state self.on_floor, of_bridge.gd line 632 of the pinned bridge), "
                         "wall_contact and on_ladder null (not in the bridge), mode left out"),
}


def on(adapter: Any) -> bool:
    return fix_on(getattr(adapter, "_fix", frozenset()), GROUP)


def caps_14(c: dict[str, Any]) -> dict[str, Any]:
    return mark_caps_1_4(c, claims=CLAIMS, zoom=False, drop=False,
                         notes="OpenFire: move_state only. No objective (team deathmatch), no outcome (no winner sent), no zoom (ADS never toggled), no drop.")


def post_obs(raw: Mapping[str, Any], obs: dict[str, Any]) -> dict[str, Any]:
    s = raw.get("self")
    of = s.get("on_floor") if isinstance(s, Mapping) else None
    if "objective" in obs["extra"]:
        obs["extra"]["bridge_objective"] = obs["extra"].pop("objective")
    obs["extra"]["move_state"] = {"on_ground": None if of is None else bool(of), "wall_contact": None, "on_ladder": None}
    return obs


class OpenFire14Adapter(_base.OpenFireAdapter):
    """The shipped adapter plus the 1.4 fields behind the fix group ``contract_1_4``, on this lane's own bridge copy and runtime copy."""

    def launch(self, seed: int, config: Mapping[str, Any] | None = None) -> None:
        _base.BRIDGE_ENV = BRIDGE_COPY
        cfg = dict(config or {})
        cfg["runtime"] = str(OWN_RUNTIME)
        super().launch(seed, cfg)

    def _to_canonical(self, raw: dict[str, Any], events: list[dict[str, Any]]) -> dict[str, Any]:
        obs = super()._to_canonical(raw, events)
        if on(self):
            post_obs(raw, obs)
        return obs

    def capabilities(self) -> dict[str, Any]:
        caps = super().capabilities()
        return caps_14(caps) if on(self) else caps


ADAPTER_CLASS = OpenFire14Adapter
