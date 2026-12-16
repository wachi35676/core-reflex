r"""blue_nebula v5 gate (2026-12-16), helper H1 of the runner lead. A COPY, not an edit: the frozen module custom_2026_12_07.py (v3) and the
v4 module custom_v4_2026_12_16.py stay untouched. This module registers ONE new gate type, BN7V5, for the terms kill, hit, shot and state. It
uses its own step table and its own cache. Oracles stay the frozen BN7BIT (the spec lists the frozen module as a plugin for them).

Source of every rule: the full order table analysis/bn-event-order-2026-12-16/DIAGNOSIS.md section 4 (TABLE.md) and its second reading
analysis/bn-order-table-check-2026-12-16/CHECK.md (D1 to D3, M1 to M3). Rule names below give the table row they repair.

  V5-S   shot against own death (rows S2 to S7, M1). A shot stamped k ran in frame k-1. The body is dead for the shot if a death is stamped before
         k-1, or at k-1 when that death was a suicide (lava, material, fall: handled while the message is read, before the queued shot) or an own
         blast or own pellet (queued before the shot). A death at k-1 by another body or by damage over time comes after the shot: alive.
         The blast rule of v3 is not applied to a throw (M1, grenade shot with the death in the next frame).
  V5-H   hit or kill against own death (rows H2 to H8). Order by stamp, then by place in the event list, for every weapon: the v3 rule that
         counts every same frame blast as after the death goes (H5). In a step that began dead, an event stamped at or after the agent's
         respawn stamp is on a living body (H8); its counters are the empty counters of the new life.
  V5-C   reload from empty (rows C4 to C8, C6, M3). Counted only if the magazine was 0 in the record before. For smg, flamer and zapper
         (90 ms delay: the last round and the automatic reload fit in one step, C7) also when the fired events cover the rest and the fire
         key is down. Why the fire key decides (game.cpp frame order, weapons.cpp checkweapons, game.h canshoot and canreload): in frame 0 the
         shot runs before the reload key is read, and the shot's wait blocks the key reload (canreload needs weapwaited); the key is read only
         in frame 0, so with the fire key down a rise can only be the automatic reload at 0 rounds, which the server counts. With the fire
         key up the rise is a key reload that began with rounds left, and the server does not count it (M3, the extra fired events being kicks).
  V5-K   a kick is written as a shot of the weapon in hand (rows S9, C10). On a living body the falling magazine decides (unchanged). In the
         step of the own death the magazine is not seen: a shotgun event counts only if the timing rule holds (fire value sent, a shell left,
         the stamp on the frame where the weapon stops waiting); if two fit, the first. Any other weapon in the death step needs at least the
         fire value sent and a round left, except the grenade (D268o, second reading READER2-V5-H4.md section 1.1): a grenade is thrown on
         the key's release or at the end of a full cook (weapons.cpp 304-334, cooktime 3000 ms, weapons.h 247-249), so in the death step a
         grenade event counts only with a round left AND either a release (D268o re-read: the fire value SENT in step t-1 and none sent in
         step t, since the adapter clears its press flag on any fired event, a kick included; the event stamped 8(t-1)+1, plus or minus 1)
         or the fire value sent in step t with the key held without a break since the cook began 3000 ms (180 frames) or more before the
         event stamp (full cook, the first fired event that late). A kick while the key holds a cook is not a throw. Touches only P03, P06.
  V5-B   blast_first across a respawn (M2): a hit before the agent's own respawn does not count against "first", because the spawn clears the
         server's sghit stamp (server.cpp 720, 731).
The calls in V5-C (smg branch) and V5-K are fixed here and are not revised after any reading. stats() counts how often each was used.
"""
from __future__ import annotations

from ufa.bugs import AGENT, register_gate
from ufa.adapters.blue_nebula.bugs.custom_2026_12_07 import HIT_HEAD, _common_ok, _count, _need_ok

SEMI = {"pistol", "shotgun", "rifle", "grenade", "mine", "rocket"}   # weapons.h 435, primary fire once per press
FAST = {"smg", "flamer", "zapper"}                                  # delayattack 90 ms (weapons.h 308)
FLAGS = {"S": True, "H": True, "C": True, "K": True, "B": True}     # every repair on; the proof switches one off to name a changed step

