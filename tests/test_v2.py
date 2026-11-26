"""Unit tests for the CORE reflex v2 and the frozen v1 copy (no game process).
Run with PYTHONPATH=D:\\wt\\core-reflex;D:\\wt\\core-reflex\\_deps;D:\\wt\\oq-trial;D:\\wt\\r1c-prep."""
import hashlib
import math
import os
import statistics

import pytest

from ufa.aim import direction
from ufa.contract import MOVE_LEFT, MOVE_NONE, MOVE_RIGHT, wrap_deg
from core_reflex import arms as core_arms
from core_reflex.config import param_hash
from core_reflex.config_v2 import CONFIGS_V2, OPEN_QUARTZ_V2, PARAMS_V2, param_hash_v2
from core_reflex.reflex_v1 import ProgrammedReflex as FrozenV1
from core_reflex.reflex_v2 import ProgrammedReflexV2, key_dir
from test_core_reflex import CAPS, GuardObs, enemy, mk_obs

HERE = os.path.dirname(os.path.dirname(__file__))
V1_PARAM_HASH = "291933a9d2c36003b62af602c9ea1d06645f4fef9249cb885c363b86bb456d0b"
V1_CONFIG_SHA = "8f4fd0f6860bcd35cae74eb3953880eaefbbb9ce95b2aaf6c8a8711adb71fe18"
V1_REFLEX_LF = "b7b94fd19a22a5acda975266a70f1090726e12f413c9e47c96a55f14e61632e9"    # git blob at tag core-reflex-v1
V1_REFLEX_CRLF = "bb5d5f5a348cd311aa669c9066c627d1f629119cb3dfcbf034fa326cbdc7b8ae"  # rule section 7 (working tree, CRLF)


def new2(seed=1):
    r = ProgrammedReflexV2(OPEN_QUARTZ_V2, CAPS)
    r.reset(seed)
    return r


def obs_with(vel=(0.0, 0.0, 0.0), **kw):
    o = mk_obs(**kw)
    o["self"]["vel"] = list(vel)
    return o


# ------------------------------------------------------------------ v1 stays v1
def test_v1_frozen_copy_matches_tag_and_rule_hash():
    raw = open(os.path.join(HERE, "core_reflex", "reflex_v1.py"), "rb").read()
    lf = raw.replace(b"\r\n", b"\n")
    assert hashlib.sha256(lf).hexdigest() == V1_REFLEX_LF
    assert hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest() == V1_REFLEX_CRLF       # CORE-OQ-RULE section 7


def test_v1_params_and_config_untouched():
    assert param_hash() == V1_PARAM_HASH
    raw = open(os.path.join(HERE, "core_reflex", "config.py"), "rb").read()
    assert hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() == V1_CONFIG_SHA      # line ending insensitive: a worktree checkout may write CRLF


def test_v2_hash_is_separate_and_stable():
    h = param_hash_v2()
    assert h == param_hash_v2() and h != param_hash() and len(h) == 64
    assert "open_quartz" in CONFIGS_V2 and PARAMS_V2.gain_acq <= 0.7          # no snapping: acquisition gain stays <= 0.7


def test_arm_names_select_version():
    for n in ("reflex", "reflex_v1", "fix050", "fix050_v1", "fixall025", "handover", "handover_v1"):
        a = core_arms.make_arm(n)
        assert a.reflex_cls is FrozenV1 and a.reflex_version == "v1"
    for n in ("reflex_v2", "fix025_v2", "fix050_v2", "fix075_v2", "fixall025_v2", "fixall050_v2", "fixall075_v2",
              "handover_v2"):
        a = core_arms.make_arm(n)
        assert a.reflex_cls is ProgrammedReflexV2 and a.name == n and a.cfgs is CONFIGS_V2
        a.bind(None, CAPS)
        assert isinstance(a.reflex, ProgrammedReflexV2)
    assert core_arms.make_arm("reflex_v1").name == "reflex_v1"
    assert core_arms.make_arm("reflex").name == "reflex"
    with pytest.raises(ValueError):
        core_arms.make_arm("coach_v2")


# ------------------------------------------------------------------ perception and fire gate
def test_v2_never_reads_actors():
    o = GuardObs(mk_obs(perceived=[], actors=[enemy(0.0)]))
    r = new2()
    for _ in range(60):
        a = r.step(o)
        assert a.fire == 0 and r.info["mode"] != "fight"


