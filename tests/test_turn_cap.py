"""Turn cap in the mixed arms (2026-11-26). The over cap readings of the Open Quartz v3 test were teleporters, not the
mixer: the realised view of a step is the discrete turn (or 0.875 of the look) plus 0.125 of the previous step's look,
so any owner switch stays at or under the cap. These tests pin that arithmetic and the teleport tagging."""
import gzip
import json
import math
import random

from ufa.aim import cap_look
from ufa.contract import STEP_S, TURN_FAST_DEG, PITCH_STEP_DEG

from core_reflex import summarize as S

CAP = 400.0 * STEP_S


def realised(prev_look, cur):
    """cur = ("look", (dy, dp)) or ("turn", (dy, dp)). The look is delivered as a rate over the step's 8 ticks, so 0.125 of the
    previous look lands in this step (checked against the logged Open Quartz rows); a discrete turn lands in full."""
    cy, cp = (0.125 * prev_look[0], 0.125 * prev_look[1]) if prev_look else (0.0, 0.0)
    kind, (dy, dp) = cur
    k = 0.875 if kind == "look" else 1.0
    return cy + k * dy, cp + k * dp


def test_owner_switches_never_exceed_the_cap():
    rng = random.Random(7)
    prev = None
    worst = 0.0
    for _ in range(20000):
        if rng.random() < 0.5:
            raw = (rng.uniform(-300, 300), rng.uniform(-90, 90))
            look, _ = cap_look(raw, CAP)
            cur = ("look", look)
        else:
            cur = ("turn", (rng.choice((-TURN_FAST_DEG, TURN_FAST_DEG, 0.0)), rng.choice((-PITCH_STEP_DEG, 0.0, PITCH_STEP_DEG))))
        y, p = realised(prev, cur)
        worst = max(worst, math.hypot(y, p))
        prev = cur[1] if cur[0] == "look" else None
    assert worst <= CAP + 1e-6


def stream(path, positions):
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write(json.dumps({"meta": {}}) + "\n")
        for i, pos in enumerate(positions):
            f.write(json.dumps({"i": i, "obs": {"self": {"pos": pos}}}) + "\n")


def test_teleport_jump_tags_this_and_next_row(tmp_path):
    p = tmp_path / "s.a0.jsonl.gz"
    stream(p, [[0, 0, 0], [10, 0, 0], [2500, 0, 0], [2510, 0, 0], [2520, 0, 0]])
    j = S.teleport_jumps(p, 4)
    assert j[1] == j[2] > 2000          # row 1 holds the jump, row 2 follows it
    assert j[0] == 10 and j[3] < 20


def test_teleport_jumps_missing_stream_is_none(tmp_path):
    assert S.teleport_jumps(tmp_path / "nope.gz", 3) is None


def row(dy, dp, tpj):
    return {"a": 1, "a1": 1, "dy": dy, "dp": dp, "pe": 0, "mv": 0, "f": 0, "tpj": tpj}


def test_teleport_rows_are_excluded_and_counted_and_the_flag_fires_otherwise():
    ok = [row(10, 0, 3.0), row(50, 0, 3.0), row(30, 28.2, 3000.0)]       # last: a teleporter (59 deg/step hypot... excluded)
    h = S.human_readings([ok])
    assert h["turn_excluded_teleport"] == 1 and h["turn_steps_over_cap_non_teleport"] == 0
    assert h["turn_speed_dps"]["all"]["max"] <= 400.0
    bad = [row(40, 30, 3.0)]                                              # 50 deg/step is fine, 60.0 hypot is not
    assert S.human_readings([bad])["turn_steps_over_cap_non_teleport"] == 0
    bad = [row(45, 40, 3.0)]
    h = S.human_readings([bad])
    assert h["turn_steps_over_cap_non_teleport"] == 1 and h["turn_speed_dps"]["all"]["max"] > 400.0


def test_rows_without_a_stream_fall_back_to_the_old_rule():
    r = {"a": 1, "a1": 1, "dy": 20.0, "dp": 0.0, "pe": 0, "mv": 0, "f": 0}
    h = S.human_readings([[r]])
    assert h["turn_steps_without_position"] == 1 and h["turn_excluded_teleport"] == 0


def dead():
    return {"a": 0, "a1": 0, "pe": 0, "mv": 0, "f": 0}


def test_respawn_step_with_a_game_set_view_is_excluded_and_a_normal_row_is_not():
    # dead row, then the first alive step: the game set the view (25 deg yaw, under the 60 deg rule, no teleport)
    resp = row(25.0, 0.0, 3.0)
    normal = row(10.0, 0.0, 3.0)
    h = S.human_readings([[row(5, 0, 3.0), dead(), resp, normal]])
    assert h["turn_excluded_respawn"] == 1 and h["turn_excluded_over_60deg"] == 0 and h["turn_excluded_teleport"] == 0
    assert h["turn_speed_dps"]["all"]["n"] == 2                      # the first row and the normal row after the respawn
    assert h["turn_speed_dps"]["all"]["max"] <= 400.0
    # the first row of an episode follows no dead step and is kept
    assert S.respawn_flags([row(5, 0, 3.0), row(5, 0, 3.0)]) == [False, False]
    # a flagged restart step is excluded too
    r2 = row(25.0, 0.0, 3.0)
    r2["rs"] = 1
    assert S.respawn_flags([row(5, 0, 3.0), r2]) == [False, True]


def test_game_view_kick_is_not_the_agents_turn():
    """A step whose realised turn is over the cap only because the game added a view kick (weapon recoil) while the applied look was at the
    cap reads the agent's applied look (games that log lk). Without lk, or with an applied look over the cap, the realised turn decides."""
    kick = row(52.3601, 11.2347, 3.0)               # assaultcube random 471403 e2 row 619: look at the cap, plus 1.09 deg of game pitch kick
    kick["lk"] = [-52.3601, 10.1420]
    h = S.human_readings([[kick]])
    assert h["turn_steps_over_cap_non_teleport"] == 0 and h["turn_game_kick_steps"] == 1
    assert abs(h["turn_speed_dps"]["all"]["max"] - 400.0) < 0.01
    no_lk = row(52.3601, 11.2347, 3.0)
    assert S.human_readings([[no_lk]])["turn_steps_over_cap_non_teleport"] == 1
    over = row(60.0, 0.0, 3.0)
    over["lk"] = [55.0, 0.0]
    assert S.human_readings([[over]])["turn_steps_over_cap_non_teleport"] == 1
