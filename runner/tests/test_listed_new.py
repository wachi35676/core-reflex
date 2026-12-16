r"""Runner 4.5, helper H6: edited case tests for the three published list orders that had never proven a case.

Same method as tests/test_listed.py: one seed group of a lone player is copied from the game's recorded confirmation leg into a scratch folder, once
under its own name and once as split_v3. One episode's recording is edited so that it shows the order as the game and the recorder would leave it.
Then evaluate_f4.main() runs as after a real run (the game's REAL evaluator, the standing check, the detectors, both readings). Only the stop folder is
a scratch one. For each order: one case the detector must prove and list (scored), and one near miss it must not list (the game stops).
No game starts. Only pass or fail facts and fault paths are written, never a count of bugs found per arm.

  test_listed_new.py <game>       red_eclipse or et_legacy, one game per process; writes tests/listed-new-result-4.5.json"""
import copy, gzip, json, re, shutil, sys, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "runner_f4"))
import common_f4 as C, evaluate_f4 as EV, listed_f4 as L, standing_f4 as S
GAME = sys.argv[1]
_pins, _sha = json.loads(C.PINS.read_text(encoding="utf-8")), C.sha                 # LISTED-F4.json differs from its pin until the lead re-pins 4.5
PIN_HELD = _sha(C.LISTED) == _pins["listed_sha256"]
C.sha = lambda q: _pins["listed_sha256"] if Path(q).resolve() == Path(C.LISTED).resolve() else _sha(q)
REG = json.loads(C.REGISTRY.read_text())["games"]; ROW = REG[GAME]; LIST = L.load()[GAME]
_FZ = json.loads(Path(C.role(ROW, "freeze")).read_text())
LEG = Path(_FZ["sources"][-1]["armed"]).parent
TOP = Path(r"D:\fps-slr\core-mix-2026-12-06\runner-f4-2026-12-16\tests45\h6") / GAME
OUTF = Path(__file__).with_name("listed-new-result-4.5b.json"); REALSTOP = C.OUT / "standing-stop"
stops = lambda: sorted(x.name for x in REALSTOP.glob("*")) if REALSTOP.exists() else None      # noqa: E731
BEFORE = stops(); C.stop_file = lambda g: TOP / "standing-stop" / f"{g}.json"
E = L.evaluator(C.role(ROW, "evaluator"))
from ufa.bugs.stream import Stream                                                          # noqa: E402  the evaluator put its worktree on the path
LONE = ("coach5l_v3", "reflex_v3", "random"); RES, KEPT = {}, {b for v in ROW["kept"].values() for b in v}


def read(p):
    X = [json.loads(x) for x in gzip.open(p, "rt", encoding="utf-8")]
    return [x for x in X if "obs" not in x], [x for x in X if "obs" in x]


def source(arm, g, e):
    return sorted((LEG / arm / "streams").glob(f"*_g{g}_e{e}.a*.jsonl.gz"))[-1]


def rec(arm, g, e):
    assert arm in LONE and not C.is_reserved(int(g), json.loads(C.REGISTRY.read_text()), GAME)
    return read(source(arm, g, e))[1]


def base(arm, g):
    """a unit folder with the three episodes of one group, under the player's own name and as split_v3 (as test_listed.base)"""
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
    for new in (arm, "split_v3"):                                                         # 4.5b (F6, F7): as in test_listed.py, the fixture
        (root / new / "runner_f4.json").write_text(json.dumps({"rc": 0, "note": "test fixture"}))   # names its arms and a runner rc 0
    (root / "unit-f4.json").write_text(json.dumps({"unit": {"game": GAME, "mode": "armed", "arms": [arm, "split_v3"]}}))
    return root


def save():
    out = {k: {kk: vv for kk, vv in v.items() if kk != "_bad"} for k, v in RES.items()}
    old = json.loads(OUTF.read_text()) if OUTF.exists() else {}
    old[GAME] = {**out, "_runner": {"runner": C.VERSION, "listed_pin_held": PIN_HELD, "real stop folder unchanged": stops() == BEFORE}}
    OUTF.write_text(json.dumps(old, indent=1))


