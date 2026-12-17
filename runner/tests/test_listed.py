r"""Offline end to end test of the "listed cases" rule (LISTED-F4.json, listed_f4.py). No game starts.

For each of the four games one seed group of a lone player is copied from the game's recorded confirmation leg into a scratch folder, once under
its own name and once as split_v3. The recording of an episode is edited so that it shows a listed order as the game and the recorder would leave
it: the record changes, and the bug channel is written again from the server's own rule (checked first: on the unedited recording this gives the
recorded channel back exactly). Then evaluate_f4.main() runs as after a real run: the game's REAL evaluator, the standing check, the detectors and
both readings. Only the stop folder is a scratch one.

  test_listed.py <game> [case ...]      one game in one process (each game has its own ufa package); writes tests/listed-result.json"""
import copy, gzip, itertools, json, math, os, random, re, shutil, sys, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "runner_f4"))
import common_f4 as C, evaluate_f4 as EV, listed_f4 as L, standing_f4 as S
GAME, ONLY = sys.argv[1], sys.argv[2:]
_pins, _sha = json.loads(C.PINS.read_text(encoding="utf-8")), C.sha                        # 4.5: LISTED-F4.json may differ from its pin until the lead
PIN_HELD = _sha(C.LISTED) == _pins["listed_sha256"]                                         # re-pins it; the test then reads it as if the pin held
C.sha = lambda q: _pins["listed_sha256"] if Path(q).resolve() == Path(C.LISTED).resolve() else _sha(q)
REG = json.loads(C.REGISTRY.read_text())["games"]; ROW = REG[GAME]; LIST = L.load()[GAME]
_FZ = json.loads(Path(C.role(ROW, "freeze")).read_text())
LEG = Path(_FZ["sources"][-1]["armed"]).parent if "sources" in _FZ else {               # 4.5: the librequake v4 freeze names no legs; its
    "librequake": Path(r"D:\fps-slr\core-mix-2026-12-06\librequake\planbugs-2026-12-16\pb-armed-PB1C")}[GAME]   # confirmation leg (brief)
TOP = C.OUT / "tests45" / "listed-test" / GAME; OUTF = Path(__file__).with_name("listed-result-4.5b.json"); REALSTOP = C.OUT / "standing-stop"
stops = lambda: sorted(x.name for x in REALSTOP.glob("*")) if REALSTOP.exists() else None
BEFORE = stops(); C.stop_file = lambda g: TOP / "standing-stop" / f"{g}.json"
E = L.evaluator(C.role(ROW, "evaluator"))
from ufa.bugs.stream import Stream                                                                  # the evaluator put its own worktree on the path
LONE = ("coach5l_v3", "reflex_v3", "coach", "random"); RES, KEPT = {}, {b for v in ROW["kept"].values() for b in v}


# ------------------------------------------------------------------ folders and recordings
def read(p):
    X = [json.loads(x) for x in gzip.open(p, "rt", encoding="utf-8")]
    return [x for x in X if "obs" not in x], [x for x in X if "obs" in x]


def source(arm, g, e):
    return sorted((LEG / arm / "streams").glob(f"*_g{g}_e{e}.a*.jsonl.gz"))[-1]


def rec(arm, g, e):
    assert arm in LONE and not C.is_reserved(int(g), json.loads(C.REGISTRY.read_text()), GAME)
    return read(source(arm, g, e))[1]


def base(arm, g):
    """a unit folder with the three episodes of one group, under the player's own name and as split_v3"""
    root = TOP / f"base-{arm}-{g}"
    if root.exists():
        return root
    for x in LEG.iterdir():
        if x.is_file() and x.name in ("batch.json", "DONE"):
            root.mkdir(parents=True, exist_ok=True); shutil.copy2(x, root / x.name)
    for new in (arm, "split_v3"):
        for p in (LEG / arm).rglob("*"):
            m = re.search(r"_g(\d+)", p.name)
            if not p.is_file() or "__pycache__" in p.parts or (m and int(m[1]) != g) or p.stat().st_size > 4e8:
                continue
            q = root / new / str(p.relative_to(LEG / arm)).replace(arm, new); q.parent.mkdir(parents=True, exist_ok=True); b = p.read_bytes()
            if p.suffix in (".json", ".jsonl"):
                ln = [x for x in b.decode("utf-8").splitlines(keepends=True) if p.suffix == ".json" or not x.startswith("{") or json.loads(x).get("group", g) == g]
                b = "".join(ln).replace(arm, new).encode("utf-8")
            elif p.name.endswith(".gz"):
                b = gzip.compress(gzip.decompress(b).replace(arm.encode(), new.encode()), 1)
            q.write_bytes(b)
    for new in (arm, "split_v3"):                                                         # 4.5b (F6): a confirmation leg has no runner record;
        (root / new / "runner_f4.json").write_text(json.dumps({"rc": 0, "note": "test fixture"}))   # the fixture says the runner ended with rc 0
    (root / "unit-f4.json").write_text(json.dumps({"unit": {"game": GAME, "mode": "armed", "arms": [arm, "split_v3"]}}))   # 4.5b (F7): the unit names its arms, else
                                                                                       # the five confirmatory arms are judged and the absent ones make exit 4
    return root


