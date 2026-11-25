"""Unit tests for core_reflex (no game process). Run with PYTHONPATH=D:\\wt\\core-reflex;D:\\wt\\oq-trial;D:\\wt\\r1c-prep."""
import math
import random
import statistics

import pytest

from ufa.aim import AimMacro
from ufa.contract import Action, wrap_deg
from core_reflex.arms import FixedArm, HandoverArm, ReflexArm, make_arm, view_group
from core_reflex.config import CONFIGS, OPEN_QUARTZ, PARAMS, param_hash
from core_reflex.reflex import ProgrammedReflex

CAPS = {"actions": {"move": True, "turn": True, "pitch": True, "fire": True, "jump": True, "next_weapon": True,
                    "crouch": False, "reload": False, "use": False, "aim": True},
        "look": True, "humanlike": {"eye_height": 22.0, "target_height": 4.0}}


def enemy(bearing_deg=0.0, dist=320.0, elev=0.0, eid=7, los=True, alive=True, hostile=True, eye=22.0):
    """An actor whose aim point (pos + 4.0) is at the given bearing from an eye at (0,0,eye)."""
    x = dist * math.cos(math.radians(bearing_deg))
    y = dist * math.sin(math.radians(bearing_deg))
    z = eye + dist * math.tan(math.radians(elev)) - 4.0
    return {"id": eid, "kind": "bot", "team": None, "pos": [x, y, z], "hp": 100, "alive": alive, "hostile": hostile,
            "los": los}


def mk_obs(perceived=None, actors=None, yaw=0.0, pitch=0.0, pos=(0.0, 0.0, 0.0), hp=100, alive=True, ammo_reserve=50,
           eye=22.0):
    o = {"tick": 0, "self": {"pos": list(pos), "yaw_deg": yaw, "pitch_deg": pitch, "hp": hp, "alive": alive,
                             "ammo_mag": None, "ammo_reserve": ammo_reserve, "weapon": "mac10"},
         "actors": actors if actors is not None else [], "events": [], "extra": {"eye_height_now": eye}}
    if perceived is not None:
        o["perceived"] = perceived
    return o


class GuardObs(dict):
    """A mapping that raises if anything asks for the authoritative actors list."""
    def _chk(self, k):
        if k == "actors":
            raise AssertionError("reflex read obs['actors']")

    def get(self, k, d=None):
        self._chk(k)
        return super().get(k, d)

    def __getitem__(self, k):
        self._chk(k)
        return super().__getitem__(k)

    def __contains__(self, k):
        self._chk(k)
        return super().__contains__(k)

    def items(self):
        raise AssertionError("reflex iterated the obs")

    def keys(self):
        raise AssertionError("reflex iterated the obs")

    def __iter__(self):
        raise AssertionError("reflex iterated the obs")


def new(seed=1, caps=CAPS):
    r = ProgrammedReflex(OPEN_QUARTZ, caps)
    r.reset(seed)
    return r


# ------------------------------------------------------------------ perception
def test_never_reads_actors_and_no_target_from_actors():
    o = GuardObs(mk_obs(perceived=[], actors=[enemy(0.0)]))
    r = new()
    for _ in range(50):
        a = r.step(o)
        assert a.fire == 0 and r.info["mode"] != "fight" and "target" not in r.info


def test_missing_or_none_perceived_is_no_enemy():
    r = new()
    for obs in (GuardObs(mk_obs(actors=[enemy(0.0)])), GuardObs({**mk_obs(actors=[enemy(0.0)]), "perceived": None})):
        for _ in range(20):
            a = r.step(obs)
            assert a.fire == 0 and r.info["mode"] != "fight"


def test_filters_dead_los_false_hostile_false():
    r = new()
    bad = [enemy(0.0, eid=1, alive=False), enemy(0.0, eid=2, los=False), enemy(0.0, eid=3, hostile=False)]
    for _ in range(20):
        a = r.step(mk_obs(perceived=bad))
        assert a.fire == 0 and r.info["mode"] != "fight"


