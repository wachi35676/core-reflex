r"""REFILL COPY (ashworth_station, 2026-12-15) of mix_as8_eval.py. Changes, nothing else:
  (1) defs from defs_asrf.py (this folder): the refill worktree, the refill commit and spec armed_set-refill-2026-12-14.json (76
      causes: the frozen 30 and the 46 AS8-RF, all armed and counted; the frozen 3 spares built and never armed); the worktree checks
      (ufa folder equal to the refill commit, no untracked file) apply to the refill worktree;
  (2) TWO MORE CHANNELS: extra.hits and extra.shots are decoded at every step like extra.score_value (natural part = value mod 2^20,
      the real count, must never fall within a life; bits 20 and up map to refill ids 0..32 on hits and 33..45 on shots); unmapped
      bits and bad values of every channel are counted; SELFDIFF stays on the score channel only;
  (3) outputs eval-rows-refill.json and decode-refill.json (the frozen evaluator's eval-rows.json and decode.json are never written);
  (4) the 33 / 3 / 33 count assert becomes 79 / 3 / 33 + 33 + 13.
Original docstring follows.

EIGHT ARM check on ashworth_station freeze1 (2026-12-10): evaluator with the BUG CHANNEL DECODED AT EVERY STEP. Port of
mix_ss8_eval.py of the sandstorm_cla_go eight arm check to this game's channel. Read only over run folders; writes <out>/eval-rows.json and
<out>/decode.json.

Set: tag bugs-ashworth_station-freeze1 (ec3b3eab), armed_set-2026-12-08.json (30 causes, gates AS8 or chain over AS8 links, oracles
AS8_BIT, plugin custom_2026_12_08) read only from D:\wt\bugs-ashworth_station, whose ufa folder must equal the tag with no untracked file.
CATALOGUE: loaded with the check ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only); a refusal
stops the script. The 30 armed causes are counted (drivers/defs_as8.py). The 3 spares (AS8-R03, AS8-P11, AS8-RP09) are patched but never
armed: their gate (spec gate) and their oracle (AS8_BIT) are evaluated from the spec at the tag, and they must stay silent.

Per cause and episode (the frozen attribution rule ufa.bugs.attribution.gate_and_fire): gate pass steps, agent firing steps, discovery
steps (own oracle on body self at or after the first own gate pass), firing steps of any body, firings by other bodies, placement
violations. Per step: owner and rule (core rows), weapon (stream obs self.weapon). Per episode: kills, deaths, hits, shots, steps from
episodes.jsonl.

THE CHANNEL AT EVERY STEP (raw, independent of the oracle code): the patch writes score = (real score mod 2^20) + code into the game's
score, code = sum of 2**(20+n) over the armed causes whose predicate holds at this step, REPLACED every step (custom_2026_12_08.py header).
For every stream record t: v = obs.extra.score_value; natural = v & (2^20 - 1), code bits = the set bits from 20 up. Each code bit maps to
exactly one of the 33 patched ids (defs_as8.IDS order); a set bit no id maps to is UNMAPPED. A non integer or negative value is BADVALUE;
obs.extra.score.self different from score_value is SELFDIFF. The natural part must never decrease within a life.
Classes per armed cause (fixed in the plan before any run):
  raw acts:        ON_PASS (a gate pass of the cause at t), NEXT (no pass at t, a pass at t-1; listed apart but COUNTED in UNEXPLAINED,
                   because this design acts on the gate step itself), OFF_GATE (neither; split at a death or last step and elsewhere);
  gate passes:     ANSWERED (raw act at t), SILENT (none; split at a life ending step and elsewhere);
  oracle firings:  on pass, off gate; firings by another body.
  UNEXPLAINED = raw NEXT + raw OFF_GATE + SILENT passes + oracle firings off gate + firings by another body + any act or firing of a
  spare + UNMAPPED bits + BADVALUE values + SELFDIFF rows. It must be 0 on the armed build. On the clean and disarmed builds: 0 oracle
  firings of all 33, 0 raw acts, 0 unmapped, 0 badvalue (gate passes there are expected and are all "silent", since nothing can answer).

  mix_as8_eval.py <root> [--out <dir>] [arm ...]
"""
import glob, gzip, json, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs_asrf import BWT, TAG, SPEC_REL, CLS, BIT0, NEW_IDS, check_against_tag   # noqa: E402  REFILL
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the bug worktree's ufa folder differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(1, BWT)
from ufa.bugs.spec import load_armed_set                                # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
from ufa.bugs.gates import evaluate_gate                                 # noqa: E402
from ufa.bugs.oracles import evaluate_oracle                             # noqa: E402
import ufa                                                               # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS, CODE, CODE2, CODE3 = check_against_tag()   # REFILL: CODE2 = hits channel, CODE3 = shots channel
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 79 and len(UNARMED) == 3 and len(CODE) == 33 and len(CODE2) == 33 and len(CODE3) == 13 and len(CLS) == 76   # REFILL
NEW = list(NEW_IDS)
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
NAT = (1 << BIT0) - 1


