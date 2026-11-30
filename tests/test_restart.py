"""Generic in-episode restart (core_reflex/restart.py): unit tests with a fake one life game, plus episodes through the real
play_episode, PassHarness-like harness and CoreMeter (the interplay lives in code this repo cannot edit)."""
import gzip
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from ufa.contract import Action
from ufa.r1f import episode_f as EP
from ufa.r1f.actionlog import RecordingEnv

from core_reflex import restart as R
from core_reflex.run import _build_meter


def actor(i="7"):
    return {"id": i, "pos": [10.0, 0.0, 0.0], "alive": True, "los": True, "hostile": True, "hp": 100.0}


class OneLife:
    """Layer-like fake of a one life game. The agent dies at the GAME steps in ``die_at`` (the reset step does not step the game);
    that step returns episode done with ``reason``. A step after done is not refused (like survive_the_night).
    ``respawn`` makes it a respawning game instead (alive again 3 steps after the death)."""

    def __init__(self, die_at=(300, 700), reason="death", respawn=False, report_alive=False, end_at=None, end_reason="victory"):
        self.die_at, self.reason, self.respawn, self.report_alive = list(die_at), reason, respawn, report_alive
        self.end_at, self.end_reason = end_at, end_reason
        self.t, self.dead_t = 0, None
        self.resets, self.steps, self.last_applied = [], 0, None
        self.macro = type("M", (), {"counters": {}, "last": {}})()
        self.full = None

    def capabilities(self):
        return {"contract": "1.4", "humanlike": {"eye_height": 1.6, "target_height": 1.3}, "look": True, "units": "m",
                "fire_release": False, "humanlike_layer": {"active": True, "version": "1.1"}}

    def obs(self, alive, events=(), done=False, reason=None):
        a = [actor()] if alive else []
        return {"tick": self.steps, "game_time_s": self.steps / 7.5,
                "self": {"pos": [0.0, 0.0, 0.0], "yaw_deg": 0.0, "pitch_deg": 0.0, "hp": 100.0 if alive else 0.0, "hp_max": 100.0,
                         "alive": alive, "ammo_mag": 30, "ammo_reserve": None, "weapon": "g"},
                "actors": [dict(x) for x in a], "perceived": [dict(x) for x in a], "extra": {"eye_height_now": 1.6},
                "events": list(events), "episode": {"done": done, "reason": reason},
                "humanlike": {"yaw_violations": 0, "look_violations": 0}}

    def reset(self, seed):
        self.resets.append(int(seed))
        self.t, self.dead_t = 0, None
        return self.obs(True)

    def step(self, action):
        self.last_applied = action
        self.steps += 1
        self.t += 1
        if self.dead_t is not None:
            if self.respawn:
                if self.steps - self.dead_t >= 3:
                    self.dead_t = None
                    return self.obs(True), []
                return self.obs(False), []
            return self.obs(False, done=True, reason=self.reason), []       # a step after done is silently accepted
        if self.steps in self.die_at:
            self.dead_t = self.steps
            ev = [{"type": "death", "source": "self", "target": None, "amount": None, "tick": self.steps, "detail": {}}]
            if self.respawn:
                return self.obs(False, ev), ev
            return self.obs(self.report_alive, ev, done=True, reason=self.reason), ev
        if self.end_at is not None and self.steps == self.end_at:
            return self.obs(True, done=True, reason=self.end_reason), []
        ev = [{"type": "hit", "source": "self", "target": "7", "amount": None, "tick": self.steps, "detail": {}}] if self.steps % 50 == 0 else []
        return self.obs(True, ev), ev

    def close(self):
        pass


class Arm:
    name, aim_version = "fake", "1.0"

    def __init__(self):
        self.info, self.counters, self.dead_steps, self.n = {}, {}, 0, 0

    def reset(self, seed):
        pass

    def dead_step(self):
        self.dead_steps += 1

    def step(self, obs):
        self.n += 1
        self.info = {"owner": "fake"}
        return Action(fire=1)


class Pass:
    def __init__(self, arm):
        self.arm = arm
        self.counters = arm.counters
        self.last = arm.info

    def reset(self, seed):
        pass

    def act(self, obs, arm):
        return arm.step(obs)