_CACHE: dict[int, dict] = {}
STATS: dict[str, int] = {}


def _st(k, n=1):
    STATS[k] = STATS.get(k, 0) + n


def _act(s, t):
    return (s.records[t].get("action") or {}) if t < len(s.records) else {}


def death_kind(evs, di):
    """How the server made the agent's own death: 'other', 'residual by other', 'own blast', 'residual' or 'suicide' (bn_rows.py rule)."""
    x = evs[di]
    d = x.get("detail") or {}
    if x.get("source") not in (None, AGENT):
        return "other" if d.get("weapon") != "none" else "residual by other"
    if d.get("weapon") not in (None, "none"):
        return "own blast"
    return "residual" if any(y.get("type") == "damage_taken" and y.get("tick") == x.get("tick") for y in evs[:di]) else "suicide"


def fire_input(s):
    """The fire value the adapter really sent on every step (a held key on a once per press weapon is sent until one shot has gone)."""
    out, prev, pend = [0], 0, False
    for t in range(1, len(s)):
        f = int(bool(_act(s, t).get("fire")))
        held, prev = f and prev, f
        w = s.me(t - 1).get("weapon")
        if not f:
            pend, v = False, 0
        elif w not in SEMI:
            v = 1
        else:
            if not held:
                pend = True
            v = int(pend)
        out.append(v)
        if any(x.get("type") == "weapon_fired" for x in s.events(t)):
            pend = False
    return out


def can_fire(T, t, tick):
    """Is a shotgun fired event stamped tick a real shot (bn_rows.py rule)? Fire value sent, a shell left, and tick on the first frame of the step
    in which the weapon does not wait: 750 ms after its last shot, 400 ms after a weapon change, 1000 ms after a reload from empty."""
    if not T["FI"][t] or not (T["A"][t - 1] or 0):
        return False
    ready = late = 8 * (t - 1) + 1
    for u in range(t - 1, max(0, t - 16), -1):
        if not T["alive"][u - 1]:
            break
        for x in T["ev"][u]["shots"]:
            if x[0] == "shotgun":
                ready = max(ready, x[1] + 45)
        if T["W"][u] != T["W"][u - 1]:
            ready = max(ready, 8 * (u - 1) + 1 + 24)
        if T["W"][u] == "shotgun" == T["W"][u - 1] and T["A"][u - 1] == 0 and (T["A"][u] or 0) > 0:
            ready, late = max(ready, 8 * (u - 1) + 61), max(late, 8 * (u - 1) + 68)
    return ready - 1 <= tick <= max(ready, late) + 1