def test_fire_never_without_perceived_target():
    rng = random.Random(5)
    r = new(3)
    for t in range(600):
        o = mk_obs(perceived=[], yaw=rng.uniform(-180, 180), pitch=rng.uniform(-30, 30),
                   pos=(rng.uniform(0, 500), rng.uniform(0, 500), 0), hp=100 - (t % 7))
        a = r.step(o)
        assert a.fire == 0 and a.aim == 0


def test_aim_always_zero_and_look_capped():
    r = new(2)
    rng = random.Random(1)
    for t in range(500):
        per = [enemy(rng.uniform(-170, 170), dist=rng.uniform(100, 900), elev=rng.uniform(-30, 30))] if t % 3 else []
        a = r.step(mk_obs(perceived=per, yaw=rng.uniform(-180, 180), pitch=rng.uniform(-60, 60)))
        assert a.aim == 0 and a.turn == 0 and a.pitch == 0
        assert math.hypot(*a.look) <= PARAMS.cap_deg_step + 1e-6


# ------------------------------------------------------------------ fire gate
def first_fire(err_deg):
    r = new(11)
    return r.step(mk_obs(perceived=[enemy(err_deg)])).fire


def test_fire_gate_three_degrees():
    assert first_fire(2.9) == 1
    assert first_fire(0.0) == 1
    assert first_fire(3.1) == 0
    assert first_fire(20.0) == 0


# ------------------------------------------------------------------ tracking and noise
def test_look_is_eased_gain_055():
    ys = []
    for seed in range(400):
        r = new(seed)
        ys.append(r.step(mk_obs(perceived=[enemy(30.0)])).look[0])
    m = statistics.mean(ys)
    assert abs(m - 0.55 * 30.0) < 0.5, m          # eased, not a snap onto 30 degrees
    sd = statistics.pstdev(ys)
    assert 1.1 < sd < 1.55            # noise sd about max(1.0, 0.08 * 16.5) = 1.32


def test_noise_sd_floor_is_one_degree():
    r = new(4)
    ys, ps = [], []
    for _ in range(4000):
        a = r.step(mk_obs(perceived=[enemy(0.0)]))
        ys.append(a.look[0])
        ps.append(a.look[1])
    assert abs(statistics.mean(ys)) < 0.1
    assert 0.92 < statistics.pstdev(ys) < 1.08
    assert 0.92 < statistics.pstdev(ps) < 1.08


def test_zero_look_in_wander_is_exactly_zero_tracking_keeps_floor():
    r = new(5)
    for _ in range(50):
        assert r._look(0.0, 0.0) == (0.0, 0.0)
    ys = [r._look(0.0, 0.0, tracking=True)[0] for _ in range(3000)]
    assert 0.92 < statistics.pstdev(ys) < 1.08


def test_look_sign_matches_aim_macro():
    macro = AimMacro(0, sigma_deg=0.0).configure(CAPS)
    for yaw_off, pit_off in ((25.0, 10.0), (-25.0, -10.0), (40.0, -12.0), (-40.0, 12.0)):
        o = mk_obs(perceived=[enemy(yaw_off, elev=pit_off)])
        want = macro.resolve(Action(aim=1), o).look
        vals = [new(s).step(o).look for s in range(200)]
        assert math.copysign(1, statistics.mean(v[0] for v in vals)) == math.copysign(1, want[0])
        assert math.copysign(1, statistics.mean(v[1] for v in vals)) == math.copysign(1, want[1])


def test_aim_error_shrinks_when_view_follows_look():
    """Closed loop with a perfect turn: the view follows the look, the error must fall to the fire gate fast."""
    r = new(9)
    yaw, pitch = 0.0, 0.0
    errs = []
    for _ in range(12):
        e = enemy(30.0, elev=5.0)
        a = r.step(mk_obs(perceived=[e], yaw=yaw, pitch=pitch))
        errs.append(r.info["err"])
        yaw = wrap_deg(yaw + a.look[0])
        pitch += a.look[1]
    assert errs[0] > 25 and errs[4] < 8 and errs[-1] < 4


