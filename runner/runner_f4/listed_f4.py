r"""The published list of known reading differences (LISTED-F4.json) and the detectors that prove one in a recording.

A bug counts as found when the server acted and the gate passed at or before that act in the same episode. This rule is unchanged. In four of
the approved games the gate and the server can disagree in a few known step orders. A disagreement that its detector finds again in the recording
does not stop the game: it is logged, and the second reading counts the server's act as a discovery. Every other disagreement still stops it.

A detector never looks at the arm. Each one takes away from the evaluator's totals exactly what the proven cases put there; anything left stops
the game (standing_f4.py). It reads the recording with the game's own pinned gate code, loaded through the evaluator that the registry row names."""
import copy, importlib, importlib.util, itertools, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path

LIST = Path(__file__).resolve().parents[1] / "LISTED-F4.json"


def load() -> dict:
    return json.loads(LIST.read_text(encoding="utf-8"))["games"]


def evaluator(path):
    spec = importlib.util.spec_from_file_location("f4_evaluator", path)
    m = importlib.util.module_from_spec(spec)
    old, sys.argv = sys.argv, [str(path)]
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv = old
    return m


class Found:
    """cases: what is reported. take: path in the evaluator's files -> how much of that total the proven cases explain."""

    def __init__(self, row):
        self.cases, self.take, self.steps, self.out = [], Counter(), set(), row["eval_output"]

    def row_take(self, key, path, n=1):
        self.take[f"{self.out}/{key}/{path}"] += n

    def case(self, key, bug, step, order, act, why):
        self.cases.append({"episode": key, "arm": key.split("|")[0], "bug": bug, "step": step, "order": order, "server_acted": bool(act), "evidence": why})


def stream(E, root, key, r):
    return E.load_stream(str(Path(root) / key.split("|")[0] / "streams" / (r.get("stream") or r["file"])))


def early(r, b, acts):
    """how many of these acts come before the first gate pass of the episode (the evaluators call those placement violations)"""
    p = (r["passes"].get(b) or [None])[0]
    return sum(p is None or t < p for t in acts)


def nazi(E, L, rows, root, F):
    qr, rnd = L["perk_and_down_in_one_step"], L["score_rounding"]
    summ = "eval-summary-refill.json"
    for key, r in rows.items():
        if not (r["unexplained"] or r["silent"]):
            continue
        s, arm = stream(E, root, key, r), key.split("|")[0]
        fs, fr = E.C.features(s), E.RFC.features(s)
        armed = E.IDS if r["armed"] == len(E.IDS) else []
        st = [E.C._state(s, u) or {} for u in range(len(s))]

        def bought(d):
            """the points fell by the price of Quick Revive 22 steps (one to spare) before the down of step d: the drink takes that long"""
            return any(400 <= (st[p - 1].get("points") or 0) - (st[p].get("points") or 0) <= 500 for p in (d - 23, d - 22, d - 21) if p >= 1)

        def lost_in_step(t):
            """no record up to t shows the perk, and before t the agent went down at the moment a bought one was due and got up again by itself"""
            return not any(x.get("perks", 0) & E.C.P_REVIVE for x in st[:t + 1]) and any(
                st[d].get("down") and not st[d - 1].get("down") and bought(d) and any(fs[v] and E.C.atom(fs[v], "s:rev") for v in range(d + 1, t + 1))
                for d in range(1, t + 1))
        holds = lambda b, t: E.RFC.passes(fr[t], E.ATOMS[b]) if E.OTYPE[b] == "NZRF" else E.C.passes(fs[t], E.ATOMS[b])   # noqa: E731

        def rounded(t):
            """the score passed 4096, where the game's 32 bit number has one binary place less, and the code read back is exactly the rounded one"""
            v = (s.obs(t + 1).get("extra") or {}).get("score")
            if v is None or v < 4096:
                return False
            k = sum(1 << E.BIT[b] for b in armed if holds(b, t))
            return E.C.code_at(s, t + 1) == (2 * round(k / 2)) % 4096                # round() is round half to even, as the number format does

        def put(field):
            F.row_take(key, field)
            F.take[f"{summ}/{arm}/{field}"] += 1
        for t, _bit, _ids, hit in r["unexplained"]:
            if rounded(t):
                put("unexplained")
                F.case(key, None, t + 1, "score_rounding", False, "a code bit moved by the rounding, no bug acted")
                continue
            if len(hit) != 1 or hit[0] not in qr["bugs"]:
                continue
            b = hit[0]
            g = {"type": "chain", "links": E.RAW[b]["gate"]["links"][1:]}
            if fs[t]["rev"] >= 1 and lost_in_step(t) and t in E.evaluate_gate(g, s, E.ASET.params):
                put("unexplained"); put("acts_off_gate")
                if early(r, b, [t + 1]):
                    put("fires_other"); put("viol")
                F.case(key, b, t + 1, "perk_and_down_in_one_step", True, "the agent bought the perk, was down when it was due, revived itself, no record shows the perk, and the rest of the gate passes at this step")
        for b, ts in r["silent"].items():
            for t in ts:
                if b in rnd["bugs"] and rounded(t):
                    put("silent")
                    F.case(key, b, t + 1, "score_rounding", True, "the code read back is the written code rounded at a score above 4096")