def run(name, arm, g, edits, want, listed=(), own=None, reuse=False, left_as=None, note=""):
    """edits: episode -> records. want: "scored" or "stopped". listed: the cases that must be logged, {(episode, bug, step, order, server acted)}.
    own: the faults the real evaluator itself must report, exactly. left_as: an earlier case whose remaining faults must be the same."""
    if ONLY and name not in ONLY and not reuse:
        return
    t0, root = time.time(), TOP / f"case-{arm}"
    if not reuse:
        shutil.rmtree(root, ignore_errors=True); shutil.copytree(base(arm, g), root)
        for e, X in edits.items():
            for new in (arm, "split_v3"):
                p = next((root / new / "streams").glob(f"*_g{g}_e{e}.a*.jsonl.gz")); h, _ = read(p)
                p.write_bytes(gzip.compress("".join(json.dumps(x) + "\n" for x in h + X).encode("utf-8"), 1))
    for p in (root / "standing-f4.json", root / "kept-f4.json", C.stop_file(GAME)):
        p.unlink(missing_ok=True)
    try:
        rc = EV.main(["--game", GAME, "--root", str(root)])
    except C.Refused as e:
        rc = str(e)
    rows = json.loads((root / ROW["eval_output"]).read_text()); st = json.loads((root / "standing-f4.json").read_text()); kf = root / "kept-f4.json"; ck = {}
    ck["evaluator errors none"] = not any(r.get("errors") for r in rows.values())
    cases = lambda a: sorted([int(x["episode"].split("|")[2]), x["bug"] or "", x["step"], x["order"], x["server_acted"]] for x in st["listed"] if x["arm"] == a)
    ck["listed as expected"] = cases(arm) == sorted([e, b or "", t, o, bool(s)] for e, b, t, o, s in listed)
    ck["same for both agent names"] = cases(arm) == cases("split_v3")
    if own is not None:
        have = {a: {(int(k.split("|")[2]), *x) for k, r in rows.items() if k.startswith(a + "|") for x in OWN(r)} for a in (arm, "split_v3")}
        ck["the evaluator reports exactly the edited faults"] = have[arm] == have["split_v3"] == set(own)
        if have[arm] != set(own): print("   evaluator", sorted(have[arm]), "\n   expected ", sorted(own))
    if want == "stopped":
        ck["stopped, stop file, no kept file"] = rc == 7 and C.stop_file(GAME).exists() and not kf.exists() and not st["pass"] and st["faults"] > 0
        if left_as:
            ck["what stops it is the unlisted fault alone"] = st["first"] == RES[left_as]["_first"]
    else:
        ck["scored, no stop file"] = rc == 0 and kf.exists() and not C.stop_file(GAME).exists() and st["pass"] and st["faults"] == 0
        if kf.exists():
            k = json.loads(kf.read_text()); ok1 = ok2 = ok3 = True
            for key, r in rows.items():
                fl = lambda d: {b for v in d[key].values() for b in v}; main, two = fl(k["kept"]), fl(k["kept_second_reading"])
                add = {x["bug"] for x in st["listed"] if x["episode"] == key and x["server_acted"]} & KEPT
                ok1 &= main == {b for b, v in r["disc"].items() if v and b in KEPT}
                ok2 &= two == main | add
                ok3 &= two == ({b for b in KEPT if ACTED(r, b)} | add)
            ck["main reading is the frozen count"], ck["second reading adds the listed acts and nothing else"], ck["second reading is every bug the server acted on"] = ok1, ok2, ok3
            n = {}
            for x in st["listed"]: n.setdefault(x["arm"], {}).setdefault(x["order"], 0); n[x["arm"]][x["order"]] += 1
            ck["logged per agent"] = k["listed_per_arm"] == n and k["complete"]
    ok = all(ck.values())
    RES[name] = {"pass": ok, "want": want, "source": f"{arm} group {g}", "listed": cases(arm), "failed checks": [a for a, v in ck.items() if not v], "seconds": round(time.time() - t0), "_first": st["first"]}
    if note: RES[name]["note"] = note
    print("PASS" if ok else "FAIL", GAME, name, f"listed {cases(arm)[:6]}", "" if ok else (RES[name]["failed checks"], rc, st["faults"], st["first"][:4]), f"{time.time() - t0:.0f} s", flush=True)


def errors(arm, g):
    """what an error inside a detector does: the evaluator's files of the last case (a listed one) are used again"""
    keep, old, ev = EV.run_evaluator, L.DETECT[GAME], L.evaluator
    def boom(*a): raise KeyError("test")
    def out(*a): raise SystemExit("refused: test")
    def half(E_, L_, rows, root, F): old(E_, L_, rows, root, F); raise ValueError("after the cases were found")
    EV.run_evaluator = lambda game, row, root, mode: root / row["eval_output"]
    try:
        for nm, d, e in (("an error in the detector", boom, ev), ("an error after the detector proved its cases", half, ev), ("the evaluator refuses to load in the detector", old, out)):
            L.DETECT[GAME], L.evaluator = d, e; run(nm, arm, g, {}, "stopped", reuse=True)
            st_ = json.loads((TOP / f"case-{arm}" / "standing-f4.json").read_text())                 # 4.5: every fault, not only the first 40
            allf = [x for v in (st_.get("faults_per_arm") or {}).values() for x in v] or RES[nm]["_first"]
            RES[nm]["pass"] &= any("error in the detector" in x[0] for x in allf)
    finally:
        EV.run_evaluator, L.DETECT[GAME], L.evaluator = keep, old, ev


