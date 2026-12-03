"""Coach s2.9 objective skills: the frozen CORE coach (GeneralFighterFourthCheck, called s2.8 here) plus ONE shared rung,
"go to a known point and interact", ACTIVE ONLY for a game declared in OBJ_GAMES. Student ruling 2026-12-03: fix coach
skill gaps one by one, per game, opt in. Design and numbers in COACH-OBJECTIVE-SKILLS-2026-12-03.md.

Identity for every other game is by construction: ``coach_versions`` only builds ``ObjFighter`` for a game in OBJ_GAMES
whose selected version is that game's own version. The frozen coach files are not edited; ``ObjFighter`` is a subclass
of the class ``oq_trial.frozen_coach.load()`` returns (hash checked as before).

The shared part (``ObjFighter``) is the intention machinery: travel in a straight line with the coach's own stuck escape,
an approach to the target's reach, an interaction (``use``: press use on alternate CLEAN steps, rule W6; ``touch``: walk
onto the point), a done test, give ups (no progress, timeout, unanswered presses) and per target cool downs, and the
safety gate (a perceived enemy closer than ``safe_m`` hands the step to the frozen ladder, the fight, and the intention
waits). The per game part is a small ``Skill`` that turns the observation the adapter already sends into ranked wanted
targets and says when a target is done. A skill reads only observation fields the adapter publishes and acts only
through contract fields (move, turn, pitch, use). No map or waypoint file is read.

BDI terms. Desire ``objective`` holds when the skill lists a wanted target. It becomes the intention ``obj`` (kind, key,
mode, phase travel or interact) when the coach is safe enough. The intention ends when the skill reports the target
done, when the target leaves the observation, or on a give up (then the target is cooled down).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Mapping

COACH_V_OLD = "s2.8"


# ----------------------------------------------------------------------------------------------------------- skills
class Skill:
    """A game's own objective skill. Subclasses read only ``f.ob_obs`` (the observation) and ``f.b`` (beliefs)."""
    name = "skill"

    def new_life(self, f) -> None:
        pass

    def observe(self, f) -> list[str]:
        """Called once per step before the rung decides: update skill memory, return keys of targets now done."""
        return []

    def wants(self, f) -> list[dict[str, Any]]:
        """Ranked wanted targets: dicts with key, kind, pos (x, y, z game units), mode ('use' or 'touch'), reach (game
        units, 2D) and optional needy (True: travel even with an enemy inside safe_m, e.g. no ammunition at all)."""
        return []

    def present(self, f, key: str) -> bool:
        """True while the target is still offered by the observation."""
        return True

    def guard(self, f, it: Mapping[str, Any]) -> str | None:
        """Before an interaction press: None to press, 'closer' to step onto the target first, 'skip' to give up."""
        return None

    def yield_to_ladder(self, f) -> bool:
        """True when the frozen ladder should have this step even with a want (for example a reload it will do)."""
        return False

    def counts(self) -> dict[str, Any]:
        return {}


# Last Line (R49685): weapon to ammunition item, from the shipped config src/config/weapons.ts (ammoItemId). The
# observation names the held weapon (self.weapon) and each ground loot row's item id (extra.loot_nearby), so the
# mapping is the game's own rule, declared here the way coach_shop declares classnames.
LL_AMMO = {"rifle": "ammo.rifle", "smg": "ammo.light", "shotgun": "ammo.shell", "sniper": "ammo.sniper"}
LL_EYE_M = 1.76            # the game's actor eye above the feet (ADAPTER.md section 3, extra.eye_height_now)
LL_PICK_M = 3.0            # src/game/rules/loot.ts LOOT_INTERACTION_DISTANCE, 3D from the eye
LL_NOT_USABLE = ("bandage", "medkit", "grenade")   # healing and throwing are not in the action contract (ADAPTER.md 2)