def load_set():
    aset = load_armed_set(SPEC, catalogue=CAT)           # the check ON; a refusal raises and stops the script
    print("CATALOGUE loaded with the check ON", flush=True)
    spares = {c["id"]: c for c in json.load(open(SPEC, encoding="utf-8"))["spares"]}
    return aset, spares


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL
    return json.loads(p.read_text()) if p.exists() else {}


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon = []
    for t in range(len(s)):
        try:
            weapon.append((s.obs(t).get("self") or {}).get("weapon"))
        except Exception:                                    # noqa: BLE001
            weapon.append(None)
    return owner, rule, weapon


def channel(s):
    """Every step decode of extra.score_value (frozen ids, CODE; SELFDIFF against extra.score.self), extra.hits (refill ids 0..32,
    CODE2) and extra.shots (refill ids 33..45, CODE3): acts per cause id, unmapped bits, bad values, self mismatches, natural part checks
    per channel. REFILL: two channels added."""
    acts, unmapped, bad, selfdiff, natdrop = {}, [], [], [], []
    natmax = 0
    for field, cmap in (("score_value", CODE), ("hits", CODE2), ("shots", CODE3)):
        prev = None
        prev_life = None
        for t in range(len(s)):
            try:
                life = s.life_id(t)
            except Exception:                                    # noqa: BLE001
                life = None
            if life != prev_life:
                prev = None
                prev_life = life
            ex = s.obs(t).get("extra") or {}
            v = ex.get(field)
            if v is None:
                continue
            if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 or float(v) != int(v):
                bad.append([t, v, field])
                continue
            if field == "score_value":
                sc = ex.get("score")
                if isinstance(sc, dict) and sc.get("self") != v:
                    selfdiff.append([t, sc.get("self"), v])
            n = int(v)
            nat = n & NAT
            if field == "score_value":
                natmax = max(natmax, nat)
            if prev is not None and nat < prev:
                natdrop.append([t, prev, nat, field])
            prev = nat
            code = n >> BIT0
            b = BIT0
            while code:
                if code & 1:
                    cid = cmap.get(b)
                    if cid is None:
                        unmapped.append([t, b, field])
                    else:
                        acts.setdefault(cid, []).append(t)
                code >>= 1
                b += 1
    return acts, unmapped, bad, selfdiff, natdrop, natmax