def _tab5(s):
    key = (id(s), tuple(sorted(FLAGS.items())))
    if key in _CACHE and _CACHE[key]["s"] is s:
        return _CACHE[key]
    n = len(s)
    life = [s.life_id(t) for t in range(n)]
    alive = [s.alive(t) for t in range(n)]
    W = [s.me(t).get("weapon") for t in range(n)]
    A = [s.me(t).get("ammo_mag") for t in range(n)]
    T = {"s": s, "n": n, "life": life, "alive": alive, "W": W, "A": A, "ev": [], "FI": fire_input(s)}
    ev = T["ev"]
    for t in range(n):
        e = {"nf": {}, "shots": [], "kills": [], "hits": [], "hurtby": set(), "pick": False, "sw": None, "rel0": None, "deaths": [],
             "resp": None, "evs": []}
        if t > 0:
            evs = s.events(t)
            e["evs"] = evs
            for i, x in enumerate(evs):
                ty = x.get("type")
                d = x.get("detail") or {}
                tk = x.get("tick")
                if ty == "weapon_fired" and x.get("source") == AGENT:
                    e["shots"].append((d.get("weapon"), tk, i))
                    e["nf"][d.get("weapon")] = e["nf"].get(d.get("weapon"), 0) + 1
                elif ty == "kill" and x.get("source") == AGENT and not d.get("friendly") and not d.get("self"):
                    e["kills"].append((x.get("target"), d.get("weapon"), int(d.get("flags") or 0), tk, i))
                elif ty == "hit" and x.get("source") == AGENT and not d.get("friendly") and not d.get("self") \
                        and (x.get("amount") or 0) > 0:
                    e["hits"].append((x.get("target"), d.get("weapon"), tk, i))
                elif ty == "damage_taken" and x.get("source") not in (None, AGENT) and not d.get("friendly") \
                        and not d.get("self") and (x.get("amount") or 0) > 0:
                    e["hurtby"].add(x.get("source"))
                elif ty == "pickup":
                    e["pick"] = True
                elif ty == "death" and x.get("target") == AGENT:
                    e["deaths"].append((tk, i))
                elif ty == "respawn" and x.get("target") == AGENT and e["resp"] is None:
                    e["resp"] = tk
            fired = [x for x in e["shots"] if x[0] is not None and x[0] == W[t - 1]]
            death_step = bool(alive[t - 1]) and not alive[t]
            if fired and W[t] == W[t - 1] and (A[t] or 0) < (A[t - 1] or 0):
                pick = [fired[-1]]                                          # frozen selection
                if FLAGS["K"] and death_step:                               # V5-K: the magazine of a dead body is not seen
                    if W[t - 1] == "shotgun":
                        f = [x for x in fired if x[1] is not None and can_fire(T, t, x[1])]
                        _st("V5-K shotgun death steps")
                        if not f:
                            _st("V5-K shotgun death steps, no event fits (no shot)")
                        pick = f[:1]
                    elif W[t - 1] == "grenade":                               # D268o: release or full cook, never a kick while cooking
                        _st("V5-K grenade death steps")
                        k1 = bool(_act(s, t).get("fire"))
                        f = []
                        if (A[t - 1] or 0) > 0:
                            if T["FI"][t - 1] and not T["FI"][t]:            # sent values decide the cook, not the keys (adapter.py 195)
                                f = [x for x in fired if x[1] is not None and abs(x[1] - (8 * (t - 1) + 1)) <= 1][:1]
                                _st("V5-K grenade death steps, release")
                            elif k1 and T["FI"][t]:
                                u = t
                                while u > 1 and _act(s, u - 1).get("fire") and alive[u - 2]:
                                    u -= 1
                                f = [x for x in fired if x[1] is not None and x[1] >= 8 * (u - 1) + 1 + 180]
                                _st("V5-K grenade death steps, key held" + (", full cook" if f else ", no full cook (no throw)"))
                        if not f:
                            _st("V5-K grenade death steps, no throw")
                        pick = f[:1]
                    else:
                        _st("V5-K other weapon death steps")
                        pick = pick if (T["FI"][t] and (A[t - 1] or 0) > 0) else []
                e["shots"] = pick
            else:
                e["shots"] = []
            same = alive[t] and alive[t - 1] and life[t] is not None and life[t] == life[t - 1]
            if same and not e["pick"] and W[t] != W[t - 1] and W[t] is not None:
                e["sw"] = W[t]
            if same and not e["pick"] and W[t] == W[t - 1] and W[t] is not None and isinstance(A[t - 1], int) and isinstance(A[t], int) \
                    and A[t] > A[t - 1]:
                rest = A[t - 1] - e["nf"].get(W[t], 0) <= 0
                if not FLAGS["C"]:
                    if rest:
                        e["rel0"] = W[t]
                elif A[t - 1] == 0:
                    e["rel0"] = W[t]
                elif W[t] in FAST and rest:
                    a = _act(s, t)
                    _st("V5-C fast weapon rise with fired events covering the rest")
                    if a.get("fire"):
                        e["rel0"] = W[t]
                        _st("V5-C fast weapon counted")
        ev.append(e)
    cnt = [None] * n
    c, cur = None, None
    zero = lambda: {"sw": {}, "shot": {}, "rel0": {}, "pk": {}, "hurt": None, "hurtby": {}}
    for t in range(1, n):
        lp = life[t - 1]
        if lp is None:
            cur, c = None, None
        else:
            if lp != cur:
                cur, c = lp, zero()
            _count(c, ev[t - 1], W[t - 1], t - 1)
        if c is None:
            cnt[t] = zero() if (FLAGS["H"] and ev[t]["resp"] is not None) else None   # V5-H: the new life's empty counters
        else:
            cnt[t] = {"sw": dict(c["sw"]), "shot": dict(c["shot"]), "rel0": dict(c["rel0"]), "pk": dict(c["pk"]), "hurt": c["hurt"],
                      "hurtby": dict(c["hurtby"])}
    kt = [(t, k) for t in range(n) for k in ev[t]["kills"]]
    T.update(cnt=cnt, kt=kt)
    _CACHE.clear()
    _CACHE[key] = T
    return T


