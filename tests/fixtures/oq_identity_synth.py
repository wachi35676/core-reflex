"""Digest of the actions of ProgrammedReflexV3 on a fixed synthetic scenario (moving enemies, switches, losses, deaths,
weapon states, velocities). Run with PYTHONPATH pointing at a core_reflex tree. The digest of the commit before the generic
changes (c0cc0e3) must equal the digest of the current tree: Open Quartz behaviour is unchanged.
    python analysis\\oq_identity_synth.py
"""
import hashlib
import json
import math
import sys

sys.path[:0] = [r"D:\wt\core-reflex\tests"]
import dataclasses                                          # noqa: E402
from core_reflex.config_v3 import OPEN_QUARTZ_V3, PARAMS_V3  # noqa: E402
from core_reflex.reflex_v3 import ProgrammedReflexV3      # noqa: E402
from test_core_reflex import CAPS, enemy, mk_obs          # noqa: E402


def run(seed, n=3000):
    # the iteration 1 behaviour (latch_keep_stand 1) is what c0cc0e3 does, later iterations change it on purpose
    P = dataclasses.replace(PARAMS_V3, latch_keep_stand=1.0) if hasattr(PARAMS_V3, 'latch_keep_stand') else PARAMS_V3
    r = ProgrammedReflexV3(OPEN_QUARTZ_V3, CAPS, P)
    r.reset(seed)
    h = hashlib.sha256()
    yaw, pitch = 0.0, 0.0
    for i in range(n):
        ph = i / 17.0
        pool = []
        if i % 400 < 330:
            pool.append(enemy(25.0 * math.sin(ph) + yaw * 0, dist=60.0 + 500.0 * (0.5 + 0.5 * math.sin(i / 90.0)), eid=3 + (i // 400) % 3,
                              elev=4.0 * math.sin(i / 11.0)))
        if i % 530 < 90:
            pool.append(enemy(-40.0 + 10.0 * math.cos(ph), dist=250.0, eid=9))
        o = mk_obs(perceived=pool, yaw=yaw, pitch=pitch, hp=100 - (i // 700) * 10 - (5 if i % 650 == 0 else 0),
                   alive=(i % 1500 != 1499), ammo_reserve=(0 if 800 < i < 830 else 40))
        o["self"]["vel"] = [60.0 * math.cos(i / 7.0), 300.0 * math.sin(i / 5.0), 0.0]
        a = r.step(o)
        if a.look is not None:
            yaw = (yaw + a.look[0] + 180.0) % 360.0 - 180.0
            pitch = max(-80.0, min(80.0, pitch + a.look[1]))
        h.update(json.dumps([a.move, a.fire, a.jump, a.next_weapon, a.reload, None if a.look is None else [round(v, 9) for v in a.look]]).encode())
    return h.hexdigest()


if __name__ == "__main__":
    print(hashlib.sha256("".join(run(s) for s in range(1, 7)).encode()).hexdigest())
