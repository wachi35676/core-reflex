"""Tests of the supplementary random arm (added after the rules, 2026-11-26). No game process."""
import pytest

from core_reflex import arms as core_arms
from core_reflex import run as core_run
from core_reflex.config_games import param_hash_dust
from core_reflex.config_v3 import param_hash_v3
from core_reflex.random_arm import RandomArm
from test_core_reflex import CAPS, mk_obs


def test_make_arm_random_for_every_game_and_no_version_suffix():
    for g in ("open_quartz", "dust_corridor", "cube_2_sauerbraten"):
        a = core_arms.make_arm("random", 4704209, g)
        assert isinstance(a, RandomArm) and a.name == "random" and a.launch_seed == 4704209
        assert a.supplementary == "added after the rule, 2026-11-26"


def test_actions_are_deterministic_per_episode_seed_and_differ_between_seeds():
    def run(seed):
        a = core_arms.make_arm("random")
        a.bind(None, CAPS)
        a.reset(seed)
        return [repr(a.step(mk_obs())) for _ in range(40)]
    assert run(7) == run(7)
    assert run(7) != run(8)


def test_random_arm_fires_and_moves_and_counts_steps():
    a = core_arms.make_arm("random")
    a.bind(None, CAPS)
    a.reset(3)
    acts = [a.step(mk_obs()) for _ in range(300)]
    assert any(x.fire for x in acts) and any(not x.fire for x in acts)
    assert len({x.move for x in acts}) > 2
    assert a.counters["steps"] == 300 and a.info["owner"] == "random"
    a.dead_step()          # no error, no state


def test_reset_restarts_the_stream():
    a = core_arms.make_arm("random")
    a.bind(None, CAPS)
    a.reset(5)
    first = [repr(a.step(mk_obs())) for _ in range(10)]
    a.reset(5)
    assert first == [repr(a.step(mk_obs())) for _ in range(10)]


def test_runner_needs_the_supplementary_flag(monkeypatch):
    monkeypatch.setenv("CORE_TEST_RUN", "games-dust_corridor")
    with pytest.raises(SystemExit, match="supplementary"):
        core_run.main(["--arm", "random", "--game", "dust_corridor", "--groups", "470420", "--root", "D:\nonexistent-x"])


def test_guard_lets_random_run_under_each_game_token():
    import os
    os.environ["CORE_TEST_RUN"] = "v3"
    try:
        core_run.guard_groups("470210,470211", "", "", "open_quartz")
    finally:
        del os.environ["CORE_TEST_RUN"]
    os.environ["CORE_TEST_RUN"] = "games-dust_corridor"
    try:
        core_run.guard_groups("470420,470421", "", "", "dust_corridor")
    finally:
        del os.environ["CORE_TEST_RUN"]


def test_frozen_parameter_hashes_unchanged():
    assert param_hash_v3().startswith("bfc4cf9d") and param_hash_dust().startswith("bb1dc3ff")


def test_summarize_adds_pairs_for_random(tmp_path):
    from core_reflex import summarize as S
    src = open(S.__file__, encoding="utf-8").read()
    assert '"random" in data' in src and "(A, \"random\")" in src
