"""Shared launch gate for CORE game processes, version GATE_VERSION (H481 and the student's per game memory decision, H482, 2026-11-26).

Every CORE driver that starts a game process takes a slot here first and holds it until the driver process exits. The gate lives at ONE
absolute folder outside every worktree (env CORE_GATE_DIR, default D:/fps-slr/core-gate), so the workers of every game worktree share it.

Rules (H482, the student's words: "switch to the per game memory check so we can run multiple games together instead of just 2 or 3, even if
a lot of RAM is free"):
* each game has a measured peak memory in the GAME-MEMORY ledger (<gate>/game-memory.json): the largest drop of free physical memory over a
  full development episode run ALONE (its Windows processes, the WSL VM growth, Xvfb and helpers, all inside that drop). A game with no
  measured peak uses DEFAULT_PEAK_GIB (4) until measured. A peak is void when the game's config hash changes;
* a slot is granted only if free physical >= peak + 3 GiB AND free virtual (commit headroom) >= peak + 4 GiB AND the total CPU load over the
  last 30 s is below 85 percent;
* no fixed cap on how many games run at once. A game whose speed fell more than 30 percent under its solo rate while others ran gets a
  max_concurrent in the ledger, and is then launched only while at most max_concurrent games (itself included) run, and nothing joins it
  beyond that. A lockstep game whose cap was lifted under H489 (ledger key max_concurrent_lifted, with the evidence) is exempt: the cap
  is not applied and the guard does not set it again (gate 2.4). Gate 2.13 (H505, 2026-12-01): a cap is never a hard block on other
  games. A grant that would put more games beside a capped game than its cap (the requester's own cap, or the cap of a live game) goes
  only while the total CPU load is under CAP_CPU_MAX (70 percent), so a capped game is protected under load but never stops the pool
  while the machine is lightly used (on 2026-12-01 one real time game with cap 1 held every other game for nine hours at 14 percent CPU);
* guard: below 3 GiB free physical or 4 GiB commit, new launches pause (acquire waits). A running unit is never killed for memory;
* a game granted in the last SETTLE_S seconds may not show its memory yet, so its peak is added to the need of the next grant (gate 2.2,
  this replaced a flat settle wait that let one worker starve when others kept being granted). Gate 2.5 (student, about 13:00): there is
  no queue. Any launch that fits goes at once, even while an earlier, larger request still waits. CORE_GATE_PRIORITY=low only breaks a
  tie, yielding to a normal waiter that itself fits now. Gate 2.9 (student, about 14:30, H494): CORE_GATE_SMOKE=1, for adapter
  connection smokes only, skips both CPU checks. The memory checks stay;
* a slot file names its holder by pid AND process creation time. A slot whose holder is gone, or whose pid now belongs to another process,
  is stale and is removed;
* the check and the grant happen under one mutex (an O_EXCL lock file), so two workers never both read enough memory and launch together.

Nothing here touches a game, a seed or an arm, so it cannot change any measured number (only when a unit runs and beside what).
"""
from __future__ import annotations

import atexit
import ctypes
import json
import os
import socket
import time
from pathlib import Path
from typing import Callable

GATE_VERSION = "gate-2.13-per-game-2026-12-01"
GIB = 1024 ** 3
GATE_DIR = Path(os.environ.get("CORE_GATE_DIR", r"D:\fps-slr\core-gate"))
DEFAULT_PEAK_GIB = 4.0
SMOKE_DEFAULT_PEAK_GIB = 1.5   # an unmeasured connection smoke (CORE_GATE_SMOKE=1, three short episodes), gate 2.11, H495
PHYS_MARGIN_GIB = 3.0
VIRT_MARGIN_GIB = 4.0
GUARD_PHYS_GIB = 3.0
GUARD_VIRT_GIB = 4.0
CPU_MAX = 0.85
CAP_CPU_MAX = 0.70   # gate 2.13 (H505): a grant beyond a slowdown cap goes only while total CPU load is under this
CPU_WINDOW_S = 30.0
SLOW_FRAC = 0.30
SETTLE_S = 90.0
LOCK_STALE_S = 120.0

