"""Tests of the generic, config driven v3 features (fire tolerance by distance, reload, weapon rules, tick lag) and of
the Open Quartz identity. No game process."""
import dataclasses
import math
import os
import subprocess
import sys

import pytest

from core_reflex.config_v3 import OPEN_QUARTZ_V3
from core_reflex.reflex_v3 import ProgrammedReflexV3
from test_core_reflex import CAPS, enemy, mk_obs

HERE = os.path.dirname(os.path.dirname(__file__))
# digest of analysis/oq_identity_synth.py. Was f8080a66... at c0cc0e3 (before the generic changes); re-pinned after the
# review fix P1-1 (latch keeps only a strafe or forward key), which changes Open Quartz actions on purpose.
OQ_SYNTH_DIGEST = "936b7f0c9f8e274a79f6b6b43ecbc04281f4c9b247c5c9a1f2b06e0ccad306da"
CAPS_RELOAD = {**CAPS, "actions": {**CAPS["actions"], "reload": True}}


def mk(cfg=OPEN_QUARTZ_V3, caps=CAPS, seed=1):
    r = ProgrammedReflexV3(cfg, caps)
    r.reset(seed)
    return r


def obs(perceived, mag=None, res=50, weapon="mac10", reloading=None, **kw):
    o = mk_obs(perceived=perceived, ammo_reserve=res, **kw)
    o["self"]["ammo_mag"] = mag
    o["self"]["weapon"] = weapon
    o["self"]["vel"] = [0.0, 0.0, 0.0]
    if reloading is not None:
        o["extra"]["reloading"] = reloading
    return o


def test_open_quartz_actions_are_identical_to_the_commit_before_the_generic_changes():
    sys.path.insert(0, os.path.join(HERE, "tests", "fixtures"))
    import oq_identity_synth as m
    import hashlib
    assert hashlib.sha256("".join(m.run(s) for s in range(1, 7)).encode()).hexdigest() == OQ_SYNTH_DIGEST


def test_open_quartz_config_keeps_every_generic_feature_off():
    c = OPEN_QUARTZ_V3
    r = mk()
    assert all(r._tol(d) == c.fire_tol_deg == 3.0 for d in (0.3, 1.0, 5.0, 30.0, 200.0))
    assert r.tick_lag_eff == 0.125 and r.can_reload is False
    assert c.next_weapon_on_empty and not c.skip_weapons and not c.melee_weapons and c.reload_frac == 0.0


def test_fire_tolerance_shrinks_with_distance_when_the_config_asks():
    cfg = dataclasses.replace(OPEN_QUARTZ_V3, target_halfwidth_m=0.4, fire_tol_k=1.0)
    r = mk(cfg)
    assert r._tol(1.0) == 3.0                                         # close: capped at the fire tolerance
    assert r._tol(20.0) == pytest.approx(math.degrees(math.atan(0.4 / 20.0)))
    assert r._tol(40.0) < r._tol(20.0) < 3.0
    assert dataclasses.replace(cfg, fire_tol_k=0.0) and mk(dataclasses.replace(cfg, fire_tol_k=0.0))._tol(40.0) == 3.0
    # the gate follows it: 2 degrees off at 30 m (tol ~0.76) does not fire, at 1 m (tol 3) it does
    far, near = mk(cfg, seed=2), mk(cfg, seed=2)
    assert far.step(obs([enemy(2.0, dist=960.0)])).fire == 0
    assert near.step(obs([enemy(2.0, dist=32.0)])).fire == 1


def test_tick_lag_comes_from_ticks_per_step():
    assert mk(dataclasses.replace(OPEN_QUARTZ_V3, ticks_per_step=4.0)).tick_lag_eff == 0.25


def test_reload_on_empty_magazine_only_when_the_game_declares_reload():
    r = mk(caps=CAPS_RELOAD)
    a = r.step(obs([], mag=0, res=30))
    assert a.reload == 1 and a.next_weapon == 0
    assert r.step(obs([], mag=0, res=30)).reload == 0                  # gap between presses
    r = mk(caps=CAPS)                                                 # reload not declared: never
    assert all(r.step(obs([], mag=0, res=30)).reload == 0 for _ in range(10))
    r = mk(caps=CAPS_RELOAD)
    assert r.step(obs([], mag=0, res=0)).reload == 0                  # nothing to reload with
    r = mk(caps=CAPS_RELOAD)
    assert r.step(obs([], mag=0, res=30, reloading=True)).reload == 0


def test_low_magazine_reloads_only_with_no_enemy_perceived():
    cfg = dataclasses.replace(OPEN_QUARTZ_V3, mag_size=30.0, reload_frac=0.3)
    r = mk(cfg, CAPS_RELOAD)
    assert r.step(obs([], mag=8, res=60)).reload == 1
    r = mk(cfg, CAPS_RELOAD)
    assert r.step(obs([enemy(0.0)], mag=8, res=60)).reload == 0
    r = mk(cfg, CAPS_RELOAD)
    assert r.step(obs([], mag=20, res=60)).reload == 0


def test_no_fire_while_reloading():
    r = mk(caps=CAPS_RELOAD)
    for _ in range(30):
        assert r.step(obs([enemy(0.0)], mag=10, res=40, reloading=True)).fire == 0
    r = mk(caps=CAPS_RELOAD, seed=3)
    assert sum(r.step(obs([enemy(0.0)], mag=10, res=40, reloading=False)).fire for _ in range(30)) > 3


def test_next_weapon_flag_skip_and_melee_rules():
    cfg = dataclasses.replace(OPEN_QUARTZ_V3, skip_weapons=("grenade",), melee_weapons=("fist",), melee_range_m=2.0)
    r = mk(cfg)
    a = r.step(obs([enemy(0.0, dist=320.0)], mag=10, weapon="grenade"))
    assert a.next_weapon == 1 and a.fire == 0                       # leave the grenade, never fire it
    r = mk(cfg)
    fires = [r.step(obs([enemy(0.0, dist=320.0)], mag=10, weapon="fist")).fire for _ in range(30)]
    assert sum(fires) == 0                                           # fist at 10 m: no fire
    r = mk(cfg, seed=4)
    assert sum(r.step(obs([enemy(0.0, dist=32.0)], mag=10, weapon="fist")).fire for _ in range(30)) > 3   # fist at 1 m
    r = mk(cfg)
    presses = [i for i in range(40) if r.step(obs([], mag=10, weapon="fist")).next_weapon]
    assert presses[0] == 0 and all(b - a >= cfg.melee_leave_gap for a, b in zip(presses, presses[1:])) and len(presses) >= 3
    off = dataclasses.replace(cfg, next_weapon_on_empty=False)
    r = mk(off)
    assert all(r.step(obs([], mag=0, res=0, weapon="fist")).next_weapon == 0 for _ in range(20))
    r = mk()                                                         # the Open Quartz rule: empty weapon, every 4 steps
    ps = [i for i in range(20) if r.step(obs([], mag=None, res=0)).next_weapon]
    assert ps == [0, 4, 8, 12, 16]