# ------------------------------------------------------------------ nazi_zombies_portable
def nazi():
    global OWN, ACTED
    K, F = E.C, E.RFC; W32 = K.F32; qr, rnd = LIST["perk_and_down_in_one_step"]["bugs"], LIST["score_rounding"]["bugs"]; x = lambda X, t: X[t]["obs"]["extra"]
    OWN = lambda r: [("unexplained", t, j) for t, j, *_ in r["unexplained"]] + [("silent", t, b) for b, v in r["silent"].items() for t in v]
    ACTED = lambda r, b: b in r["acts"]

    def server(X):
        """steps where each armed bug acts by the server's own rule (the step test on the states of t-1 and t), and the code it writes"""
        s = Stream(X); fs, fr = K.features(s), F.features(s)
        P = {b: [t for t in range(len(X)) if (F.passes(fr[t], E.ATOMS[b]) if E.OTYPE[b] == "NZRF" else K.passes(fs[t], E.ATOMS[b]))] for b in E.IDS}
        code = [0] * len(X)
        for b, v in P.items():
            for t in v: code[t] |= 1 << E.BIT[b]
        return P, code

    def write(X, whole=None):
        """the score as the game leaves it: the whole number, plus the code of the step before in a 32 bit number (which rounds above 4096)"""
        for t, n in enumerate(whole or [math.floor(x(X, u)["score"]) for u in range(len(X))]): x(X, t)["score"] = n
        P, code = server(X)
        for t in range(1, len(X)): x(X, t)["score"] = float("%.9g" % W32(W32(x(X, t)["score"]) + W32(code[t - 1] / 4096)))
        return P, code

    def hide_perk(X, buy=True):
        """Quick Revive is never shown: the agent goes down in the step that gives it. buy: the purchase then lies 22 steps before the down."""
        for d in [t for t in range(1, len(X)) if x(X, t)["downed"] and x(X, t - 1)["perks"] & K.P_REVIVE and not x(X, t - 1)["downed"]]:
            on = max(t for t in range(1, d) if x(X, t)["perks"] & K.P_REVIVE and not x(X, t - 1)["perks"] & K.P_REVIVE)
            p = max(t for t in range(1, on) if x(X, t - 1)["points"] - x(X, t)["points"] == 500)
            for u in range(p, d - 22) if buy else (): x(X, u)["points"] += 500
            for u in range(on, d): x(X, u)["perks"] &= ~K.P_REVIVE
        return X

    def perk_cases(X, e):
        P, _ = write(X); acts = [(b, t) for b in qr for t in P[b] if t < len(X) - 1 and not any(x(X, u)["perks"] & K.P_REVIVE for u in range(t + 1))]
        return [(e, b, t + 1, "perk_and_down_in_one_step", True) for b, t in acts], [(e, "unexplained", t, E.BIT[b]) for b, t in acts]
    for a in LONE:                                                            # the server's rule gives the recorded scores back, every step
        for p in sorted((LEG / a / "streams").glob("*.gz"))[:6]:
            X = read(p)[1]; Y = copy.deepcopy(X); write(Y); assert [x(X, t)["score"] for t in range(1, len(X))] == [x(Y, t)["score"] for t in range(1, len(X))], p
    A, seen = "coach5l_v3", set()
    for g, es in ((562607, (0, 1)), (562608, (0, 1, 2))):
        run(f"e unedited, group {g}", A, g, {}, "scored", own=())
        ed, li, ow = {}, [], []
        for e in es:
            X = hide_perk(rec(A, g, e)); l, o = perk_cases(X, e); ed[e] = X; li += l; ow += o
        seen |= {b for _, b, *_ in li}; run(f"a perk and down in one step, group {g}", A, g, ed, "scored", li, ow)
        if g == 562607: e1, l1, o1 = ed, li, ow
    # the one listed bug that no recorded episode reaches: at a listed hit the agent runs and the zombie stands between the distance bands
    X = copy.deepcopy(e1[0]); s = Stream(X); fs = K.features(s)
    t = next(t for b, t in ((b, t - 1) for e, b, t, *_ in l1 if e == 0) if b == "NZE-P05" and not any(K.passes(fs[t], E.ATOMS[q]) for q in ("NZE-RP15",)))
    st = {u: {a["id"]: a for a in X[u]["obs"]["actors"]} for u in (t - 1, t)}; me = lambda u: X[u]["obs"]["self"]["pos"]
    me(t)[0] = me(t - 1)[0] + 30.0
    for i, a in st[t - 1].items():
        if (a.get("hp") or 0) > 0 and (i not in st[t] or st[t][i]["hp"] < a["hp"]):
            for u in (t - 1, t): st[u][i]["pos"] = [me(u)[0] + 150.0, me(u)[1], me(u)[2]]
    l, o = perk_cases(X, 0); seen |= {b for _, b, *_ in l}; assert any(b == "NZRF-RP04" for _, b, *_ in l)
    run("a perk and down in one step, with NZRF-RP04", A, 562607, {0: X}, "scored", l, o, note="agent and zombie positions of one hit moved, so that the hit meets this bug")
    assert seen == set(qr), set(qr) - seen
    # b) the same bugs, another cause
    X = hide_perk(rec(A, 562607, 0), buy=False); _, o = perk_cases(X, 0)
    run("b no purchase 22 steps before the down, the perk is just missing in the record", A, 562607, {0: X}, "stopped", (), o)
    X = copy.deepcopy(e1[0]); b, t = "NZE-P08", next(t - 1 for e, b, t, *_ in l1 if b == "NZE-P08" and e == 0)
    y = lambda t, d: x(X, t).update(score=x(X, t)["score"] + d * (1 << E.BIT[b]) / 4096)
    y(t + 1, -1); y(t + 4, 1)
    run("b the act of the revive comes three steps late", A, 562607, {0: X}, "stopped", [z for z in l1 if z[0] == 0 and z[1] != b],
        [z for z in o1 if z[0] == 0 and z[1:] != ("unexplained", t, E.BIT[b])] + [(0, "unexplained", t + 3, E.BIT[b])])
    X = copy.deepcopy(e1[0]); u = next(t for t in range(len(X)) if x(X, t)["downed"]) - 3; x(X, u)["perks"] |= K.P_REVIVE; write(X)
    run("the same episode with one record that shows the perk: the gate passes, no case", A, 562607, {0: X}, "scored", (), ())
    # c), d) another bug disagrees: a recorded act of it is missing
    def drop(X, e, q=lambda b: b not in rnd and b not in qr):
        P, code = server(X); b, t = next((b, t) for b in E.IDS if q(b) for t in P[b] if t < len(X) - 1 and not any(b2 != b and E.BIT[b2] == E.BIT[b] and t in P[b2] for b2 in E.IDS) and b not in qr)
        x(X, t + 1)["score"] -= (1 << E.BIT[b]) / 4096; return (e, "silent", t, b)
    X = rec(A, 562607, 1); f = drop(X, 1); run("c another bug is silent", A, 562607, {1: X}, "stopped", (), [f])
    X1 = copy.deepcopy(e1[1]); f1 = drop(X1, 1)
    run("d a listed case and an unlisted fault, other episode and same episode", A, 562607, {0: e1[0], 1: X1}, "stopped", l1, o1 + [f1], left_as="c another bug is silent")
    # score rounding: the whole number lies at 3400 at the step of the pass, the step after adds 800 (a nuke under double points)
    def lift(X, t):
        n = [math.floor(x(X, u)["score"]) for u in range(len(X))]; d = 3400 - n[t]; return write(X, [v + d + 800 * (u > t) for u, v in enumerate(n)])
    def rounding(e, P, code, t):
        k, r = code[t], (2 * round(code[t] / 2)) % 4096; own = [b for b in E.IDS if t in P[b]]
        s = [(e, b, t + 1, "score_rounding", True) for b in own if not r >> E.BIT[b] & 1]; j = [i for i in range(12) if r >> i & 1 and not k >> i & 1]
        return s + [(e, None, t + 1, "score_rounding", False) for _ in j], [(e, "silent", t, b) for _, b, *_ in s] + [(e, "unexplained", t, i) for i in j]
    cover, legs, r04, miss = set(), [], None, set()
    for a in ("reflex_v3", "coach5l_v3"):
        for p in sorted((LEG / a / "streams").glob("*.gz")):
            g, e = map(int, re.search(r"_g(\d+)_e(\d+)", p.name).groups()); X = read(p)[1]; P, code = server(X)
            for t in range(40, len(X) - 1):
                if not code[t] & 1: continue
                l, o = rounding(e, P, code, t); bugs = {b for _, b, *_ in l if b}
                if not bugs <= set(rnd): miss |= bugs - set(rnd); r04 = r04 or (a, g, e, t, sorted(bugs - set(rnd))); continue
                if bugs - cover and not any(x_[:3] == (a, g, e) for x_ in legs): cover |= bugs; legs.append((a, g, e, t))
    for (a, g), v in itertools.groupby(sorted(legs), key=lambda z: z[:2]):
        ed, li, ow = {}, [], []
        for _, _, e, t in v: X = rec(a, g, e); P, code = lift(X, t); l, o = rounding(e, P, code, t); ed[e] = X; li += l; ow += o
        run(f"a score rounding, {a} group {g}", a, g, ed, "scored", li, ow, note="the score is lifted: no recorded score comes near 4096"); last = (a, g, e, t, X, li)
    RES["score rounding: listed bugs seen"] = {"pass": True, "covered": sorted(cover), "not reachable in these recordings": sorted(set(rnd) - cover)}
    a, g, e, t, X, li = last; Y = copy.deepcopy(X); x(Y, t + 1)["score"] = float(math.floor(x(Y, t + 1)["score"])) + 1024 / 4096
    run("b score above 4096, but another code than the rounded one", a, g, {e: Y}, "stopped")
    Y = rec(a, g, e); P, code = server(Y); b = next(b for b in rnd if t in P[b] and E.BIT[b] == 0); x(Y, t + 1)["score"] -= 1 / 4096
    run("b the same bit is missing at a score below 4096", a, g, {e: Y}, "stopped", (), [(e, "silent", t, b)])
    if r04:
        a, g, e, t, w = r04; X = rec(a, g, e); P, code = lift(X, t); l, o = rounding(e, P, code, t)
        run("a bug that the rounding also silences but that is not on the list", a, g, {e: X}, "stopped", [z for z in l if z[1] in rnd or not z[1]], o, note=f"{w} at step {t}: the game stops, LISTED-F4.json does not name it")
        RES["a bug that the rounding also silences but that is not on the list"]["bugs of this kind in these recordings"] = sorted(miss)
    X = hide_perk(rec(A, 562607, 0)); l, o = perk_cases(X, 0); run("a perk again, for the error test", A, 562607, {0: X}, "scored", l, o); errors(A, 562607)


