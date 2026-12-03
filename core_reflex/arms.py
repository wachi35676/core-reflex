"""CORE arms (CORE-OQ-RULE-2026-11-25.md section 4). Interface: oq_trial.arms_base.TrialArm.

  reflex                      the programmed reflex alone
  coach                       oq_trial's CoachArm, unchanged
  fix025 fix050 fix075        coin per alive step: coach (chance w) or reflex owns the view and trigger group
                              (look, turn, pitch, aim, fire). Movement and other keys are always the coach's.
  fixall025 fixall050 fixall075   EXTRA: the same coin gives the whole action to one side
  handover                    coach decides; the reflex takes full control from the first R3_ENGAGE step until 6
                              consecutive steps without R3_ENGAGE; R2_EVADE_LOW_HEALTH / R0_DEAD_RESPAWN end it at once

Both halves are stepped on every step of every mixed arm, so each keeps its memory.
All counters are numbers (the episode runner subtracts them per episode).
"""
from __future__ import annotations

import random
from typing import Any, Mapping

from oq_trial.arms_base import CoachArm, TrialArm, make_coach

from .config import CONFIGS
from .config_v2 import CONFIGS_V2
from .config_v3 import CONFIGS_V3
from .reflex import ProgrammedReflex as HookedReflex       # v1 plus inert diagnosis hooks, used only by the diag arm
from .reflex_v1 import ProgrammedReflex as FrozenV1Reflex   # byte copy of the tagged v1 reflex.py
from .reflex_v2 import ProgrammedReflexV2
from .reflex_v3 import ProgrammedReflexV3

LAUNCH_SEED = 3881309
HANDOVER_HOLD = 6
END_AT_ONCE = ("R2_EVADE_LOW_HEALTH", "R0_DEAD_RESPAWN", "R2A_NO_AMMO", "R2U_UNARMED", "R2H_LEAVE_HAZARD")
ENGAGE = "R3_ENGAGE"
TRAVEL = "travel_aiming"


def _coach_for(game, caps, seed):
    """The frozen coach (make_coach) for every game, the shop coach s2.9-shop only for a game in coach_shop.SHOP_GAMES."""
    from .coach_shop import SHOP_GAMES, make_game_coach
    if game not in SHOP_GAMES:
        return make_coach(caps, seed)
    return make_game_coach(game, caps, seed)


def is_travel_engage(trace) -> bool:
    """Amendment 2a. The frozen coach returns rule R3_ENGAGE with intention "travel_aiming" (also last_trace
    ["fighter"]["posture"]) when it judges the enemy no threat and keeps travelling. That is not a decision to fight."""
    t = trace or {}
    if t.get("intention") == TRAVEL:
        return True
    return (t.get("fighter") or {}).get("posture") == TRAVEL


def is_dead(obs: Mapping[str, Any]) -> bool:
    return (obs.get("self") or {}).get("alive") is False


def view_group(c, r):
    """The reflex owns the whole view and trigger group on top of the coach's other fields."""
    return c.replace(turn=0, pitch=0, aim=0, look=r.look, fire=r.fire)


class _CoreArm(TrialArm):
    aim_version = "1.0"
    reflex_cls = FrozenV1Reflex          # unsuffixed arm names and *_v1 are the frozen v1 reflex
    cfgs = CONFIGS
    reflex_version = "v1"
    reflex_params = None                 # v2 and v3 only: a params override for iterations (default PARAMS_V2 or PARAMS_V3)

    def __init__(self, game: str = "open_quartz") -> None:
        super().__init__()
        self.game = game
        self.env = None
        self.reflex = None
        self.coach = None
        self.dead_run = 0

    def _fresh(self) -> dict:
        return {"steps": 0, "dead_steps": 0, "coach_owned": 0, "reflex_owned": 0}

    def bind(self, env: Any, caps: Mapping[str, Any]) -> None:
        self.env = env
        cfg = self.cfgs.get(self.game)
        if cfg is None and self.reflex_version in ("v3", "v4"):     # v4 (opt in, config_v4.V4_GAMES) reads the same v3 game config
            from .config_games import GAME_CONFIGS_V3     # Dust Corridor and Cube 2: kept out of the frozen CONFIGS_V3 and its hash
            cfg = GAME_CONFIGS_V3[self.game]
        if cfg is None:
            raise KeyError(self.game)
        self.reflex = (self.reflex_cls(cfg, caps) if self.reflex_params is None
                       else self.reflex_cls(cfg, caps, self.reflex_params))
        self.counters = self._fresh()

    def reset(self, seed: int) -> None:
        self.reflex.reset(seed)
        self.dead_run = 0
        self.info = {}

    def dead_step(self) -> None:
        self.reflex.dead_step()

    def _own(self, move: bool, view: bool) -> None:
        """Tell a v2 reflex which parts of this step it will actually drive (see ProgrammedReflexV2.own_now_*)."""
        if self.reflex_version in ("v2", "v3", "v4"):
            self.reflex.own_now_move, self.reflex.own_now_view = bool(move), bool(view)


