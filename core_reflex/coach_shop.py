"""Coach s2.9-shop: the frozen CORE coach (GeneralFighterFourthCheck, called s2.8 here) plus a shop skill, ACTIVE ONLY
for games that declare a shop in SHOP_GAMES. Student instruction 2026-12-03, design in COACH-SHOP-SKILL-2026-12-03.md.

Byte identity for every other game is by construction: ``make_game_coach`` and ``coach_arm`` return exactly the objects
the old code built (``oq_trial.arms_base.make_coach`` and ``CoachArm()``) unless the game is in SHOP_GAMES and the selected
version is s2.9-shop. The frozen coach files are not edited; the shop coach is a subclass of the class that
``oq_trial.frozen_coach.load()`` returns (hash checked as before).

The skill is one extra rung put IN FRONT of the frozen ladder (``_decide_v3``). It reads only the observation the adapter
already sends (``extra.points``, ``extra.perks``, ``extra.power_on``, ``extra.interactables`` rows
``[ent, class, x, y, z, solid, state, cost, health]``) and the coach's own beliefs, and acts only through the contract's
own fields (move, turn, pitch, use). No map file, no waypoint graph: a buyable is walked to in a straight line, with
the coach's own stuck escape, a progress timeout and a per target cooldown when it cannot be reached.

BDI terms. Desire ``shop`` holds when some buyable is affordable and wanted (the wants are ranked: Quick Revive, a better
wall weapon, ammunition for a bought wall weapon running low, a cost door, the power switch, a perk once the power is on).
It becomes the intention ``buy`` (kind, entity, cost, phase travel or use) when the coach is safe enough: no perceived
enemy closer than ``safe_m`` and not low on health. Any closer enemy hands the step back to the frozen ladder (the fight)
and the intention waits, keeping its target. The intention ends when the points drop (bought), or on a timeout, a lack of
progress or too many unanswered use presses (the target is then cooled down).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Mapping

COACH_V_OLD = "s2.8"
COACH_V_SHOP = "s2.9-shop"
VERSIONS = (COACH_V_OLD, COACH_V_SHOP)


@dataclass(frozen=True)
class ShopDecl:
    """A game's own shop, declared from its shipped rules (the classnames its server sends in extra.interactables)."""
    weapon_classes: tuple = ()          # wall buys; a buy of a weapon already held is the game's ammunition buy
    perk_prefix: str = ""               # perk machines
    no_power_perks: tuple = ()          # perk classes that sell without the power (solo Quick Revive)
    revive_perk: str = ""               # the perk bought first (one life without it)
    door_classes: tuple = ()            # cost doors (open when no longer solid 4 / state 1)
    power_class: str = ""               # the power switch (cost 0)
    ammo_cost_frac: float = 0.5         # the price of ammunition at a wall buy, as a share of the weapon cost
    power_after_door: bool = True       # the power switch is wanted only once a door has been bought this life
    revive_first: bool = True           # Quick Revive ranks above a wall weapon (else below it)
    safe_m: float = 8.0                 # no perceived enemy closer than this to start or continue travelling
    use_safe_m: float = 3.0             # in the use phase only an enemy this close stops the buy
    reach_u: float = 56.0               # game units, 2D, from which use is pressed
    note: str = ""


SHOP_GAMES: dict[str, ShopDecl] = {
    "nazi_zombies_portable": ShopDecl(
        weapon_classes=("buy_weapon",), perk_prefix="perk_", no_power_perks=("perk_revive",),
        revive_perk="perk_revive", door_classes=("door_nzp_cost",), power_class="power_switch",
        note="NZ:P classic solo: wall buys (buy_weapon, a held weapon buys ammunition), perk machines (Quick Revive sells "
             "without the power in solo), cost doors (door_nzp_cost), the power switch. Classnames and prices as the "
             "server sends them in extra.interactables; probes_use.json proved the wall buy and Quick Revive by use."),
}


def default_version(game: str) -> str:
    return COACH_V_SHOP if game in SHOP_GAMES else COACH_V_OLD