# ------------------------------------------------------------------ last_line
def last_line():
    global OWN, ACTED
    LL, bugs, O = E.LLC, LIST["same_weapon_swap_in_reload"]["bugs"], "same_weapon_swap_in_reload"; aset = E.load_armed_set(E.SPEC, catalogue=E.CATALOGUE, check_catalogue=True)
    OWN = lambda r: [(b, t) for f in ("without", "outside") for b, v in r[f].items() for t in v]
    ACTED = lambda r, b: bool(r["agent"].get(b))
    ALL = E.KEPT; BITS = {b: E.CC[b]["oracle"] for b in ALL}; own_picks = lambda o: [v for v in o["obs"]["events"] if v.get("type") == "pickup" and v.get("source") == "self"]

    def passes(X):
        s = Stream(X); return {b: set(E.gate_and_fire(aset.cause(b), s, aset)["passes"]) for b in ALL}

    def toggle(X, b, t):
        """bug b acts (or no longer acts) in step t: its bit of the kill counter is the other way round until the life ends"""
        for u in range(t, next(z for a, z in Stream(X).lives() if a <= t <= z) + 1):
            x = X[u]["obs"]["extra"]; d = x["stats"] if BITS[b]["type"] == "LLRF_BIT" else x; k = int(d["kills"]); d["kills"] = type(d["kills"])(k ^ (1 << BITS[b]["bit"]))

    def server(X, X0, silent):
        """the game runs the gate's own rule on these numbers; it stays silent only where no reload of its own started or ended (silent)"""
        P0, P1 = passes(X0), passes(X); acts = {b: P1[b] - {t for q, t in silent if q == b} for b in ALL}; assert all(t in P1[b] for b, t in silent), silent
        for b in ALL:
            for t in sorted(P0[b] ^ acts[b]): toggle(X, b, t)
        return X
    EVT = next(copy.deepcopy(v) for a in LONE for p in sorted((LEG / a / "streams").glob("*.gz")) for o in read(p)[1] for v in own_picks(o) if str(v["detail"]["item"]).startswith("weapon."))

    def pick(X, t, w=None):
        v = copy.deepcopy(EVT); v["detail"]["item"] = "weapon." + (w or X[t]["obs"]["self"]["weapon"]); assert not own_picks(X[t]); X[t]["obs"]["events"].append(v)
    for a in LONE:                                                            # the counter's bits are exactly the gate's passes
        for p in sorted((LEG / a / "streams").glob("*.gz"))[:3]:
            X = read(p)[1]; s = Stream(X); P = passes(X); assert all(P[b] == {f.step for f in E.evaluate_oracle(aset.cause(b).oracle, s, aset.params)} for b in ALL), p
    A, g, other = "coach5l_v3", 562906, lambda w: "rifle" if w != "rifle" else "smg"
    run("e unedited", A, g, {}, "scored", own=())

    def swap(X0, silent):
        X = copy.deepcopy(X0)
        for t in sorted({t for _, t in silent}): pick(X, t)
        return server(X, X0, silent)
    R1 = rec(A, g, 1); R2 = rec(A, g, 2); s1, s2 = [("LL-P7-01", 546), ("LL-P8-03", 621)], [("LL-P7-02", 916), ("LL-P8-03", 954)]
    a1, a2 = swap(R1, s1), swap(R2, s2); li = [(e, b, t, O, False) for e, v in ((1, s1), (2, s2)) for b, t in v]
    run("a reload flag rises or falls by a swap", A, g, {1: a1, 2: a2}, "scored", li, [(e, b, t) for e, b, t, *_ in li])
    # LL-P7-17 is in no recording: the same life, but the weapon was found, put in the second place and swapped there
    X0 = copy.deepcopy(R1); a0, w = 500, R1[546]["obs"]["self"]["weapon"]; t2 = next(t for t in range(a0 + 1, 546) if any(v["detail"]["item"].startswith("ammo.") for v in own_picks(X0[t]))) - 2
    t1 = next(t for t in range(t2 - 1, a0, -1) if not own_picks(X0[t]))
    for t in range(a0, 1001):
        o = X0[t]["obs"]
        if t < t2: o["self"]["weapon"] = other(w)
        else: o["extra"]["weapon_slot"] = {0: 1, 1: 0}.get(o["extra"]["weapon_slot"])
    pick(X0, t1, w); X0[t2]["action"]["next_weapon"] = 1; P0 = passes(R1); P1 = passes(X0)
    for b in ALL:
        for t in sorted(P0[b] ^ P1[b]): toggle(X0, b, t)
    t = next(t for t in sorted(P1["LL-P7-17"]) if not own_picks(X0[t])); both = [(b, t) for b in bugs if t in P1[b]]
    run("the story for LL-P7-17 before the swap: gate and game agree", A, g, {1: X0}, "scored", (), ())
    run("a reload flag rises by a swap in the second place, LL-P7-17", A, g, {1: swap(X0, both)}, "scored", [(1, b, t, O, False) for b, t in both], [(1, b, t) for b, t in both],
        note="weapon, place and one pickup of an earlier part of the life edited")
    def lone(b, t, f=None):
        X = copy.deepcopy(R1)
        if f: f(X)
        return server(X, R1, [(b, t)])
    own = [(1, "LL-P7-01", 546)]
    run("b the same silent pass without any pickup", A, g, {1: lone("LL-P7-01", 546)}, "stopped", (), own)
    run("b a weapon of another type was picked up", A, g, {1: lone("LL-P7-01", 546, lambda X: pick(X, 546, other(w)))}, "stopped", (), own)
    run("b the same weapon was picked up one step later", A, g, {1: lone("LL-P7-01", 546, lambda X: pick(X, 547))}, "stopped", (), own)
    X = copy.deepcopy(a1); toggle(X, "LL-P7-01", 549)
    run("b the act comes three steps after the swap", A, g, {1: X}, "stopped", [(1, *z, O, False) for z in s1], [(1, *z) for z in s1] + [(1, "LL-P7-01", 549)])
    b, t = next((b, t) for b in ALL if b not in bugs for t in sorted(passes(R1)[b]) if t > 500); X = copy.deepcopy(R1); toggle(X, b, t)
    run("c another bug is silent", A, g, {1: X}, "stopped", (), [(1, b, t)])
    X = copy.deepcopy(R1); pick(X, t) if not own_picks(X[t]) else None; server(X, R1, [])
    if t in passes(X)[b]:
        toggle(X, b, t); run("c another bug is silent in a step with a swap", A, g, {1: X}, "stopped", (), [(1, b, t)])
    X = copy.deepcopy(a1); toggle(X, b, t)
    run("d a listed case and an unlisted fault in one episode, a listed case in another", A, g, {1: X, 2: a2}, "stopped", li, [(e, q, u) for e, q, u, *_ in li] + [(1, b, t)], left_as="c another bug is silent")
    run("a again, for the error test", A, g, {1: a1}, "scored", [z for z in li if z[0] == 1], [z[:3] for z in li if z[0] == 1]); errors(A, g)