# ------------------------------------------------------------------ bursts, strafe
def run_on_target(n=2500, dist=320.0, seed=21):
    r = new(seed)
    fire, move, mode = [], [], []
    for _ in range(n):
        a = r.step(mk_obs(perceived=[enemy(0.0, dist=dist)]))
        fire.append(a.fire)
        move.append(a.move)
        mode.append(r.info["mode"])
    return fire, move, mode


def runs(seq, val):
    out, n = [], 0
    for x in seq:
        if x == val:
            n += 1
        else:
            if n:
                out.append(n)
            n = 0
    if n:
        out.append(n)
    return out


def test_burst_and_pause_lengths_in_range():
    fire, _, _ = run_on_target()
    b = runs(fire, 1)
    p = runs(fire, 0)
    assert len(b) > 50
    assert min(b) >= 3 and max(b) <= 7 and len(set(b)) >= 4
    inner = p[1:-1]
    assert min(inner) >= 1 and max(inner) <= 3 and len(set(inner)) == 3


def test_burst_stops_past_six_degrees():
    r = new(5)
    r.step(mk_obs(perceived=[enemy(0.0)]))      # start a burst
    assert r.in_burst
    a = r.step(mk_obs(perceived=[enemy(8.0)]))  # target now 8 deg off
    assert a.fire == 0 and not r.in_burst and r.pause_left >= 1


def test_strafe_segments_vary_and_switch():
    _, move, _ = run_on_target(3000)
    strafe_runs = [n for k in (3, 4) for n in runs(move, k)]
    assert len(set(strafe_runs)) >= 5
    cvv = statistics.pstdev(strafe_runs) / statistics.mean(strafe_runs)
    assert cvv > 0.2
    assert 3 in move and 4 in move and 0 in move
    assert max(strafe_runs) <= 10 * 2 + 1  # merged same direction segments stay short


def test_band_forward_beyond_18m_and_back_inside_6m():
    far = run_on_target(1500, dist=700.0)[1]      # 21.9 m
    near = run_on_target(1500, dist=120.0)[1]     # 3.75 m
    assert far.count(1) > far.count(2) * 5 and far.count(1) > 0.4 * len(far)
    assert near.count(2) > near.count(1) * 5 and near.count(2) > 0.4 * len(near)
    mid = run_on_target(1500, dist=400.0)[1]      # 12.5 m
    assert mid.count(1) == 0 and mid.count(2) == 0


def test_jump_rate():
    r = new(8)
    j = sum(r.step(mk_obs(perceived=[enemy(0.0)])).jump for _ in range(5000))
    assert 60 < j < 150    # 0.02 per fight step


# ------------------------------------------------------------------ stuck, search, weapon
def test_stuck_after_six_held_steps():
    r = new(2)
    lens = []
    for _ in range(8):
        r.step(mk_obs(perceived=[]))
        lens.append(len(r.held_hist))
    assert lens[:6] == [1, 2, 3, 4, 5, 6]
    assert lens[6] == 1                  # step 7 detected stuck (no movement over 6 steps) and cleared the history


def test_not_stuck_when_moving():
    r = new(2)
    for t in range(30):
        r.step(mk_obs(perceived=[], pos=(t * 20.0, 0, 0)))
    assert len(r.held_hist) == 6


def test_hit_with_no_enemy_turns_180_in_steps_of_at_most_35():
    r = new(6)
    r.step(mk_obs(perceived=[], hp=100))
    modes, ys = [], []
    for _ in range(9):
        a = r.step(mk_obs(perceived=[], hp=80))
        modes.append(r.info["mode"])
        ys.append(a.look[0])
    assert modes[:6] == ["turn_hit"] * 6 and modes[6] != "turn_hit"
    assert abs(abs(sum(ys[:6])) - 180) < 12
    assert max(abs(y) for y in ys[:6]) < 35 + 6