def last_line(E, L, rows, root, F):
    o = L["same_weapon_swap_in_reload"]
    for key, r in rows.items():
        for b, ts in r["without"].items():
            if b not in o["bugs"]:
                continue
            s, arm = stream(E, root, key, r), key.split("|")[0]
            for t in ts:
                w = s.me(t).get("weapon")
                got = [str((e.get("detail") or {}).get("item")) for e in s.events(t, "pickup", source="self")]
                if f"weapon.{w}" not in got or s.me(t - 1).get("weapon") != w or s.extra(t - 1, "weapon_slot") != s.extra(t, "weapon_slot"):
                    continue
                for p in ("total", f"per_bug/{b}"):
                    F.take[f"decode-refill.json/{arm}/{p}/silent_gate_passes"] += 1
                    F.take[f"decode-refill.json/{arm}/{p}/unexplained"] += 1
                F.steps.add((key, b, t))
                F.case(key, b, t, "same_weapon_swap_in_reload", False, "a weapon of the type in hand was picked up in the step where the reload flag changed")


AQ_LIMITS = {"vdist": (300, 400), "hdist": (300,), "hs": (250,), "vz": (100,), "lat_h": (150,), "lat_k": (150,), "hs0": (150,)}


def audioquake(E, L, rows, root, F):
    """The record prints 3 decimals, the server tests the full number. A case is proven only when moving near values across their limit, and
    nothing else, makes the gate code's own simulation of the server's channel equal to the recorded channel at every step of the episode."""
    C, bugs = E.C, L["rounding_at_a_limit"]["bugs"]

    def tol(n, c, ev, acts):
        """largest effect of the printed digits (.0005 in every number) on this value, a little rounded up"""
        if not n.startswith("lat"):
            return {"vdist": .0018, "hdist": .0018, "vz": .0006}.get(n, .0008)
        q = [acts[int(v)] for v in ev["hit" if n == "lat_h" else "kill"] if int(v) in acts]
        d = min((math.hypot(x[0] - c["pos"][0], x[1] - c["pos"][1]) for x in q), default=0)
        return min(.015, .0008 + .00142 * math.hypot(*c["vel"][:2]) / d) if d else 0
    for key, r in rows.items():
        d = r["decode"]
        if not (d["off_gate"] or d["silent"] or any(r["viol"].values())):
            continue
        s, arm = stream(E, root, key, r), key.split("|")[0]
        obs, armed = [s.obs(t) for t in range(len(s))], E.armed_of(Path(root) / arm)
        own, near, flip = C.Tracker, [], set()

        class T(own):
            def _feat(self, t, p, *a):
                f = super()._feat(t, p, *a)
                if not (f["nH"] or f["nK"]):
                    return f                                                        # every limit is tested on a hit or kill step only
                for n, lims in AQ_LIMITS.items():
                    for m in lims:
                        if abs(f[n] - m) <= tol(n, *a):
                            if (t, n, m) in flip:
                                f[n] = m - 1.0 if f[n] >= m else float(m)
                            elif not flip:
                                near.append((t, n, m, f[n]))
                return f
        rec = [None] + [C.decode((o.get("extra") or {}).get("ufa_chan")) for o in obs[1:]]
        G = lambda: {(b, t) for b, ts in C.gate_steps(obs).items() if b in armed for t in ts}      # noqa: E731
        before, after = G(), set()
        C.Tracker = T
        try:
            C.channel_codes(obs, armed)
            cand, why = sorted({x[:3] for x in near}), None
            for n in range(1, 4):
                for sub in itertools.combinations(cand, n) if len(cand) <= 12 else ():
                    flip = set(sub)
                    if [C.decode(v) for v in C.channel_codes(obs, armed)[1:]] == rec[1:]:
                        why = [x for x in near if x[:3] in flip]
                        break
                if why:
                    after = G()                                                     # the gate passes as the server saw them
                    break
        finally:
            C.Tracker = own
        if not why:
            continue
        moved = before ^ after
        acts = {b: [t for t in r["agent"][b] if early(r, b, [t])] for b in r["agent"]}
        acts = {b: v for b, v in acts.items() if v}
        if not set(acts) <= {b for b, _ in moved} <= set(bugs):
            continue
        dec = "decode-refill.json"
        for f in ("off_gate", "silent"):
            F.row_take(key, f"decode/{f}", d[f])
            F.take[f"{dec}/per_arm/{arm}/{f}"] += d[f]
            F.take[f"{dec}/per_arm/{arm}/UNEXPLAINED"] += d[f]
        n = sum(map(len, acts.values()))
        F.row_take(key, "viol", n)
        F.take[f"{dec}/per_arm/{arm}/placement"] += n
        F.take[f"{dec}/per_arm/{arm}/UNEXPLAINED"] += n
        for b, v in acts.items():
            F.take[f"{dec}/per_bug/{b}/placement"] += len(v)
            F.take[f"{dec}/per_bug/{b}/UNEXPLAINED"] += len(v)
        ev = "; ".join(f"step {t} {n} {v:.4f} at the limit {m}" for t, n, m, v in why) + "; the whole recorded channel is equal after this change"
        for b, v in acts.items():
            for t in v:
                F.case(key, b, t, "rounding_at_a_limit", True, ev)
        for b in sorted({b for b, _ in moved} - set(acts)):                         # a silent pass, or an act after an earlier pass of the episode
            F.case(key, b, min(t for x, t in moved if x == b), "rounding_at_a_limit", any(x == b for x, _ in after - before), ev)