def test_v2_fire_gate_and_no_fire_without_enemy():
    r = new2(3)
    fired = 0
    for i in range(400):
        berr = (0.0 if i % 2 else 9.0)                 # aligned half the time, 9 deg off the other half
        o = obs_with(perceived=[enemy(berr)], yaw=0.0)
        a = r.step(o)
        if a.fire:
            fired += 1
            assert r.info["err"] <= 3.0 + 1e-9
    assert fired > 20
    r = new2(4)
    for _ in range(200):
        assert r.step(obs_with(perceived=[])).fire == 0
        assert r.step(obs_with(perceived=[enemy(0.0, los=False)])).fire == 0


# ------------------------------------------------------------------ own motion feed forward
@pytest.mark.parametrize("tbear", [0.0, 70.0, 140.0, 180.0, -110.0, -40.0])         # target quadrants
@pytest.mark.parametrize("vdir", [0.0, 90.0, 180.0, -90.0, 45.0, -135.0])           # own velocity directions
def test_own_ff_matches_the_geometry(tbear, vdir):
    r = new2()
    eye = (0.0, 0.0, 22.0)
    dist = 1500.0
    tpt = (dist * math.cos(math.radians(tbear)), dist * math.sin(math.radians(tbear)), 30.0)
    by, bp, _ = direction(eye, tpt)
    spd = 320.0
    vel = (spd * math.cos(math.radians(vdir)), spd * math.sin(math.radians(vdir)), 25.0)
    r._last_move = MOVE_LEFT                           # no key change, so the measured velocity is used as it is
    dy, dp = r._own_ff({"vel": list(vel)}, MOVE_LEFT, 0.0, eye, tpt, by, (0.0, 0.0))
    dt = PARAMS_V2.step_s
    eye2 = (eye[0] + vel[0] * dt, eye[1] + vel[1] * dt, eye[2] + vel[2] * dt)
    by2, bp2, _ = direction(eye2, tpt)
    ty, tp = wrap_deg(by2 - by), bp2 - bp
    assert dy == pytest.approx(ty, rel=0.08, abs=0.05)
    assert dp == pytest.approx(tp, rel=0.15, abs=0.08)
    if abs(ty) > 0.5:
        assert math.copysign(1, dy) == math.copysign(1, ty)


def test_own_ff_is_zero_when_standing_and_falls_back_without_velocity():
    r = new2()
    eye, tpt = (0.0, 0.0, 22.0), (500.0, 100.0, 26.0)
    by, _, _ = direction(eye, tpt)
    r._last_move = MOVE_NONE
    assert r._own_ff({"vel": [0.0, 0.0, 0.0]}, MOVE_NONE, 0.0, eye, tpt, by, (9.0, 9.0)) == (0.0, 0.0)
    assert r._own_ff({}, MOVE_NONE, 0.0, eye, tpt, by, (1.5, -2.5)) == (1.5, -2.5)


def test_key_dir_matches_the_contract():
    assert key_dir(MOVE_LEFT, 0.0) == pytest.approx((0.0, 1.0)) and key_dir(MOVE_RIGHT, 0.0) == pytest.approx((0.0, -1.0))
    assert key_dir(MOVE_NONE, 33.0) == (0.0, 0.0)


# ------------------------------------------------------------------ the two phase gain, no lead in the error
def test_two_phase_gain_on_a_still_target():
    def mean_look(err_deg, n=500):
        ys = []
        for sd in range(n):
            r = new2(sd)
            r.step(obs_with(perceived=[enemy(err_deg)], yaw=0.0, pitch=0.0))      # step 1 builds history
            r.step(obs_with(perceived=[enemy(err_deg)], yaw=0.0, pitch=0.0))
            r._last_look = (0.0, 0.0)      # the test view does not move, so no unseen tick
            a = r.step(obs_with(perceived=[enemy(err_deg)], yaw=0.0, pitch=0.0))
            ys.append(a.look[0])
        return statistics.mean(ys)
    assert mean_look(20.0) == pytest.approx(PARAMS_V2.gain_acq * 20.0, abs=0.5)    # acquisition
    assert mean_look(6.0) == pytest.approx(PARAMS_V2.gain_pur * 6.0, abs=0.25)     # pursuit


