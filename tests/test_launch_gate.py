"""The shared launch gate, per game version (H481, H482): peaks, margins, CPU, guard, settle time, stale slots, slowdown cap."""
import json
import os
import time

import pytest

from core_reflex import launch_gate as g

Q = dict(limit_s=0, poll_s=0, cpu_window_s=0)


@pytest.fixture
def gate(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "GATE_DIR", tmp_path)
    monkeypatch.setattr(g, "_held", None)
    monkeypatch.setattr(g.atexit, "register", lambda f: None)
    return tmp_path


def _slot(d, pid, created, at, game="other", **kw):
    (d / f"slot-{pid}-{created}.json").write_text(json.dumps({"pid": pid, "created": created, "at": at, "game": game, **kw}))


def test_default_peak_4_until_measured(gate, monkeypatch):
    monkeypatch.setattr(g, "memory_gib", lambda: (8.5, 7.5))       # needs 4+3 physical, 4+4 commit
    r = g.acquire(lambda m: None, game="x", **Q)
    assert r["peak_gib"] == 4.0 and "default" in r["peak_source"]
    assert g.acquire(lambda m: None, game="x", **Q)["reused"] is True
    g.release()
    monkeypatch.setattr(g, "memory_gib", lambda: (8.5, 6.9))
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", **Q)


def test_measured_peak_and_config_hash(gate, monkeypatch):
    g.record_peak("x", 1.5, 120.0, "abcd" * 16)
    monkeypatch.setattr(g, "memory_gib", lambda: (5.6, 4.6))
    assert g.acquire(lambda m: None, game="x", config_hash="abcd" * 16, **Q)["peak_gib"] == 1.5
    g.release()
    assert g.game_peak_gib("x", "ffff" * 16)[0] == 4.0               # config changed: the peak is void


def test_no_fixed_cap_but_settle(gate, monkeypatch):
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    for i in range(5):
        _slot(gate, 100 + i, i, at=0.0)
    assert g.acquire(lambda m: None, game="x", **Q)["others_held"] == 5
    g.release()
    _slot(gate, 200, 9, at=time.time())                             # granted just now, default peak 4: reserved, 4+3+4 <= 30 still grants
    assert g.acquire(lambda m: None, game="x", **Q)["reserved_recent_gib"] == 4.0
    g.release()
    _slot(gate, 201, 10, at=time.time(), peak_gib=25.0)              # 4+3+4+25 > 30: refused until its memory shows or 90 s pass
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", **Q)


def test_no_queue_a_fitting_launch_goes_past_a_waiter(gate, monkeypatch):
    """Gate 2.5: an earlier waiter, even one that cannot fit, never blocks a launch that fits."""
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    g.record_peak("big", 50.0, None, None)                          # cannot fit in 30 GiB
    (gate / "wait-7-7.json").write_text(json.dumps({"pid": 7, "created": 7, "game": "big", "since": 1.0}))
    assert g.acquire(lambda m: None, game="x", **Q)["others_held"] == 0
    g.release()
    (gate / "wait-7-7.json").write_text(json.dumps({"pid": 7, "created": 7, "game": "y", "since": 1.0}))   # one that fits does not block either
    assert g.acquire(lambda m: None, game="x", **Q)["others_held"] == 0
    g.release()


def test_lifted_cap_is_not_applied_or_reset(gate, monkeypatch):
    g.record_peak("x", 1.0, 100.0, None)
    led = g.load_ledger(); led["x"].update(max_concurrent=1, max_concurrent_lifted={"why": "lockstep"}); g.save_ledger(led)
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    _slot(gate, 1, 1, at=0.0, game="x")
    _slot(gate, 2, 2, at=0.0, game="y")
    assert g.acquire(lambda m: None, game="x", **Q)["others_held"] == 2
    g.release()
    assert g.report_speed("x", 100, 10.0, lambda m: None).get("slow") is None
    assert g.load_ledger()["x"]["max_concurrent"] == 1 and "slowdowns" not in g.load_ledger()["x"]


def test_cpu_refusal(gate, monkeypatch):
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    monkeypatch.setattr(g, "cpu_load", lambda w: 0.9)
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", limit_s=0, poll_s=0, cpu_window_s=1)


def test_stale_slot_removed(gate, monkeypatch):
    monkeypatch.setattr(g, "memory_gib", lambda: (20.0, 9.0))
    _slot(gate, os.getpid(), 12345, at=0.0)                        # live pid, wrong creation time: pid reuse, stale
    r = g.acquire(lambda m: None, game="x", **Q)
    assert r["others_held"] == 0 and not (gate / f"slot-{os.getpid()}-12345.json").exists()
    g.release()


def test_exclusive(gate, monkeypatch):
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    _slot(gate, 1, 1, at=0.0)
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", exclusive=True, **Q)
    (gate / "slot-1-1.json").unlink()
    _slot(gate, 2, 2, at=0.0, exclusive=True)
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", **Q)