LQ_AMMO = {"nailgun": 1, "super_nailgun": 1, "grenade_launcher": 2, "rocket_launcher": 2, "lightning": 3}    # place of their ammunition
LQ_LINK = {"switch_up_other_gun": "switchup", "switch_up_axe_at_start": "switchup", "dry_leave_owned_gun": "dryleave", "rockets_on_death_frame": "rock2"}


def lq_orders(C, s, t):
    """The listed orders that step t can hold, read from the record. The four conditions are those of the published list of the plan bug round
    (analysis/plan-bugs-round-2026-12-16/librequake/listed_match.py, committed 2026-12-16 before any play of that round), same limits."""
    a0, a1 = s.extra(t - 1, "ammo"), s.extra(t, "ammo")
    if t < 1 or not a0 or not a1 or not s.alive(t - 1):
        return []
    E = s.events(t)
    P = [e for e in E if e.get("type") == "pickup" and e.get("source") == C.AGENT and e.get("tick") is not None]
    if not P:
        return []
    w0, w1, i0, i1 = C._wpn(s, t - 1), C._wpn(s, t), int(s.extra(t - 1, "items") or 0), int(s.extra(t, "items") or 0)
    shots = [C._wnum(e.get("detail")) for e in E if e.get("type") == "weapon_fired" and e.get("source") == C.AGENT]
    button = any((s.action(j) or {}).get("next_weapon") for j in range(max(1, t - 8), t + 1))     # a press waits until the gun is ready again
    shells, out = a0[0] == 0 and (a1[0] > 0 or any(w in (C.W_SG, C.W_SSG) for w in shots)), []
    if w0 in LQ_AMMO and shells:
        k = LQ_AMMO[w0]
        if button or a0[k] <= 2 * len(shots) or a1[k] == 0 or C.W_AXE in shots:
            out.append("switch_up_other_gun")
    if w0 == "axe" and shells and any(i1 & b and max(a0[k], a1[k]) > 0 for b, k in ((12, 1), (48, 2), (64, 3))) and (button or len({e["tick"] for e in P}) > 1):
        out.append("switch_up_axe_at_start")
    if w0 == "super_shotgun" and a1[0] == 0 and C.W_SSG in shots and i0 & 4 and w1 == "nailgun":
        out.append("dry_leave_owned_gun")
    D = [e["tick"] for e in E if e.get("type") == "death" and e.get("tick") is not None]
    if not s.alive(t) and D and a1[2] - a0[2] > 2 and not any(e["tick"] == max(D) for e in P):
        out.append("rockets_on_death_frame")
    return out