_held: Path | None = None
_held_game: str | None = None


# ---------------------------------------------------------------- machine readings (Windows)

def _creation_time(pid: int) -> int | None:
    """Windows process creation time (FILETIME as an int), None when the pid is not running."""
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, int(pid))         # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    try:
        code = ctypes.c_ulong()
        k.GetExitCodeProcess(h, ctypes.byref(code))
        if code.value != 259:                           # STILL_ACTIVE
            return None
        c, e, kt, ut = (ctypes.c_ulonglong() for _ in range(4))
        if not k.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(kt), ctypes.byref(ut)):
            return None
        return int(c.value)
    finally:
        k.CloseHandle(h)


class _MemStatus(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def memory_gib() -> tuple[float, float]:
    """(free virtual, free physical) in GiB. Free virtual is the commit headroom (as Win32_OperatingSystem FreeVirtualMemory), free physical is
    available physical memory."""
    m = _MemStatus()
    m.dwLength = ctypes.sizeof(_MemStatus)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPageFile / GIB, m.ullAvailPhys / GIB


def _system_times() -> tuple[int, int]:
    idle, kern, user = (ctypes.c_ulonglong() for _ in range(3))
    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kern), ctypes.byref(user))
    return int(idle.value), int(kern.value) + int(user.value)      # kernel time includes idle time


def cpu_load(window_s: float = CPU_WINDOW_S) -> float:
    """Total CPU load (0..1, all logical CPUs) over the next window_s seconds."""
    i0, t0 = _system_times()
    time.sleep(window_s)
    i1, t1 = _system_times()
    dt = t1 - t0
    return 0.0 if dt <= 0 else max(0.0, min(1.0, 1.0 - (i1 - i0) / dt))


# ---------------------------------------------------------------- the GAME-MEMORY ledger

def ledger_path() -> Path:
    return GATE_DIR / "game-memory.json"


def load_ledger() -> dict:
    try:
        return json.loads(ledger_path().read_text())
    except (OSError, ValueError):
        return {}


def save_ledger(led: dict) -> None:
    GATE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = ledger_path().with_suffix(".tmp")
    tmp.write_text(json.dumps(led, indent=1, sort_keys=True))
    os.replace(tmp, ledger_path())


def game_peak_gib(game: str, config_hash: str | None = None) -> tuple[float, str]:
    """(peak GiB, source). The measured peak when the ledger has one for this config hash, else DEFAULT_PEAK_GIB."""
    e = load_ledger().get(game) or {}
    pk = e.get("peak_gib")
    if pk is None:
        obs = observed_peak_gib(game)
        if obs is not None:
            return obs
        return DEFAULT_PEAK_GIB, "default (not measured)"
    if config_hash and e.get("config_hash") and e["config_hash"] != config_hash:
        return DEFAULT_PEAK_GIB, f"default (measured peak void: config {e['config_hash'][:8]} is not {config_hash[:8]})"
    return float(pk), f"measured {e.get('measured_at', '?')}"


OBS_MIN_SLOTS = 2          # finished slots needed before an observed peak is used
OBS_MIN_HELD_S = 120.0     # each held at least this long (a real run, not a smoke that died); 300 until gate 2.12 excluded fast games
OBS_FACTOR, OBS_PAD_GIB = 1.25, 0.25


def observed_peak_gib(game: str) -> tuple[float, str] | None:
    """Gate 2.6 (H491): the peak seen by drivers/gate_peak_watch.py, the largest private bytes sum over a holder's Windows process tree,
    used only when there is no exclusive measurement. Only Windows native trees count (a tree with wsl.exe undercounts, its memory sits in
    the WSL VM, so such a game keeps the default). Needs OBS_MIN_SLOTS finished slots held OBS_MIN_HELD_S or longer. Uses the largest
    reading seen at all (finished or not) times OBS_FACTOR plus OBS_PAD_GIB, never above DEFAULT_PEAK_GIB. A reading that rises raises it
    at once."""
    f = GATE_DIR / "observed" / f"{game}.jsonl"
    try:
        rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    except (OSError, ValueError):
        return None
    if not rows or any(r.get("wsl") for r in rows):
        return None
    full = {r.get("slot") for r in rows if r.get("final") and float(r.get("held_s") or 0) >= OBS_MIN_HELD_S}
    if len(full) < OBS_MIN_SLOTS:
        return None
    top = max(float(r.get("peak_gib") or 0) for r in rows)
    pk = min(DEFAULT_PEAK_GIB, round(top * OBS_FACTOR + OBS_PAD_GIB, 3))
    return pk, f"observed {top:.2f} GiB max over {len(full)} full slots (x{OBS_FACTOR} + {OBS_PAD_GIB})"


