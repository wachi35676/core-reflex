"""Small geometry reading used by the per step log (Amendment 2f)."""
from __future__ import annotations

import math
from typing import Any, Mapping

from ufa.aim import AimMacro, direction, perceivable_targets
from ufa.contract import wrap_deg


def crosshair_error(geo: AimMacro, obs: Mapping[str, Any] | None) -> float | None:
    """Degrees from the view to the aim point of the perceived enemy NEAREST THE CROSSHAIR (the old measure takes the
    nearest by distance). None when no step reading exists."""
    if not obs:
        return None
    s = obs.get("self") or {}
    if s.get("pos") is None or s.get("alive") is False or obs.get("perceived") is None:
        return None
    eye = geo.eye(obs)
    best = None
    for a in perceivable_targets(obs):
        y, p, _ = direction(eye, geo.point(a))
        e = math.hypot(wrap_deg(y - float(s["yaw_deg"])), p - float(s["pitch_deg"]))
        if best is None or e < best:
            best = e
    return best