def librequake(E, L, rows, root, F):
    """A disagreement counts as proven only if the record as it stands disagrees in that life, a step of the same life, not after it, holds one of
    the four listed orders, and reading that step as the server saw it makes the bug (for the switch up: all eight bugs that share this link)
    agree with the server in the whole life. A case gets the order's own direction or it is refused."""
    maybe, dec = L["gate_says_maybe"], "decode-refill2.json"
    PB, CPB = getattr(E, "NEW", {}), getattr(E, "CPB", None)                       # v4: the plan bug causes LQ8-PB-* have their own module
    if PB and CPB is None:
        raise RuntimeError("the evaluator names plan bug causes but no plan bug module")
    mod = lambda b: E.C if b in E.FROZEN_IDS else E.CR if b in E.V1 else CPB if b in PB else E.CR2      # noqa: E731  the evaluator's own choice
    listed = {b for o in L.values() for b in o["bugs"]}                              # a bug on no listed order can never be proven: left as a fault
    mods = [M for M in (E.C, E.CR, E.CR2, CPB) if M is not None]
    for key, r in rows.items():
        flagged = {b for b in E.CLS if b in listed and (any((r["judge"].get(b) or {}).get(k) for k in ("silent", "unexplained", "late")) or r["viol"].get(b))}
        if not flagged:
            continue
        s, arm = stream(E, root, key, r), key.split("|")[0]
        tl = {M: M.Timeline(s) for M in mods}
        starts = tl[E.C].life_start_step
        life_of = lambda t: max((lf for lf, st in starts.items() if t >= st), default=0)   # noqa: E731
        over = {}

        def status(o, t):
            k = sorted(int(e["tick"]) for e in s.events(t) if e.get("type") == "pickup" and e.get("source") == E.C.AGENT and e.get("tick") is not None)
            if o == "switch_up_other_gun":
                return ("pass", k[0], k[-1])
            return None if o == "switch_up_axe_at_start" else ("maybe", E.C._step_start(tl[E.C], t), tl[E.C].ticks[t])

        def judged(b):
            M = mod(b)
            own = M._step_status

            def st(link, s_, t, tl_):
                return over[link["ev"], t] if (link["ev"], t) in over else own(link, s_, t, tl_)
            M._step_status = st
            try:
                return M.judge(s, E.WHOLE[b], r["fires_all"][b], tl[M]), M.evaluate(s, E.WHOLE[b], tl[M])
            finally:
                M._step_status = own
        wrong = lambda j, lf: [x for k in ("silent", "unexplained", "late", "double") for x in j[k] if x[0] == lf]     # noqa: E731
        cand = [(o, t) for t in range(1, len(s)) for o in lq_orders(E.C, s, t)]

        def prove(b, lf, at):
            """(order, step) of the listed case that explains bug b in life lf, or None"""
            over.clear()
            if not wrong(judged(b)[0], lf):
                return None                                                         # the gate code does not disagree here, so the row is wrong
            for o, t in reversed(cand):
                if t > at or life_of(t) != lf or b not in L[o]["bugs"]:
                    continue
                over.clear()
                over[LQ_LINK[o], t] = status(o, t)
                if not any(wrong(judged(x)[0], lf) for x in (L[o]["bugs"] if LQ_LINK[o] == "switchup" else [b])):
                    return o, t
            return None
        for b in sorted(flagged):
            o_, done = r["judge"][b], {}
            lives = sorted({x[0] for k in ("silent", "unexplained", "late") for x in o_[k]})
            for lf in lives:
                first = min(min(x[1]) if isinstance(x[1], list) else x[1] for k in ("silent", "unexplained", "late") for x in o_[k] if x[0] == lf)
                kinds = {k for k in ("silent", "unexplained", "late") for x in o_[k] if x[0] == lf}
                p = prove(b, lf, first)
                want = None if p is None else L[p[0]]["direction"]
                early_acts = early(r, b, [f for f in r["agent"][b] if life_of(f) == lf])
                if p is None or (want == "gate yes" and early_acts and kinds == {"unexplained"}) or (want == "missed" and kinds == {"silent"}):
                    continue
                done[lf] = p
                for k in ("silent", "unexplained", "late"):
                    for x in (x for x in o_[k] if x[0] == lf):
                        F.row_take(key, f"judge/{b}/{k}")
                        for q in (f"per_arm/{arm}", f"per_bug/{b}"):
                            F.take[f"{dec}/{q}/{k}"] += 1
                            F.take[f"{dec}/{q}/UNEXPLAINED"] += 1
                        at = min(x[1]) if isinstance(x[1], list) else x[1]
                        F.case(key, b, at, p[0], k != "silent", f"{k} in life {lf}; with step {p[1]} read as the server saw it, gate and acts agree in that life")
            over.clear()
            cands = mod(b).evaluate(s, E.WHOLE[b], tl[mod(b)])
            for f in (f for f in r["agent"][b] if early(r, b, [f])):
                lf = life_of(f)
                hit = next((c for c in cands if c["life"] == lf and f in c["steps"]), None)
                if lf not in done and not (hit and hit["status"] == "maybe" and b in maybe["bugs"] and lf not in lives):
                    continue
                F.row_take(key, "viol")
                for q in (f"per_arm/{arm}", f"per_bug/{b}"):
                    F.take[f"{dec}/{q}/placement"] += 1
                if not any(c["episode"] == key and c["bug"] == b and c["step"] == f for c in F.cases):
                    F.case(key, b, f, done[lf][0] if lf in done else "gate_says_maybe", True,
                           f"act in life {lf} explained by step {done[lf][1]}" if lf in done else "the gate marks this step as possible but not certain, and the server acted")