DEFAULT_CPU_SHARE = 0.10   # share of all CPUs a unit is assumed to take until observed (gate 2.8, H493)


def observed_cpu_share(game: str) -> float:
    """Gate 2.8 (H493): the largest mean CPU share of the machine seen for one slot of this game by drivers/gate_peak_watch.py (slots held
    60 s or longer). A tree that reaches into WSL undercounts, so such a game keeps DEFAULT_CPU_SHARE, as does a game never observed."""
    f = GATE_DIR / "observed" / f"{game}.jsonl"
    try:
        rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    except (OSError, ValueError):
        return DEFAULT_CPU_SHARE
    rows = [r for r in rows if float(r.get("held_s") or 0) >= 60 and r.get("cpu_share") is not None]
    if not rows or any(r.get("wsl") for r in rows):
        return DEFAULT_CPU_SHARE
    return round(max(float(r["cpu_share"]) for r in rows), 4)


def record_peak(game: str, peak_gib: float, solo_sps: float | None, config_hash: str | None, note: str = "") -> None:
    """Written only by drivers/measure_game_memory.py (a full development episode run alone)."""
    with _Mutex():
        led = load_ledger()
        e = led.get(game) or {}
        e.update(peak_gib=round(float(peak_gib), 3), solo_sps=None if solo_sps is None else round(float(solo_sps), 2),
                 config_hash=config_hash, measured_at=time.strftime("%F %T"), note=note, gate_version=GATE_VERSION)
        led[game] = e
        save_ledger(led)


def report_speed(game: str, steps: int, wall_s: float, log: Callable[[str], None] = print) -> dict | None:
    """Called after each episode. Appends to <gate>/speed.jsonl. When others ran beside this unit and its steps per second fell more than
    SLOW_FRAC under the game's solo rate, lowers the game's max_concurrent in the ledger (never raises it) and says so."""
    if not wall_s or wall_s <= 0 or not steps:
        return None
    sps = steps / wall_s
    live = [r for _, r in _slots() if _live(r)]
    conc = max(1, len(live))
    rec = {"at": time.strftime("%F %T"), "game": game, "sps": round(sps, 2), "concurrent": conc, "pid": os.getpid(),
           "others": sorted({r.get("game", "?") for r in live if r.get("pid") != os.getpid()})}
    with _Mutex():
        led = load_ledger()
        e = led.get(game) or {}
        solo = e.get("solo_sps")
        rec["solo_sps"] = solo
        if solo and conc > 1 and sps < (1.0 - SLOW_FRAC) * float(solo) and not e.get("max_concurrent_lifted"):
            new = max(1, min(int(e.get("max_concurrent") or 99), conc - 1))
            if new != e.get("max_concurrent"):
                e["max_concurrent"] = new
                e.setdefault("slowdowns", []).append({**rec, "set_max_concurrent": new})
                led[game] = e
                save_ledger(led)
                log(f"gate: {game} ran at {sps:.1f} steps/s beside {conc - 1} other games, more than {SLOW_FRAC:.0%} under its solo "
                    f"{solo} steps/s: max_concurrent {new}")
            rec["slow"] = True
        with open(GATE_DIR / "speed.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
    return rec


# ---------------------------------------------------------------- slots

def _slots() -> list[tuple[Path, dict]]:
    out = []
    for p in sorted(GATE_DIR.glob("slot-*.json")):
        try:
            out.append((p, json.loads(p.read_text())))
        except (OSError, ValueError):
            continue
    return out


def _live(rec: dict) -> bool:
    ct = _creation_time(int(rec.get("pid", 0)))
    return ct is not None and ct == rec.get("created")


class _Mutex:
    def __init__(self):
        self.path = GATE_DIR / "gate.lock"

    def __enter__(self):
        GATE_DIR.mkdir(parents=True, exist_ok=True)
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, str(os.getpid()).encode())
                os.close(fd)
                return self
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime > LOCK_STALE_S:
                        self.path.unlink()
                        continue
                except OSError:
                    pass
                time.sleep(0.5)

    def __exit__(self, *exc):
        try:
            self.path.unlink()
        except OSError:
            pass