class LastLineLoot(Skill):
    """Last Line: walk to ground loot listed in extra.loot_nearby and take it with use (the game's interact picks the
    NEAREST pickable loot within 3 m of the eye). Wanted, ranked:
      0 ammunition for the held weapon while its reserve is under two magazines;
      1 armour, 2 helmet, of a higher level than owned this life (worn on pickup);
      3 ammunition for the other owned weapon (at most two stacks per life);
      4 a weapon while a slot is free, those whose ammunition is listed first;
      5 a swap: while the held weapon is dry (magazine and reserve empty) and no ammunition for an owned weapon is
        listed, a weapon of a type neither owned nor dropped dry this life (those whose ammunition is listed first; a
        dead bot's weapon keeps its magazine), at most once per ``swap_cool`` steps. A swap drops the held weapon at the
        feet, so without these conditions the body swaps back and forth (it0 did 68 swaps in one episode).
    Bandages, medkits and grenades are never wanted: the contract has no use item or throw action, so they would only
    fill the six backpack stacks. Reload is left to the frozen ladder (its keep loaded rule reloads once the reserve
    is above zero); the rung yields to it while the magazine is empty and the reserve is not."""
    name = "ll_loot"
    swap_cool = 150
    seen_m = 30.0

    def __init__(self) -> None:
        self.c = {"picked": 0, "picked_ammo": 0, "picked_armor": 0, "picked_helmet": 0, "picked_weapon": 0,
                  "picked_other": 0, "swaps": 0}
        self.new_life(None)

    def new_life(self, f) -> None:
        self.slots = 1                 # the prelude hands the player one weapon (ADAPTER.md section 1)
        self.armor_lv = 0
        self.helmet_lv = 0
        self.owned: set[str] = set()   # weapon names owned this life (seen in hand or picked up)
        self.ammo_picks: dict[str, int] = {}
        self.last_swap = -10 ** 9
        self.dropped: set[str] = set() # weapon types dropped dry by a swap this life, never taken back
        self.held = None
        self.rows: dict[str, dict[str, Any]] = {}
        self.mem: dict[str, dict[str, Any]] = {}   # every row seen this life, kept while it may still lie there

    @staticmethod
    def _rows(f) -> list[dict[str, Any]]:
        return [r for r in ((f.ob_obs.get("extra") or {}).get("loot_nearby") or [])
                if isinstance(r, dict) and isinstance(r.get("pos"), (list, tuple)) and len(r["pos"]) == 3]

    def observe(self, f) -> list[str]:
        """Loot memory (it2): a row seen this life is remembered; it is forgotten once the body is within ``seen_m`` of
        it (2D) and the list no longer holds it (taken), so loot seen while not wanted can be walked back to later.
        The list holds only rows within 40 m (and at most 20), so beyond ``seen_m`` absence says nothing."""
        listed = {str(r["id"]): r for r in self._rows(f)}
        me = f.b["pos"]
        for k, r in list(self.mem.items()):
            if k not in listed and math.hypot(float(r["pos"][0]) - me[0], float(r["pos"][1]) - me[1]) < f.m(self.seen_m):
                del self.mem[k]
        self.mem.update(listed)
        self.rows = dict(self.mem)
        done = []
        before = self.held
        for e in f.ob_obs.get("events") or []:
            if not isinstance(e, dict) or e.get("type") != "pickup" or e.get("source") != "self":
                continue
            item = str((e.get("detail") or {}).get("item") or "")
            self.c["picked"] += 1
            if item.startswith("weapon."):
                if self.slots >= 2:                    # a swap: the held weapon was dropped
                    self.c["swaps"] += 1
                    self.last_swap = f.t
                    if before:
                        self.owned.discard(before)
                        self.dropped.add(before)
                self.slots = min(2, self.slots + 1)
                self.owned.add(item.split(".", 1)[1])
                self.c["picked_weapon"] += 1
            elif item.startswith("armor."):
                self.armor_lv = max(self.armor_lv, int(item.split(".")[1] or 0))
                self.c["picked_armor"] += 1
            elif item.startswith("helmet."):
                self.helmet_lv = max(self.helmet_lv, int(item.split(".")[1] or 0))
                self.c["picked_helmet"] += 1
            elif item.startswith("ammo."):
                self.ammo_picks[item] = self.ammo_picks.get(item, 0) + 1
                self.c["picked_ammo"] += 1
            else:
                self.c["picked_other"] += 1
            done.append(str(e.get("target")))
            self.mem.pop(str(e.get("target")), None)
            self.rows.pop(str(e.get("target")), None)
        w = f.b.get("weapon")
        if w:
            self.owned.add(w)
        self.held = w
        return done

    def present(self, f, key: str) -> bool:
        return key in self.rows

    @staticmethod
    def _dry(f) -> bool:
        b = f.b
        return b.get("mag") == 0 and b.get("reserve") == 0

    def _want(self, f, r, listed: set) -> tuple[int, str] | None:
        item = str(r.get("item") or "")
        b = f.b
        w = b.get("weapon")
        if item.startswith(LL_NOT_USABLE):
            return None
        if item.startswith("ammo."):
            if w and item == LL_AMMO.get(w):
                mm = b.get("mag_max") or 0
                res = b.get("reserve")
                return (0, "ammo") if isinstance(res, int) and res < 2 * max(mm, 1) else None
            if any(LL_AMMO.get(o) == item for o in self.owned if o != w) and self.ammo_picks.get(item, 0) < 2:
                return 3, "ammo_other"
            return None
        if item.startswith("armor."):
            return (1, "armor") if int(item.split(".")[1] or 0) > self.armor_lv else None
        if item.startswith("helmet."):
            return (2, "helmet") if int(item.split(".")[1] or 0) > self.helmet_lv else None
        if item.startswith("weapon."):
            wt = item.split(".", 1)[1]
            if self.slots < 2 and wt not in self.owned:
                return 4, "weapon"
            if (self._dry(f) and wt not in self.owned and wt not in self.dropped
                    and not any(LL_AMMO.get(o) in listed for o in self.owned)
                    and f.t - self.last_swap >= self.swap_cool):
                return 5, "weapon_swap"             # it3: any type not owned and not dropped (a bot's weapon keeps its magazine)
        return None

    def wants(self, f) -> list[dict[str, Any]]:
        me = f.b["pos"]
        listed = {str(r.get("item")) for r in self.rows.values()}
        out = []
        for key, r in self.rows.items():
            w = self._want(f, r, listed)
            if w is None or not f.ob_avail(key):
                continue
            p = tuple(float(v) for v in r["pos"])
            d = math.hypot(p[0] - me[0], p[1] - me[1])
            ammo_listed = 0 if LL_AMMO.get(str(r.get("item", "")).split(".", 1)[-1]) in listed else 1
            out.append((w[0], ammo_listed if w[1] in ("weapon", "weapon_swap") else 0, d, key,
                        {"key": key, "kind": w[1], "item": r.get("item"), "pos": p, "mode": "use", "reach": f.m(1.5),
                         "needy": self._dry(f) and w[1] in ("ammo", "ammo_other", "weapon", "weapon_swap")}))
        out.sort(key=lambda x: x[:4])
        return [x[4] for x in out]

    def _d3(self, f, r) -> float:
        me = f.b["pos"]
        eye = (me[0], me[1], me[2] + LL_EYE_M)
        return math.dist(eye, tuple(float(v) for v in r["pos"]))

    def guard(self, f, it) -> str | None:
        """The game picks the NEAREST pickable loot, so press only while the target is the nearest row in reach.
        A weapon is always pickable (it swaps with the held one), so a nearer row means step closer first."""
        tgt = self.rows.get(it["key"])
        if tgt is None:
            return "skip"
        dt = self._d3(f, tgt)
        if dt > LL_PICK_M:
            return "closer"
        nearer = [r for k, r in self.rows.items() if k != it["key"] and self._d3(f, r) < dt]
        return "closer" if nearer else None

    def yield_to_ladder(self, f) -> bool:
        b = f.b
        return b.get("mag") == 0 and isinstance(b.get("reserve"), int) and b["reserve"] > 0

    def counts(self) -> dict[str, Any]:
        return {**self.c, "slots": self.slots, "armor_lv": self.armor_lv, "helmet_lv": self.helmet_lv,
                "owned": sorted(self.owned)}