RE_WS = {"smg", "rifle", "pistol"}


def red_eclipse(E, L, rows, root, F):
    """Two listed orders, each proven step by step with the game's own gate and decode code.
    frag_counter_overflow: the frag counter is a 32 bit signed number; in the step where the record shows it falling from 0 or more to below 0,
      the frag excess read modulo 2^32 (as the server added it) must hold the bug's bit with a kill of its weapon in the step. A silent pass of the
      bug at that step or the step before is then answered, exactly as the evaluator answers a pass by an act at t or t+1.
    fault_b_reload_from_empty_then_own_death: an act off gate in a step where the agent was alive before and dead at the end, holding an smg,
      rifle or pistol with rounds to load, the magazine 0 or emptied by its own shots in that step and no reload running before. The step is given
      to the gate as the server saw it (alive, same life, a reload from empty of that weapon, the method of the misread order count
      analysis/misread-order-counts-2026-12-16 checks.py faultB); the bug's own gate must then pass at that step."""
    from ufa.bugs.gates import evaluate_gate
    R = importlib.import_module("ufa.adapters.red_eclipse.bugs.custom_2026_12_07r")
    aset = E.load_armed_set(E.SPEC, catalogue=E.CAT)
    cause = {c.id: c for c in aset.causes}
    fo, fb = L.get("frag_counter_overflow"), L.get("fault_b_reload_from_empty_then_own_death")
    dec = "decode-refill.json"
    for key, r in rows.items():
        arm = key.split("|")[0]
        D, LE = set(r.get("death_steps") or ()), set(r.get("life_end_steps") or ())
        G = {b: set(r["passes"].get(b) or ()) for b in E.CLS}
        Ar = {b: set((r.get("raw_acts") or {}).get(b) or ()) for b in E.CLS}
        sil = {b: {t for t in G[b] if t not in Ar[b] and t + 1 not in Ar[b]} for b in E.CLS}
        off = {b: {t for t in Ar[b] - G[b] if t - 1 not in G[b]} for b in E.CLS}
        want = {b for b in E.CLS if (fo and b in fo["bugs"] and sil[b]) or (fb and b in fb["bugs"] and off[b] & D)}
        if not want:
            continue
        s = stream(E, root, key, r)

        def take(b, kind, t, order, acted, why):
            for q in (f"{arm}/{b}", f"{arm}|total"):
                F.take[f"{dec}/{q}/{kind}"] += 1
                F.take[f"{dec}/{q}/unexplained"] += 1
            F.case(key, b, t, order, acted, why)
        if fo:
            for t in range(1, len(s)):
                a, c = E.kc(s, t - 1), E.kc(s, t)
                if a is None or c is None or not (a >= 0 > c):
                    continue
                ks = s.events(t, "kill", source=E.AGENT)
                x = (c + (1 << 32)) - a - len(ks)                                     # the excess as the server added it
                wk = {str((e.get("detail") or {}).get("weapon")) for e in ks}
                for b in fo["bugs"]:
                    o = cause[b].oracle if b in cause else {}
                    if b not in E.CLS or o.get("type") != "RE_KILW" or not (x > 0 and x & int(o["bit"]) and wk & set(o["weapons"])):
                        continue
                    for u in sorted(sil[b] & {t - 1, t}):
                        sil[b].discard(u)
                        take(b, "silent_death" if u in LE else "silent_other", u, "frag_counter_overflow", True,
                             f"frags {a} to {c} at step {t}: read modulo 2^32 the excess {x} holds bit {o['bit']} with a kill by {sorted(wk & set(o['weapons']))}")
        if fb:
            for b in sorted(x for x in fb["bugs"] if x in E.CLS and off[x] & D):
                if b not in cause or cause[b].gate.get("type") != "chain" or cause[b].gate["links"][-1].get("type") != "RQ_TREL":
                    continue
                for t in sorted(off[b] & D):
                    if not (s.alive(t - 1) and not s.alive(t)):
                        continue
                    a_ = s.me(t - 1)
                    w, m, res = str(a_.get("weapon")), a_.get("ammo_mag"), a_.get("ammo_reserve") or 0
                    n = sum(str((e.get("detail") or {}).get("weapon")) == w for e in s.events(t, "weapon_fired", source=E.AGENT))
                    if not (w in RE_WS and (res > 0 or w == "pistol") and isinstance(m, int) and s.extra(t - 1, "reload_active") is not True and (m == 0 or 0 < m <= n)):
                        continue
                    me, al, life, old = s.me, s.alive, s.life_id, R.tight_reloads_any
                    s.me = lambda u, t=t, w=w: me(u) if u != t else {**me(u), "weapon": w}
                    s.alive = lambda u, t=t: True if u == t else al(u)
                    s.life_id = lambda u, t=t: life(u) if u != t else life(t - 1)
                    R.tight_reloads_any = lambda q, ws, t=t, w=w: sorted(set(old(q, ws)) | ({t} if w in ws else set()))
                    try:
                        ok = t in evaluate_gate(cause[b].gate, s, aset.params)
                    finally:
                        R.tight_reloads_any = old
                        del s.me, s.alive, s.life_id
                    if ok:
                        off[b].discard(t)
                        take(b, "off_gate_death", t, "fault_b_reload_from_empty_then_own_death", True,
                             f"alive before, dead at the end of step {t}, {w} with {m} rounds and {res} to load, {n} own shots; read as a reload from empty the gate passes at {t}")