def wave_game(s):
    """Descriptive wave game measures per step (the steps where they happen; the readers map steps to owners): waves cleared (objective
    wave_cleared events), train open objectives, pickups by kind, kills with the weapon held at that step, completed reloads (magazine up
    with the same weapon and reserve down, no pickup at that step), weapon switches (weapon field changes while alive)."""
    w = {"wave_cleared": [], "objective_other": [], "pickups": [], "kills": [], "reloads": [], "switches": []}
    prev = None
    for t in range(len(s)):
        o = s.obs(t)
        me = o.get("self") or {}
        ev = o.get("events") or []
        picked = False
        for e in ev:
            ty, det = e.get("type"), (e.get("detail") or {})
            if ty == "objective" and e.get("source") == "self":
                (w["wave_cleared"] if det.get("kind") == "wave_cleared" else w["objective_other"]).append([t, det.get("kind")])
            elif ty == "pickup" and e.get("source") == "self":
                w["pickups"].append([t, det.get("kind")])
                picked = True
            elif ty == "kill" and e.get("source") == "self":
                w["kills"].append([t, me.get("weapon")])
        if prev is not None and me.get("alive") and prev.get("alive"):
            if me.get("weapon") != prev.get("weapon"):
                w["switches"].append([t, prev.get("weapon"), me.get("weapon")])
            elif (not picked and isinstance(me.get("ammo_mag"), (int, float)) and isinstance(prev.get("ammo_mag"), (int, float))
                  and me["ammo_mag"] > prev["ammo_mag"] and (me.get("ammo_reserve") or 0) < (prev.get("ammo_reserve") or 0)):
                w["reloads"].append([t, me.get("weapon")])
        prev = me
    return w