# ------------------------------------------------------------------ audioquake
def audioquake():
    global OWN, ACTED
    Q, bugs, O = E.C, LIST["rounding_at_a_limit"]["bugs"], "rounding_at_a_limit"; rnd = random.Random(7)
    OWN = lambda r: [(f, r["decode"][f]) for f in ("off_gate", "silent", "align", "missing") if r["decode"][f]] + [("early act", b, n) for b, n in r["viol"].items() if n]
    ACTED = lambda r, b: bool(r["fires_all"].get(b))
    obs = lambda X: [o["obs"] for o in X]; gates = lambda X: {(b, t) for b, v in Q.gate_steps(obs(X)).items() for t in v}
    chan = lambda X: [Q.decode(o["extra"].get("ufa_chan")) for o in obs(X)][1:]; sim = lambda X: [Q.decode(v) for v in Q.channel_codes(obs(X))][1:]

    def channel(X, like):
        """the channel as the game writes it when it sees the recording `like`"""
        for o, v in list(zip(obs(X), Q.channel_codes(obs(like))))[1:]: o["extra"]["ufa_chan"] = type(o["extra"]["ufa_chan"])(v)
        return X

    class Feat(Q.Tracker):
        def _feat(self, t, p, c, ev, acts):
            f = super()._feat(t, p, c, ev, acts); self.log[t] = (f, p, c, ev, acts); return f

    def feats(X):
        k = Feat(); k.log = {}
        for o in obs(X): k.step(o)
        return k.log

    def value(X, n, t, ids):
        """one value the server tests, from the numbers in X, with the gate code's own functions"""
        me, pv = X[t]["obs"]["self"], X[t - 1]["obs"]["self"]; pos = lambda i: next(a["pos"] for a in X[t]["obs"]["actors"] if int(a["id"]) == i)
        if n in ("vdist", "hdist"): return max(Q.F._d3(me["pos"], pos(i)) for i in ids)
        if n in ("lat_h", "lat_k"): return max(Q._lat(me["pos"], me["vel"], pos(i)) for i in ids)
        return abs(me["vel"][2]) if n == "vz" else math.hypot(*(me if n == "hs" else pv)["vel"][:2])

    def near(X, log, n, t, m, up, off=None):
        """(record, what the server had): value n of step t on the two sides of limit m. up: the server is at or over it, the record below.
        off: the two values lie this far on their sides instead, farther than the printed digits can carry them"""
        f, p, c, ev, acts = log[t]; ids = [int(i) for i in ev["hit" if n in ("hdist", "lat_h") else "kill"] if int(i) in acts]
        if n in ("vdist", "hdist", "lat_h", "lat_k") and len(ids) != 1: return None
        T = copy.deepcopy(X); me, pv = T[t]["obs"]["self"], T[t - 1]["obs"]["self"]
        if n in ("vdist", "hdist"):
            a = next(a for a in T[t]["obs"]["actors"] if int(a["id"]) == ids[0]); d = Q.F._d3(me["pos"], a["pos"]); spot, key = a, "pos"
            at = [x + (y - x) * m / d for x, y in zip(me["pos"], a["pos"])]
        elif n in ("lat_h", "lat_k"):
            u = [acts[ids[0]][i] - me["pos"][i] for i in (0, 1)]; h = math.hypot(*u); rad = (me["vel"][0] * u[0] + me["vel"][1] * u[1]) / h
            sg = 1 if me["vel"][0] * u[1] - me["vel"][1] * u[0] >= 0 else -1; spot, key = me, "vel"
            at = [rad * u[0] / h + sg * m * u[1] / h, rad * u[1] / h - sg * m * u[0] / h, me["vel"][2]]
        else:
            spot, key = (pv if n == "hs0" else me), "vel"; h = math.hypot(*spot["vel"][:2]) or 1
            at = [*spot["vel"][:2], math.copysign(m, spot["vel"][2] or 1)] if n == "vz" else [spot["vel"][0] * m / h, spot["vel"][1] * m / h, spot["vel"][2]] if h > 1 else [m * .6, m * .8, 0]
        for _ in range(40000):
            full = [x + rnd.uniform(-.002, .002) * (i < 3) for i, x in enumerate(at)]
            if off:
                k = 1 if up else -1; full = [x * (1 + k * off / m) for x in at] if n not in ("vdist", "hdist") else [a + (x - a) * (1 + k * off / m) for a, x in zip(me["pos"], at)]
                shown = [round(x * (1 - k * off / m), 3) for x in at] if n not in ("vdist", "hdist") else [round(a + (x - a) * (1 - k * off / m), 3) for a, x in zip(me["pos"], at)]
            else: shown = [round(x, 3) for x in full]
            spot[key] = full; v = value(T, n, t, ids); spot[key] = shown; w = value(T, n, t, ids)
            if (v >= m > w) if up else (v < m <= w):
                Y = copy.deepcopy(T); spot[key] = full; return Y, T
            if off: return None
        return None

    def expect(Y, T, e):
        """cases and the evaluator's own faults of a recording Y whose game saw T"""
        g0, g1 = gates(Y), gates(T); mv = g0 ^ g1; r, s = chan(Y), sim(Y); slot = {Q.BIT[b] + 1: b for b in Q.BIT}; acts = [(slot[a], t + 1) for t, (a, _) in enumerate(r) if a]
        early = [(b, t) for b, t in acts if not any(q == b and u <= t for q, u in g0)]; li = [(e, b, t, O, True) for b, t in early]
        li += [(e, b, min(t for q, t in mv if q == b), O, any(q == b for q, _ in g1 - g0)) for b in sorted({b for b, _ in mv} - {b for b, _ in early})]
        cnt = {}; [cnt.__setitem__(b, cnt.get(b, 0) + 1) for b, _ in early]
        off = sum(1 for a, b in zip(r, s) if a != b and a[0]), sum(1 for a, b in zip(r, s) if a != b and b[0])
        return li, [(e, f, n) for f, n in zip(("off_gate", "silent"), off) if n] + [(e, "early act", b, n) for b, n in cnt.items()]
    log_life = lambda X, u, t: u < t and all(X[v]["obs"]["self"]["alive"] for v in range(u, t))       # u lies earlier in the same life (the gate passes once)
    A, kinds, cov = ("reflex_v3", "coach5l_v3", "random"), {}, set()
    for a in A:
        gs = sorted({int(re.search(r"_g(\d+)", p.name)[1]) for p in (LEG / a / "streams").glob("*.gz")})
        for g in gs:
            for e in range(3):
                X = rec(a, g, e); assert chan(X) == sim(X), (a, g, e); log = feats(X); base0 = gates(X)
                for t, (f, *_r) in log.items():
                    if not (f["nH"] or f["nK"]) or not 30 < t < len(X) - 6: continue
                    for n, lims in L.AQ_LIMITS.items():
                        for m in lims:
                            for up in (True, False):
                                if n == "vz" and up: continue
                                if n in ("vdist", "lat_k") and not f["nK"] or n in ("hdist", "lat_h") and not f["nH"]: continue
                                # a cheap look first: does crossing this limit change any gate at all?
                                lo, hi = {**f, n: m - .5}, {**f, n: m + .5}
                                w = {b for b, _k, _t, pr in Q.SPEC if bool(pr(lo)) != bool(pr(hi)) and not any(q == b and log_life(X, u, t) for q, u in base0)}
                                if not w or (w <= cov and len(kinds.get((n, m, up), ())) >= 2): continue
                                z = near(X, log, n, t, m, up)
                                if not z or gates(z[0]) == gates(z[1]): continue
                                w = {b for b, _ in gates(z[0]) ^ gates(z[1])}; old = kinds.setdefault((n, m, up), [])
                                cov |= w
                                old.append(dict(arm=a, g=g, e=e, t=t, n=n, m=m, up=up, bugs=w))
    missing = [k for k in ((n, m, up) for n, v in L.AQ_LIMITS.items() for m in v for up in (True, False)) if k not in kinds and k[::2] != ("vz", True)]
    todo = [z for v in itertools.zip_longest(*kinds.values()) for z in v if z]; cover, n_leg, first = set(), 0, None
    run("e unedited", "reflex_v3", min(z["g"] for z in todo if z["arm"] == "reflex_v3"), {}, "scored", own=())
    while todo:                                                               # one near value per episode, as many episodes as fit in one group
        a, g, leg = todo[0]["arm"], todo[0]["g"], {}
        for z in list(todo):
            if (z["arm"], z["g"]) == (a, g) and z["e"] not in leg: leg[z["e"]] = z; todo.remove(z)
        ed, li, ow, nt = {}, [], [], []
        for e, z in leg.items():
            X = rec(a, g, e); Y, T = near(X, feats(X), z["n"], z["t"], z["m"], z["up"]); channel(Y, T); l, o = expect(Y, T, e); ed[e] = Y; li += l; ow += o
            cover |= {b for _, b, *_ in l}; nt.append(f"episode {e}: {z['n']} at {z['m']}, step {z['t']}, " + ("game at or over the limit, record below" if z["up"] else "game below the limit, record at it"))
        n_leg += 1; run(f"a rounding at a limit, leg {n_leg}", a, g, ed, "scored", li, ow, note="; ".join(nt))
        if first is None and any(z["up"] for z in leg.values()): first = (a, g, next(z for z in leg.values() if z["up"]), leg, ed, li, ow)
    RES["limits and bugs seen"] = {"pass": set(cover) <= set(bugs), "limits without a fitting step": [list(map(str, k)) for k in missing], "covered": sorted(cover), "not covered": sorted(set(bugs) - cover),
                                   "note": "vz has one direction only: 100 prints without loss, so a speed at or over 100 never prints below it"}
    a, g, z, leg, ed, li, ow = first; e = z["e"]; X = rec(a, g, e); slot = {Q.BIT[b] + 1: b for b in Q.BIT}

    def drop(Y, pred, move=0):
        t = next(t for t, (c, _) in enumerate(chan(Y), 1) if c and pred(slot[c]) and t + move < len(Y) and not chan(Y)[t + move - 1][0] ^ (c if not move else 0)); x = lambda u: Y[u]["obs"]["extra"]
        c = chan(Y)[t - 1][0]; x(t)["ufa_chan"] -= c
        if move: x(t + move)["ufa_chan"] += c
        return Y, slot[c], t
    plain = lambda b: b not in bugs
    Y, T = near(X, feats(X), z["n"], z["t"], z["m"], z["up"]); channel(Y, X); same = gates(X) == gates(T)
    Y2, b, t = drop(copy.deepcopy(X), lambda b: b in bugs)
    run("b a listed bug is silent, no value is near a limit", a, g, {e: Y2}, "stopped")
    Y3, b, t = drop(copy.deepcopy(X), lambda b: b in bugs, 3)
    run("b a listed bug acts three steps late", a, g, {e: Y3}, "stopped")
    Y, T = near(X, feats(X), z["n"], z["t"], z["m"], z["up"]); channel(Y, T); tz = z["t"]; c = chan(Y); u = next(t for t in range(tz + 1, len(c) + 1) if c[t - 1][0]); w = next(v for v in range(u + 2, len(c)) if not c[v - 1][0])
    k = c[u - 1][0]; Y[u]["obs"]["extra"]["ufa_chan"] -= k; Y[w]["obs"]["extra"]["ufa_chan"] += k
    run("b the value is near the limit, but the act comes in another step", a, g, {e: Y}, "stopped")
    for nm, d in (("b record and game lie .02 apart on the two sides of the limit, more than the printed digits explain", .01), ("b record and game lie .006 apart on the two sides of the limit", .003)):
        Y, T = near(X, feats(X), z["n"], z["t"], z["m"], z["up"], off=d); channel(Y, T); assert gates(Y) != gates(T); run(nm, a, g, {e: Y}, "stopped")
    hit = None
    for g2, e2 in itertools.product(sorted({z["g"] for v in kinds.values() for z in v if z["arm"] == a}), range(3)):
        X2 = rec(a, g2, e2); log = feats(X2)
        for t, (f, *_r) in log.items():
            if hit is None and 30 < t < len(X2) - 6 and f["nH"] and abs(f["hs0"] - 150) < 60:
                z2 = near(X2, log, "hs0", t, 150, True)
                if z2 and gates(z2[0]) == gates(z2[1]): hit = (g2, e2, channel(*z2))
    g2, e2, Y = hit; run("a value within the printed digits of a limit that decides nothing: no fault, no case", a, g2, {e2: copy.deepcopy(Y)}, "scored", (), ())
    Y, b, t = drop(Y, lambda b: b in bugs); run("b such a value stands in the record, and a listed bug is silent elsewhere", a, g2, {e2: Y}, "stopped")
    e3 = next(i for i in range(3) if i not in leg or len(leg) == 3 and i != e); X3 = ed.get(e3) or rec(a, g, e3); Xc, b, t = drop(rec(a, g, e3), plain)
    run("c a bug without any limit is silent", a, g, {e3: Xc}, "stopped")
    run("d a listed case in one episode, an unlisted fault in another", a, g, {e: ed[e], e3: Xc}, "stopped", [v for v in li if v[0] == e], left_as="c a bug without any limit is silent")
    Xd, b, t = drop(copy.deepcopy(ed[e]), plain)
    run("d a listed case and an unlisted fault in one episode", a, g, {e: Xd}, "stopped", (), note="nothing of this episode is logged: the whole recorded channel must come out equal, so one unlisted fault refuses the case too")
    run("a again, for the error test", a, g, {e: ed[e]}, "scored", [v for v in li if v[0] == e], [v for v in ow if v[0] == e]); errors(a, g)


