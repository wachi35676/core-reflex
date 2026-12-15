r"""REFILL COPY (survive_the_night, 2026-12-15) of mix_st8_eval.py. Changes, nothing else: (1) the set is the REFILL spec
armed_set-refill-2026-12-14.json in the refill worktree D:\wt\bugs-survive_the_night-refill at the refill build commit 0705017e4 (the ufa folder must equal
that commit, no untracked file under it); 74 causes (46 frozen + 28 STN-RF), 70 armed, class map defs_strf.py; (2) it writes
eval-rows-refill.json and decode-refill.json (never the frozen eval-rows.json / decode.json). Gate, oracle, attribution and decode code
unchanged. Original docstring follows.

EIGHT ARM check on survive_the_night freeze7 (2026-12-10): evaluator. Port of the five arm check's mix_stn_eval.py (freeze6) to the
freeze7 set, with the structure of the red_eclipse eight arm evaluator (mix_re8_eval.py):
(a) the FROZEN set: tag bugs-survive_the_night-freeze7 (61fbe8cd0), spec armed_set-2026-12-08-frozen7.json; gates, oracles (STN_MARK9 of
    custom_1208r.py) and plugins read only from D:\wt\bugs-survive_the_night, whose ufa folder must equal the tag, with no untracked file
    under it. All 46 causes are evaluated; the 42 armed are counted (drivers/defs_st8.py), the 4 spares are only checked silent.
    Catalogue check ON with no fallback (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only).
(b) a discovery is the frozen attribution rule (ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or after
    the agent's first pass of the bug's own gate in the same episode. Per cause and episode the row keeps: gate pass steps, agent firing
    steps, discovery steps, firing steps of any body, firings by other bodies, placement violations; plus per step owner and rule (core
    rows) and the coach's stuck counter (core row stk), held weapon, health and pack size WITHOUT the private markers per stream record, lives, kills, deaths and the harness counters.
(c) THE BUG CHANNEL DECODED AT EVERY STEP, RAW, independently of the oracle code: at every stream record the private marker entries of
    extra.inventory (entries [name, count] whose name starts "STN-") are read; a RAW ACT of cause b at step t is a rise of b's marker
    count from t - 1 to t (count(t) > count(t - 1)), or a positive count below the previous one (a reset with a pass in the same step).
    Also recorded per stream: steps where a marker rises by more than one (MULTI; the patch bumps at most once per step), marker names
    that are not one of the 46 causes (UNKNOWN), and falls of a marker that do not coincide with a change of life (FALL_OTHER).
(d) the every step decode per arm and cause, written to <out>/decode.json, with classes fixed in the plan before any run (as the red
    eclipse decode; the r9 patch IS the gate, so every act should land ON its own gate pass step):
      raw act steps:  ON_PASS (a gate pass of the cause at t), of which UNSEEN (no oracle firing at t),
                      NEXT (no pass at t, a pass at t-1), OFF_GATE (neither; split into at a death or last step and elsewhere),
      gate passes:    ANSWERED (raw act at t), LATE (raw act at t+1 only, counted in NEXT), SILENT (neither; split into a life ending
                      step and elsewhere),
      oracle firings: on pass, next, off gate, and every firing by another body,
      UNEXPLAINED = raw OFF_GATE acts + raw NEXT acts + SILENT passes + oracle firings off gate or next + firings by another body + any act
                    or firing of a spare + UNKNOWN markers + MULTI steps + FALL_OTHER. It must be 0 on the armed build (unlike red
                    eclipse, a one step late act is NOT accepted here: the r9 patch evaluates the gate on the same step's state).
    On the clean and disarmed builds the check is: 0 oracle firings of all 46 causes, 0 raw acts, 0 marker entries of any name.

  mix_st8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, subprocess, sys
from pathlib import Path

BWT = r"D:\wt\bugs-survive_the_night-refill"   # REFILL
TAG = "0705017e47efab21e08de82c3c068adc74a4e985"
SPEC_REL = "ufa/adapters/survive_the_night/bugs/armed_set-refill-2026-12-14.json"
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the bug worktree's ufa folder differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ufa.bugs.spec import load_armed_set                                 # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
import ufa                                                               # noqa: E402
from defs_strf import CLS, SPARES, check_against_tag   # REFILL                      # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS, _SPEC = check_against_tag()
assert len(ALL_IDS) == 74 and sorted(b for b in ALL_IDS if b not in CLS) == sorted(SPARES)
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"
    return json.loads(p.read_text()) if p.exists() else {}


def inv(s, t):
    try:
        v = s.extra(t, "inventory")
    except Exception:                                        # noqa: BLE001
        v = None
    return v if isinstance(v, list) else None


def markers(v):
    out = {}
    for x in v or ():
        if isinstance(x, list) and len(x) == 2 and isinstance(x[0], str) and x[0].startswith("STN-"):
            out[x[0]] = out.get(x[0], 0) + (x[1] if isinstance(x[1], (int, float)) else 0)
    return out


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    stuck = [r.get("stk") for r in crow]                     # the coach's stuck counter per control step (core row key stk)
    weapon, hp, pack = [], [], []
    for t in range(len(s)):                                  # value at stream record t (record 0 = the reset)
        try:
            me = s.obs(t).get("self") or {}
        except Exception:                                    # noqa: BLE001
            me = {}
        weapon.append(me.get("weapon"))
        hp.append(me.get("hp"))
        v = inv(s, t)
        pack.append(None if v is None else sum(1 for x in v if not (isinstance(x, list) and x and isinstance(x[0], str) and x[0].startswith("STN-"))))
    return owner, rule, stuck, weapon, hp, pack


def raw_acts(s):
    """Per cause the raw marker act steps, and the stream level MULTI, UNKNOWN and FALL_OTHER records, plus death and life end steps."""
    n = len(s)
    prev = markers(inv(s, 0))
    acts, multi, unknown, fall_other = {}, [], [], []
    known = set(ALL_IDS)
    for name in prev:
        if name not in known:
            unknown.append([0, name])
    for t in range(1, n):
        cur = markers(inv(s, t))
        same_life = s.life_id(t) == s.life_id(t - 1)
        for name in set(cur) | set(prev):
            c0, c1 = prev.get(name, 0), cur.get(name, 0)
            if name not in known and c1 and c1 != c0:
                unknown.append([t, name])
            if c1 > c0 or (0 < c1 < c0):
                acts.setdefault(name, []).append(t)
                if c1 - c0 > 1:
                    multi.append([t, name, c0, c1])
            if c1 < c0 and same_life:
                fall_other.append([t, name, c0, c1])
        prev = cur
    death = sorted(t for t in range(n) if (not s.alive(t)) or s.events(t, "death", target=AGENT) or t >= n - 1)
    life_end = sorted(t for t in range(n) if t + 1 >= n or not s.alive(t + 1) or s.life_id(t + 1) != s.life_id(t))
    return acts, multi, unknown, fall_other, death, life_end


def score(root, out=None, arms_sel=None):
    root = Path(root)
    out = Path(out) if out else root
    out.mkdir(parents=True, exist_ok=True)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)
    aset = load_armed_set(SPEC, catalogue=CAT)                # catalogue check ON, no fallback
    causes = [aset.cause(b) for b in ALL_IDS]
    cache = load_cache(out)
    for arm in arms:
        ad = root / arm
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, open(ad / "episodes.jsonl"))}
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
            g, e = int(m.group(1)), int(m.group(2))
            key = f"{arm}|{g}|{e}"
            if (g, e) not in eps or key in cache or not str(eps[(g, e)].get("stream", "")).replace("\\", "/").endswith(os.path.basename(f)):
                continue
            s = load_stream(f)
            row = {"passes": {}, "agent": {}, "disc": {}, "other_body": {}, "viol": {}, "errors": {}, "fires_all": {}}
            for c in causes:
                try:
                    r = gate_and_fire(c, s, aset)
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                row["passes"][c.id] = list(r["passes"])
                row["agent"][c.id] = [fi.step for fi in r["fires"] if fi.body == AGENT]
                row["disc"][c.id] = [fi.step for fi in r["discoveries"]]
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = sorted({fi.step for fi in r["fires"]})
                row["viol"][c.id] = len(r["placement_violations"])
            acts, multi, unknown, fall_other, death, life_end = raw_acts(s)
            owner, rule, stuck, weapon, hp, pack = per_step(ad, g, e, s)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, stuck=stuck, weapon=weapon, hp=hp,
                       pack=pack, kills=ep.get("kills"), deaths=ep.get("deaths"), restarts=ep.get("restarts"), hits=ep.get("hits"),
                       visible_hits=ep.get("visible_hits"), shots=ep.get("shots"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"),
                       harness=ep.get("harness"), stream=os.path.basename(f), stream_sha256=ep.get("stream_sha256"),
                       raw_acts={b: v for b, v in acts.items() if v}, multi=multi, unknown=unknown, fall_other=fall_other,
                       death_steps=death, life_end_steps=life_end)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "on_pass", "on_pass_unseen", "next", "off_gate_death", "off_gate_other",
        "answered", "late", "silent_life_end", "silent_other", "oracle_on_pass", "oracle_next", "oracle_off_gate", "other_body", "violations",
        "unexplained", "errors")


def decode(cache):
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
        D = set(r.get("death_steps") or ())
        LE = set(r.get("life_end_steps") or ())
        for b in ALL_IDS:
            d = A.setdefault(b, {**{k: 0 for k in COLS}, "kind": CLS.get(b) or "spare", "armed": b in CLS, "examples": []})
            d["episodes"] += 1
            if b in r["errors"]:
                d["errors"] += 1
                continue
            G = set(r["passes"].get(b) or ())
            Ar = set((r.get("raw_acts") or {}).get(b) or ())
            F = set(r["agent"].get(b) or ())
            nb = int(r["other_body"].get(b, 0) or 0)
            d["gate_steps"] += len(G)
            d["raw_acts"] += len(Ar)
            d["oracle_fires"] += len(F)
            d["other_body"] += nb
            d["violations"] += r["viol"].get(b, 0)
            ex = {}
            if b not in CLS:                                  # spare: any act or firing is unexplained
                u = len(Ar) + len(F) + nb
                d["unexplained"] += u
                if u:
                    ex = {"raw": sorted(Ar)[:5], "oracle": sorted(F)[:5], "other_body": nb}
            else:
                on = Ar & G
                nxt = {t for t in Ar - G if t - 1 in G}
                off = Ar - G - nxt
                d["on_pass"] += len(on)
                d["on_pass_unseen"] += len(on - F)
                d["next"] += len(nxt)
                d["off_gate_death"] += len(off & D)
                d["off_gate_other"] += len(off - D)
                late = {t for t in G if t not in Ar and t + 1 in Ar}
                sil = {t for t in G if t not in Ar and t + 1 not in Ar}
                d["answered"] += len(G) - len(sil) - len(late)
                d["late"] += len(late)
                d["silent_life_end"] += len(sil & LE)
                d["silent_other"] += len(sil - LE)
                fon = F & G
                fnx = {t for t in F - G if t - 1 in G}
                foff = F - G - fnx
                d["oracle_on_pass"] += len(fon)
                d["oracle_next"] += len(fnx)
                d["oracle_off_gate"] += len(foff)
                d["unexplained"] += len(off) + len(nxt) + len(sil) + len(foff) + len(fnx) + nb
                if off or sil or foff or nb or nxt or fnx:
                    ex = {"off": sorted(off)[:5], "silent": sorted(sil)[:5], "oracle_off": sorted(foff)[:5], "other_body": nb,
                          "next": sorted(nxt)[:5], "oracle_next": sorted(fnx)[:5]}
            if ex and len(d["examples"]) < 8:
                d["examples"].append({"group": r["group"], "ep": r["ep"], **ex})
    for arm, A in list(out.items()):
        rows = [r for r in cache.values() if r["arm"] == arm]
        tot = {k: sum(v[k] for b, v in A.items() if b in CLS) for k in COLS if k != "episodes"}
        tot["episodes"] = len(rows)
        tot["spare_unexplained"] = sum(A[b]["unexplained"] for b in SPARES if b in A)
        tot["spare_gate_steps"] = sum(A[b]["gate_steps"] for b in SPARES if b in A)
        tot["multi_steps"] = sum(len(r.get("multi") or ()) for r in rows)
        tot["unknown_markers"] = sum(len(r.get("unknown") or ()) for r in rows)
        tot["fall_other"] = sum(len(r.get("fall_other") or ()) for r in rows)
        tot["marker_acts_any"] = sum(len(v) for r in rows for v in (r.get("raw_acts") or {}).values())
        tot["unexplained_total"] = tot["unexplained"] + tot["spare_unexplained"] + tot["multi_steps"] + tot["unknown_markers"] + tot["fall_other"]
        tot["anomaly_examples"] = [[r["group"], r["ep"], k, x] for r in rows for k in ("multi", "unknown", "fall_other") for x in (r.get(k) or ())][:8]
        out[arm + "|total"] = tot
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    out = None
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    root, sel = args[0], (args[1:] or None)
    c = score(root, out, sel)
    dec = decode(c)
    (Path(out or root) / "decode-refill.json").write_text(json.dumps(dec, indent=1))
    for k, v in dec.items():
        if k.endswith("|total"):
            print("DECODE", k, {x: y for x, y in v.items() if not x.endswith("_examples")})
    arms = sorted({r["arm"] for r in c.values()})
    for arm in arms:
        rows = [r for r in c.values() if r["arm"] == arm]
        fires = sum(1 for r in rows for b in CLS if r["agent"].get(b) or r["other_body"].get(b))
        spare = sum(len(r["fires_all"].get(b) or ()) for r in rows for b in SPARES)
        disc = sum(1 for r in rows for b in CLS if r["disc"].get(b))
        gates = sum(1 for r in rows for b in CLS if r["passes"].get(b))
        print(f"{arm:22s} eps {len(rows):3d} ep-bug gate passes {gates:4d} discoveries {disc:4d} firings any body {fires:4d} "
              f"spare firings {spare:3d} other-body {sum(r['other_body'].get(b, 0) for r in rows for b in CLS)} "
              f"errors {sum(len(r['errors']) for r in rows)} violations {sum(sum(r['viol'].values()) for r in rows)} "
              f"raw marker acts {sum(len(v) for r in rows for v in (r.get('raw_acts') or {}).values())}")