def resolve_version(game: str, asked: str | None) -> str:
    v = asked or default_version(game)
    if v not in VERSIONS:
        raise ValueError(f"unknown coach version {v!r}")
    if v == COACH_V_SHOP and game not in SHOP_GAMES:
        raise ValueError(f"{game} declares no shop: only coach {COACH_V_OLD} exists for it")
    return v


SELECTED: dict[str, str] = {}           # game -> version, set by run.py before the arm is built


def _version(game: str) -> str:
    return SELECTED.get(game) or default_version(game)


def make_game_coach(game: str, caps, seed):
    """The coach for ``game``: the frozen one unless the game declares a shop and s2.9-shop is selected."""
    from oq_trial.arms_base import make_coach
    if game not in SHOP_GAMES or _version(game) != COACH_V_SHOP:
        return make_coach(caps, seed)
    return shop_class()(caps, seed=int(seed), keep_trace=True, nav_hint=None, shop=SHOP_GAMES[game])


def coach_arm(game: str):
    """The plain coach arm: oq_trial's CoachArm itself unless the game's shop coach is selected."""
    from oq_trial.arms_base import CoachArm
    if game not in SHOP_GAMES or _version(game) != COACH_V_SHOP:
        return CoachArm()

    class ShopCoachArm(CoachArm):
        name = "coach"

        def bind(self, env, caps) -> None:
            self.env = env
            self.coach = make_game_coach(game, caps, self.launch_seed)

        def step(self, obs):
            a = self.coach.act(obs)
            tr = getattr(self.coach, "last_trace", None) or {}
            self.info = {"owner": "coach", "rule": tr.get("rule")}
            return a
    return ShopCoachArm()


_CLS: dict[str, Any] = {}


