import random
import pytest
from ufa.contract import Action
from oq_trial import arms_mix
from oq_trial.arms_mix import SplitArm, ProbMixArm, make_arm


class FakeView:
    def __init__(self):
        self.fired_last = False

    def target_present(self, obs):
        return bool(obs.get("tgt"))


class FakeBody:
    def __init__(self):
        self.view = FakeView()
        self.calls = 0
        self.dead_calls = 0
        self.seen_fired_last = []
        self.rng = random.Random(5)

    def reset(self, seed):
        pass

    def dead_step(self):
        self.dead_calls += 1
        self.view.fired_last = False

    def __call__(self, obs):
        self.calls += 1
        self.seen_fired_last.append(self.view.fired_last)
        return Action(look=(self.rng.uniform(-5, 5), 1.0), fire=self.rng.randrange(2))


class FakeCoach:
    def __init__(self):
        self.calls = 0
        self.rng = random.Random(9)

    def reset(self, seed):
        pass

    def act(self, obs):
        self.calls += 1
        r = self.rng
        return Action(move=r.randrange(5), turn=r.randrange(5), pitch=r.randrange(3), fire=r.randrange(2),
                      jump=r.randrange(2), crouch=r.randrange(2), reload=r.randrange(2), use=r.randrange(2),
                      next_weapon=r.randrange(2), aim=r.randrange(2))


class FakeEnv:
    last_applied = None


@pytest.fixture(autouse=True)
def patch(monkeypatch):
    monkeypatch.setattr(arms_mix, "make_coach", lambda caps, s: FakeCoach())
    monkeypatch.setattr(arms_mix, "make_reflex_body", lambda caps, sn, ck, ls: FakeBody())


def build(arm, seed=1):
    arm.bind(FakeEnv(), {})
    arm.reset(seed)
    return arm


def obs(alive=True, tgt=True):
    return {"self": {"alive": alive}, "perceived": [], "tgt": tgt}


def play(arm, seq):
    """seq: list of (alive, tgt). Mimics play_episode: dead -> arm.dead_step() then step."""
    out = []
    for alive, tgt in seq:
        if not alive:
            arm.dead_step()
        a = arm.step(obs(alive, tgt))
        arm.env.last_applied = a
        out.append((a, dict(arm.info)))
    return out


def test_names_and_factory():
    for n in ["split_s1", "split_s2", "mix050_s1", "mix050_s2", "mix025_s1", "mix025_s2", "mix075_s1", "mix075_s2"]:
        assert make_arm(n).name == n
    assert make_arm("mix075_s2").w == 0.75
    with pytest.raises(ValueError):
        make_arm("mix050_s3")


def test_split_ownership_and_validity():
    arm = build(SplitArm(4401, "x"))
    rng = random.Random(1)
    seq = [(rng.random() > 0.2, rng.random() > 0.5) for _ in range(500)]
    res = play(arm, seq)
    coach_ref = FakeCoach()
    for (alive, tgt), (a, info) in zip(seq, res):
        c = coach_ref.act(None)
        if not alive:
            assert info["owner"] == "coach_dead" and a == c
        elif tgt:
            assert info["owner"] == "net"
            assert a.turn == 0 and a.pitch == 0 and a.aim == 0 and a.look is not None
            assert (a.move, a.jump, a.crouch, a.reload, a.use, a.next_weapon) == \
                   (c.move, c.jump, c.crouch, c.reload, c.use, c.next_weapon)
        else:
            assert info["owner"] == "coach" and a == c
        assert not (a.look is not None and (a.turn or a.pitch))
    cn = arm.counters
    assert cn["steps"] == 500
    assert cn["dead_steps"] == sum(1 for s in seq if not s[0])
    assert cn["net_owned"] == sum(1 for s in seq if s[0] and s[1])
    assert cn["net_owned"] + cn["coach_owned"] + cn["dead_steps"] == 500


def test_body_and_coach_call_counts():
    arm = build(SplitArm(4401, "x"))
    play(arm, [(True, True), (True, False), (False, True), (True, True)])
    assert arm.coach.calls == 4
    assert arm.body.calls == 3          # not on the dead step
    assert arm.body.dead_calls == 1


def test_fired_last_corrected():
    arm = build(SplitArm(4401, "x"))
    arm.step(obs())
    arm.env.last_applied = Action(fire=1)
    arm.step(obs())
    assert arm.body.seen_fired_last[1] is True
    arm.env.last_applied = Action(fire=0)
    arm.body.view.fired_last = True      # network's own stale proposal
    arm.step(obs())
    assert arm.body.seen_fired_last[2] is False
    arm.dead_step()                      # after a dead step the previous step was not alive: no correction
    arm.step(obs(False))
    arm.env.last_applied = Action(fire=1)
    arm.step(obs())
    assert arm.body.seen_fired_last[3] is False
    arm2 = build(SplitArm(4401, "x"))    # last_applied None: untouched
    arm2.step(obs())
    arm2.body.view.fired_last = True
    arm2.step(obs())
    assert arm2.body.seen_fired_last[1] is True


def test_prob_w1_and_w0():
    seq = [(True, bool(i % 2)) for i in range(200)]
    arm = build(ProbMixArm(4401, "x", 1.0))
    ref = FakeCoach()
    for a, info in play(arm, seq):
        assert info["owner"] == "coach" and a == ref.act(None)
    arm = build(ProbMixArm(4401, "x", 0.0))
    ref = FakeCoach()
    for a, info in play(arm, seq):
        c = ref.act(None)
        assert info["owner"] == "net" and a.turn == 0 and a.aim == 0 and a.move == c.move


def test_coin_once_per_step_and_determinism():
    seq = [(i % 5 != 0, True) for i in range(300)]
    a1 = build(ProbMixArm(4401, "x", 0.5), seed=7)
    o1 = [i["owner"] for _, i in play(a1, seq)]
    assert a1.counters["coin_draws"] == 300
    a2 = build(ProbMixArm(4401, "x", 0.5), seed=7)
    assert o1 == [i["owner"] for _, i in play(a2, seq)]
    a3 = build(ProbMixArm(4401, "x", 0.5), seed=8)
    assert o1 != [i["owner"] for _, i in play(a3, seq)]
    b = build(ProbMixArm(4401, "x", 0.5), seed=7)      # coin stream is independent of the alive pattern
    ob = [i["owner"] for _, i in play(b, [(True, True)] * 300)]
    for k, (x, y) in enumerate(zip(o1, ob)):
        if seq[k][0]:
            assert x == y


def test_net_share_half():
    arm = build(ProbMixArm(4401, "x", 0.5), seed=3)
    res = play(arm, [(True, True)] * 2000)
    share = sum(1 for _, i in res if i["owner"] == "net") / 2000
    assert 0.45 <= share <= 0.55
    assert arm.coach.calls == 2000 and arm.body.calls == 2000
    assert all(not (a.look is not None and (a.turn or a.pitch)) for a, _ in res)


def test_prob_dead_steps():
    arm = build(ProbMixArm(4401, "x", 0.5))
    res = play(arm, [(False, True)] * 5)
    assert all(i["owner"] == "coach_dead" for _, i in res)
    assert arm.body.calls == 0 and arm.coach.calls == 5 and arm.counters["coin_draws"] == 5