class ReflexArm(_CoreArm):
    name = "reflex"

    def step(self, obs):
        self.counters["steps"] += 1
        if is_dead(obs):
            from ufa.contract import Action
            self.counters["dead_steps"] += 1
            press = self.dead_run % 2 == 0       # same as the trial's reflex arms: fire on alternate dead steps
            self.dead_run += 1
            self.info = {"owner": "reflex_dead"}
            return Action(fire=1 if press else 0)
        self.dead_run = 0
        a = self.reflex.step(obs, owns=True)
        self.counters["reflex_owned"] += 1
        self.info = {"owner": "reflex", **self.reflex.info}
        return a


class _MixCore(_CoreArm):
    def bind(self, env, caps) -> None:
        super().bind(env, caps)
        self.coach = _coach_for(self.game, caps, self.launch_seed)

    def reset(self, seed: int) -> None:
        super().reset(seed)
        self.coach.reset(seed)

    def _dead(self, obs):
        c = self.coach.act(obs)
        self.counters["steps"] += 1
        self.counters["dead_steps"] += 1
        self.info = {"owner": "coach_dead"}
        return c


class FixedArm(_MixCore):
    """Coin per alive step. w is the coach's share. whole=False: view and trigger group only."""

    def __init__(self, w: float, whole: bool = False, game: str = "open_quartz") -> None:
        super().__init__(game)
        self.w, self.whole = float(w), bool(whole)
        self.name = f"{'fixall' if whole else 'fix'}{int(round(self.w * 100)):03d}"
        self.coin = random.Random("core-coin-0")

    def _fresh(self) -> dict:
        d = super()._fresh()
        d["coin_draws"] = 0
        return d

    def reset(self, seed: int) -> None:
        super().reset(seed)
        self.coin = random.Random(f"core-coin-{seed}")

    def step(self, obs):
        if is_dead(obs):
            return self._dead(obs)
        self.counters["steps"] += 1
        coin = self.coin.random()
        self.counters["coin_draws"] += 1
        c = self.coach.act(obs)
        coach_wins = coin < self.w
        self._own(move=(not coach_wins and self.whole), view=not coach_wins)
        r = self.reflex.step(obs, owns=(not coach_wins and self.whole))
        if coach_wins:
            self.counters["coach_owned"] += 1
            out, owner = c, "coach"
        else:
            self.counters["reflex_owned"] += 1
            out = r if self.whole else view_group(c, r)
            owner = "reflex"
        self.info = {"owner": owner, "coin": round(coin, 4), **self.reflex.info,
                     "rule": (getattr(self.coach, "last_trace", None) or {}).get("rule")}
        return out


class HandoverArm(_MixCore):
    name = "handover"

    def _fresh(self) -> dict:
        d = super()._fresh()
        d.update(handovers=0, handover_steps=0, travel_engage_steps=0)
        return d

    def reset(self, seed: int) -> None:
        super().reset(seed)
        self.active = False
        self.calm = 0
        self.cur_len = 0
        self.lengths: list[int] = []

    def bind(self, env, caps) -> None:
        super().bind(env, caps)
        self.active, self.calm, self.cur_len, self.lengths = False, 0, 0, []

    def _end(self) -> int:
        n = self.cur_len
        self.lengths.append(n)
        self.active, self.calm, self.cur_len = False, 0, 0
        return n

    def step(self, obs):
        if is_dead(obs):
            ended = self._end() if self.active else None
            out = self._dead(obs)
            if ended is not None:
                self.info["ho_len"] = ended
            return out
        self.counters["steps"] += 1
        c = self.coach.act(obs)
        trace = getattr(self.coach, "last_trace", None) or {}
        rule = trace.get("rule")
        travel = rule == ENGAGE and is_travel_engage(trace)
        if travel:
            self.counters["travel_engage_steps"] += 1
        started = False
        ended = None
        if rule in END_AT_ONCE:
            if self.active:
                ended = self._end()
        elif rule == ENGAGE and not travel:
            if not self.active:
                self.active, started = True, True
                self.counters["handovers"] += 1
            self.calm = 0
        elif self.active:
            self.calm += 1
        owns = self.active
        self._own(move=owns, view=owns)
        r = self.reflex.step(obs, owns=owns)
        if owns:
            self.cur_len += 1
            self.counters["reflex_owned"] += 1
            self.counters["handover_steps"] += 1
            out, owner = r, "reflex"
            if (rule not in (ENGAGE,) + END_AT_ONCE or travel) and self.calm >= HANDOVER_HOLD:
                ended = self._end()          # this was the 6th quiet step, the coach has control from the next step
        else:
            self.counters["coach_owned"] += 1
            out, owner = c, "coach"
        self.info = {"owner": owner, "rule": rule, "ho": int(owns), "ho_start": int(started), "tr": int(travel),
                     **self.reflex.info}
        if ended is not None:
            self.info["ho_len"] = ended
        self.info["ho_open"] = self.cur_len if self.active else 0    # Amendment 2e: summarize logs it at the last step
        return out


