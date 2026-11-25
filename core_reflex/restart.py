"""Generic in-episode restart for one-life games (opt in per game, default off). See RESTART-DESIGN.md.

``RestartEnv`` wraps the launched ``E14Env`` UNDER ``RecordingEnv`` and the meter. To everything above it (``play_episode``,
the arms, the harness, the action log) a game that ends on the agent's death looks like a game that respawns: the death
step comes back with ``episode.done`` False and the agent dead, the next control step ignores the body's action, resets the
game through the adapter's own reset path with a derived seed, and returns the fresh observation. Steps keep counting toward
the same step budget. The restart step is flagged (``restart_step``) and carries no applied action.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any, Mapping

SALT = "core-restart-v1"


def derive_seed(episode_seed: int, j: int) -> int:
    """Seed of the j th restart (j = 1, 2, ...) of an episode: deterministic from the episode seed and the index."""
    h = hashlib.sha256(f"{SALT}:{int(episode_seed)}:{int(j)}".encode("ascii")).digest()
    return int.from_bytes(h[:4], "big") & 0x7FFFFFFF


class RestartError(RuntimeError):
    """A restart that did not work (bad reset result, stale game over flag, too many restarts) or a bad restart config.
    Raised from step(), so the harness's crash and relaunch path runs and the arm stops loudly after its attempts."""


#: Event types of a reset observation that stay in ``obs["events"]`` (the coach clears its beliefs on them). Everything else the
#: reset observation carried (credit events such as hits) is moved to ``obs["restart_obs_events"]``, so the stream never counts it.
KEPT_RESET_EVENTS = ("respawn", "round_start", "level_change")


@dataclass(frozen=True)
class RestartConfig:
    reasons: tuple = ("death", "fell_out_of_world")     # episode.reason values that are the agent's death (a real end otherwise)
    dead_run_steps: int | None = None                   # alive false this many steps in a row with no done flag = a dead game (off)
    max_restarts: int = 20                              # restarts per episode above which the episode stops with a RestartError


def config_from_spec(spec: Mapping[str, Any]) -> RestartConfig | None:
    """The restart config of a games.py entry: None (off) unless ``restart`` is true or a dict of overrides."""
    r = spec.get("restart")
    if not r:
        return None
    if r is True:
        return RestartConfig()
    if not isinstance(r, dict):
        raise RestartError(f"restart config must be true, false or a dict, got {r!r}")
    d = dict(r)
    if not d.pop("enabled", True):
        return None                                    # an explicit off switch means off: no wrapper at all
    unknown = sorted(set(d) - {"reasons", "dead_run_steps", "max_restarts"})
    if unknown:
        raise RestartError(f"unknown restart config keys {unknown}; allowed: enabled, reasons, dead_run_steps, max_restarts")
    if "reasons" in d:
        d["reasons"] = tuple(d["reasons"])
    return RestartConfig(**d)