# ------------------------------------------------------------------ librequake
MODEL = r'''
import json, sys, tempfile
sys.path.insert(0, r"D:\wt\bugs-librequake-pb\bugs-work\planbugs"); sys.dont_write_bytecode = True
real = tempfile.mkdtemp; tempfile.mkdtemp = lambda *a, **k: real(dir=sys.argv[1])
import compare_old as X
R = X.R; X.init(R.source()); Q = R.Q; B = dict(mons=[["monster_ogre", 80]], shots=[[]], at=[[4, "touch", "shells20"]], steps=3, items=Q.AXE | Q.SG | Q.NG)
O = {**B, "mons": [["monster_ogre", 20]], "ammo": [2, 0, 0, 0], "weapon": Q.SG, "steps": 5, "shots": [[[0, 24]]]}
S = {"other_gun_runs_out": {**B, "ammo": [0, 1, 0, 0], "weapon": Q.NG, "acts": [[0, 1], [0, 1], [0, 0]], "at": [[8, "touch", "shells20"]]},
     "other_gun_button": {**B, "ammo": [0, 5, 0, 0], "weapon": Q.NG, "acts": [[1, 0], [0, 0], [0, 0]]},
     "axe_button": {**B, "ammo": [0, 5, 0, 0], "weapon": Q.AXE, "acts": [[1, 0], [0, 0], [0, 0]]},
     "axe_pickup": {**B, "ammo": [0, 0, 0, 0], "weapon": Q.AXE, "acts": [[0, 0]] * 3, "at": [[2, "touch", "nails25"], [5, "touch", "shells20"]]},
     "dry": {**B, "ammo": [0, 5, 0, 0], "weapon": Q.AXE, "steps": 18, "acts": [[0, 0]] + [[0, 1]] * 17, "at": [[2, "touch", "super_shotgun"], [95, "touch", "nailgun"]]},
     "rockets": {**O, "acts": [[0, 1]] + [[0, 0]] * 4, "at": [[18, "touch", "ogre_pack"], [21, "touch", "rockets5"], [21, "lethal", [0, 5]]], "items": Q.AXE | Q.SG},
     "plain": {**B, "ammo": [0, 0, 0, 0], "weapon": Q.AXE, "acts": [[0, 0]] * 3, "items": Q.AXE | Q.SG}}
open(sys.argv[2], "w").write(json.dumps({k: R.strip(R.play(p, X.QC)[0]) for k, p in S.items()}))
'''