def test_memory_22_steps_then_wander():
    r = new(3)
    r.step(mk_obs(perceived=[enemy(0.0)]))
    modes = [None]
    for _ in range(30):
        r.step(mk_obs(perceived=[]))
        modes.append(r.info["mode"])
    assert modes[1:23] == ["memory"] * 22 and modes[23] == "wander"


def test_memory_turns_toward_last_known_position():
    r = new(3)
    r.step(mk_obs(perceived=[enemy(40.0)]))
    ys = [r.step(mk_obs(perceived=[], yaw=0.0)).look[0] for _ in range(1)]
    assert ys[0] > 0          # last seen to the left


def test_wander_heading_changes_in_range():
    r = new(12)
    headings = []
    for t in range(400):
        r.step(mk_obs(perceived=[], pos=(t * 20.0, 0, 0)))
        if not headings or headings[-1] != r.heading:
            headings.append(r.heading)
    assert 8 <= len(headings) <= 30


def test_next_weapon_when_empty_at_most_every_4_steps():
    r = new(1)
    presses = [r.step(mk_obs(perceived=[], ammo_reserve=0)).next_weapon for _ in range(40)]
    assert sum(presses) == 10 and presses[:4] == [1, 0, 0, 0]
    r2 = new(1)
    assert sum(r2.step(mk_obs(perceived=[], ammo_reserve=30)).next_weapon for _ in range(40)) == 0


def test_actions_from_caps_without_jump_or_look():
    caps = {"actions": {"move": True, "turn": True, "pitch": True, "fire": True, "jump": False, "next_weapon": False},
            "look": False, "humanlike": {"eye_height": 22.0, "target_height": 4.0}}
    r = new(2, caps)
    for _ in range(300):
        a = r.step(mk_obs(perceived=[enemy(20.0)]))
        assert a.jump == 0 and a.next_weapon == 0 and a.look is None


def test_determinism_and_seed_dependence():
    def run(seed):
        r = new(seed)
        out = []
        for t in range(200):
            per = [enemy((t * 7) % 60 - 30)] if t % 4 else []
            a = r.step(mk_obs(perceived=per, hp=100 - t % 5))
            out.append(a.to_dict() | {"look": a.look})
        return out
    assert run(5) == run(5)
    assert run(5) != run(6)


def test_param_hash_stable():
    assert param_hash() == param_hash() and len(param_hash()) == 64


# ------------------------------------------------------------------ arms
class FakeCoach:
    def __init__(self, rules=None):
        self.rules = list(rules or [])
        self.i = 0
        self.last_trace = {}
        self.resets = 0
        self.calls = 0

    def reset(self, seed):
        self.resets += 1
        self.i = 0

    def act(self, obs):
        self.calls += 1
        rule = self.rules[self.i] if self.i < len(self.rules) else "R9_EXPLORE"
        self.i += 1
        self.last_trace = {"rule": rule}
        return Action(move=1, aim=1 if rule == "R3_ENGAGE" else 0)


def wire(arm, coach, seed=1):
    arm.reflex = ProgrammedReflex(OPEN_QUARTZ, CAPS)
    arm.coach = coach
    arm.counters = arm._fresh()
    arm.reset(seed)
    return arm


def owners(arm, n, dead_at=()):
    out = []
    for t in range(n):
        o = mk_obs(perceived=[], alive=t not in dead_at)
        if t in dead_at:
            arm.dead_step()
        arm.step(o)
        out.append(arm.info["owner"])
    return out


def test_handover_state_machine_start_hold_end():
    rules = ["R9_EXPLORE", "R3_ENGAGE", "R3_ENGAGE"] + ["R9_EXPLORE"] * 8
    arm = wire(HandoverArm(), FakeCoach(rules))
    ow = owners(arm, 11)
    assert ow == ["coach", "reflex", "reflex"] + ["reflex"] * 6 + ["coach", "coach"]
    assert arm.counters["handovers"] == 1 and arm.lengths == [8] and arm.counters["reflex_owned"] == 8


