r"""REFILL RN COPY (refill world_of_padman W9-RF, 2026-12-15) of mix_wpm8_eval.py, written by D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\world_of_padman\make_rn_eval.py. Changes:
  1. the bug worktree is the refill worktree D:\wt\bugs-world_of_padman-refill (pinned refill commit e8f8365ae, checks by
     defs_wpm8_rn.py), spec armed_set-refill-2026-12-14.json: all 58 causes evaluated (the 40 frozen plus W9-RF-R01..R08 and
     W9-RF-RP01..RP10), 45 counted (defs_wpm8_rn).
  2. the channel decoder reads the frozen "#w9" suffix (bits 0..47) and the refill word "#wr<5 hex>" before it (bits 48..65).
  3. it writes eval-rows-refill.json and decode-refill.json (never the frozen evaluator's eval-rows.json or decode.json).
  4. FROZEN-EQUAL: where the frozen evaluator's own eval-rows.json is in the root, the 40 frozen causes' passes must equal it on
     every episode (exit 3 otherwise).
Same row format (passes, agent, disc, other_body, viol, errors, fires_all per cause per episode). Original header follows.
EIGHT ARM check on world_of_padman freeze3 (2026-12-11): the evaluator, a port of mix_om8_eval.py to the World of Padman W9 set.
Written BEFORE any run.

Score arm folders with the FROZEN world_of_padman freeze3 bug set (tag bugs-world_of_padman-freeze3, 65c2c8f2f, spec
armed_set-2026-12-09.json; gates W9 and W9_PART, oracle W9_BIT and the plugin custom_2026_12_09 read only from D:\wt\bugs-world_of_padman,
whose key files and ufa/bugs folder must equal the tag, checked by defs_wpm8.check_worktree and check_imports). All 40 causes of the spec
are evaluated; the 27 of the armed key are counted (drivers/defs_wpm8.py); the 13 unarmed (10 spares, 3 dropped) are only checked silent.
The catalogue check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only). A discovery is the
frozen attribution rule (ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or after the agent's first pass of the
bug's own gate in the same episode. Per cause and episode the row keeps gate pass steps, agent firing steps, discovery steps, firing steps
of any body, firings by other bodies, placement violations.

THE BUG CHANNEL DECODED AT EVERY STEP (the bug job's mirror9.py logic): the step's code is the suffix "#w9<12 hex>" every listed bot carries
in actors[].name (one code per step; bots disagreeing is a channel fault); a cause ACTS at step t when its bit is set. Per armed cause:
gate steps (the Python tracker, the frozen gate), raw act steps, ACTS OFF GATE (bit without the gate), SILENT GATE PASSES (gate without
the bit); any bit of an unarmed cause; steps where bots disagree; steps with a malformed suffix; steps with no bot listed (counted apart:
the code cannot be read there, and a gate pass on such a step is listed). UNEXPLAINED = acts off gate + silent passes + unarmed bits +
disagree steps + malformed suffix steps + oracle firings off gate + firings by another body. It must be 0 on the armed build. On the clean
and disarmed builds: 0 raw acts and 0 oracle firings of all 40 causes, 0 suffixed names.

Per step (for the play and diagnosis readers): owner and rule (core rows, owner[t-1] = owner of control step t), the held weapon, alive,
an enemy perceived (obs perceived non empty), health, armour, the held weapon's ammo (self.ammo_reserve; World of Padman sends one ammo
count per weapon in ammo_reserve, leaving ammo_mag null), extra.weapons_mask, agent kill, death and pickup events per stream record; per
episode the harness counters of episodes.jsonl (handover starts, survival rule S0, S1, S2 and weapon rule W counters of the handover8 arms).

  mix_wpm8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, sys
from pathlib import Path

BWT = r"D:\wt\bugs-world_of_padman-refill"   # REFILL RN COPY
SPEC_REL = "ufa/adapters/world_of_padman/bugs/armed_set-refill-2026-12-14.json"   # REFILL RN COPY
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs_wpm8_rn import CLS, check_against_tag, check_worktree, check_imports  # noqa: E402   REFILL RN COPY
check_worktree()
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                                     # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                               # noqa: E402
from ufa.bugs.attribution import gate_and_fire                               # noqa: E402
from ufa.adapters.world_of_padman.bugs import custom_2026_12_09 as WC        # noqa: E402
from ufa.adapters.world_of_padman.bugs import custom_2026_12_14_refill as RFM  # noqa: E402   REFILL RN COPY
BIT = {**WC.BIT, **{b: 48 + v for b, v in RFM.BIT_RF.items()}}              # REFILL RN COPY: refill word as bits 48..65
import ufa                                                                   # noqa: E402
check_imports()
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS = check_against_tag()
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 58 and len(UNARMED) == 13 and len(WC.CAUSES) == 40 and len(RFM.CAUSES_RF) == 18   # REFILL RN COPY
FROZEN_IDS = [c for c, _k in WC.CAUSES]                                    # REFILL RN COPY
assert sorted(BIT) == sorted(ALL_IDS)
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
SUF = re.compile(r"#w9([0-9a-f]{12})$")


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL RN COPY
    return json.loads(p.read_text()) if p.exists() else {}


SUF_RF = re.compile(r"#wr([0-9a-f]{5})(?=(#w9[0-9a-f]{12})?$)")   # REFILL RN COPY: the refill word, before any frozen suffix


def channel(s):
    """REFILL RN COPY. Per stream record: (code or None, flags). Code = the frozen "#w9<12 hex>" suffix (bits 0..47) plus the refill word
    "#wr<5 hex>" shifted to bits 48..65; every listed bot must carry the same code; a "#w9" or "#wr" that does not parse is malformed."""
    codes, no_actor, disagree, bad, suffixed = [], [], [], [], 0
    for t in range(len(s)):
        o = s.obs(t)
        acts = o.get("actors") or []
        if not acts:
            no_actor.append(t)
            codes.append(None)
            continue
        sf, malformed = set(), False
        for a in acts:
            n = str(a.get("name") or "")
            m = SUF.search(n)
            mr = SUF_RF.search(n)
            sf.add((int(m.group(1), 16) if m else 0) | ((int(mr.group(1), 16) << 48) if mr else 0))
            malformed |= ("#w9" in n and not m) or ("#wr" in n and not mr)
        if any(sf):
            suffixed += 1
        if malformed:
            bad.append(t)
            codes.append(None)
            continue
        if len(sf) > 1:
            disagree.append(t)
            codes.append(None)
            continue
        codes.append(sf.pop())
    return codes, no_actor, disagree, bad, suffixed


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon, alive, perc, hp, armor, ammo, wmask = [], [], [], [], [], [], []
    pick = []
    for t in range(len(s)):                                  # at stream record t (record 0 = the reset)
        o = s.obs(t)
        me = o.get("self") or {}
        ex = o.get("extra") or {}
        weapon.append(me.get("weapon"))
        alive.append(1 if me.get("alive") else 0)
        perc.append(len(o.get("perceived") or []))
        hp.append(me.get("hp"))
        armor.append(me.get("armor"))
        ammo.append(me.get("ammo_reserve"))                  # World of Padman sends ammo in self.ammo_reserve (ammo_mag is null)
        wmask.append(int(ex.get("weapons_mask") or 0))
        for ev in (o.get("events") or ()):
            if isinstance(ev, dict) and ev.get("type") == "pickup" and (ev.get("target") == AGENT or ev.get("source") == AGENT):
                amt = int(round(float(ev.get("amount") or 1.0)))
                pick.append([t, amt, ev.get("detail")])
    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    return owner, rule, weapon, alive, perc, hp, armor, ammo, wmask, pick, kills, deaths


def score(root, out=None, arms_sel=None):
    root = Path(root)
    out = Path(out) if out else root
    out.mkdir(parents=True, exist_ok=True)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)
    aset = load_armed_set(SPEC, catalogue=CAT)                # catalogue check ON, no fallback
    check_imports()
    causes = [aset.cause(b) for b in ALL_IDS]
    cache = load_cache(out)
    for arm in arms:
        ad = root / arm
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, open(ad / "episodes.jsonl"))}
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
            if not m or ".cut-" in f:
                continue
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
                row["passes"][c.id] = list(r["passes"])
                row["agent"][c.id] = [fi.step for fi in r["fires"] if fi.body == AGENT]
                row["disc"][c.id] = [fi.step for fi in r["discoveries"]]
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = sorted({fi.step for fi in r["fires"]})
                row["viol"][c.id] = len(r["placement_violations"])
            codes, no_actor, disagree, bad, suffixed = channel(s)
            raw = {b: [t for t, c in enumerate(codes) if c and (c >> BIT[b] & 1)] for b in ALL_IDS}   # REFILL RN COPY
            owner, rule, weapon, alive, perc, hp, armor, ammo, wmask, pick, kills, deaths = per_step(ad, g, e, s)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       alive=alive, perc=perc, hp=hp, armor=armor, ammo=ammo, wmask=wmask, pickups=pick, kill_steps=kills, death_steps_ev=deaths,
                       harness=ep.get("harness"),
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"), stream=os.path.basename(f),
                       raw_acts={b: v for b, v in raw.items() if v}, no_actor_steps=no_actor, disagree_steps=disagree,
                       bad_suffix_steps=bad, suffixed_steps=suffixed)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL RN COPY
    return cache


def frozen_equal(cache, out):   # REFILL RN COPY: the 40 frozen causes' passes must equal the frozen evaluator's own rows
    p = Path(out) / "eval-rows.json"
    if not p.exists():
        return {"checked": False, "why": "no eval-rows.json of the frozen evaluator in this root"}
    own = json.loads(p.read_text())
    keys = sorted(set(own) | set(cache))
    miss = [k for k in keys if k not in own or k not in cache]
    bad = [k for k in keys if k in own and k in cache
           and any(sorted(own[k]["passes"].get(b) or []) != sorted(cache[k]["passes"].get(b) or []) for b in FROZEN_IDS)]
    return {"checked": True, "episodes_own": len(own), "episodes_refill": len(cache), "missing": miss, "mismatch_episodes": bad + miss,
            "causes_compared": len(FROZEN_IDS)}


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "acts_off_gate", "silent_gate", "silent_gate_no_actor", "oracle_off_gate",
        "other_body", "violations", "unexplained", "errors")


def decode(cache):
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
        NA = set(r.get("no_actor_steps") or ())
        for b in ALL_IDS:
            d = A.setdefault(b, {**{k: 0 for k in COLS}, "kind": CLS.get(b) or "unarmed", "armed": b in CLS, "examples": []})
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
            if b not in CLS:                                  # unarmed cause: any act or firing is unexplained
                u = len(Ar) + len(F) + nb
                d["unexplained"] += u
                if u:
                    ex = {"raw": sorted(Ar)[:5], "oracle": sorted(F)[:5], "other_body": nb}
            else:
                off = Ar - G
                sil = G - Ar
                sil_na = sil & NA
                foff = F - G
                d["acts_off_gate"] += len(off)
                d["silent_gate"] += len(sil - NA)
                d["silent_gate_no_actor"] += len(sil_na)
                d["oracle_off_gate"] += len(foff)
                d["unexplained"] += len(off) + len(sil - NA) + len(foff) + nb
                if off or sil or foff or nb:
                    ex = {"off": sorted(off)[:5], "silent": sorted(sil)[:5], "silent_no_actor": sorted(sil_na)[:5],
                          "oracle_off": sorted(foff)[:5], "other_body": nb}
            if ex and len(d["examples"]) < 8:
                d["examples"].append({"group": r["group"], "ep": r["ep"], **ex})
    for arm, A in list(out.items()):
        rows = [r for r in cache.values() if r["arm"] == arm]
        tot = {k: sum(v[k] for b, v in A.items() if b in CLS) for k in COLS if k != "episodes"}
        tot["episodes"] = len(rows)
        tot["unarmed_unexplained"] = sum(A[b]["unexplained"] for b in UNARMED if b in A)
        tot["unarmed_gate_steps"] = sum(A[b]["gate_steps"] for b in UNARMED if b in A)
        tot["no_actor_steps"] = sum(len(r.get("no_actor_steps") or ()) for r in rows)
        tot["disagree_steps"] = sum(len(r.get("disagree_steps") or ()) for r in rows)
        tot["bad_suffix_steps"] = sum(len(r.get("bad_suffix_steps") or ()) for r in rows)
        tot["suffixed_steps"] = sum(int(r.get("suffixed_steps") or 0) for r in rows)
        tot["unexplained_total"] = tot["unexplained"] + tot["unarmed_unexplained"] + tot["disagree_steps"] + tot["bad_suffix_steps"]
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
    if not c:                                                  # an empty or missing root must never read as "0 firings"
        print("REFUSED: no arm folder with episodes.jsonl and no episode scored under", root)
        sys.exit(2)
    dec = decode(c)
    (Path(out or root) / "decode-refill.json").write_text(json.dumps(dec, indent=1))   # REFILL RN COPY
    fz = frozen_equal(c, Path(out or root))                                          # REFILL RN COPY
    print("FROZEN-EQUAL", json.dumps(fz))
    if fz["checked"] and fz["mismatch_episodes"]:
        print("REFUSED: the frozen causes' passes differ from the frozen evaluator's own eval-rows.json")
        sys.exit(3)
    for k, v in dec.items():
        if k.endswith("|total"):
            print("DECODE", k, v)
    arms = sorted({r["arm"] for r in c.values()})
    for arm in arms:
        rows = [r for r in c.values() if r["arm"] == arm]
        fires = sum(1 for r in rows for b in CLS if r["agent"].get(b) or r["other_body"].get(b))
        unarmed = sum(len(r["fires_all"].get(b) or ()) for r in rows for b in UNARMED)
        disc = sum(1 for r in rows for b in CLS if r["disc"].get(b))
        gates = sum(1 for r in rows for b in CLS if r["passes"].get(b))
        print(f"{arm:22s} eps {len(rows):3d} ep-bug gate passes {gates:4d} discoveries {disc:4d} firings any body {fires:4d} "
              f"unarmed-cause firings {unarmed:3d} other-body {sum(r['other_body'].get(b, 0) for r in rows for b in CLS)} "
              f"errors {sum(len(r['errors']) for r in rows)} violations {sum(sum(r['viol'].values()) for r in rows)} "
              f"raw acts {sum(len(v) for r in rows for v in (r.get('raw_acts') or {}).values())}")
