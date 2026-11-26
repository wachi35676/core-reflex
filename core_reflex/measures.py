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


def crosshair_target(geo: AimMacro, obs: Mapping[str, Any] | None, upm: float = 32.0, vel_scale: float = 1.0) -> dict[str, Any] | None:
    """The perceived enemy NEAREST THE CROSSHAIR (same pick and same error as crosshair_error), with what the v3 hold,
    retreat and first swing readings need: ce (degrees, as crosshair_error), ey and ep (signed errors, + is left and up),
    dm (distance to the aim point, metres), rv (the player's own horizontal velocity along the line of sight, metres per
    second, + toward the target) and tid (the actor id). None when crosshair_error gives None or there is no enemy.
    vel_scale turns the observation's vel into units per second (1.0 for every game but the original Cube)."""
    if not obs:
        return None
    s = obs.get("self") or {}
    if s.get("pos") is None or s.get("alive") is False or obs.get("perceived") is None:
        return None
    eye = geo.eye(obs)
    best = None
    for a in perceivable_targets(obs):
        y, p, d = direction(eye, geo.point(a))
        ey, ep = wrap_deg(y - float(s["yaw_deg"])), p - float(s["pitch_deg"])
        e = math.hypot(ey, ep)
        if best is None or e < best[0]:
            best = (e, ey, ep, d, y, a.get("id"))
    if best is None:
        return None
    e, ey, ep, d, y, tid = best
    vel = s.get("vel")
    rv = None
    if isinstance(vel, (list, tuple)) and len(vel) >= 2:
        b = math.radians(y)
        rv = (float(vel[0]) * math.cos(b) + float(vel[1]) * math.sin(b)) / upm
        if vel_scale != 1.0:
            rv = (float(vel[0]) * math.cos(b) + float(vel[1]) * math.sin(b)) * vel_scale / upm
    return {"ce": e, "ey": ey, "ep": ep, "dm": d / upm, "rv": rv, "tid": tid}