def test_handover_hold_resets_on_new_engage():
    rules = ["R3_ENGAGE", "R9_EXPLORE", "R9_EXPLORE", "R3_ENGAGE"] + ["R9_EXPLORE"] * 7
    arm = wire(HandoverArm(), FakeCoach(rules))
    ow = owners(arm, 11)
    assert ow == ["reflex"] * 10 + ["coach"]
    assert arm.counters["handovers"] == 1


def test_handover_ends_at_once_on_r2_and_r0():
    arm = wire(HandoverArm(), FakeCoach(["R3_ENGAGE", "R3_ENGAGE", "R2_EVADE_LOW_HEALTH"]))
    ow = owners(arm, 3)
    assert ow == ["reflex", "reflex", "coach"] and arm.lengths == [2]
    # death ends it at once and the coach acts on the dead step
    arm = wire(HandoverArm(), FakeCoach(["R3_ENGAGE", "R3_ENGAGE", "R0_DEAD_RESPAWN", "R3_ENGAGE"]))
    ow = owners(arm, 4, dead_at=(2,))
    assert ow[:3] == ["reflex", "reflex", "coach_dead"] and arm.lengths == [2] and ow[3] == "reflex"
    assert arm.counters["handovers"] == 2


def test_handover_calls_coach_and_reflex_every_step():
    coach = FakeCoach(["R9_EXPLORE"] * 20)
    arm = wire(HandoverArm(), coach)
    t0 = arm.reflex.t
    owners(arm, 20)
    assert coach.calls == 20 and arm.reflex.t - t0 == 20


@pytest.mark.parametrize("w", [0.25, 0.5, 0.75])
def test_fixed_coin_share_close_to_w(w):
    arm = wire(FixedArm(w, False), FakeCoach(), seed=3)
    ow = owners(arm, 10000)
    share = ow.count("coach") / len(ow)
    assert abs(share - w) < 0.02, share
    assert arm.counters["coin_draws"] == 10000 and arm.reflex.t >= 10000


def test_fixed_group_vs_whole_ownership():
    for whole in (False, True):
        arm = wire(FixedArm(0.0, whole), FakeCoach(), seed=2)      # w=0: reflex owns every step
        a = arm.step(mk_obs(perceived=[]))
        assert arm.info["owner"] == "reflex" and a.aim == 0 and a.look is not None
        if whole:
            assert a.move == arm.reflex.info.get("move", a.move)
        else:
            assert a.move == 1                                      # coach's movement always
    arm = wire(FixedArm(1.0, False), FakeCoach(["R3_ENGAGE"]), seed=2)
    a = arm.step(mk_obs(perceived=[]))
    assert arm.info["owner"] == "coach" and a.aim == 1 and a.look is None


def test_view_group_keeps_coach_movement():
    c = Action(move=2, aim=1, jump=1)
    r = Action(look=(3.0, 1.0), fire=1, move=4)
    out = view_group(c, r)
    assert out.move == 2 and out.jump == 1 and out.look == (3.0, 1.0) and out.fire == 1 and out.aim == 0


def test_fixed_coin_deterministic_per_episode_seed():
    a1 = wire(FixedArm(0.5, False), FakeCoach(), seed=77)
    a2 = wire(FixedArm(0.5, False), FakeCoach(), seed=77)
    assert owners(a1, 300) == owners(a2, 300)
    a3 = wire(FixedArm(0.5, False), FakeCoach(), seed=78)
    assert owners(a3, 300) != owners(a1, 300)


def test_reflex_arm_dead_alternates_fire_and_make_arm_names():
    arm = ReflexArm()
    arm.reflex = ProgrammedReflex(OPEN_QUARTZ, CAPS)
    arm.counters = arm._fresh()
    arm.reset(1)
    fires = [arm.step(mk_obs(perceived=[], alive=False)).fire for _ in range(4)]
    assert fires == [1, 0, 1, 0]
    for n in ("reflex", "coach", "fix025", "fix050", "fix075", "fixall025", "fixall050", "fixall075", "handover"):
        assert make_arm(n).name == n
    with pytest.raises(ValueError):
        make_arm("nope")