# ------------------------------------------------------------------ stop and shoot, planting, irregular strafing
def run_still_view(err_deg, n, seed=7):
    """Enemy fixed at err_deg off the (never moving) view, 12 m away, inside the distance band."""
    r = new2(seed)
    out = []
    for _ in range(n):
        a = r.step(obs_with(perceived=[enemy(err_deg, dist=384.0)], yaw=0.0, pitch=0.0))
        out.append((a, dict(r.info), r.in_burst))
    return r, out


def test_stop_rate_matches_stop_p_of_strafe_steps():
    _, out = run_still_view(25.0, 4000)
    stops = sum(1 for a, i, _ in out if i["rel"] == "stop")
    kept = sum(1 for a, i, _ in out if i["rel"] is None and a.move in (MOVE_LEFT, MOVE_RIGHT))
    assert stops + kept > 1000
    assert stops / (stops + kept) == pytest.approx(PARAMS_V2.stop_p, abs=0.04)
    assert all(a.fire == 0 for a, _, _ in out)


def test_burst_plant_rate_and_no_move_key_during_planted_bursts():
    r = new2(11)
    starts = planted = 0
    prev_burst = False
    in_planted = False
    steps_planted = 0
    for _ in range(4000):
        a = r.step(obs_with(perceived=[enemy(0.0, dist=384.0)], yaw=0.0, pitch=0.0))
        if r.in_burst and not prev_burst:
            starts += 1
            planted += int(r._plant)
        if r._plant or (a.fire and r.info.get("rel") == "plant"):
            steps_planted += 1
            assert a.move == MOVE_NONE
        prev_burst = r.in_burst
    assert starts > 300
    assert planted / starts == pytest.approx(PARAMS_V2.plant_p, abs=0.05)
    assert steps_planted > 100


def test_strafing_stays_irregular_and_timers_run_through_a_release():
    r, out = run_still_view(25.0, 3000, seed=5)
    runs, cur, key = [], 0, None
    for a, _, _ in out:
        k = a.move if a.move in (MOVE_LEFT, MOVE_RIGHT) else None
        if k is not None and k == key:
            cur += 1
        else:
            if key is not None:
                runs.append(cur)
            key, cur = k, (1 if k is not None else 0)
    assert len(runs) > 100
    assert statistics.pstdev(runs) / statistics.mean(runs) > 0.2
    # a release is an output override only: the underlying segment keeps its strafe move
    r2 = new2(5)
    seen = 0
    for _ in range(300):
        r2.step(obs_with(perceived=[enemy(25.0, dist=384.0)], yaw=0.0, pitch=0.0))
        if r2.info["rel"] == "stop":
            seen += 1
            assert r2.seg_move in (MOVE_LEFT, MOVE_RIGHT)
    assert seen > 20


def test_standing_not_over_sixty_percent_in_a_normal_fight_scenario():
    # a target the view keeps up with: error mostly small. Steps with no move key must stay under 60 percent
    r = new2(2)
    yaw = 0.0
    still = fight = 0
    for t in range(2500):
        ang = 25.0 * math.sin(t / 25.0)
        o = obs_with(perceived=[enemy(ang, dist=384.0)], yaw=yaw, pitch=0.0)
        a = r.step(o)
        yaw = wrap_deg(yaw + a.look[0])
        fight += 1
        still += int(a.move == MOVE_NONE)
    assert still / fight < 0.6


# ------------------------------------------------------------------ search pitch
def mem_pitch_run(cls_new, elev):
    r = cls_new()
    pitch = 0.0
    r.step(mk_obs(perceived=[enemy(0.0, dist=300.0, elev=elev)], yaw=0.0, pitch=pitch))
    mx = 0.0
    for _ in range(22):
        a = r.step(mk_obs(perceived=[], yaw=0.0, pitch=pitch))
        assert r.info["mode"] == "memory"
        pitch = max(-89.0, min(89.0, pitch + a.look[1]))
        mx = max(mx, abs(pitch))
    return mx