G0 = 562844                                                                # v4 (plan bug round, PB1C): groups 562844..562849; v3 was 562818..562823


def librequake():
    """The four orders: real recordings edited for the two switch ups and for the answer maybe; all four also as scripted episodes of the frame model
    of the plan bug round (the real patch text, frame by frame), which take the place of one recorded episode."""
    global OWN, ACTED
    Q, SU, KINDS = E.C, LIST["switch_up_other_gun"]["bugs"], ("silent", "unexplained", "late", "double"); import subprocess
    OWN = lambda r: [(b, k, v[0]) for b in E.CLS for k in KINDS for v in r["judge"][b][k]] + [(b, "early", n) for b, n in r["viol"].items() if n]
    ACTED = lambda r, b: bool(r["fires_all"].get(b)); CA = {c["id"]: c["oracle"] for c in E.SP["causes"]}; RST = ("respawn", "round_end", "level_change")
    x = lambda X, t: X[t]["obs"]["extra"]

    def acts(X):
        s = Stream(X); return {b: [f.step for f in Q.oracle_counter8(s, None, CA[b])] for b in CA}

    def life(X):
        st = sorted(Q.Timeline(Stream(X)).life_start_step.items()); return lambda t: max(l for l, a in st if t >= a)

    def act(X, b, t, sign):
        """the server's act of bug b in step t is taken out or put in: one rise of the game's own counter, until the map starts again"""
        o = CA[b]; n = sign * (1 << (int(o["low_bits"]) + int(o["field"])))
        for u in range(t, len(X)):
            if u > t and any(v.get("type") in RST for v in X[u]["obs"]["events"]): break
            if x(X, u).get(o["counter"]) is not None: x(X, u)[o["counter"]] += n

    def hand(X, t, w, ammo=None, press=None):
        """the weapon in hand at the start of step t, its ammunition there, and the weapon button of step t and the eight before"""
        X[t - 1]["obs"]["self"]["weapon"] = w
        if ammo is not None:
            for u in (t - 1, t): x(X, u)["ammo"][1] = ammo
        for u in range(max(1, t - 8), t + 1): X[u]["action"]["next_weapon"] = int(bool(press and u == t)) if press is not None else X[u]["action"].get("next_weapon", 0)
        return X

    def missed(X, e, t, o):
        """after the edit of step t the gate no longer has the switch up: every act of the eight bugs in that life has no pass"""
        lf, A = life(X), acts(X); v = [(b, u) for b in SU for u in A[b] if lf(u) == lf(t) and u >= t]; ear = [(b, u) for b, u in v if u == A[b][0]]
        return [(e, b, u, o, True) for b, u in v], [(e, b, "unexplained", lf(u)) for b, u in v] * (o != "gate_says_maybe") + [(e, b, "early", 1) for b, _ in ear]
    A, g = "coach5l_v3", G0; run("e unedited", A, g, {}, "scored", own=())
    top = TOP / "model"; top.mkdir(parents=True, exist_ok=True); r = subprocess.run([C.PY, "-B", "-c", MODEL, str(top), str(top / "m.json")], capture_output=True, text=True, creationflags=C.NOWIN)
    assert r.returncode == 0, r.stderr[-600:]; M = json.loads((top / "m.json").read_text())
    for X in M.values():                                                      # the bits of the three newer bugs are not in this build
        for o in X:
            if o["obs"]["extra"].get("total_secrets") is not None: o["obs"]["extra"]["total_secrets"] &= ~(7 << 16)
    own_ = lambda e, b, k: [(e, b, k, 0)] + ([(e, b, "early", 1)] if k == "unexplained" else [])
    def model(name, b, k):
        X = copy.deepcopy(M[name]); s = Stream(X); t = acts(X)[b]; return X, (t[0] if t else next(c["steps"][0] for c in Q.evaluate(s, E.WHOLE[b]) if c["status"] == "pass"))
    D = {"other_gun_runs_out": ("switch_up_other_gun", "LQ8-P02", "unexplained"), "other_gun_button": ("switch_up_other_gun", "LQ8-P02", "unexplained"), "axe_button": ("switch_up_axe_at_start", "LQ8-P02", "silent"),
         "axe_pickup": ("switch_up_axe_at_start", "LQ8-P02", "silent"), "dry": ("dry_leave_owned_gun", "LQ8-P01", "unexplained"), "rockets": ("rockets_on_death_frame", "LQ8-P04", "unexplained")}
    for nm in (("other_gun_runs_out", "axe_button", "dry"), ("other_gun_button", "axe_pickup", "rockets")):
        ed, li, ow = {}, [], []
        for e, n in enumerate(nm): o, b, k = D[n]; X, t = model(n, b, k); ed[e] = X; li.append((e, b, t, o, k != "silent")); ow += own_(e, b, k)
        run("a frame model: " + ", ".join(nm), A, g, ed, "scored", li, ow)
    run("the plain switch up of the frame model: gate and game agree", A, g, {0: M["plain"]}, "scored", (), ())
    # real recordings
    cover = {"switch_up_other_gun": set(), "switch_up_axe_at_start": set(), "gate_says_maybe": set()}; best = None
    for a, g2 in ((A, G0), ("reflex_v3", G0 + 5), ("reflex_v3", G0 + 2), (A, G0 + 1)):
        for o in cover:
            ed, li, ow = {}, [], []
            for e in range(3):
                X = rec(a, g2, e); P = acts(X); lf = life(X); t = next((t for t in P["LQ8-P02"] if x(X, t)["ammo"][0] > 0 and x(X, t - 1)["ammo"][0] == 0 and X[t - 1]["obs"]["self"]["weapon"] == "axe"), None)
                if t is None: continue
                if o == "switch_up_axe_at_start":                             # the button brings up a loaded gun first: the game sees no axe at the pickup, the bugs never act in that life
                    hand(X, t, "axe", 5, True); [x(X, u).__setitem__("items", x(X, u)["items"] | 4) for u in (t - 1, t)]
                    v = [(b, u) for b in SU for u in P[b] if lf(u) == lf(t) and u >= t]; [act(X, b, u, -1) for b, u in v]
                    l, w = [(e, b, u, o, False) for b, u in v], [(e, b, "silent", lf(u)) for b, u in v]
                else: hand(X, t, *(("nailgun", 0, False) if o == "switch_up_other_gun" else ("shotgun", None, True))); l, w = missed(X, e, t, o)
                ed[e] = X; li += l; ow += w; cover[o] |= {b for _, b, *_ in l}
            if ed:
                run(f"a {o}, real recordings, {a} group {g2}", a, g2, ed, "scored", li, ow)
                if best is None: best = ed, li, ow
    RES["bugs seen per order in real recordings"] = {"pass": True, **{o: {"covered": sorted(v), "not covered": sorted(set(LIST[o]["bugs"]) - v)} for o, v in cover.items()}}
    # b) the same bugs, another cause
    X = rec(A, g, 1); t = acts(X)["LQ8-P02"][0]; base1 = copy.deepcopy(X); hand(X, t, "nailgun", 100, False); l, o = missed(X, 1, t, "")
    run("b another gun in hand with plenty of ammunition and no button: the axe cannot have come up", A, g, {1: X}, "stopped", (), o)
    X = hand(copy.deepcopy(base1), t, "nailgun", 0, False); act(X, "LQ8-P02", t, -1); act(X, "LQ8-P02", t - 3, 1)
    run("b the act comes three steps before the step that shows the order", A, g, {1: X}, "stopped", (), None,
        note="4.5: nothing is listed. A switch up order is proven only when, read as the server saw it, gate and acts agree in that life for EVERY "
             "bug of the order (listed_f4.librequake prove). LQ8-P02 still acts three steps early there, so no bug of that life is proven. The "
             "v3 expectation (the other bugs listed) did not match that rule.")
    X = copy.deepcopy(base1); act(X, "LQ8-P02", t, -1)
    run("b axe at the start, no button, no second gun: the bug is just silent", A, g, {1: X}, "stopped", (), [(1, "LQ8-P02", "silent", life(X)(t))])
    X = hand(copy.deepcopy(base1), t, "shotgun", None, True); act(X, "LQ8-P02", t, -1); act(X, "LQ8-P02", t + 4, 1)
    run("b the gate says maybe at one step, the act comes at another", A, g, {1: X}, "stopped", [z for z in missed(X, 1, t, "gate_says_maybe")[0] if z[1] != "LQ8-P02"], None)
    for n, b, d in (("dry", "LQ8-P01", -2), ("rockets", "LQ8-P04", -1)):
        X, t = model(n, b, None); act(X, b, t, -1); act(X, b, t + d, 1); run(f"b frame model, {n}: the act comes {-d} steps too early", A, g, {0: X}, "stopped", (), own_(0, b, "unexplained"))
    # c), d)
    X = rec(A, g, 1); P = acts(X); b, t = next((b, u) for b in E.CLS if b not in LIST["gate_says_maybe"]["bugs"] for u in P[b]); act(X, b, t, -1); f = (1, b, "silent", life(X)(t))
    run("c another bug is silent", A, g, {1: X}, "stopped", (), [f])
    pb = [(e_, b_, u_) for e_ in range(3) for X_ in [rec(A, g, e_)] for b_, v_ in acts(X_).items() if b_ in getattr(E, "NEW", ()) and b_ in E.CLS for u_ in v_[:1]]
    if pb:                                                                    # 4.5: a plan bug cause (module CPB) is flagged: the detector must not raise
        e_, b_, u_ = pb[0]; X = rec(A, g, e_); act(X, b_, u_, -1)
        run("c a plan bug cause (LQ8-PB) is silent: no error in the detector, the fault stands", A, g, {e_: X}, "stopped", (), None)
        RES["c a plan bug cause (LQ8-PB) is silent: no error in the detector, the fault stands"]["pass"] &= not any("error in the detector" in x[0] for x in RES["c a plan bug cause (LQ8-PB) is silent: no error in the detector, the fault stands"]["_first"])
    else:
        RES["c a plan bug cause (LQ8-PB) is silent"] = {"pass": True, "note": f"no act of a plan bug cause in group {g}: case not built"}
    ed, li, ow = copy.deepcopy(best); act(ed[1], b, t, -1)
    run("d listed cases and an unlisted fault in one episode, listed cases in another", A, g, ed, "stopped", li, ow + [f], left_as="c another bug is silent")
    run("a again, for the error test", A, g, best[0], "scored", best[1], best[2]); errors(A, g)


{"nazi_zombies_portable": nazi, "last_line": last_line, "audioquake": audioquake, "librequake": librequake}[GAME]()
for x in RES.values(): x.pop("_first", None)
RES["the real stop folder is unchanged"] = {"pass": stops() == BEFORE}
RES["_runner"] = {"pass": True, "runner": C.VERSION, "listed_pin_held": PIN_HELD, "note": "" if PIN_HELD else "LISTED-F4.json differs from its pin (H5 4.5); read as if the pin held"}
old = json.loads(OUTF.read_text()) if OUTF.exists() else {}
old[GAME] = {**(old.get(GAME, {}) if ONLY else {}), **RES}; OUTF.write_text(json.dumps(old, indent=1))
shutil.rmtree(TOP, ignore_errors=True); print(GAME, sum(x["pass"] for x in RES.values()), "of", len(RES), "pass"); sys.exit(not all(x["pass"] for x in RES.values()))