@dataclass(frozen=True)
class ObjDecl:
    """A game's objective skill declaration."""
    version: str                          # the coach version name of this game's skill, e.g. s2.9-loot
    skill: type                           # the Skill subclass
    safe_m: float = 12.0                  # no perceived enemy closer than this to start or continue travelling
    use_safe_m: float = 4.0               # in the interact phase only an enemy this close stops the intention
    progress_m: float = 1.0               # travel must gain this much within no_progress steps
    no_progress: int = 40                 # rung steps without progress before a give up
    timeout: int = 300                    # rung steps in all before a give up
    max_presses: int = 12                 # unanswered use presses before a give up
    closer_steps: int = 10                # steps spent stepping onto a target a guard asked to get closer to
    cool: int = 150                       # cool down steps per failure of a target
    note: str = ""


OBJ_GAMES: dict[str, ObjDecl] = {
    "last_line": ObjDecl(
        version="s2.9-loot", skill=LastLineLoot,
        note="Last Line BR: loot in extra.loot_nearby (the frozen coach reads only extra.items, null under contract_1_4), "
             "use = the game's interact (nearest pickable loot within 3 m of the eye); weapon to ammo from "
             "src/config/weapons.ts; healing items are not actuable (no use item in the contract)."),
}


def versions_of(game: str) -> tuple[str, ...]:
    return (COACH_V_OLD, OBJ_GAMES[game].version) if game in OBJ_GAMES else (COACH_V_OLD,)