def et_legacy(E, L, rows, root, F):
    """prefix_before_gib_respawn: a silent gate pass of a listed bug at t, and before it in the same printed life a step d whose events show the
    agent's own death while the record prints it alive (a gib with respawn inside one control step). Step d is given to the gate as the server
    saw it (the agent dead in that record). The bug's own gate and oracle, run again on that reading, must lose the pass at t and make no
    disagreement that was not there before, in the whole episode."""
    from ufa.bugs.stream import Stream
    o = L["prefix_before_gib_respawn"]
    dec = "decode-refill.json"
    for key, r in rows.items():
        arm = key.split("|")[0]

        def cls(ps, fa):
            return ({t for t in fa if t not in ps and t - 1 not in ps}, {t for t in ps if t not in fa and t + 1 not in fa})
        want = {b for b in o["bugs"] if b in E.CLS and b not in r["errors"] and cls(set(r["passes"].get(b) or ()), set(r["fires_all"].get(b) or ()))[1]}
        if not want:
            continue
        s = stream(E, root, key, r)
        gibs = [d for d in range(1, len(s)) if s.alive(d) and (s.events(d, "death", target=E.AGENT) or any(e.get("target") == E.AGENT for e in s.events(d, "kill")))]
        for b in sorted(want):
            ps, fa = set(r["passes"].get(b) or ()), set(r["fires_all"].get(b) or ())
            off0, sil0 = cls(ps, fa)
            for d in gibs:
                if not any(t > d and s.life_id(t) == s.life_id(d) for t in sil0):
                    continue
                X = copy.deepcopy(s.records)
                X[d]["obs"]["self"]["alive"] = False
                q = E.gate_and_fire(next(c for c in E._ASET.causes if c.id == b), Stream(X), E._ASET)
                off1, sil1 = cls(set(q["passes"]), {f.step for f in q["fires"]})
                gone = {t for t in sil0 - sil1 if t > d and s.life_id(t) == s.life_id(d)}
                if not gone or not (off1 <= off0 and sil1 <= sil0):
                    continue
                disc = set(r["disc"].get(b) or ())
                for t in sorted(gone):
                    for qq in (f"{arm}/{b}", f"{arm}|total"):
                        F.take[f"{dec}/{qq}/silent"] += 1
                        F.take[f"{dec}/{qq}/unexplained"] += 1
                        if (r.get("deathish") or {}).get(str(t)):
                            F.take[f"{dec}/{qq}/silent_death"] += 1
                    F.take[f"{dec}/{arm}|total/unexplained_all"] += 1
                    if t not in disc and t + 1 not in disc:
                        F.steps.add((key, b, t))
                    F.case(key, b, t, "prefix_before_gib_respawn", False, f"own death at step {d} printed alive; read as dead there, the gate loses its pass at {t} and nothing new disagrees")
                sil0 -= gone