def alive_shot(T, t, tick):
    """V5-S."""
    if t < 1 or not T["alive"][t - 1] or T["life"][t - 1] is None:
        return False
    evs = T["ev"][t]["evs"]
    for (dt, di) in T["ev"][t]["deaths"]:
        if dt is None or tick is None:
            return False
        if not FLAGS["S"]:
            if dt < tick - 1:          # v4 rule
                return False
            continue
        if dt < tick - 1 or (dt == tick - 1 and death_kind(evs, di) in ("own blast", "suicide")):
            return False
    return True


def alive_ev(T, t, tick, idx, weapon):
    """V5-H, for hits and kills."""
    if t < 1:
        return False
    if not T["alive"][t - 1] or T["life"][t - 1] is None:
        r = T["ev"][t]["resp"]
        return bool(FLAGS["H"] and r is not None and tick is not None and tick >= r)
    for (dt, di) in T["ev"][t]["deaths"]:
        if dt is None or tick is None:
            return False
        if dt < tick or (dt == tick and (di < idx or (not FLAGS["H"] and weapon in ("grenade", "mine", "rocket")))):
            return False
    return True


def _spawn_cut(T, t):
    """(step, stamp) of the agent's latest respawn at or before step t, or None."""
    for u in range(t, 0, -1):
        r = T["ev"][u]["resp"]
        if r is not None:
            return u, r
    return None


def gate_bn7v5(s, P, cfg):
    T = _tab5(s)
    term = cfg["term"]
    weaps = set(cfg.get("weap") or [])
    need = cfg.get("need") or {}
    out = []
    if term == "kill":
        kt = T["kt"]
        for i, (t, k) in enumerate(kt):
            if out and out[-1] == t:
                continue
            if weaps and k[1] not in weaps:
                continue
            if not alive_ev(T, t, k[3], k[4], k[1]):
                continue
            if cfg.get("head") and not (k[2] & HIT_HEAD):
                continue
            if "mk" in cfg:
                prior = sum(1 for j in range(i) if t - kt[j][0] <= cfg["mk"]["steps"])
                if prior + 1 < cfg["mk"]["n"]:
                    continue
            if not _need_ok(T["cnt"][t], need) or not _common_ok(s, T, t, cfg, k[0]):
                continue
            out.append(t)
        return out
    for t in range(1, T["n"]):
        e = T["ev"][t]
        if term == "state":
            if T["alive"][t - 1] and _need_ok(T["cnt"][t], need):
                out.append(t)
            continue
        if term == "shot":
            if not any(w in weaps and alive_shot(T, t, tk) for (w, tk, _i) in e["shots"]):
                continue
            tgt = None
        elif term == "hit":
            hs = [h for h in e["hits"] if (not weaps or h[1] in weaps) and alive_ev(T, t, h[2], h[3], h[1])]
            if not hs:
                continue
            if cfg.get("blast_first"):
                cut = _spawn_cut(T, t) if FLAGS["B"] else None
                prior = False
                for u in range(max(1, t - 3), t):
                    for h in T["ev"][u]["hits"]:
                        if weaps and h[1] not in weaps:
                            continue
                        if cut and (u < cut[0] or (u == cut[0] and (h[2] is None or h[2] < cut[1]))):
                            continue                                   # V5-B: before the respawn, cleared by the spawn
                        prior = True
                if prior:
                    continue
            if cfg.get("tgt2") and len({h[0] for h in hs}) < 2:
                continue
            ok = [h for h in hs if _common_ok(s, T, t, cfg, h[0])]
            if not ok:
                continue
            tgt = ok[0][0]
        else:
            raise ValueError(f"unknown term {term!r}")
        if not _need_ok(T["cnt"][t], need) or not _common_ok(s, T, t, cfg, tgt):
            continue
        out.append(t)
    return out


register_gate("BN7V5", gate_bn7v5, replace=True)