def run_episode(tmp_path, env, steps=1000, wrap=None):
    Meter = _build_meter(1.0)
    meter = Meter(RecordingEnv(env if wrap is None else wrap(env)))
    arm = Arm()
    meter.arm = arm
    r = EP.play_episode(meter, arm, Pass(arm), "fake", "u", 100, 0, 1000, steps, tmp_path / "s.jsonl.gz", tmp_path / "a.jsonl", "t")
    r.update(meter.extra())
    meter.flush(tmp_path / "core.jsonl.gz")
    rows = [json.loads(x) for x in gzip.open(tmp_path / "core.jsonl.gz", "rt")]
    return r, rows, arm, meter


def test_derive_seed_is_deterministic_and_distinct():
    assert R.derive_seed(4701, 1) == R.derive_seed(4701, 1)
    s = {R.derive_seed(e, j) for e in (4701, 4702) for j in range(1, 60)}
    assert len(s) == 2 * 59 and all(0 <= x < 2 ** 31 for x in s)


def test_config_from_spec():
    assert R.config_from_spec({}) is None and R.config_from_spec({"restart": False}) is None
    assert R.config_from_spec({"restart": True}) == R.RestartConfig()
    c = R.config_from_spec({"restart": {"reasons": ["death"], "dead_run_steps": 40}})
    assert c.reasons == ("death",) and c.dead_run_steps == 40
    assert R.ONE_LIFE_REASONS["ashworth_station"] == ("death",) and len(R.ONE_LIFE_REASONS) == 24


def test_death_step_not_done_then_reset_step_with_derived_seed():
    g = OneLife(die_at=(3,))
    e = R.RestartEnv(g, R.RestartConfig())
    e.reset(1000)
    for _ in range(2):
        o, _ = e.step(Action())
        assert not o["episode"]["done"] and o["self"]["alive"]
    o, ev = e.step(Action())                       # step 3: the death
    assert o["self"]["alive"] is False and o["episode"]["done"] is False and o["episode"]["reason"] == "death"
    assert e.restarts == 0 and not e.restart_step
    o, ev = e.step(Action(fire=1))                 # step 4: the reset step, the action is ignored
    assert ev == [] and o["self"]["alive"] and e.restart_step and e.last_applied is None
    assert g.resets == [1000, R.derive_seed(1000, 1)] and e.restarts == 1 and e.ranges == [[4, 4]]
    o, _ = e.step(Action())
    assert not e.restart_step and e.last_applied is not None and o["self"]["alive"]
    assert g.steps == 4          # the reset step did not step the game


def test_real_ends_pass_through():
    g = OneLife(die_at=(), end_at=5, end_reason="victory")
    e = R.RestartEnv(g, R.RestartConfig())
    e.reset(1)
    for _ in range(4):
        e.step(Action())
    o, _ = e.step(Action())
    assert o["episode"]["done"] is True and o["episode"]["reason"] == "victory" and e.restarts == 0
    g = OneLife(die_at=(2,), reason="time_limit")          # a reason that is not the agent's death is a real end too
    e = R.RestartEnv(g, R.RestartConfig())
    e.reset(1)
    e.step(Action())
    o, _ = e.step(Action())
    assert o["episode"]["done"] is True and e.restarts == 0


def test_forced_dead_when_game_reports_done_but_alive():
    g = OneLife(die_at=(2,), report_alive=True)            # death step: done true, but the obs still says alive
    e = R.RestartEnv(g, R.RestartConfig())
    e.reset(1)
    e.step(Action())
    o, _ = e.step(Action())
    assert o["self"]["alive"] is False and o["episode"]["done"] is False and e.forced_dead == 1


def test_respawning_game_never_triggers():
    g = OneLife(die_at=(5, 20), respawn=True)
    e = R.RestartEnv(g, R.RestartConfig(dead_run_steps=40))
    e.reset(1)
    for _ in range(100):
        e.step(Action())
    assert e.restarts == 0 and g.resets == [1] and e.ranges == []


