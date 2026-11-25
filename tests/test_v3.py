"""Unit tests for the CORE reflex v3 (no game process).
Run with PYTHONPATH=D:\\wt\\core-reflex;D:\\wt\\core-reflex\\_deps;D:\\wt\\oq-trial;D:\\wt\\r1c-prep."""
import hashlib
import json
import os
import statistics

import pytest

from ufa.contract import MOVE_BACK, MOVE_FORWARD, MOVE_LEFT, MOVE_NONE, MOVE_RIGHT
from core_reflex import arms as core_arms
from core_reflex import run as core_run
from core_reflex import summarize as S
from core_reflex.config import param_hash
from core_reflex.config_v2 import CONFIGS_V2, PARAMS_V2, param_hash_v2
from core_reflex.config_v3 import CONFIGS_V3, OPEN_QUARTZ_V3, PARAMS_V3, param_hash_v3
from core_reflex.reflex_v2 import ProgrammedReflexV2
from core_reflex.reflex_v3 import ProgrammedReflexV3
from test_core_reflex import CAPS, GuardObs, enemy, mk_obs

HERE = os.path.dirname(os.path.dirname(__file__))


def new3(seed=1, params=PARAMS_V3):
    r = ProgrammedReflexV3(OPEN_QUARTZ_V3, CAPS, params)
    r.reset(seed)
    return r


def obs_with(vel=(0.0, 0.0, 0.0), **kw):
    o = mk_obs(**kw)
    o["self"]["vel"] = list(vel)
    return o


# ------------------------------------------------------------------ v1 and v2 stay as they were
def test_v2_frozen_files_and_hash_unchanged():
    man = json.load(open(os.path.join(HERE, "tests", "fixtures", "FREEZE-V2.json"), encoding="utf-8"))
    assert param_hash_v2() == man["param_hash_v2"]
    for rel in ("core_reflex/reflex_v1.py", "core_reflex/reflex_v2.py", "core_reflex/config.py", "core_reflex/config_v2.py"):
        raw = open(os.path.join(HERE, rel), "rb").read().replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == man["files_sha256_lf"][rel], rel


def test_v3_hash_is_separate_and_stable():
    h = param_hash_v3()
    assert h == param_hash_v3() and len(h) == 64 and h not in (param_hash(), param_hash_v2())
    assert "open_quartz" in CONFIGS_V3 and "open_quartz" in CONFIGS_V2
    assert PARAMS_V3.gain_acq <= 0.7                               # no snapping
    assert PARAMS_V3.noise_floor_deg == 0.5 and PARAMS_V3.noise_rel == PARAMS_V2.noise_rel == 0.08
    assert OPEN_QUARTZ_V3.band_m == (3.0, 18.0) and PARAMS_V3.back_p == 0.3 and PARAMS_V3.back_cancel_m == 4.0


def test_arm_names_select_v3():
    for n in ("reflex_v3", "fix025_v3", "fix050_v3", "fix075_v3", "fixall025_v3", "fixall050_v3", "fixall075_v3",
              "handover_v3"):
        a = core_arms.make_arm(n)
        assert a.reflex_cls is ProgrammedReflexV3 and a.name == n and a.cfgs is CONFIGS_V3 and a.reflex_version == "v3"
        a.bind(None, CAPS)
        assert isinstance(a.reflex, ProgrammedReflexV3)
    assert tuple(core_arms.ARMS_V3) == tuple(a + "_v3" for a in ("reflex", "fix025", "fix050", "fix075", "fixall025",
                                                                  "fixall050", "fixall075", "handover"))
    assert core_arms.make_arm("reflex_v2").reflex_cls is ProgrammedReflexV2
    with pytest.raises(ValueError):
        core_arms.make_arm("coach_v3")
    # the efference ownership terms are driven for v3 like for v2
    a = core_arms.make_arm("fixall050_v3")
    a.bind(None, CAPS)
    a._own(move=False, view=True)
    assert a.reflex.own_now_move is False and a.reflex.own_now_view is True