def test_slowdown_lowers_max_concurrent(gate, monkeypatch):
    g.record_peak("x", 1.0, 100.0, None)
    monkeypatch.setattr(g, "_live", lambda rec: True)
    _slot(gate, 1, 1, at=0.0, game="x")
    _slot(gate, 2, 2, at=0.0, game="y")
    _slot(gate, 3, 3, at=0.0, game="z")
    r = g.report_speed("x", 600, 10.0, lambda m: None)              # 60 steps/s against solo 100, 3 running
    assert r["slow"] and g.load_ledger()["x"]["max_concurrent"] == 2
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    monkeypatch.setattr(g, "cpu_load", lambda w: 0.75)
    with pytest.raises(SystemExit):                                 # 3 run, x caps at 2: nothing more joins under load (gate 2.13)
        g.acquire(lambda m: None, game="w", limit_s=0, poll_s=0, cpu_window_s=1)
    assert g.report_speed("x", 900, 10.0, lambda m: None).get("slow") is None


def test_cap_never_blocks_the_pool_at_low_load(gate, monkeypatch):
    """Gate 2.13 (H505): a live game's cap of 1 no longer stops another game while total CPU load is under 70 percent, and a capped
    game's own launch beside others follows the same rule."""
    g.record_peak("rt", 1.0, 7.4, None)
    led = g.load_ledger(); led["rt"]["max_concurrent"] = 1; g.save_ledger(led)
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    _slot(gate, 1, 1, at=0.0, game="rt")
    monkeypatch.setattr(g, "cpu_load", lambda w: 0.20)
    assert g.acquire(lambda m: None, game="w", limit_s=0, poll_s=0, cpu_window_s=1)["others_held"] == 1
    g.release()
    monkeypatch.setattr(g, "cpu_load", lambda w: 0.72)
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="w", limit_s=0, poll_s=0, cpu_window_s=1)
    (gate / "slot-1-1.json").unlink()
    _slot(gate, 2, 2, at=0.0, game="w")
    with pytest.raises(SystemExit):                                 # its own launch beside others, under load: waits
        g.acquire(lambda m: None, game="rt", limit_s=0, poll_s=0, cpu_window_s=1)
    monkeypatch.setattr(g, "cpu_load", lambda w: 0.30)
    assert g.acquire(lambda m: None, game="rt", limit_s=0, poll_s=0, cpu_window_s=1)["others_held"] == 1
    g.release()


def test_guard(gate, monkeypatch):
    g.record_peak("x", 0.0, None, None)
    monkeypatch.setattr(g, "memory_gib", lambda: (3.9, 10.0))
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", **Q)


def test_gate_config_hash_every_game():
    from core_reflex import games as G
    from core_reflex.run import gate_config_hash
    for game in G.GAMES:
        assert len(gate_config_hash(game)) == 64


def test_pending_exclusive_blocks_ordinary_grants(gate, monkeypatch):
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    me = os.getpid()
    (gate / "pending-1-1.json").write_text(json.dumps({"pid": me, "created": g._creation_time(me)}))
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", **Q)
    (gate / "pending-1-1.json").unlink()
    assert g.acquire(lambda m: None, game="x", **Q)["others_held"] == 0
    g.release()


def test_shared_gate_loads_one_module():
    from core_reflex.run import shared_gate
    m = shared_gate()
    assert m is shared_gate() and m.GATE_VERSION.startswith("gate-2")


def test_low_priority_only_breaks_ties(gate, monkeypatch):
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    (gate / "wait-7-7.json").write_text(json.dumps({"pid": 7, "created": 7, "game": "y", "since": 1.0, "prio": 1}))
    assert g.acquire(lambda m: None, game="x", **Q)["others_held"] == 0         # a normal acquire goes before an older low priority waiter
    g.release()
    monkeypatch.setenv("CORE_GATE_PRIORITY", "low")
    (gate / "wait-8-8.json").write_text(json.dumps({"pid": 8, "created": 8, "game": "z", "since": 2.0}))
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", **Q)                                  # a low one yields to a normal waiter that fits now
    g.record_peak("z", 50.0, None, None)                                          # that normal waiter cannot fit
    assert g.acquire(lambda m: None, game="x", **Q)["others_held"] == 0         # so the low one goes at once
    g.release()


def test_observed_peak_rules(gate):
    """Gate 2.6: an observed peak needs two full slots, never comes from a WSL tree, takes the max x1.25 + 0.25, capped at the default."""
    o = gate / "observed"
    o.mkdir()
    f = o / "x.jsonl"
    row = lambda slot, pk, held, final=True, wsl=False: json.dumps({"slot": slot, "peak_gib": pk, "held_s": held, "final": final, "wsl": wsl})
    f.write_text(row("a", 1.0, 600) + "\n")
    assert g.game_peak_gib("x")[0] == g.DEFAULT_PEAK_GIB                      # one full slot only
    f.write_text(row("a", 1.0, 600) + "\n" + row("b", 1.2, 100) + "\n")
    assert g.game_peak_gib("x")[0] == g.DEFAULT_PEAK_GIB                      # second slot too short
    f.write_text(row("a", 1.0, 600) + "\n" + row("b", 1.2, 900) + "\n" + row("c", 1.6, 30, final=False) + "\n")
    pk, src = g.game_peak_gib("x")
    assert pk == 2.25 and src.startswith("observed")                           # max 1.6 x 1.25 + 0.25, an unfinished reading counts
    f.write_text(row("a", 1.0, 600) + "\n" + row("b", 1.2, 900, wsl=True) + "\n")
    assert g.game_peak_gib("x")[0] == g.DEFAULT_PEAK_GIB                      # a WSL tree undercounts: never used
    f.write_text(row("a", 5.0, 600) + "\n" + row("b", 1.2, 900) + "\n")
    assert g.game_peak_gib("x")[0] == g.DEFAULT_PEAK_GIB                      # capped at the default
    g.record_peak("x", 0.5, None, None)
    assert g.game_peak_gib("x")[0] == 0.5                                       # an exclusive measurement wins


