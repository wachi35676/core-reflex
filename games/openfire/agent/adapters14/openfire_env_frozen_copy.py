"""openfire_env.py -- Python side of the OpenFire Stage-3 lockstep bridge.

Launches one headless Godot host (`--headless --fixed-fps 60`), connects to the
blocking TCP step channel in `res://bridge/of_bridge.gd`, and exposes a Gym-style
`reset()` / `step(a)` at the Stage-1 cadence (action_repeat = 8 physics ticks at
60 Hz => 7.5 Hz control).

Action space: contract v3w, Discrete(58) -- see stage3/ACTION-SPACE.md.
ids 0..49 are the Stage-1 core (a = move*10 + turn*2 + shoot); ids 50..57 are
the v3w verbs (pitch up/down, crouch toggle, activate/use, jump, aim macro,
next_weapon, ADS toggle).  Every arm, random included, samples the full space
(PROTOCOL Addenda E item 1 and H item 1).  `ads` remains an optional auxiliary
wire bit, OR-ed with the id-57 latch.

Nothing here interprets game rules; the JSON state is the host's own
authoritative values.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]                 # thesis-env-eval
RUNTIME = ROOT / "runtime" / "openfire"
GODOT = Path(r"C:\Users\wasif\Documents\GitHub\thesis\vendor\godot"
             r"\Godot_v4.6.2-stable_win64_console.exe")

N_ACTIONS = 58
N_CORE = 50            # ids 0..49: the Stage-1 move/turn/shoot core
VERBS = {50: "pitch_up", 51: "pitch_down", 52: "crouch_toggle", 53: "use",
         54: "jump", 55: "aim_macro", 56: "next_weapon", 57: "ads_toggle"}


def free_port(lo: int | None = None, hi: int | None = None) -> int:
    """A loopback TCP port that is actually bindable right now.

    Windows reserves several 50000-51600 UDP blocks on this machine
    (`netsh int ipv4 show excludedportrange`), and a crashed host can hold a
    port, so the port is probed rather than assumed.
    """
    # Concurrent suites on this machine must not race for the same port: set
    # OPENFIRE_PORT_BASE per process so each gets a disjoint 40-port window.
    if lo is None:
        lo = int(os.environ.get("OPENFIRE_PORT_BASE", "50500"))
    if hi is None:
        hi = lo + 40
    for p in range(lo, hi):
        s = socket.socket()
        try:
            s.bind(("127.0.0.1", p))
            return p
        except OSError:
            continue
        finally:
            s.close()
    raise RuntimeError("no free bridge port in [%d,%d)" % (lo, hi))


def decode(a: int):
    """Discrete(58) -> (move, turn, shoot); see of_bridge.gd::_apply_action.

    The eight v3w verbs are STANDALONE: they command no movement and no trigger,
    except the aim macro (id 55), which holds the trigger for its own step.  A
    caller asking "did this step press fire?" must therefore use `shoots(a)`.
    """
    a = max(0, min(N_ACTIONS - 1, int(a)))
    if a >= N_CORE:
        return 0, 0, (1 if a == 55 else 0)
    return a // 10, (a % 10) // 2, a % 2


def shoots(a: int) -> bool:
    """True iff action `a` holds the trigger for its control step."""
    return decode(a)[2] == 1


def verb(a: int):
    """The v3w verb name for `a`, or None for a core id."""
    return VERBS.get(int(a))


def encode(move: int, turn: int, shoot: int) -> int:
    return move * 10 + turn * 2 + shoot


class OpenFireEnv:
    def __init__(self, *, port=50501, seed=12345, mode="tdm",
                 map_path="res://maps/arena.tscn", bots=6, skill=1.0,
                 action_repeat=8, bugs=(), log_path=None, quiet=True,
                 connect_timeout=90.0):
        self.port = int(port)
        self.seed = int(seed)
        self.mode = mode
        self.bugs = list(bugs)
        self.action_repeat = int(action_repeat)
        self._proc = None
        self._sock = None
        self._f = None
        self._log = open(log_path, "w", encoding="utf-8") if log_path else \
            (subprocess.DEVNULL if quiet else None)
        env = dict(os.environ)
        env.update({
            "OPENFIRE_PORT": str(self.port),
            "OPENFIRE_SEED": str(self.seed),
            "OPENFIRE_MODE": mode,
            "OPENFIRE_MAP": map_path,
            "OPENFIRE_BOTS": str(int(bots)),
            "OPENFIRE_SKILL": str(float(skill)),
            "OPENFIRE_ACTION_REPEAT": str(self.action_repeat),
            "OPENFIRE_BUGS": ",".join(str(b) for b in self.bugs),
        })
        self._proc = subprocess.Popen(
            [str(GODOT), "--headless", "--fixed-fps", "60",
             "--path", str(RUNTIME), "res://bridge/bridge_main.tscn"],
            cwd=str(RUNTIME), env=env,
            stdout=self._log if self._log is not None else None,
            stderr=subprocess.STDOUT)
        self._connect(connect_timeout)
        self.last = None

    # ------------------------------------------------------------------ wire
    def _connect(self, timeout: float) -> None:
        t0 = time.time()
        while time.time() - t0 < timeout:
            if self._proc.poll() is not None:
                raise RuntimeError(f"godot exited rc={self._proc.returncode} "
                                   f"before accepting a connection")
            try:
                s = socket.create_connection(("127.0.0.1", self.port), 1.0)
                s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                s.settimeout(None)          # lockstep: block until the host steps
                self._sock = s
                self._f = s.makefile("rwb")
                return
            except OSError:
                time.sleep(0.05)
        raise TimeoutError(f"no bridge on 127.0.0.1:{self.port}")

    def _recv(self) -> dict:
        line = self._f.readline()
        if not line:
            raise ConnectionError("bridge closed")
        return json.loads(line)

    def _send(self, obj: dict) -> None:
        self._f.write((json.dumps(obj) + "\n").encode())
        self._f.flush()

    # ------------------------------------------------------------------ api
    def reset(self, seed: int | None = None) -> dict:
        """First call just reads the boot state; later calls rebuild the world."""
        if self.last is None:
            self.last = self._recv()
            return self.last
        self._send({"cmd": "reset", "seed": int(self.seed if seed is None else seed)})
        self.last = self._recv()
        return self.last

    def step(self, a: int, ads: bool = False) -> dict:
        self._send({"cmd": "step", "a": int(a), "ads": bool(ads)})
        self.last = self._recv()
        return self.last

    def close(self) -> None:
        try:
            if self._f:
                self._send({"cmd": "close"})
        except Exception:
            pass
        for c in (self._f, self._sock):
            try:
                c.close()
            except Exception:
                pass
        if self._proc and self._proc.poll() is None:
            try:
                self._proc.wait(timeout=8)
            except Exception:
                # Godot's console launcher spawns the real process as a child, so
                # a plain kill() would orphan it.  Kill the tree.
                try:
                    subprocess.run(["taskkill", "/T", "/F", "/PID",
                                    str(self._proc.pid)],
                                   capture_output=True)
                except Exception:
                    self._proc.kill()
        if hasattr(self._log, "close"):
            try:
                self._log.close()
            except Exception:
                pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