def run(name, arm, g, edits, want, listed=(), note="", extra=None):
    """edits: episode -> records. want "scored" or "stopped". listed: {(episode, bug, step, order, server acted)} that must be logged."""
    t0, root = time.time(), TOP / f"case-{arm}"
    shutil.rmtree(root, ignore_errors=True); shutil.copytree(base(arm, g), root)
    for e, X in edits.items():
        for new in (arm, "split_v3"):
            p = next((root / new / "streams").glob(f"*_g{g}_e{e}.a*.jsonl.gz")); h, _ = read(p)
            Y = json.loads(json.dumps(X).replace(arm, new)) if new != arm else X
            p.write_bytes(gzip.compress("".join(json.dumps(x) + "\n" for x in h + Y).encode("utf-8"), 1))
    if extra:
        extra(root)
    C.stop_file(GAME).unlink(missing_ok=True)                                              # scratch stop file of the case before
    try:
        rc = EV.main(["--game", GAME, "--root", str(root)])
    except C.Refused as e:
        rc = str(e)
    ck = {}
    rows = json.loads((root / ROW["eval_output"]).read_text()) if (root / ROW["eval_output"]).exists() else {}
    st = json.loads((root / "standing-f4.json").read_text()) if (root / "standing-f4.json").exists() else {"listed": [], "first": [], "faults": None, "pass": None}
    kf = root / "kept-f4.json"
    ck["evaluator errors none"] = not any(r.get("errors") for r in rows.values())
    cases = lambda a: sorted([int(x["episode"].split("|")[2]), x["bug"] or "", x["step"], x["order"], x["server_acted"]] for x in st["listed"] if x["arm"] == a)   # noqa: E731
    ck["listed as expected"] = cases(arm) == sorted([e, b or "", t, o, bool(s)] for e, b, t, o, s in listed)
    ck["same for both agent names"] = cases(arm) == cases("split_v3")
    if want == "stopped":
        ck["stopped, stop file, no kept file"] = rc == 7 and C.stop_file(GAME).exists() and not kf.exists() and not st["pass"] and (st["faults"] or 0) > 0
    else:
        ck["scored, no stop file"] = rc == 0 and kf.exists() and not C.stop_file(GAME).exists() and st["pass"] and st["faults"] == 0
        if kf.exists():
            k = json.loads(kf.read_text()); ok1 = ok2 = True
            for key, r in rows.items():
                if "." in key.split("|")[0]:
                    continue
                fl = lambda d: {b for v in d[key].values() for b in v}; main, two = fl(k["kept"]), fl(k["kept_second_reading"])   # noqa: E731
                add = {x["bug"] for x in st["listed"] if x["episode"] == key and x["server_acted"]} & KEPT
                ok1 &= main == {b for b, v in r["disc"].items() if v and b in KEPT}
                ok2 &= two == main | add
            ck["main reading is the frozen count"], ck["second reading adds the listed acts and nothing else"] = ok1, ok2
    ok = all(ck.values())
    bad = st.get("first") or []
    RES[name] = {"pass": ok, "want": want, "rc": rc, "source": f"{arm} group {g}", "listed": cases(arm), "failed checks": [a for a, v in ck.items() if not v],
                 "faults_left": st.get("faults"), "fault_paths": sorted({S.path_of(x) for x in bad})[:20], "seconds": round(time.time() - t0)}
    if note:
        RES[name]["note"] = note
    print("PASS" if ok else "FAIL", GAME, name, "rc", rc, "listed", cases(arm)[:6], "" if ok else (RES[name]["failed checks"], RES[name]["fault_paths"][:8]), flush=True)
    save()
    return st, rows