def test_dead_run_trigger_flags_the_whole_run():
    class Stuck(OneLife):
        def step(self, action):
            self.steps += 1
            self.t += 1
            return self.obs(self.t < 4), []

    g = Stuck()
    e = R.RestartEnv(g, R.RestartConfig(reasons=(), dead_run_steps=5))
    e.reset(7)
    for _ in range(9):
        e.step(Action())
    # step 4 is the first dead RESULT (its row is alive and measured), step 5 the first step whose before obs is dead. The 5th dead result is step 8 (trigger); step 9 is the reset step: range [5, 9]
    assert e.restarts == 1 and e.ranges == [[5, 9]] and e.in_restart(6) and not e.in_restart(4)
    assert e.restart_summary()["restart_steps"] == 5


def test_episode_through_play_episode_deaths_at_300_and_700(tmp_path):
    g = OneLife(die_at=(300, 700))
    r, rows, arm, _ = run_episode(tmp_path, g, wrap=lambda env: R.RestartEnv(env, R.RestartConfig()))
    assert r["steps"] == 1000 and r["done_reason"] is None and len(rows) == 1000
    # deaths 2 (each restart is one death), respawns 2, the dead steps are exactly the two reset steps
    assert r["deaths"] == 2 and r["dead"]["deaths"] == 2 and r["dead"]["respawns"] == 2 and r["dead"]["dead_steps"] == 2
    assert arm.dead_steps == 2           # arm.dead_step() (the arms' respawn hook) ran before each reset step
    assert r["restarts"] == 2 and r["restart_steps"] == 2 and r["restart_forced_dead"] == 0
    assert g.resets == [1000] + r["restart_seeds"] and r["restart_seeds"] == [R.derive_seed(1000, 1), R.derive_seed(1000, 2)]
    flagged = [i + 1 for i, x in enumerate(rows) if x["rs"]]
    assert flagged == [301, 702]
    assert all(rows[i - 1]["a"] == 0 and rows[i - 1]["f"] == 0 for i in flagged)       # dead going in, no action reached the game
    assert sum(x["a"] for x in rows) == 998
    assert r["hits"] == 17 and r["turn_cap"]["violations"] == 0      # hits across lives are summed (every 50th game step except the two death steps, none on a reset step)


def test_off_path_adds_nothing(tmp_path):
    g = OneLife(die_at=(), end_at=40)
    r, rows, arm, _ = run_episode(tmp_path, g, steps=100)
    assert r["steps"] == 40 and r["done_reason"] == "victory"
    assert not any(k.startswith("restart") for k in r)
    assert all("rs" not in x for x in rows)


def test_one_life_without_restart_ends_at_death(tmp_path):
    g = OneLife(die_at=(300, 700))
    r, rows, arm, _ = run_episode(tmp_path, g)
    assert r["steps"] == 300 and r["done_reason"] == "death" and r["deaths"] == 1


def test_restart_on_a_respawning_game_changes_nothing(tmp_path):
    a = OneLife(die_at=(100, 500), respawn=True)
    ra, rowsa, _, _ = run_episode(tmp_path, a)
    b = OneLife(die_at=(100, 500), respawn=True)
    d = tmp_path / "b"
    d.mkdir()
    rb, rowsb, _, _ = run_episode(d, b, wrap=lambda env: R.RestartEnv(env, R.RestartConfig()))
    assert rb["restarts"] == 0 and b.resets == [1000]
    assert [{k: v for k, v in x.items() if k != "rs"} for x in rowsb] == rowsa
    assert all(x["rs"] == 0 for x in rowsb)
    for k in ("steps", "hits", "visible_hits", "deaths", "kills", "dead"):
        assert ra[k] == rb[k]


def test_shipped_games_never_get_a_wrapper():
    from core_reflex import games as G
    for name in ("open_quartz", "dust_corridor", "cube_2_sauerbraten", "world_of_padman", "red_eclipse", "xonotic", "cube"):
        assert R.config_from_spec(G.GAMES[name]) is None, name
    # astra_floor is a one life game: restart ON, reason death only (RESTART-SIGNALS.md)
    assert R.config_from_spec(G.GAMES["astra_floor"]) == R.RestartConfig(reasons=("death",))


class Stale(OneLife):
    """After a reset the game still reports the old game over: done+death with alive True on the very next step."""

    def step(self, action):
        self.last_applied = action
        self.steps += 1
        if len(self.resets) >= 2 or self.steps == 3:
            return self.obs(True, done=True, reason="death"), []
        return self.obs(True), []