# ------------------------------------------------------------------ perception guard and fire gate
def test_v3_never_reads_actors():
    o = GuardObs(mk_obs(perceived=[], actors=[enemy(0.0)]))
    r = new3()
    for _ in range(60):
        a = r.step(o)
        assert a.fire == 0 and r.info["mode"] != "fight"


def test_v3_fire_gate_and_no_fire_without_enemy():
    r = new3(3)
    fired = 0
    for i in range(400):
        o = obs_with(perceived=[enemy(0.0 if i % 2 else 9.0)], yaw=0.0)
        a = r.step(o)
        if a.fire:
            fired += 1
            assert r.info["err"] <= 3.0 + 1e-9
    assert fired > 20
    r = new3(4)
    for _ in range(200):
        assert r.step(obs_with(perceived=[])).fire == 0
        assert r.step(obs_with(perceived=[enemy(0.0, los=False)])).fire == 0


# ------------------------------------------------------------------ 1. lead from the last measured rate
def feed(r, bearings, dist=384.0, eid=7):
    out = []
    for b in bearings:
        r.step(obs_with(perceived=[enemy(b, dist=dist, eid=eid)], yaw=0.0, pitch=0.0))
        out.append(r._lead)
    return out


def test_lead_is_the_last_rate_plus_half_the_latest_change_no_smoothing():
    r = new3()
    leads = feed(r, [0.0, 2.0, 4.0, 8.0, 8.0])
    assert leads[0] == (0.0, 0.0)                                   # no rate yet
    assert leads[1][0] == pytest.approx(PARAMS_V3.lead_target * 2.0, abs=1e-6)          # one rate, no change yet
    assert leads[2][0] == pytest.approx(PARAMS_V3.lead_target * 2.0, abs=1e-6)          # rate 2 after rate 2
    assert leads[3][0] == pytest.approx(PARAMS_V3.lead_target * (4.0 + 0.5 * 2.0), abs=1e-6)
    assert leads[4][0] == pytest.approx(PARAMS_V3.lead_target * (0.0 + 0.5 * (0.0 - 4.0)), abs=1e-6)   # an EMA would stay positive


def test_lead_rate_is_dropped_when_the_target_changes_or_is_lost():
    r = new3()
    feed(r, [0.0, 3.0, 6.0])
    assert r._rate is not None
    feed(r, [10.0], eid=9)                                          # another target id: nothing carries over
    assert r._rate is None and r._lead == (0.0, 0.0)
    feed(r, [11.0], eid=9)
    assert r._lead[0] == pytest.approx(PARAMS_V3.lead_target * 1.0, abs=1e-6)
    r.step(obs_with(perceived=[], yaw=0.0))                         # target lost
    assert r._rate is None and r._rate_prev is None
    feed(r, [12.0], eid=9)
    assert r._lead == (0.0, 0.0)                                    # the first step after a loss has no rate


# ------------------------------------------------------------------ 3. back rule
def test_back_segments_start_only_inside_the_edge_and_never_on_target():
    P = PARAMS_V3
    # 5 m, off target: never a back segment
    r = new3(5)
    for _ in range(3000):
        r.step(obs_with(perceived=[enemy(25.0, dist=160.0)], yaw=0.0))
        assert r.seg_move != MOVE_BACK
    # 2 m, off target: back segments do start, at about back_p of the non pause segments
    r = new3(6)
    starts = segs = 0
    last = None
    for _ in range(6000):
        r.step(obs_with(perceived=[enemy(25.0, dist=64.0)], yaw=0.0))
        if r.seg_id != last:
            last = r.seg_id
            if r.seg_move != MOVE_NONE:
                segs += 1
                starts += int(r.seg_move == MOVE_BACK)
    assert segs > 400
    assert starts / segs == pytest.approx(P.back_p, abs=0.06)
    # on target at 2 m: the decision function never starts a back segment
    for sd in range(40):
        r = new3(sd)
        for _ in range(60):
            m = r._fight_move3(2.0, False, 0.0, False)
            assert m != MOVE_BACK


