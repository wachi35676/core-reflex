"""Coach version dispatch for the CORE runner (2026-12-03). One place that knows every per game opt in coach version:
the shop coach (coach_shop.SHOP_GAMES, s2.9-shop) and the objective skill coaches (coach_obj.OBJ_GAMES, one version per
game, for example s2.9-loot). Every game declared in neither keeps the frozen coach s2.8 and gets exactly the objects
the old code built: ``oq_trial.arms_base.make_coach(caps, seed)`` and ``CoachArm()``. coach_shop.py is not changed; a
shop game is handed to it whole.
"""
from __future__ import annotations

from . import coach_obj, coach_shop

COACH_V_OLD = "s2.8"
SELECTED: dict[str, str] = {}           # game -> version, set by run.py (select) before the arm is built


def versions_of(game: str) -> tuple[str, ...]:
    if game in coach_shop.SHOP_GAMES:
        return coach_shop.VERSIONS
    return coach_obj.versions_of(game)


def default_version(game: str) -> str:
    if game in coach_shop.SHOP_GAMES:
        return coach_shop.default_version(game)
    if game in coach_obj.OBJ_GAMES:
        return coach_obj.OBJ_GAMES[game].version
    return COACH_V_OLD


def resolve_version(game: str, asked: str | None) -> str:
    if game in coach_shop.SHOP_GAMES:
        return coach_shop.resolve_version(game, asked)
    v = asked or default_version(game)
    if v not in versions_of(game):
        raise ValueError(f"coach version {v!r} does not exist for {game}: {versions_of(game)}")
    return v


def select(game: str, asked: str | None) -> str:
    v = resolve_version(game, asked)
    SELECTED[game] = v
    if game in coach_shop.SHOP_GAMES:
        coach_shop.SELECTED[game] = v
    return v


def declared(game: str) -> bool:
    return game in coach_shop.SHOP_GAMES or game in coach_obj.OBJ_GAMES


def _obj_on(game: str) -> bool:
    return game in coach_obj.OBJ_GAMES and (SELECTED.get(game) or default_version(game)) == coach_obj.OBJ_GAMES[game].version


def make_game_coach(game: str, caps, seed):
    """The coach for ``game``: the frozen one unless the game declares a skill and its version is selected."""
    from oq_trial.arms_base import make_coach
    if game in coach_shop.SHOP_GAMES:
        return coach_shop.make_game_coach(game, caps, seed)
    if _obj_on(game):
        return coach_obj.make_obj_coach(game, caps, seed)
    return make_coach(caps, seed)


def coach_arm(game: str):
    """The plain coach arm: oq_trial's CoachArm itself unless the game's skill coach is selected."""
    from oq_trial.arms_base import CoachArm
    if game in coach_shop.SHOP_GAMES:
        return coach_shop.coach_arm(game)
    if not _obj_on(game):
        return CoachArm()

    class ObjCoachArm(CoachArm):
        name = "coach"

        def bind(self, env, caps) -> None:
            self.env = env
            self.coach = make_game_coach(game, caps, self.launch_seed)

        def step(self, obs):
            a = self.coach.act(obs)
            tr = getattr(self.coach, "last_trace", None) or {}
            self.info = {"owner": "coach", "rule": tr.get("rule")}
            return a
    return ObjCoachArm()