def _drive(e, n):
    e.reset(5)
    for _ in range(n):
        e.step(Action())


def test_reset_obs_not_alive_raises():
    g = OneLife(die_at=(2,))
    g.reset = lambda seed: (g.resets.append(seed), g.obs(False))[1]
    e = R.RestartEnv(g, R.RestartConfig())
    with pytest.raises(R.RestartError, match="not alive"):
        _drive(e, 5)


def test_reset_obs_done_raises():
    g = OneLife(die_at=(2,))
    g.reset = lambda seed: (g.resets.append(seed), g.obs(True, done=True, reason="death"))[1] if len(g.resets) else (g.resets.append(seed), g.obs(True))[1]
    e = R.RestartEnv(g, R.RestartConfig())
    with pytest.raises(R.RestartError, match="done"):
        _drive(e, 5)


def test_stale_done_flag_raises_on_first_step_after_reset():
    e = R.RestartEnv(Stale(), R.RestartConfig())
    with pytest.raises(R.RestartError, match="stale game over"):
        _drive(e, 100)
    assert e.restarts == 1


def test_real_death_right_after_reset_does_not_raise():
    g = OneLife(die_at=(3, 5))       # alive False on the death step, so a legitimate spawn kill, not a stale flag
    e = R.RestartEnv(g, R.RestartConfig())
    _drive(e, 12)
    assert e.restarts == 2


def test_max_restarts_per_episode():
    g = OneLife(die_at=tuple(range(2, 400, 2)))
    e = R.RestartEnv(g, R.RestartConfig(max_restarts=3))
    with pytest.raises(R.RestartError, match="max_restarts"):
        _drive(e, 100)
    assert e.restarts == 3
    assert R.RestartConfig().max_restarts == 20


def test_dead_run_path_rs_rows_are_dead_before(tmp_path):
    class Stuck(OneLife):
        def step(self, action):
            self.steps += 1
            self.t += 1
            return self.obs(self.t < 4 or self.t > 100), []

    r, rows, arm, _ = run_episode(tmp_path, Stuck(), steps=12, wrap=lambda env: R.RestartEnv(env, R.RestartConfig(reasons=(), dead_run_steps=5)))
    assert r["restart_ranges"] == [[5, 9]] and r["restart_steps"] == 5
    assert all(x["a"] == 0 for x in rows if x["rs"]) and [x["rs"] for x in rows[:10]].count(1) == 5


def test_enabled_false_means_off_and_unknown_keys_rejected():
    assert R.config_from_spec({"restart": {"enabled": False, "reasons": ["death"]}}) is None
    assert R.config_from_spec({"restart": {"enabled": True}}) == R.RestartConfig()
    with pytest.raises(R.RestartError, match="unknown"):
        R.config_from_spec({"restart": {"reason": ["death"]}})
    with pytest.raises(R.RestartError):
        R.config_from_spec({"restart": "yes please"})


def test_reset_step_carries_respawn_event_and_moves_credit_events():
    g = OneLife(die_at=(2,))
    orig = g.reset
    hit = {"type": "hit", "source": "self", "target": "7", "amount": None, "tick": 0, "detail": {}}
    g.reset = lambda seed: {**orig(seed), "events": [hit]} if g.resets else orig(seed)
    e = R.RestartEnv(g, R.RestartConfig())
    e.reset(5)
    e.step(Action())
    e.step(Action())
    o, ev = e.step(Action())
    assert ev == [] and [x["type"] for x in o["events"]] == ["respawn"] and o["events"][0]["detail"]["synthetic"]
    assert o["restart_obs_events"] == [hit]
    g2 = OneLife(die_at=(2,))
    orig2 = g2.reset
    rs = {"type": "round_start", "source": None, "target": None, "amount": None, "tick": 0, "detail": {}}
    g2.reset = lambda seed: {**orig2(seed), "events": [rs]} if g2.resets else orig2(seed)
    e2 = R.RestartEnv(g2, R.RestartConfig())
    e2.reset(5)
    e2.step(Action())
    e2.step(Action())
    o, _ = e2.step(Action())
    assert o["events"] == [rs] and o["restart_obs_events"] == []