class RestartEnv:
    """Layer-like wrapper (reset, step, capabilities, macro, last_applied, close, full as the inner env)."""

    def __init__(self, inner: Any, cfg: RestartConfig) -> None:
        self.inner, self.cfg = inner, cfg
        self._clear(0)

    def _clear(self, seed: int) -> None:
        self.ep_seed = int(seed)
        self.restarts = 0
        self.restart_seeds: list[int] = []
        self.ranges: list[list[int]] = []              # [first, last] control step numbers (1 based) of each restart: the reset step,
                                                       # and in a dead-run restart the dead run before it too
        self.forced_dead = 0
        self.restart_step = False                      # the step just returned was a reset step
        self._pending = False
        self._dead_run = 0
        self._dead_from = 0
        self._t = 0
        self._first_after_reset = False                # the next step is the first one after a reset

    def __getattr__(self, k: str) -> Any:
        if k.startswith("__") or k == "inner":
            raise AttributeError(k)
        return getattr(self.inner, k)

    @property
    def last_applied(self) -> Any:
        return None if self.restart_step else getattr(self.inner, "last_applied", None)

    def reset(self, seed: int) -> dict[str, Any]:
        self._clear(seed)
        return self.inner.reset(seed)

    def step(self, action: Any) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        self._t += 1
        if self._pending:
            j = self.restarts + 1
            if j > self.cfg.max_restarts:
                raise RestartError(f"restart {j} would pass max_restarts={self.cfg.max_restarts} at control step {self._t}")
            s = derive_seed(self.ep_seed, j)
            obs = self.inner.reset(s)
            ep0 = (obs.get("episode") or {})
            if (obs.get("self") or {}).get("alive") is not True:
                raise RestartError(f"restart {j} (seed {s}): the reset observation is not alive")
            if ep0.get("done"):
                raise RestartError(f"restart {j} (seed {s}): the reset observation is done (reason {ep0.get('reason')!r})")
            obs = dict(obs)
            evs = list(obs.get("events") or [])
            keep = [e for e in evs if isinstance(e, dict) and e.get("type") in KEPT_RESET_EVENTS]
            if not keep:
                keep = [{"type": "respawn", "source": "self", "target": None, "amount": None, "tick": obs.get("tick"),
                         "detail": {"restart": True, "synthetic": True}}]
            obs["events"] = keep
            obs["restart_obs_events"] = [e for e in evs if e not in keep]
            self._first_after_reset = True
            self.restarts = j
            self.restart_seeds.append(s)
            self.ranges.append([self._dead_from if self._dead_from else self._t, self._t])
            self.restart_step = True
            self._pending = False
            self._dead_run = 0
            self._dead_from = 0
            return obs, []
        self.restart_step = False
        first = self._first_after_reset
        self._first_after_reset = False
        obs, events = self.inner.step(action)
        ep = obs.get("episode") or {}
        alive = (obs.get("self") or {}).get("alive")
        if ep.get("done") and ep.get("reason") in self.cfg.reasons:
            o = dict(obs)
            o["episode"] = {**ep, "done": False}
            if alive is not False:
                if first:
                    raise RestartError(f"stale game over flag: forced dead death on the first step after restart {self.restarts} "
                                       f"(control step {self._t})")
                o["self"] = {**(obs.get("self") or {}), "alive": False}
                self.forced_dead += 1
            self._pending = True
            self._dead_from = 0
            return o, events
        if alive is False and not ep.get("done"):
            self._dead_run += 1
            if self._dead_run == 1:
                self._dead_from = self._t + 1                  # the first step whose before observation is dead (this step's row is alive, measured)
            n = self.cfg.dead_run_steps
            if n and self._dead_run >= n:
                self._pending = True                   # the dead run so far becomes part of the restart (flag range)
        else:
            self._dead_run = 0
            self._dead_from = 0
        return obs, events

    def restart_summary(self) -> dict[str, Any]:
        return {"restarts": self.restarts, "restart_steps": sum(b - a + 1 for a, b in self.ranges),
                "restart_forced_dead": self.forced_dead, "restart_seeds": list(self.restart_seeds),
                "restart_ranges": [list(r) for r in self.ranges]}

    def in_restart(self, t: int) -> bool:
        """Is control step t (1 based) inside a restart range."""
        return any(a <= t <= b for a, b in self.ranges)


#: How each one life adapter signals the agent's death (read from adapter and hook code 2026-11-26, see RESTART-SIGNALS.md).
#: Every entry is an ``episode.done`` true with the listed reason. Only the reasons that mean "the agent died" are listed;
#: victory, timeouts and game wide endings stay real ends. Enabling restart for a game is a per game config decision
#: (``games.py`` entry ``restart``), this table is data for that decision, never read by the harness by itself.
ONE_LIFE_REASONS: dict[str, tuple] = {
    "ashworth_station": ("death",), "astra_floor": ("death",), "ballpoint_breach": ("death",), "black_shades": ("death",),
    "claude_of_duty": ("death",), "dead_signal_exclusion_zone": ("death",), "enemy_lines_3": ("death",),
    "ex_astris": ("death",), "fps2_unfa": ("death", "fell_out_of_world"), "g_2_slowa_do_ojca_dyr": ("death",),
    "godot_small_fps": ("death", "fell_out_of_world"), "keep_firing_3d": ("death",), "last_line": ("death",),
    "monstersmash": ("death",), "operation_ironhold": ("death",), "phantom_overload": ("death", "fell_out_of_world"),
    "potato_killer": ("death",), "red_planet_rampage": ("death",), "sandbox_ursina": ("death",),
    "survive_the_night": ("death",), "system_hazard": ("death",),
    "tuer_truly_unusual_experience_of_revolut": ("death",), "zombie_survival_fps": ("death",),
    "sandstorm_cla_go": ("death",),          # only when the game's endOnDeath config is on, otherwise the round continues
    # bserene_alifegames: done with a hook supplied reason string whose set was not read: not listed, needs a live look
}