def test_positive_limit_waits_instead_of_stopping(gate, monkeypatch):
    """Gate 2.7: a frozen run.py's limit_s=1800 no longer stops a unit, it waits. CORE_GATE_LIMIT_S restores a limit."""
    monkeypatch.setattr(g, "_live", lambda rec: True)
    mem = iter([(1.0, 1.0)] * 3 + [(40.0, 30.0)] * 50)
    monkeypatch.setattr(g, "memory_gib", lambda: next(mem))
    t = iter([0.0, 5000.0, 9000.0, 9001.0] + [9002.0] * 50)
    monkeypatch.setattr(g.time, "time", lambda: next(t))
    monkeypatch.setattr(g.time, "sleep", lambda s: None)
    assert g.acquire(lambda m: None, game="x", limit_s=1800, poll_s=0, cpu_window_s=0)["game"] == "x"
    g.release()


def test_cpu_reserved_for_recent_grants(gate, monkeypatch):
    """Gate 2.8: a grant of the last SETTLE_S seconds counts its CPU share on top of the measured load, so a burst cannot overshoot."""
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    monkeypatch.setattr(g, "cpu_load", lambda w: 0.70)
    now = time.time()
    _slot(gate, 1, 1, at=now, game="y", peak_gib=0.1, cpu_share=0.20)        # granted just now, 70 % + 20 % >= 85 %
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", limit_s=0, poll_s=0, cpu_window_s=1)
    (gate / "slot-1-1.json").unlink()
    _slot(gate, 1, 1, at=now - 1000, game="y", peak_gib=0.1, cpu_share=0.20)  # an old grant already shows in the load
    assert g.acquire(lambda m: None, game="x", limit_s=0, poll_s=0, cpu_window_s=1)["cpu_share"] == g.DEFAULT_CPU_SHARE
    g.release()


def test_smoke_flag_skips_cpu_not_memory(gate, monkeypatch):
    """Gate 2.9 (H494): CORE_GATE_SMOKE=1 launches past a full CPU, but never past the memory check."""
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "cpu_load", lambda w: 0.99)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", limit_s=0, poll_s=0, cpu_window_s=1)
    monkeypatch.setenv("CORE_GATE_SMOKE", "1")
    assert g.acquire(lambda m: None, game="x", limit_s=0, poll_s=0, cpu_window_s=1)["smoke_cpu_skip"] is True
    g.release()
    monkeypatch.setattr(g, "memory_gib", lambda: (2.0, 2.0))
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", limit_s=0, poll_s=0, cpu_window_s=1)


def test_low_priority_smoke_not_blocked_by_cpu_bound_waiter(gate, monkeypatch):
    """Gate 2.10: a low priority smoke yields only to a normal waiter whose CPU check would also pass (adapter engineer, 15:00)."""
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "cpu_load", lambda w: 0.99)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 30.0))
    monkeypatch.setenv("CORE_GATE_PRIORITY", "low")
    monkeypatch.setenv("CORE_GATE_SMOKE", "1")
    (gate / "wait-8-8.json").write_text(json.dumps({"pid": 8, "created": 8, "game": "z", "since": 1.0, "prio": 0}))
    assert g.acquire(lambda m: None, game="x", limit_s=0, poll_s=0, cpu_window_s=1)["smoke_cpu_skip"] is True
    g.release()


def test_smoke_unmeasured_peak_is_small(gate, monkeypatch):
    """Gate 2.11 (H495): an unmeasured smoke counts 1.5 GiB, in its own check and in its grant record; a measured peak still wins."""
    monkeypatch.setattr(g, "_live", lambda rec: True)
    monkeypatch.setattr(g, "memory_gib", lambda: (40.0, 5.0))           # 5 GiB free: 4 + 3 would refuse, 1.5 + 3 fits
    with pytest.raises(SystemExit):
        g.acquire(lambda m: None, game="x", **Q)
    monkeypatch.setenv("CORE_GATE_SMOKE", "1")
    r = g.acquire(lambda m: None, game="x", **Q)
    assert r["peak_gib"] == g.SMOKE_DEFAULT_PEAK_GIB and r["peak_source"].startswith("smoke default")
    g.release()
    g.record_peak("x", 3.0, None, None)
    assert g.game_peak_gib("x")[0] == 3.0