def status() -> dict:
    """What the gate sees now (for a watch command or a resume note). Read only, takes no slot, no CPU window."""
    GATE_DIR.mkdir(parents=True, exist_ok=True)
    v, p = memory_gib()
    live = [r for _, r in _slots() if _live(r)]
    return {"gate_version": GATE_VERSION, "held": len(live), "holders": live, "free_virtual_gib": round(v, 2),
            "free_physical_gib": round(p, 2), "ledger": load_ledger()}


def _pending_exclusive() -> list[tuple[Path, dict]]:
    """Live waiting memory measurements (pending-*.json). While one waits, no ordinary slot is granted, so the machine drains for it."""
    out = []
    for p in sorted(GATE_DIR.glob("pending-*.json")):
        try:
            rec = json.loads(p.read_text())
        except (OSError, ValueError):
            continue
        if _live(rec):
            out.append((p, rec))
        else:
            try:
                p.unlink()
            except OSError:
                pass
    return out


def _waiters() -> list[dict]:
    """Live waiting ordinary acquires (wait-*.json), normal priority first, then oldest. Used only for the low priority tie break (gate 2.5, no queue)."""
    out = []
    for f in GATE_DIR.glob("wait-*.json"):
        try:
            rec = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        if _live(rec):
            out.append(rec)
        else:
            try:
                f.unlink()
            except OSError:
                pass
    return sorted(out, key=lambda r: (int(r.get("prio", 0)), float(r.get("since", 0)), int(r.get("pid", 0))))   # normal before low (CORE_GATE_PRIORITY=low), then first come


def _cap(e: dict | None) -> int:
    """A game's slowdown cap. A cap lifted under H489 (lockstep game, rows identical alone and under load, ledger key
    max_concurrent_lifted) is not applied, and report_speed does not set it again (gate 2.4)."""
    e = e or {}
    if e.get("max_concurrent_lifted"):
        return 0
    return int(e.get("max_concurrent") or 0)


def _refusal(game: str, peak: float, live: list[dict], newest: float, exclusive: bool, v: float, p: float,
             pending: int = 0, recent_gib: float = 0.0, older_waiter: bool = False, load: float | None = None) -> str | None:
    if exclusive and live:
        return f"exclusive measurement needs the machine alone, {len(live)} games run"
    if any(r.get("exclusive") for r in live):
        return "a game memory measurement holds the machine alone"
    if pending and not exclusive:
        return "a game memory measurement is waiting for the machine to drain"
    led = load_ledger()
    capped = [(c, n) for c, n in [(_cap(led.get(game)), game)] + [(_cap(led.get(r.get("game"))), r.get("game")) for r in live] if c > 0]
    over = [(c, n) for c, n in capped if len(live) + 1 > c]
    if over and (load is None or load >= CAP_CPU_MAX):      # gate 2.13: a cap binds only under load, never a hard block
        c, n = min(over)
        lt = "unknown" if load is None else f"{load:.0%}"
        return (f"max_concurrent {c} of {n} (slowdown ledger) with {len(live)} games running, CPU load {lt} not under "
                f"{CAP_CPU_MAX:.0%}")
    if older_waiter:
        return "tie break: a normal priority waiter that fits now goes first (low priority)"
    if p < GUARD_PHYS_GIB or v < GUARD_VIRT_GIB:
        return f"guard: physical {p:.2f} GiB or commit {v:.2f} GiB under {GUARD_PHYS_GIB}/{GUARD_VIRT_GIB}, new launches paused"
    need_p, need_v = peak + PHYS_MARGIN_GIB + recent_gib, peak + VIRT_MARGIN_GIB + recent_gib
    if p < need_p or v < need_v:
        return (f"memory: physical {p:.2f} GiB (needs {need_p:.2f}), commit {v:.2f} GiB (needs {need_v:.2f}), "
                f"{game} peak {peak:.2f}, not yet visible peaks of grants in the last {SETTLE_S:.0f} s {recent_gib:.2f}")
    return None