def shop_class():
    if "cls" in _CLS:
        return _CLS["cls"]
    from oq_trial import frozen_coach
    from ufa.contract import (MOVE_FORWARD, MOVE_NONE, PITCH_DOWN, PITCH_NONE, PITCH_UP, TURN_NONE, wrap_deg)
    base = frozen_coach.load()

    class ShopFighter(base):                                   # type: ignore[misc, valid-type]
        """GeneralFighterFourthCheck with the shop rung (coach s2.9-shop)."""
        COACH_VERSION = COACH_V_SHOP

        def __init__(self, caps=None, seed: int = 0, keep_trace: bool = False, nav_hint=None,
                     shop: ShopDecl | None = None) -> None:
            self.shop = shop or ShopDecl()
            super().__init__(caps, seed=seed, keep_trace=keep_trace, nav_hint=nav_hint)

        # ------------------------------------------------------------ state
        def reset(self, seed=None) -> None:
            super().reset(seed)
            self.sh_obs: Mapping[str, Any] = {}
            self.sh_it: dict[str, Any] | None = None          # the buy intention
            self.sh_cool: dict[int, int] = {}                 # ent -> step until which it is not wanted
            self.sh_fail: dict[int, int] = {}                 # ent -> failures this life
            self._sh_new_life()
            self.sh_log: list[dict[str, Any]] = []            # every purchase and every give up
            self.sh_counts = {"bought": 0, "gave_up": 0, "steps": 0}
            self.sh_desire: dict[str, Any] | None = None

        def _sh_new_life(self) -> None:
            self.sh_weapon_cost: dict[str, float] = {}         # weapon name -> cost paid this life
            self.sh_weapon_ent: dict[str, int] = {}            # weapon name -> wall buy it came from
            self.sh_perk_bit: dict[str, int] = getattr(self, "sh_perk_bit", {})     # learned once, kept
            self.sh_paid: dict[int, float] = {}                # wall buy ent -> cost paid this life
            self.sh_pending: dict[str, Any] | None = None      # a wall buy paid for, weapon not yet in hand
            self.sh_doors_bought = 0
            self.sh_perk_pending: dict[str, Any] | None = None  # a perk paid for, its bit not yet in extra.perks
            self.sh_it = None
            self.sh_fail = {}
            self.sh_cool = {}

        def perceive(self, obs):
            o = obs or {}
            if "restart_obs_events" in o or ((o.get("extra") or {}).get("round") == 0
                                              and (self.sh_obs.get("extra") or {}).get("round", 0)):
                self._sh_new_life()                            # in-episode restart: points, perks and doors reset
            self.sh_obs = o
            return super().perceive(obs)

        def desires(self):
            d = super().desires()
            if self.sh_desire is not None and "shop" not in d:
                d.insert(max(0, len(d) - 1), "shop")
            return d

        def act(self, obs):
            a = super().act(obs)
            self.last_trace["shop"] = {"version": COACH_V_SHOP, "desire": self.sh_desire,
                                       "intention": None if self.sh_it is None else
                                       {k: self.sh_it[k] for k in ("kind", "ent", "cls", "cost", "phase", "since")},
                                       "counts": dict(self.sh_counts)}
            return a

        # ------------------------------------------------------------ world from the observation
        def _rows(self) -> list[list]:
            return [r for r in ((self.sh_obs.get("extra") or {}).get("interactables") or [])
                    if isinstance(r, (list, tuple)) and len(r) >= 8]

        def _points(self) -> float:
            p = (self.sh_obs.get("extra") or {}).get("points")
            return float(p) if isinstance(p, (int, float)) else 0.0

        def _perks(self) -> int:
            return int((self.sh_obs.get("extra") or {}).get("perks") or 0)

        def _power(self) -> bool:
            return bool((self.sh_obs.get("extra") or {}).get("power_on"))

        @staticmethod
        def _closed(r) -> bool:
            return int(r[5]) == 4 and int(r[6]) == 1

        def _d2(self, r) -> float:
            me = self.b["pos"]
            return math.hypot(float(r[2]) - me[0], float(r[3]) - me[1])

        def _avail(self, r) -> bool:
            return self.sh_cool.get(int(r[0]), -1) <= self.t

        def _wants(self) -> list[tuple[str, list, float]]:
            """Ranked wanted purchases the points can pay for now: (kind, row, price)."""
            s, pts = self.shop, self._points()
            rows = [r for r in self._rows() if self._avail(r)]
            out: list[tuple[str, list, float]] = []
            perks, power = self._perks(), self._power()

            def perk_owned(cls: str) -> bool:
                if self.sh_perk_pending is not None and self.sh_perk_pending["cls"] == cls:
                    return True                                # paid for, the drink animation is still running
                bit = self.sh_perk_bit.get(cls)
                return bit is not None and bool(perks & bit)
            revive = [("perk", r, float(r[7])) for r in rows if s.revive_perk and r[1] == s.revive_perk
                      and not perk_owned(r[1]) and 0 < float(r[7]) <= pts][:1]
            if s.revive_first:
                out += revive
            w = self.b.get("weapon")
            best_paid = max(self.sh_paid.values(), default=0.0)
            buys = sorted([r for r in rows if r[1] in s.weapon_classes and float(r[7]) > 0],
                          key=lambda r: (-float(r[7]), self._d2(r)))
            for r in buys:
                c = float(r[7])
                if c > best_paid and c <= pts and int(r[0]) not in self.sh_paid:
                    out.append(("wall_weapon", r, c))
                    break
            if w in self.sh_weapon_ent:
                src = next((r for r in rows if int(r[0]) == self.sh_weapon_ent[w]), None)
                mmax = self.b.get("mag_max") or 0
                res = self.b.get("reserve")
                if (src is not None and isinstance(res, (int, float)) and res <= max(mmax, 1)
                        and s.ammo_cost_frac * float(src[7]) <= pts):
                    out.append(("ammo", src, s.ammo_cost_frac * float(src[7])))
            if not s.revive_first:
                out += revive
            doors = sorted([r for r in rows if r[1] in s.door_classes and self._closed(r) and 0 < float(r[7]) <= pts],
                           key=self._d2)
            if doors:
                out.append(("door", doors[0], float(doors[0][7])))
            if s.power_class and not power and (self.sh_doors_bought or not s.power_after_door):
                for r in rows:
                    if r[1] == s.power_class:
                        out.append(("power", r, 0.0))
                        break
            if s.perk_prefix:
                pk = sorted([r for r in rows if str(r[1]).startswith(s.perk_prefix) and r[1] != s.revive_perk
                             and (power or r[1] in s.no_power_perks) and not perk_owned(r[1])
                             and 0 < float(r[7]) <= pts], key=lambda r: float(r[7]))
                if pk:
                    out.append(("perk", pk[0], float(pk[0][7])))
            return out

        # ------------------------------------------------------------ the rung
        def _decide_v3(self):
            r = self._shop_rung()
            if r is not None:
                self.f_posture, self.f_why, self.f_travel = "shop", self.why, False
                self.sh_counts["steps"] += 1
                return r
            return super()._decide_v3()

        def _shop_rung(self):
            b = self.b
            self.sh_desire = None
            if not b.get("alive"):
                self.sh_it = None
                return None
            pend = self.sh_pending
            if pend is not None:
                w = b.get("weapon")
                if w and w != pend["before"] and w not in self.sh_weapon_ent:
                    self.sh_weapon_ent[w], self.sh_weapon_cost[w] = pend["ent"], pend["cost"]
                    self.sh_pending = None
                elif self.t - pend["t"] > 60:
                    self.sh_pending = None
            pp = self.sh_perk_pending
            if pp is not None:
                gained = self._perks() & ~pp["perks0"]
                if gained:
                    self.sh_perk_bit[pp["cls"]] = gained       # the bit arrives about 20 steps after the points drop
                    self.sh_perk_pending = None
                elif self.t - pp["t"] > 60:
                    self.sh_perk_pending = None
            it = self.sh_it
            # did the last use buy it? (points fell while the intention was in its use phase)
            if it is not None and it["phase"] == "use" and self._points() < it["pts0"] - 0.5:
                self._sh_done(it, "bought")
                it = None
            wants = self._wants()
            if wants:
                k, r, c = wants[0]
                self.sh_desire = {"kind": k, "ent": int(r[0]), "cls": r[1], "cost": c}
            if it is None:
                if not wants:
                    return None
                k, r, c = wants[0]
                it = self.sh_it = {"kind": k, "ent": int(r[0]), "cls": r[1], "cost": c, "phase": "travel",
                                   "since": self.t, "best_d": None, "best_t": 0, "clock": 0, "uses": 0,
                                   "pts0": self._points(), "perks0": self._perks()}
            row = next((x for x in self._rows() if int(x[0]) == it["ent"]), None)
            if row is None or (it["kind"] == "door" and not self._closed(row)) or \
                    (it["kind"] == "power" and self._power()) or self._points() < it["cost"] - 0.5:
                self.sh_it = None                              # gone, already open, or no longer affordable
                return None
            enemy = b.get("enemy")
            near = enemy["dist_m"] if enemy is not None else None
            needy = it["kind"] in ("wall_weapon", "ammo") and b.get("weapon_state") in ("no_ammo", "dry", "fallback", "unarmed")
            limit = self.shop.use_safe_m if (it["phase"] == "use" or needy) else self.shop.safe_m
            if (b.get("low_health") and not needy) or (near is not None and near < limit):
                return None                                    # the fight first; the intention waits
            if self.intention is not None:
                self._drop("preempted_by_shop")
            it["clock"] += 1                                   # the intention's own clock runs only on shop steps
            tgt = (float(row[2]), float(row[3]), float(row[4]))
            me = b["pos"]
            d = math.hypot(tgt[0] - me[0], tgt[1] - me[1])
            if it["clock"] > 400:
                return self._sh_give_up(it, "timeout")
            tb = math.degrees(math.atan2(tgt[1] - me[1], tgt[0] - me[0]))
            if d > self.shop.reach_u:
                it["phase"] = "travel"
                if it["best_d"] is None or d < it["best_d"] - 16.0:
                    it["best_d"], it["best_t"] = d, it["clock"]
                elif it["clock"] - it["best_t"] > 60:
                    return self._sh_give_up(it, "no_progress")
                esc = self._escape()
                self.why = f"shop: walking to {it['cls']} {it['ent']} ({it['kind']}, {it['cost']:.0f} points)"
                if esc is not None:
                    return "R6_SHOP", "buy_travel", esc
                turn, err = self._turn_toward(tb)
                return "R6_SHOP", "buy_travel", {"move": MOVE_FORWARD if abs(err) < 60 else MOVE_NONE,
                                                 "turn": turn, "pitch": self._level_pitch()}
            # use phase: face it, then press use on alternate steps
            if it["phase"] != "use":
                it["phase"], it["pts0"], it["perks0"] = "use", self._points(), self._perks()
            eye = me[2] + float((self.sh_obs.get("extra") or {}).get("eye_height_now") or 32.0)
            want_p = math.degrees(math.atan2(tgt[2] - eye, max(d, 1.0)))
            want_p = max(-25.0, min(25.0, want_p)) if it["uses"] < 20 else 0.0
            turn, err = self._turn_toward(tb)
            dp = want_p - float(b.get("pitch") or 0.0)
            pitch = PITCH_UP if dp > 4.0 else (PITCH_DOWN if dp < -4.0 else PITCH_NONE)
            self.why = f"shop: at {it['cls']} {it['ent']}, buying ({it['kind']}, {it['cost']:.0f} points)"
            if abs(wrap_deg(err)) > 12.0 or pitch != PITCH_NONE:
                return "R6_SHOP", "buy_face", {"move": MOVE_NONE, "turn": turn, "pitch": pitch}
            it["uses"] += 1
            if it["uses"] > 40:
                return self._sh_give_up(it, "no_sale")
            if it["uses"] % 12 == 0:
                return "R6_SHOP", "buy_nudge", {"move": MOVE_FORWARD, "turn": TURN_NONE, "pitch": PITCH_NONE}
            if it["uses"] % 2 == 1:
                return "R6_SHOP", "buy_use", {"use": 1}
            return "R6_SHOP", "buy_use", {"move": MOVE_NONE, "turn": TURN_NONE, "pitch": PITCH_NONE}

        def _sh_done(self, it, how: str) -> None:
            gained = self._perks() & ~it["perks0"]
            if it["kind"] == "perk":
                if gained:
                    self.sh_perk_bit[it["cls"]] = gained
                else:
                    self.sh_perk_pending = {"cls": it["cls"], "perks0": it["perks0"], "t": self.t}
            if it["kind"] == "door":
                self.sh_doors_bought += 1
            if it["kind"] == "wall_weapon":
                self.sh_paid[it["ent"]] = it["cost"]
                self.sh_pending = {"ent": it["ent"], "cost": it["cost"], "before": self.b.get("weapon"), "t": self.t}
            self.sh_counts["bought"] += 1
            self.sh_log.append({"t": self.t, "how": how, "kind": it["kind"], "ent": it["ent"], "cls": it["cls"],
                                "spent": round(it["pts0"] - self._points(), 1)})
            self.sh_it = None

        def _sh_give_up(self, it, why: str):
            e = it["ent"]
            self.sh_fail[e] = self.sh_fail.get(e, 0) + 1
            self.sh_cool[e] = self.t + (600 if it["cost"] <= 0 else 150) * self.sh_fail[e]
            self.sh_counts["gave_up"] += 1
            self.sh_log.append({"t": self.t, "how": "gave_up:" + why, "kind": it["kind"], "ent": e, "cls": it["cls"]})
            self.sh_it = None
            return None

    ShopFighter.__name__ = ShopFighter.__qualname__ = "ShopFighter"
    _CLS["cls"] = ShopFighter
    return ShopFighter