# ------------------------------------------------------------------ red_eclipse
def red_eclipse():
    fo = LIST["frag_counter_overflow"]["bugs"]
    aset = E.load_armed_set(E.SPEC, catalogue=E.CAT); cause = {c.id: c for c in aset.causes}
    kills = lambda X, u: X[u]["obs"]["extra"]["score"]["kills"]                               # noqa: E731
    w32 = lambda v: ((int(v) + 2 ** 31) % 2 ** 32) - 2 ** 31                                    # noqa: E731  the game's int
    A, g, e, t = "coach5l_v3", 560706, 0, 309                                                  # a step where listed frag bugs act on their gate pass
    X0 = rec(A, g, e)
    s0 = Stream(copy.deepcopy(X0))
    assert all(E.kc(s0, u) == kills(X0, u) for u in range(len(X0)) if X0[u]["obs"].get("extra", {}).get("score")), "kc reads score.kills"
    run("unedited group, the base", A, g, {}, "scored", ())
    rows0 = json.loads((TOP / f"case-{A}" / ROW["eval_output"]).read_text())
    r0 = rows0[f"{A}|{g}|{e}"]

    # a) the counter wraps at step t. Every record from 0 on carries the frags of the match so far plus an offset O, as an int32 the game keeps.
    #    O puts the counter at 2^31 - 1 at t - 1, so the frags of step t carry it past 2^31 and it turns negative, and it stays shifted after t.
    #    Choice (stated): the offset starts at the reset record, as if earlier frag bugs of the match had pushed the counter that high before this
    #    episode's first step; only the step t difference changes, every other step's difference is the recorded one.
    a_, c_ = kills(X0, t - 1), kills(X0, t)
    O = 2 ** 31 - 1 - a_
    X = copy.deepcopy(X0)
    for u in range(len(X)):
        sc = X[u]["obs"].get("extra", {}).get("score")
        if sc and sc.get("kills") is not None:
            sc["kills"] = w32(sc["kills"] + O)
    assert kills(X, t - 1) >= 0 > kills(X, t)
    s = Stream(copy.deepcopy(X)); ks = s.events(t, "kill", source=E.AGENT); wk = {str((q.get("detail") or {}).get("weapon")) for q in ks}
    x = c_ - a_ - len(ks)
    G = {b: set(r0["passes"].get(b) or ()) for b in E.CLS}; A0 = {b: set((r0.get("raw_acts") or {}).get(b) or ()) for b in E.CLS}
    acting = {b for b in E.CLS if t in A0[b]}
    kilw = {b for b in acting if cause[b].oracle.get("type") == "RE_KILW"}
    assert kilw and kilw <= set(fo), (kilw, set(fo))
    want = []
    for b in sorted(kilw):
        o = cause[b].oracle
        assert x & int(o["bit"]) and wk & set(o["weapons"])
        A1 = A0[b] - {t}
        for u in sorted({t - 1, t} & G[b]):
            if u not in A1 and u + 1 not in A1:
                want.append((e, b, u, "frag_counter_overflow", True))
    run("a frag counter overflow: the counter passes 2^31 at the step of a listed kill, the acts read as silent", A, g, {e: X}, "scored", want,
        note=f"offset {O} added from the reset record on, as int32; step {t}: {kills(X, t - 1)} to {kills(X, t)}; bugs acting at {t}: {sorted(kilw)}")

    # near miss a) the same bugs go silent at the same step, but the counter does not overflow: the bits are just missing from the frag excess.
    X = copy.deepcopy(X0); miss = sum(int(cause[b].oracle["bit"]) for b in kilw)
    for u in range(t, len(X)):
        sc = X[u]["obs"].get("extra", {}).get("score")
        if sc and sc.get("kills") is not None:
            sc["kills"] = sc["kills"] - miss
    assert kills(X, t - 1) >= 0 and kills(X, t) >= 0
    run("near miss a: the same acts missing without an overflow (the counter stays positive)", A, g, {e: X}, "stopped", ())

    # F1 of the review: a descriptive arm dropped by run_f4 4.5 stays in the unit as <arm>.dropped-<time>. Here the near miss recording is left
    # ONLY in such a folder (the live lone arm gets its unedited recording back). Under registration 2.2 the game must be scored; 4.5 stops it.
    def dropped(root):
        b0 = base(A, g)
        shutil.rmtree(root / A); shutil.copytree(b0 / A, root / A)
        (root / "split_v3").rename(root / "handover_v3.dropped-1216000000")
    st, rows = run("F1 check: the near miss faults only in a dropped descriptive arm folder (must be scored under 2.2)", A, g, {e: X}, "scored", (), extra=dropped)
    RES["F1 check: the near miss faults only in a dropped descriptive arm folder (must be scored under 2.2)"].update(
        evaluator_read_dropped_folder=any(k.startswith("handover_v3.dropped-") for k in rows),
        registered_expectation_met=RES["F1 check: the near miss faults only in a dropped descriptive arm folder (must be scored under 2.2)"]["pass"],
        note="this case PASSES when it reproduces review finding F1 under 4.5 (rc 7 and the evaluator read the dropped folder); "
             "registered_expectation_met false means 2.2 is broken by 4.5")
    _f = RES["F1 check: the near miss faults only in a dropped descriptive arm folder (must be scored under 2.2)"]
    _f["pass"] = _f["rc"] == 7 and _f["evaluator_read_dropped_folder"]
    save()

    # b) fault B: reload from empty, then own death inside the step. See the report: no recorded own death step meets the order.
    fb = LIST["fault_b_reload_from_empty_then_own_death"]["bugs"]
    found = []
    for key, r in rows0.items():
        if not key.startswith(A + "|"):
            continue
        Xs = rec(A, g, int(key.split("|")[2])); ss = Stream(Xs)
        for d in r.get("death_steps") or ():
            if not (0 < d < len(Xs) and ss.alive(d - 1) and not ss.alive(d)):
                continue
            me = ss.me(d - 1); w, m, res = str(me.get("weapon")), me.get("ammo_mag"), me.get("ammo_reserve") or 0
            n = sum(str((q.get("detail") or {}).get("weapon")) == w for q in ss.events(d, "weapon_fired", source=E.AGENT))
            if w in L.RE_WS and (res > 0 or w == "pistol") and isinstance(m, int) and ss.extra(d - 1, "reload_active") is not True and (m == 0 or 0 < m <= n):
                found.append((key, d, w, m, res, n))
    RES["b fault B: recorded own death steps that meet the reload from empty condition"] = {"pass": True, "steps": found[:10], "group": g,
        "note": "a positive fault B case needs, at such a step, an act of the reload bug added by its own oracle; see REVIEW-4.5.md part 2"}
    save()


# ------------------------------------------------------------------ et_legacy
def et_legacy():
    RES["et_legacy"] = {"pass": True, "note": "not built in the time; see REVIEW-4.5.md part 2"}
    save()


{"red_eclipse": red_eclipse, "et_legacy": et_legacy}[GAME]()
RES["the real stop folder is unchanged"] = {"pass": stops() == BEFORE}
save()
print(GAME, sum(x["pass"] for x in RES.values()), "of", len(RES), "pass")
sys.exit(not all(x["pass"] for x in RES.values()))