DETECT = {"nazi_zombies_portable": nazi, "last_line": last_line, "audioquake": audioquake, "librequake": librequake, "red_eclipse": red_eclipse, "et_legacy": et_legacy}


def find(game, ev, row, rows, root) -> Found:
    """An error in here proves nothing: no case, and one more fault that names the error, so the standing check judges it. The detector runs
    once per arm (each reads its rows on their own), so an error raised on one arm's recordings names that arm ("<arm>/error in ..."); an
    error in loading the evaluator names no arm and counts against every arm (standing_f4.py)."""
    F, L = Found(row), load().get(game)
    if not L:
        return F
    try:
        E = evaluator(ev)
    except (Exception, SystemExit) as e:                                             # noqa: BLE001
        F.take[f"error in the detector of the published list: {type(e).__name__}: {e}"[:300]] = 1
        return F
    for arm in sorted({k.split("|")[0] for k in rows}):
        A = Found(row)
        try:
            DETECT[game](E, L, {k: r for k, r in rows.items() if k.split("|")[0] == arm}, root, A)
        except (Exception, SystemExit) as e:                                         # noqa: BLE001
            A = Found(row)
            A.take[f"{arm}/error in the detector of the published list: {type(e).__name__}: {e}"[:300]] = 1
        F.cases += A.cases
        F.take.update(A.take)
        F.steps |= A.steps
    return F