_CLS: dict[str, Any] = {}


def make_obj_coach(game: str, caps, seed):
    return obj_class()(caps, seed=int(seed), keep_trace=True, nav_hint=None, decl=OBJ_GAMES[game])


def obj_class():
    if "cls" in _CLS:
        return _CLS["cls"]
    from oq_trial import frozen_coach
    from ufa.contract import MOVE_FORWARD, MOVE_NONE, PITCH_NONE, TURN_NONE
    base = frozen_coach.load()

    class ObjFighter(base):                                    # type: ignore[misc, valid-type]
        """GeneralFighterFourthCheck with the shared go to and interact rung (coach s2.9 objective versions)."""

        def __init__(self, caps=None, seed: int = 0, keep_trace: bool = False, nav_hint=None,
                     decl: ObjDecl | None = None) -> None:
            self.decl = decl
            self.COACH_VERSION = decl.version
            self.skill = decl.skill()
            super().__init__(caps, seed=seed, keep_trace=keep_trace, nav_hint=nav_hint)

        # ------------------------------------------------------------ state
        def reset(self, seed=None) -> None:
            super().reset(seed)
            self.ob_obs: Mapping[str, Any] = {}
            self.skill = self.decl.skill()
            self.ob_log: list[dict[str, Any]] = []            # every done target and every give up
            self.ob_counts = {"done": 0, "gave_up": 0, "steps": 0, "presses": 0}
            self.ob_desire: dict[str, Any] | None = None
            self._ob_new_life()

        def _ob_new_life(self) -> None:
            self.ob_it: dict[str, Any] | None = None
            self.ob_cool: dict[str, int] = {}
            self.ob_fail: dict[str, int] = {}
            self.skill.new_life(self)

        def ob_avail(self, key: str) -> bool:
            return self.ob_cool.get(key, -1) <= self.t

        def perceive(self, obs):
            o = obs or {}
            if "restart_obs_events" in o:
                self._ob_new_life()                            # in-episode restart: a new match, new loot and inventory
            self.ob_obs = o
            return super().perceive(obs)

        def desires(self):
            d = super().desires()
            if self.ob_desire is not None and "objective" not in d:
                d.insert(max(0, len(d) - 1), "objective")
            return d

        def act(self, obs):
            a = super().act(obs)
            it = self.ob_it
            self.last_trace["objective"] = {"version": self.decl.version, "desire": self.ob_desire,
                                            "intention": None if it is None else
                                            {k: it[k] for k in ("kind", "key", "mode", "phase", "since")},
                                            "counts": {**self.ob_counts, **self.skill.counts()}}
            return a

        # ------------------------------------------------------------ the rung
        def _decide_v3(self):
            r = self._ob_rung()
            if r is not None:
                self.f_posture, self.f_why, self.f_travel = "objective", self.why, False
                self.ob_counts["steps"] += 1
                return r
            return super()._decide_v3()

        def _ob_done(self, it, how: str) -> None:
            self.ob_counts["done"] += 1
            self.ob_log.append({"t": self.t, "how": how, "kind": it["kind"], "key": it["key"],
                                "item": it.get("item"), "presses": it["presses"]})
            self.ob_it = None

        def _ob_give_up(self, it, why: str):
            k = it["key"]
            self.ob_fail[k] = self.ob_fail.get(k, 0) + 1
            self.ob_cool[k] = self.t + self.decl.cool * self.ob_fail[k]
            self.ob_counts["gave_up"] += 1
            self.ob_log.append({"t": self.t, "how": "gave_up:" + why, "kind": it["kind"], "key": k,
                                "item": it.get("item"), "presses": it["presses"]})
            self.ob_it = None
            return None

        def _ob_rung(self):
            b, dc, sk = self.b, self.decl, self.skill
            self.ob_desire = None
            done = set(sk.observe(self))
            if not b.get("alive"):
                self.ob_it = None
                return None
            it = self.ob_it
            if it is not None and it["key"] in done:
                self._ob_done(it, "done")
                it = None
            if it is not None and not sk.present(self, it["key"]):
                self.ob_it = it = None                        # taken by someone else, or out of the list
            wants = sk.wants(self)
            if wants:
                w0 = wants[0]
                self.ob_desire = {k: w0.get(k) for k in ("kind", "key", "item")}
            if sk.yield_to_ladder(self):
                return None
            if it is None:
                if not wants:
                    return None
                w0 = wants[0]
                it = self.ob_it = {**w0, "phase": "travel", "since": self.t, "best_d": None, "best_t": 0,
                                   "clock": 0, "presses": 0, "closer": 0}
            else:
                cur = next((w for w in wants if w["key"] == it["key"]), None)
                if cur is None:
                    self.ob_it = None                         # no longer wanted (e.g. the reserve filled up)
                    return None
                it.update(pos=cur["pos"], needy=cur.get("needy"))
            enemy = b.get("enemy")
            near = enemy["dist_m"] if enemy is not None else None
            limit = dc.use_safe_m if (it["phase"] == "interact" or it.get("needy")) else dc.safe_m
            if near is not None and near < limit:
                return None                                   # the fight first; the intention waits
            if self.intention is not None:
                self._drop("preempted_by_objective")
            it["clock"] += 1
            if it["clock"] > dc.timeout:
                return self._ob_give_up(it, "timeout")
            me = b["pos"]
            tgt = it["pos"]
            d = math.hypot(tgt[0] - me[0], tgt[1] - me[1])
            tb = math.degrees(math.atan2(tgt[1] - me[1], tgt[0] - me[0]))
            turn, err = self._turn_toward(tb)
            if d > it["reach"] and it["phase"] == "travel":
                if it["best_d"] is None or d < it["best_d"] - self.m(dc.progress_m):
                    it["best_d"], it["best_t"] = d, it["clock"]
                elif it["clock"] - it["best_t"] > dc.no_progress:
                    return self._ob_give_up(it, "no_progress")
                self.why = f"objective: walking to {it['kind']} {it['key']}"
                esc = self._escape()
                if esc is not None:
                    return "R6_OBJ", "obj_travel", esc
                return "R6_OBJ", "obj_travel", {"move": MOVE_FORWARD if abs(err) < 60 else MOVE_NONE,
                                                "turn": turn, "pitch": self._level_pitch()}
            it["phase"] = "interact"
            self.why = f"objective: at {it['kind']} {it['key']}, {it['mode']}"
            if it["mode"] == "touch":
                it["closer"] += 1
                if it["closer"] > dc.closer_steps * 3:
                    return self._ob_give_up(it, "touch_no_effect")
                return "R6_OBJ", "obj_touch", {"move": MOVE_FORWARD if abs(err) < 60 else MOVE_NONE,
                                               "turn": turn, "pitch": self._level_pitch()}
            g = sk.guard(self, it)
            if g == "skip":
                return self._ob_give_up(it, "guard_skip")
            if g == "closer":
                it["closer"] += 1
                if it["closer"] > dc.closer_steps:
                    return self._ob_give_up(it, "not_nearest")
                return "R6_OBJ", "obj_closer", {"move": MOVE_FORWARD if abs(err) < 60 else MOVE_NONE,
                                                "turn": turn, "pitch": self._level_pitch()}
            it["presses"] += 1
            if it["presses"] > 2 * dc.max_presses:
                return self._ob_give_up(it, "no_effect")
            if it["presses"] % 2 == 1:
                self.ob_counts["presses"] += 1
                return "R6_OBJ", "obj_use", {"use": 1}
            return "R6_OBJ", "obj_wait", {"move": MOVE_NONE, "turn": TURN_NONE, "pitch": PITCH_NONE}

    ObjFighter.__name__ = ObjFighter.__qualname__ = "ObjFighter"
    _CLS["cls"] = ObjFighter
    return ObjFighter