def score(root, out=None, arms_sel=None):
    root = Path(root)
    out = Path(out) if out else root
    out.mkdir(parents=True, exist_ok=True)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)
    aset, spares = load_set()
    causes = [aset.cause(b) for b in ALL_IDS if b in CLS]
    cache = load_cache(out)
    for arm in arms:
        ad = root / arm
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, open(ad / "episodes.jsonl"))}
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            if ".cut-" in f:
                continue
            m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
            g, e = int(m.group(1)), int(m.group(2))
            key = f"{arm}|{g}|{e}"
            if (g, e) not in eps or key in cache or not str(eps[(g, e)].get("stream", eps[(g, e)].get("stream_file", ""))).replace("\\", "/").endswith(os.path.basename(f)):
                continue
            s = load_stream(f)
            row = {"passes": {}, "agent": {}, "disc": {}, "other_body": {}, "viol": {}, "errors": {}, "fires_all": {}}
            for c in causes:
                try:
                    r = gate_and_fire(c, s, aset)
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                row["passes"][c.id] = sorted(r["passes"])
                row["agent"][c.id] = sorted(fi.step for fi in r["fires"] if fi.body == AGENT)
                row["disc"][c.id] = sorted(fi.step for fi in r["discoveries"])
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = sorted({fi.step for fi in r["fires"]})
                row["viol"][c.id] = len(r["placement_violations"])
            for b, c in spares.items():                      # spares: spec gate and oracle evaluated directly (never counted)
                try:
                    ps = sorted(evaluate_gate(c["gate"], s, aset.params))
                    fs = evaluate_oracle(c["oracle"], s, aset.params)
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][b] = repr(ex)[:300]
                    continue
                row["passes"][b] = ps
                row["agent"][b] = sorted(fi.step for fi in fs if fi.body == AGENT)
                row["disc"][b] = []
                row["other_body"][b] = sum(1 for fi in fs if fi.body != AGENT)
                row["fires_all"][b] = sorted({fi.step for fi in fs})
                row["viol"][b] = 0
            acts, unmapped, bad, selfdiff, natdrop, natmax = channel(s)
            row["wave"] = wave_game(s)
            owner, rule, weapon = per_step(ad, g, e, s)
            n = len(s)
            life_end = sorted(t for t in range(n) if t + 1 >= n or s.life_id(t + 1) != s.life_id(t))
            death = sorted(t for t in range(n) if (not s.alive(t)) or s.events(t, "death", target=AGENT) or t >= n - 1)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=n, lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), damage=ep.get("damage"), stream=os.path.basename(f),
                       raw_acts={b: sorted(v) for b, v in acts.items()}, unmapped=unmapped, badvalue=bad, selfdiff=selfdiff,
                       natural_drop=natdrop, natural_max=natmax, death_steps=death, life_end_steps=life_end, catalogue="ON")
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "on_pass", "next", "off_gate_death", "off_gate_other", "answered",
        "silent_life_end", "silent_other", "oracle_on_pass", "oracle_off_gate", "other_body", "violations", "unexplained", "errors")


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
            if b not in CLS:
                u = len(Ar) + len(F) + nb
                d["unexplained"] += u
                if u:
                    ex = {"raw": sorted(Ar)[:5], "oracle": sorted(F)[:5], "other_body": nb}
            else:
                on = Ar & G
                nxt = {t for t in Ar - G if t - 1 in G}
                off = Ar - G - nxt
                d["on_pass"] += len(on)
                d["next"] += len(nxt)
                d["off_gate_death"] += len(off & D)
                d["off_gate_other"] += len(off - D)
                sil = G - Ar
                d["answered"] += len(G) - len(sil)
                d["silent_life_end"] += len(sil & LE)
                d["silent_other"] += len(sil - LE)
                fon, foff = F & G, F - G
                d["oracle_on_pass"] += len(fon)
                d["oracle_off_gate"] += len(foff)
                d["unexplained"] += len(nxt) + len(off) + len(sil) + len(foff) + nb
                if off or sil or foff or nb or nxt:
                    ex = {"off": sorted(off)[:5], "silent": sorted(sil)[:5], "oracle_off": sorted(foff)[:5], "other_body": nb,
                          "next": sorted(nxt)[:5]}
            if ex and len(d["examples"]) < 8:
                d["examples"].append({"group": r["group"], "ep": r["ep"], **ex})
    for arm, A in list(out.items()):
        rows = [r for r in cache.values() if r["arm"] == arm]
        tot = {k: sum(v[k] for b, v in A.items() if b in CLS) for k in COLS if k != "episodes"}
        tot["episodes"] = len(rows)
        tot["spare_unexplained"] = sum(A[b]["unexplained"] for b in UNARMED if b in A)
        tot["spare_gate_steps"] = sum(A[b]["gate_steps"] for b in UNARMED if b in A)
        tot["unmapped_bits"] = sum(len(r.get("unmapped") or ()) for r in rows)
        tot["badvalue"] = sum(len(r.get("badvalue") or ()) for r in rows)
        tot["selfdiff"] = sum(len(r.get("selfdiff") or ()) for r in rows)
        tot["natural_drop"] = sum(len(r.get("natural_drop") or ()) for r in rows)
        tot["natural_max"] = max([r.get("natural_max") or 0 for r in rows] or [0])
        tot["unexplained_all"] = tot["unexplained"] + tot["spare_unexplained"] + tot["unmapped_bits"] + tot["badvalue"] + tot["selfdiff"]
        tot["examples_unmapped"] = [[r["group"], r["ep"], x] for r in rows for x in (r.get("unmapped") or ())][:8]
        tot["examples_natural_drop"] = [[r["group"], r["ep"], x] for r in rows for x in (r.get("natural_drop") or ())][:8]
        tot["next_by_bug"] = {b: A[b]["next"] for b in CLS if A.get(b, {}).get("next")}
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
    (Path(out or root) / "decode-refill.json").write_text(json.dumps(dec, indent=1))   # REFILL
    for k, v in dec.items():
        if k.endswith("|total"):
            print("DECODE", k, {x: y for x, y in v.items() if not x.startswith("examples")})
    arms = sorted({r["arm"] for r in c.values()})
    for arm in arms:
        rows = [r for r in c.values() if r["arm"] == arm]
        fires = sum(1 for r in rows for b in CLS if r["agent"].get(b) or r["other_body"].get(b))
        unarmed = sum(len(r["fires_all"].get(b) or ()) for r in rows for b in UNARMED)
        disc = sum(1 for r in rows for b in CLS if r["disc"].get(b))
        gates = sum(1 for r in rows for b in CLS if r["passes"].get(b))
        print(f"{arm:22s} eps {len(rows):3d} ep-bug gate passes {gates:4d} discoveries {disc:4d} firings any body {fires:4d} "
              f"spare firings {unarmed:3d} other-body {sum(r['other_body'].get(b, 0) for r in rows for b in CLS)} "
              f"errors {sum(len(r['errors']) for r in rows)} violations {sum(sum(r['viol'].values()) for r in rows)} "
              f"raw acts {sum(len(v) for r in rows for v in (r.get('raw_acts') or {}).values())}")