def test_a_back_segment_is_cancelled_beyond_the_cancel_distance():
    r = new3(2)
    r.seg_started, r.seg_move, r.seg_left = True, MOVE_BACK, 6
    assert r._fight_move3(PARAMS_V3.back_cancel_m + 0.5, False, 20.0, False) != MOVE_BACK   # far enough: the segment ends
    r = new3(2)
    r.seg_started, r.seg_move, r.seg_left = True, MOVE_BACK, 6
    assert r._fight_move3(PARAMS_V3.back_cancel_m - 1.0, False, 20.0, False) == MOVE_BACK   # still in your face: continues


# ------------------------------------------------------------------ 2. close range demand
def test_close_segments_are_shorter_and_strafe_is_released_more_often_when_close():
    r = new3(8)
    lens, cur, last = [], 0, None
    for _ in range(4000):
        r.step(obs_with(perceived=[enemy(25.0, dist=320.0)], yaw=0.0))     # 10 m, off target
        if r.seg_id != last:
            if last is not None:
                lens.append(cur)
            last, cur = r.seg_id, 0
        cur += 1
    assert max(lens) <= int(PARAMS_V3.close_seg_hi) and min(lens) >= 1
    assert statistics.mean(lens) < 5.0
    r = new3(9)
    lens = []
    cur, last = 0, None
    for _ in range(4000):
        r.step(obs_with(perceived=[enemy(25.0, dist=480.0)], yaw=0.0))     # 15 m: v1 and v2 segment lengths
        if r.seg_id != last:
            if last is not None:
                lens.append(cur)
            last, cur = r.seg_id, 0
        cur += 1
    assert max(lens) <= 10 and statistics.mean(lens) > 4.0

    def stop_rate(dist):
        r = new3(11)
        stops = kept = 0
        for _ in range(5000):
            r.step(obs_with(perceived=[enemy(25.0, dist=dist)], yaw=0.0))
            stops += int(r.info["rel"] == "stop")
            kept += int(r.info["rel"] is None and r.info["mode"] == "fight" and r.seg_move in (MOVE_LEFT, MOVE_RIGHT))
        return stops / (stops + kept)
    assert stop_rate(320.0) == pytest.approx(PARAMS_V3.close_stop_p, abs=0.05)
    assert stop_rate(480.0) == pytest.approx(PARAMS_V3.stop_p, abs=0.05)


# ------------------------------------------------------------------ 4. hold latch
def test_latch_sequence_two_on_target_steps_then_three_more():
    r = new3()
    seq = [r._update_latch(e) for e in (0.5, 0.5, 5.0, 5.0, 5.0, 5.0, 5.0)]
    assert seq == [False, True, True, True, True, False, False]
    assert r._update_latch(0.5) is False and r._update_latch(0.5) is True      # re-arms after two more on target steps


def test_latched_steps_keep_the_key_and_start_nothing_new():
    P = PARAMS_V3
    for sd in range(30):
        r = new3(sd)
        r.seg_started, r.seg_move, r.seg_left, r.strafe_dir = True, MOVE_LEFT, 0, MOVE_LEFT
        for _ in range(80):
            m = r._fight_move3(2.0, False, 10.0, True)               # latched: no reversal, no back, no pause segment
            assert m == MOVE_LEFT and r.strafe_dir == MOVE_LEFT
    # in the full step: once latched there is no stop and no new plant
    r = new3(13)
    started_planted = 0
    prev_burst = False
    for i in range(3000):
        r.step(obs_with(perceived=[enemy(0.0, dist=320.0)], yaw=0.0))
        if i >= 2:
            assert r.info["rel"] != "stop"
            if r.in_burst and not prev_burst:
                started_planted += int(r._plant)
        prev_burst = r.in_burst
    assert started_planted == 0
    assert r.latched is True


