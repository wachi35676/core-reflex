"""Per game, per purpose adapter isolation for the exploration trial (this process only, adapter modules only).

Blocks (all outside every live lane): open_quartz trial 44600..44619 display 391, watch 44640..44659;
cube_2_sauerbraten trial 44700..44719 display 393, watch 44720..44739 on WSLg display :0;
dust_corridor trial 44740..44759, watch 44760..44779.
find_free_port(lo, hi) takes [lo, hi), so a block 44700..44719 is the pair (44700, 44720).
Resources the adapters use that are NOT module constants and why they are already safe:
 cube_2_sauerbraten: home_dir is a per launch folder under the unit folder (plan per_launch_home), the game log is
  that home's log.txt, the X lock is /tmp/.X<display>-lock (display moved), no other fixed port.
 dust_corridor: two TCP ports (driver port and static http port) both taken from PORT_BLOCK, the browser is started
  by playwright with a pipe (no debugging port) and a private temp profile under TMP (D:\tmp-oqtrial), the work copy
  of dist is read only, the driver log is the per launch server log set by launch_f.
"""
from __future__ import annotations

import sys

VALUES = {
    ("open_quartz", "trial"): {"USERDIR": "/tmp/oq-trial-home", "PORT_BLOCK": (44600, 44618), "GAME_UDP_PORT": 44619,
                               "XVFB_DISPLAY": 391},
    ("open_quartz", "watch"): {"USERDIR": "/tmp/oq-trial-watch-home", "PORT_BLOCK": (44640, 44658),
                               "GAME_UDP_PORT": 44659, "XVFB_DISPLAY": 0},
    ("cube_2_sauerbraten", "trial"): {"PORT_BLOCK": (44700, 44720), "XVFB_DISPLAY": 393},
    ("cube_2_sauerbraten", "watch"): {"PORT_BLOCK": (44720, 44740), "XVFB_DISPLAY": 0},
    ("dust_corridor", "trial"): {"PORT_BLOCK": (44740, 44760)},
    ("dust_corridor", "watch"): {"PORT_BLOCK": (44760, 44780)},
}
NOTES = {("cube_2_sauerbraten", "watch"): "display 0 is WSLg: the watcher must replace Xvfb with a stub that only "
                                          "returns DISPLAY=:0 (as watch_trial.py does for Open Quartz)"}


def values(game: str, purpose: str) -> dict:
    try:
        return dict(VALUES[(game, purpose)])
    except KeyError:
        raise SystemExit(f"no isolation block for {game!r}/{purpose!r}")


def apply(game: str, purpose: str, adapter=None) -> dict:
    """Set the constants on every module of the adapter's class chain that defines them, assert, return what was set.
    ``adapter`` is an instance (its class chain is used). Raises SystemExit if a required constant is missing."""
    res = values(game, purpose)
    if adapter is None:
        from ufa.r1f import plan_f as P
        from ufa.registry import load_adapter_class
        adapter = load_adapter_class(P.GAMES[game]["adapter_module"])()
    done: dict = {}
    for cls in type(adapter).__mro__:
        mod = sys.modules.get(cls.__module__)
        if mod is None:
            continue
        for k, v in res.items():
            if hasattr(mod, k):
                setattr(mod, k, v)
                done[f"{cls.__module__}.{k}"] = v
    miss = [k for k in res if not any(x.endswith("." + k) for x in done)]
    if miss:
        raise SystemExit(f"{game}: adapter defines no {miss}; cannot isolate")
    for cls in type(adapter).__mro__:
        mod = sys.modules.get(cls.__module__)
        for k, v in res.items():
            if mod is not None and hasattr(mod, k):
                assert getattr(mod, k) == v, (cls.__module__, k)
    if (game, purpose) in NOTES:
        done["note"] = NOTES[(game, purpose)]
    return done