def with_version(arm: _CoreArm, version: str) -> _CoreArm:
    """Select the reflex version of an arm. v1 is the frozen copy, v2 is ProgrammedReflexV2, v3 is ProgrammedReflexV3. The arm name gets the
    version suffix so that v1 and v2 results never share a folder or a name."""
    if version == "v2":
        arm.reflex_cls, arm.cfgs, arm.reflex_version = ProgrammedReflexV2, CONFIGS_V2, "v2"
    elif version == "v3":
        arm.reflex_cls, arm.cfgs, arm.reflex_version = ProgrammedReflexV3, CONFIGS_V3, "v3"
    elif version == "v4":                 # opt in per game (2026-12-03, REFLEX-V4-WEAPON-SKILL-2026-12-03.md): any other game raises
        from .config_v4 import V4_GAMES
        from .reflex_v4 import ProgrammedReflexV4
        if getattr(arm, "game", None) not in V4_GAMES:
            raise ValueError(f"reflex v4 is opt in and {getattr(arm, 'game', None)!r} is not in config_v4.V4_GAMES")
        arm.reflex_cls, arm.cfgs, arm.reflex_version = ProgrammedReflexV4, CONFIGS_V3, "v4"
    elif version != "v1":
        raise ValueError(version)
    arm.name = f"{arm.name}_{version}"
    return arm


def make_arm(name: str, launch_seed: int = LAUNCH_SEED, game: str = "open_quartz"):
    """Arm names: reflex coach fix025.. fixall025.. handover, built with the frozen v1 reflex (unchanged), and the same
    names with a _v1 or _v2 suffix (reflex_v1, reflex_v2, fix050_v2, handover_v2, ...)."""
    if name.endswith(("_v1", "_v2", "_v3", "_v4")):
        arm = make_arm(name[:-3], launch_seed, game)
        if isinstance(arm, CoachArm):
            raise ValueError("the coach has no reflex version")
        return with_version(arm, name[-2:])
    if name == "coach":
        from .coach_shop import coach_arm
        return coach_arm(game)        # oq_trial's CoachArm() itself unless the game declares a shop (coach_shop.py)
    if name == "random":      # supplementary arm, added after the rule (2026-11-26)
        from .random_arm import RandomArm
        arm = RandomArm(game)
        arm.launch_seed = launch_seed
        return arm
    if name == "reflex":
        arm = ReflexArm(game)
    elif name == "handover":
        arm = HandoverArm(game)
    elif name.startswith("fixall") and name[6:].isdigit():
        arm = FixedArm(int(name[6:]) / 100.0, True, game)
    elif name.startswith("fix") and name[3:].isdigit():
        arm = FixedArm(int(name[3:]) / 100.0, False, game)
    else:
        raise ValueError(f"unknown arm {name!r}")
    arm.launch_seed = launch_seed
    return arm


ARMS_V2 = tuple(a + "_v2" for a in ("reflex", "fix025", "fix050", "fix075", "fixall025", "fixall050", "fixall075", "handover"))
ARMS_V3 = tuple(a + "_v3" for a in ("reflex", "fix025", "fix050", "fix075", "fixall025", "fixall050", "fixall075", "handover"))
ARMS = ("reflex", "coach", "fix025", "fix050", "fix075", "fixall025", "fixall050", "fixall075", "handover")