def test_latched_probe_at_6m_never_returns_back_and_latched_stand_never_stands_or_backs():
    # review P1-1: a back segment is cancelled past 4 m even when latched, and a latch never keeps a stand or a pause
    for sd in range(30):
        r = new3(sd)
        r.seg_started, r.seg_move, r.seg_left, r.strafe_dir = True, MOVE_BACK, 5, MOVE_LEFT
        for _ in range(60):
            assert r._fight_move3(6.0, False, 1.0, True) != MOVE_BACK
    for sd in range(300):
        for dist in (2.0, 3.5, 6.0, 20.0):
            for err in (1.0, 10.0):
                r = new3(sd)
                r.seg_started, r.seg_move, r.seg_left, r.strafe_dir = True, MOVE_NONE, 0, MOVE_RIGHT
                m = r._fight_move3(dist, False, err, True)
                assert m not in (MOVE_NONE, MOVE_BACK)
                for _ in range(40):
                    assert r._fight_move3(dist, False, err, True) not in (MOVE_NONE, MOVE_BACK)
    r = new3(5)
    r.seg_started, r.seg_move, r.seg_left, r.strafe_dir = True, MOVE_BACK, 0, MOVE_LEFT
    assert r._fight_move3(2.0, False, 10.0, True) == MOVE_LEFT     # latched under 3 m with a back key: a strafe is drawn


def test_summarize_acq_gain_from_arm_block_and_group_hold_retreat(tmp_path):
    import json as _json
    (tmp_path / "reflex_v3").mkdir()
    (tmp_path / "reflex_v3" / "arm.json").write_text(_json.dumps({"v3set": "gain_acq=0.8"}), encoding="utf-8")
    (tmp_path / "reflex_v2").mkdir()
    assert S.arm_gain_acq(tmp_path, "reflex_v3") == 0.8
    assert S.arm_gain_acq(tmp_path, "reflex_v2") == PARAMS_V2.gain_acq == 0.6
    assert S.arm_gain_acq(tmp_path, "coach") is None
    rows = [{"a": 1, "ce": 1.0, "tid": 1, "dm": 3.0, "rv": 0.0, "mv": 0} for _ in range(6)]
    g = S.group_hold_retreat([(1, rows), (2, rows), (None, rows)], [1, 2, 3])
    assert g["hold_share"] == [1.0, 1.0] and g["close_retreat_share"] == [0.0, 0.0]


def test_reload_key_is_a_config_field_with_a_fallback():
    assert OPEN_QUARTZ_V3.reload_key == "reload_active" and OPEN_QUARTZ_V3.reload_key_fallback == "reloading"


# ------------------------------------------------------------------ 5. noise floor
def test_tracking_noise_floor_is_half_a_degree_and_non_tracking_looks_are_exact():
    ys = [new3(sd)._look(0.0, 0.0, tracking=True)[0] for sd in range(4000)]
    assert statistics.pstdev(ys) == pytest.approx(PARAMS_V3.noise_floor_deg, rel=0.08)
    r = new3()
    assert r._look(0.0, 0.0, tracking=False) == (0.0, 0.0)
    big = [new3(sd)._look(30.0, 0.0, tracking=True)[0] for sd in range(3000)]
    assert statistics.pstdev(big) == pytest.approx(PARAMS_V3.noise_rel * 30.0, rel=0.1)    # signal part 0.08 unchanged


# ------------------------------------------------------------------ determinism
def test_v3_is_deterministic_per_seed():
    def run(seed):
        r = new3(seed)
        out = []
        for i in range(300):
            b = 20.0 * ((i * 7) % 13 - 6) / 6.0
            a = r.step(obs_with(perceived=[enemy(b, dist=200.0 + 5 * (i % 40))], yaw=0.0, vel=(0.0, 100.0, 0.0)))
            out.append((a.move, a.look, a.fire, a.jump))
        return out
    assert run(5) == run(5)
    assert run(5) != run(6)