def test_memory_pitch_is_clamped_and_v1_is_not():
    def v2():
        r = ProgrammedReflexV2(OPEN_QUARTZ_V2, CAPS)
        r.reset(1)
        return r

    def v1():
        r = FrozenV1(OPEN_QUARTZ_V2, CAPS)
        r.reset(1)
        return r
    assert mem_pitch_run(v2, 80.0) <= PARAMS_V2.mem_pitch_limit + 6.0
    assert mem_pitch_run(v1, 80.0) > 45.0                  # the v1 finding this fixes


def test_hit_turn_eases_pitch_to_level():
    r = new2(1)
    pitch = 60.0
    r.step(mk_obs(perceived=[], yaw=0.0, pitch=pitch, hp=100))
    for _ in range(4):
        a = r.step(mk_obs(perceived=[], yaw=0.0, pitch=pitch, hp=50))
        assert a.look[1] < 0.0 or r.info["mode"] != "turn_hit"
        break


# ------------------------------------------------------------------ determinism and the limits
def test_v2_is_deterministic():
    def run(seed):
        r = new2(seed)
        yaw, out = 0.0, []
        for t in range(300):
            ang = 30.0 * math.sin(t / 17.0)
            a = r.step(obs_with(vel=(0.0, 200.0, 0.0), perceived=[enemy(ang)] if t % 60 < 45 else [], yaw=yaw))
            yaw = wrap_deg(yaw + a.look[0])
            out.append((a.move, round(a.look[0], 9), round(a.look[1], 9), a.fire, a.jump))
        return out
    assert run(9) == run(9) and run(9) != run(10)


def test_v2_turn_speed_never_exceeds_the_layer_cap():
    r = new2(6)
    yaw = 0.0
    mx = 0.0
    for t in range(1500):
        ang = 170.0 * math.sin(t / 9.0)                 # violent target motion
        a = r.step(obs_with(vel=(0.0, 320.0, 0.0), perceived=[enemy(ang)], yaw=yaw))
        mx = max(mx, math.hypot(*a.look))
        yaw = wrap_deg(yaw + a.look[0])
    assert mx <= PARAMS_V2.cap_deg_step + 1e-9


# ------------------------------------------------------------------ iteration 3 to 5 additions
def test_moving_is_the_default_in_fights():
    assert PARAMS_V2.stop_p <= 0.15 and PARAMS_V2.plant_p <= 0.15 and PARAMS_V2.gain_pur <= 0.95
    _, out = run_still_view(25.0, 3000, seed=2)
    moving = sum(1 for a, _, _ in out if a.move != MOVE_NONE) / len(out)
    assert moving >= 0.6


def test_burst_hold_dir_never_reverses_inside_a_burst():
    import dataclasses
    r = ProgrammedReflexV2(OPEN_QUARTZ_V2, CAPS, dataclasses.replace(PARAMS_V2, burst_hold_dir=1.0))
    r.reset(3)
    prev_dir, prev_burst, held = r.strafe_dir, False, 0
    for t in range(3000):
        r.step(obs_with(perceived=[enemy(0.0, dist=384.0)], yaw=0.0, pitch=0.0, pos=(0.0, 20.0 * (t % 7), 0.0)))   # moving, so no stuck flip
        if prev_burst and r.in_burst:
            held += 1
            assert r.strafe_dir == prev_dir
        prev_dir, prev_burst = r.strafe_dir, r.in_burst
    assert held > 50


def test_speed_bands_definition():
    from core_reflex.summarize import speed_bands
    rows = [{"a": 1, "md": "fight", "sp": sp, "er": er, "f": f, "h": h}
            for sp, er, f, h in ((0.0, 1.0, 1, 1), (31.9, 5.0, 0, 0), (32.0, 2.0, 1, 0), (191.9, 4.0, 1, 1),
                                 (192.0, 2.5, 1, 1), (320.0, 9.0, 0, 0))]
    b = speed_bands(rows)
    assert b["n"] == 6 and b["still"]["share"] == pytest.approx(2 / 6) and b["slow"]["share"] == pytest.approx(2 / 6)
    assert b["fast"]["share"] == pytest.approx(2 / 6) and b["moving_share"] == pytest.approx(4 / 6)
    assert b["fast"]["aim_med"] == pytest.approx(5.75) and b["fast"]["hps"] == pytest.approx(1.0)
    assert b["still"]["le3"] == pytest.approx(0.5) and b["slow"]["fired"] == pytest.approx(1.0)
