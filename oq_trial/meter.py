"""MeterEnv: a thin wrapper that counts extra per-episode measures (alive steps only)."""
from __future__ import annotations

import math
from typing import Any

from ufa.r1f.reward_f import visible_ids


class MeterEnv:
    def __init__(self, inner: Any) -> None:
        self._inner = inner
        self.arm = None
        self._clear()

    def _clear(self) -> None:
        self.x = {"steps_with_enemy": 0, "steps_without_enemy": 0, "fire_with_enemy": 0, "fire_without_enemy": 0,
                  "distance": 0.0}
        self.cells: set = set()
        self.owner: dict[str, int] = {}
        self._obs = None
        self._lastpos = None

    def __getattr__(self, k: str) -> Any:
        if k.startswith("__") or k == "_inner":
            raise AttributeError(k)
        return getattr(self._inner, k)

    def _note_pos(self, obs: Any) -> None:
        s = (obs or {}).get("self") or {}
        if s.get("alive") is False or s.get("pos") is None:
            self._lastpos = None
            return
        p = s["pos"]
        x, y = float(p[0]), float(p[1])
        self.cells.add((math.floor(x / 64), math.floor(y / 64)))
        if self._lastpos is not None:
            d = math.hypot(x - self._lastpos[0], y - self._lastpos[1])
            if d <= 300:
                self.x["distance"] += d
        self._lastpos = (x, y)

    def reset(self, seed: int):
        self._clear()
        obs = self._inner.reset(seed)
        self._obs = obs
        self._note_pos(obs)
        return obs

    def step(self, action: Any):
        before = self._obs
        alive = ((before or {}).get("self") or {}).get("alive") is not False
        enemy = bool(visible_ids(before)) if alive and before is not None else False
        own = None
        if alive and self.arm is not None:
            own = (getattr(self.arm, "info", None) or {}).get("owner")
        obs, events = self._inner.step(action)
        if alive:
            ap = self._inner.last_applied
            f = int((ap.to_dict() if ap is not None else {}).get("fire", 0)) > 0
            self.x["steps_with_enemy" if enemy else "steps_without_enemy"] += 1
            if f:
                self.x["fire_with_enemy" if enemy else "fire_without_enemy"] += 1
            if own is not None:
                self.owner[str(own)] = self.owner.get(str(own), 0) + 1
        self._obs = obs
        self._note_pos(obs)
        return obs, events

    def extra(self) -> dict[str, Any]:
        return {**self.x, "distance": round(self.x["distance"], 2), "cells": len(self.cells),
                "owner_steps": dict(self.owner)}