# ------------------------------------------------------------------ run guard, new test block
def test_run_guard_new_test_block_needs_its_own_token(monkeypatch):
    monkeypatch.delenv("CORE_TEST_RUN", raising=False)
    with pytest.raises(SystemExit):
        core_run.guard_groups("470210,470211", "")
    with pytest.raises(SystemExit):
        core_run.guard_groups("470200", "")
    core_run.guard_groups("470120,470121", "", "gain_pur=0.9")             # development groups with --v3set are fine
    monkeypatch.setenv("CORE_TEST_RUN", "1")                              # the v2 token does not open the v3 block
    with pytest.raises(SystemExit):
        core_run.guard_groups("470210", "")
    monkeypatch.setenv("CORE_TEST_RUN", "v3")
    core_run.guard_groups("470210,470215", "")
    core_run.guard_groups("388130", "")
    with pytest.raises(SystemExit):
        core_run.guard_groups("470200", "")                              # nor does the v3 token open the v2 block
    with pytest.raises(SystemExit):
        core_run.guard_groups("470210", "", "gain_pur=0.5")
    with pytest.raises(SystemExit):
        core_run.guard_groups("470120", "")


# ------------------------------------------------------------------ the new readings
def mkrow(ce, tid=1, ey=None, dm=10.0, rv=0.0, mv=0, f=0, a=1):
    return {"a": a, "ce": ce, "tid": tid, "ey": ce if ey is None else ey, "dm": dm, "rv": rv, "mv": mv, "f": f}


def test_hold_readings_on_a_synthetic_log():
    rows = [mkrow(10), mkrow(2), mkrow(2), mkrow(5), mkrow(1), mkrow(1), mkrow(1, tid=2), mkrow(None, a=0)]
    h = S.hold_readings([rows])
    # run 1 (tid 1): errors 10 2 2 5 1 1 : acquired at index 1, following steps 2 5 1 1 -> three of four... (2, 5, 1, 1) = 3 within
    assert h["acquired_runs"] == 2 and h["hold_steps"] == 4 + 0
    assert h["hold_share"] == pytest.approx(3 / 4)
    assert h["streak"]["longest"] == 2 and h["streak"]["median"] == 2.0           # streaks 2, 2, 1 (tid change cuts the last)
    assert h["first_swing"]["median_err_steps_1_to_4"][0] == pytest.approx(5.5)    # steps 1 of the two runs: 10 and 1


def test_close_retreat_and_burst_readings():
    rows = [mkrow(10, dm=4.0, rv=-3.0, mv=MOVE_BACK), mkrow(10, dm=4.0, rv=0.5, mv=MOVE_LEFT), mkrow(10, dm=8.0, rv=-5.0, mv=MOVE_BACK),
            mkrow(10, dm=2.0, rv=-0.5, mv=MOVE_BACK)]
    for i, f in enumerate((1, 0, 1, 1)):
        rows[i]["f"] = f
    h = S.hold_readings([rows])
    assert h["close_retreat"]["steps_under_6m"] == 3
    assert h["close_retreat"]["away_over_1mps_share"] == pytest.approx(1 / 3)
    assert h["close_retreat"]["back_key_share"] == pytest.approx(2 / 3)
    assert h["bursts"]["n"] == 2 and h["bursts"]["mean"] == pytest.approx(1.5) and h["bursts"]["single_share"] == pytest.approx(0.5)


def test_overshoot_needs_a_sign_change_beyond_the_tolerance():
    over = [mkrow(5.0, ey=5.0)] + [mkrow(4.0, ey=-4.0)] + [mkrow(2.0, ey=1.0)] * 4
    no = [mkrow(5.0, ey=5.0)] + [mkrow(2.0, ey=1.0)] * 5
    h = S.hold_readings([over, no])
    assert h["first_swing"]["runs_ge_6"] == 2 and h["first_swing"]["overshoot_rate"] == pytest.approx(0.5)