def acquire(log: Callable[[str], None] = print, game: str = "?", config_hash: str | None = None, tag: str = "",
            limit_s: float = 1800.0, poll_s: float = 30.0, exclusive: bool = False, cpu_window_s: float = CPU_WINDOW_S) -> dict:
    """Take a slot for this process (idempotent: a process that holds one keeps it). Waits at most limit_s, then raises SystemExit so a
    detached driver stops cleanly. exclusive=True (memory measurement only) needs the machine free of other CORE games and keeps it so."""
    global _held, _held_game
    GATE_DIR.mkdir(parents=True, exist_ok=True)
    if _held is not None and _held.exists():
        rec = json.loads(_held.read_text())
        v, p = memory_gib()
        return {**rec, "free_virtual_gib": round(v, 2), "free_physical_gib": round(p, 2), "reused": True}
    me = os.getpid()
    created = _creation_time(me)
    peak, src = game_peak_gib(game, config_hash)
    if os.environ.get("CORE_GATE_SMOKE") == "1" and not exclusive and src.startswith("default"):
        peak, src = SMOKE_DEFAULT_PEAK_GIB, f"smoke default {SMOKE_DEFAULT_PEAK_GIB} (H495, unmeasured; {src})"   # gate 2.11
    my_cpu = observed_cpu_share(game)
    t0 = time.time()
    last = ""
    pend = None
    waitf = None
    if not exclusive:                                   # waiter ticket: visible in the status, used only for the low priority tie break
        waitf = GATE_DIR / f"wait-{me}-{created}.json"
        waitf.write_text(json.dumps({"pid": me, "created": created, "game": game, "since": time.time(),
                                     "prio": 1 if os.environ.get("CORE_GATE_PRIORITY") == "low" else 0,
                                     "smoke": os.environ.get("CORE_GATE_SMOKE") == "1"}))
        atexit.register(lambda: waitf.exists() and waitf.unlink())
    if exclusive:                                       # announce the wait, so ordinary grants stop and the machine drains (no starvation)
        pend = GATE_DIR / f"pending-{me}-{created}.json"
        pend.write_text(json.dumps({"pid": me, "created": created, "game": game, "at_text": time.strftime("%F %T")}))
        atexit.register(lambda: pend.exists() and pend.unlink())
    while True:
        why = None
        # CPU first, outside the mutex (it takes a window of seconds), then the memory and slot check under the mutex
        load = cpu_load(cpu_window_s) if cpu_window_s > 0 else 0.0
        smoke = os.environ.get("CORE_GATE_SMOKE") == "1" and not exclusive   # H494: adapter connection smokes skip the CPU checks
        if load >= CPU_MAX and not smoke:
            why = f"CPU load {load:.0%} over the last {cpu_window_s:.0f} s (max {CPU_MAX:.0%})"
        else:
            with _Mutex():
                live, newest, recent, recent_cpu = [], 0.0, 0.0, 0.0
                for path, rec in _slots():
                    if _live(rec):
                        live.append(rec)
                        newest = max(newest, float(rec.get("at", 0)))
                        if time.time() - float(rec.get("at", 0)) < SETTLE_S:      # granted lately: its memory may not show yet, reserve it
                            recent += float(rec.get("peak_gib") or DEFAULT_PEAK_GIB)
                            recent_cpu += float(rec.get("cpu_share") if rec.get("cpu_share") is not None else DEFAULT_CPU_SHARE)
                    else:
                        try:
                            path.unlink()
                        except OSError:
                            pass
                v, p = memory_gib()
                older = False
                if not exclusive and os.environ.get("CORE_GATE_PRIORITY") == "low":
                    # gate 2.5 (student, 2026-11-26 about 13:00): no head of line blocking. A launch that fits goes at once. Low
                    # priority is only a tie break: it yields to a normal waiter that ITSELF fits right now (and so launches within
                    # one poll), never to one that is waiting for resources.
                    npend = len(_pending_exclusive())
                    for w in _waiters():
                        if int(w.get("prio", 0)) == 0 and int(w.get("pid", -1)) != me:
                            wpeak, _ = game_peak_gib(str(w.get("game", "?")), None)
                            w_cpu_ok = bool(w.get("smoke")) or cpu_window_s <= 0 or (load < CPU_MAX and load + recent_cpu < CPU_MAX)
                            if w_cpu_ok and _refusal(str(w.get("game", "?")), wpeak, live, newest, False, v, p, pending=npend,
                                                     recent_gib=recent, load=load + recent_cpu) is None:      # gate 2.10: that waiter's CPU check counts too
                                older = True
                                break
                why = _refusal(game, peak, live, newest, exclusive, v, p, pending=len(_pending_exclusive()), recent_gib=recent,
                               older_waiter=older, load=load + recent_cpu)
                if why is None and cpu_window_s > 0 and not exclusive and not smoke and load + recent_cpu >= CPU_MAX:
                    why = (f"CPU load {load:.0%} plus {recent_cpu:.0%} reserved for grants of the last {SETTLE_S:.0f} s that may not show yet "
                           f"(max {CPU_MAX:.0%})")
                if why is None:
                    if waitf is not None and waitf.exists():
                        waitf.unlink()
                    if pend is not None and pend.exists():
                        pend.unlink()
                    rec = {"pid": me, "created": created, "host": socket.gethostname(), "game": game, "tag": tag, "at": time.time(),
                           "at_text": time.strftime("%F %T"), "others_held": len(live), "others": sorted({r.get("game", "?") for r in live}),
                           "peak_gib": peak, "peak_source": src, "cpu_load": round(load, 3), "cpu_share": my_cpu, "smoke_cpu_skip": smoke, "exclusive": exclusive, "reserved_recent_gib": round(recent, 2),
                           "free_virtual_gib": round(v, 2), "free_physical_gib": round(p, 2), "gate_version": GATE_VERSION}
                    path = GATE_DIR / f"slot-{me}-{created}.json"
                    path.write_text(json.dumps(rec))
                    _held, _held_game = path, game
                    atexit.register(release)
                    log(f"gate {GATE_VERSION}: slot granted to {game} beside {len(live)} games, physical {p:.2f} GiB, commit {v:.2f} GiB, "
                        f"peak {peak:.2f} ({src}), CPU {load:.0%}")
                    return rec
        if why != last:
            log(f"gate: {game} waiting, {why}")
            last = why
        # gate 2.7: a positive limit no longer stops a unit. Frozen run.py copies pass 1800 s, and under H490's parallel load units died
        # after 30 minutes of waiting (identity proof, 13:36). They now wait until resources free. CORE_GATE_LIMIT_S restores a limit.
        # limit_s == 0 (tests, one check) still returns at once.
        eff = float(os.environ.get("CORE_GATE_LIMIT_S", "0") or 0) if limit_s > 0 else 0.0
        if (limit_s <= 0 or eff > 0) and time.time() - t0 > (eff if limit_s > 0 else limit_s):
            raise SystemExit(f"gate: no slot for {game} in {limit_s / 60:.0f} minutes ({why}); stopping")
        time.sleep(poll_s if cpu_window_s <= 0 else min(poll_s, 5.0))


def release() -> None:
    global _held, _held_game
    if _held is not None:
        try:
            _held.unlink()
        except OSError:
            pass
        _held, _held_game = None, None


if __name__ == "__main__":
    print(json.dumps(status(), indent=1))
