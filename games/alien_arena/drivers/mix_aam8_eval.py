r"""EIGHT ARM check on alien_arena freeze2 (2026-12-13): the evaluator, a port of mix_nqm8_eval.py to the Alien Arena AA9 set.
Written BEFORE any run.

Score arm folders with the FROZEN alien_arena freeze2 bug set (tag bugs-alien_arena-freeze2, b54ad175a, spec armed_set_2026-12-10.json;
gate AA9, oracle AA9_CHAN and the plugin custom_2026_12_09 read only from D:\wt\bugs-alien_arena, whose key files and ufa/bugs folder
must equal the tag, checked by defs_aam8.check_worktree and check_imports). All 136 causes of the spec are evaluated; the 45 of the
armed key are counted (drivers/defs_aam8.py); the 91 unarmed (19 spares, the dropped and struck) are only checked silent.
The catalogue check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only). A discovery is
the frozen attribution rule (ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or after the agent's first
pass of the bug's own gate in the same episode. Per cause and episode the row keeps gate pass steps, agent firing steps, discovery
steps, firing steps of any body, firings by other bodies, placement violations. The plugin's stream cache (custom_2026_12_09._CACHE,
keyed by id(stream)) is CLEARED before every stream, so a reused object id can never return an earlier stream's steps.

THE BUG CHANNEL DECODED AT EVERY STEP (the bug job's eval_aa9.py logic): the observation key extra.ufa_chan carries the list of 1-based
channel numbers (custom_2026_12_09.NUM, 1..136) of armed causes whose predicate holds at step t ([] when none). The channel is decoded
here directly (the plugin's oracle_steps raises on an unknown number). Per armed cause: gate steps (the Python tracker, the frozen gate),
raw act steps, ACTS OFF GATE (channel number without the gate), SILENT GATE PASSES (gate without the channel number); any channel number
of an unarmed cause; steps with missing extra.ufa_chan key; steps with a malformed channel number (not an integer in 1..136).
UNEXPLAINED = acts off gate + silent passes + unarmed channel acts + missing channel steps + bad channel steps + oracle firings off gate
+ firings by another body. It must be 0 on the armed build. On the clean and disarmed builds: 0 raw acts, 0 oracle firings of all 136
causes, 0 non-empty channel steps, 0 missing channel keys.

Per step (for the play and diagnosis readers): owner, rule and fire (core rows, owner[t-1] = owner of control step t), the held weapon
(self.weapon classname), alive, perceived enemy count, health, armour, the held weapon's ammo (self.ammo_reserve; None for the alien
blaster and the violator, which use none; Alien Arena has no magazine and no reload action), crouched (self.crouched), on ground
(extra.onground), score (extra.score), agent kill, death and pickup events (pickup detail = the classnames of the step) per stream
record; per episode the harness counters of episodes.jsonl (handover starts, survival rule S0, S1, S2 and weapon rule W counters of the
handover8 arms).

  mix_aam8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, sys
from pathlib import Path

BWT = r"D:\wt\bugs-alien_arena"
SPEC_REL = "ufa/adapters/alien_arena/bugs/armed_set_2026-12-10.json"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs_aam8 import CLS, check_against_tag, check_worktree, check_imports  # noqa: E402
check_worktree()
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                                     # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                               # noqa: E402
from ufa.bugs.attribution import gate_and_fire                               # noqa: E402
from ufa.bugs.gates import evaluate_gate                                     # noqa: E402
from ufa.bugs.oracles import evaluate_oracle                                 # noqa: E402
from ufa.adapters.alien_arena.bugs import custom_2026_12_09 as NC                 # noqa: E402
import ufa                                                                   # noqa: E402
check_imports()
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS = check_against_tag()
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 136 and len(UNARMED) == 91 and len(NC.CAUSES) == 136
assert [c for c, _k, _p in NC.CAUSES] == ALL_IDS or sorted(c for c, _k, _p in NC.CAUSES) == sorted(ALL_IDS)
NAME_OF = {v: k for k, v in NC.NUM.items()}
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def one_link(c):
    """71 of the 136 spec causes (the spec's RP causes, 15 of them armed and counted) have gates written in the frozen spec as type
    "chain" with ONE link (the AA9 predicate itself, which holds only
    where the whole chain holds); the frozen ufa.bugs.gates.gate_chain refuses a chain under 2 links (ValueError), so the frozen
    gate_and_fire cannot score them. With one link gate_chain's own algorithm would return exactly that link's passes (no earlier link
    to match, no same_life or within_s key in the spec), so the harness evaluates the single link in its place and applies
    gate_and_fire's discovery and placement lines unchanged. Fixed before any run (an attachment point fix; frozen files untouched)."""
    g = c.gate if isinstance(c.gate, dict) else None
    if g and g.get("type") == "chain" and len(g.get("links") or []) == 1 and not g.get("same_life") and g.get("within_s") is None:
        return dict(g["links"][0])
    return None


def gf(c, s, aset):
    link = one_link(c)
    if link is None:
        return gate_and_fire(c, s, aset)
    passes = evaluate_gate(link, s, aset.params)
    fires = evaluate_oracle(c.oracle, s, aset.params)
    first = passes[0] if passes else None
    disc = [f for f in fires if f.body == AGENT and first is not None and first <= f.step]
    viol = [f for f in fires if first is None or f.step < first]
    return {"passes": passes, "first_pass": first, "fires": fires, "discoveries": disc, "placement_violations": viol}


def load_cache(out):
    p = Path(out) / "eval-rows.json"
    return json.loads(p.read_text()) if p.exists() else {}


def channel(s):
    """Per stream record: decode obs.extra.ufa_chan (1-based numbers in custom_2026_12_09.NUM)."""
    raw = {b: [] for b in ALL_IDS}
    missing, bad, nonempty = [], [], 0
    for t in range(len(s)):
        o = s.obs(t)
        ex = o.get("extra") or {}
        if "ufa_chan" not in ex:
            missing.append(t)
            continue
        rec = ex.get("ufa_chan") or []
        if rec:
            nonempty += 1
        for x in rec:
            cid = NAME_OF.get(x) if isinstance(x, int) and not isinstance(x, bool) else None
            if cid is None:
                bad.append(t)
            else:
                raw[cid].append(t)
    return raw, missing, bad, nonempty


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    fire = [r.get("f") for r in crow]                        # fire[t-1] = fire of the applied action of control step t (core row "f")
    weapon, alive, perc, hp, armor, ammo, crouch, ground, score_ = [], [], [], [], [], [], [], [], []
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
        ammo.append(me.get("ammo_reserve"))                  # None for the alien blaster and the violator
        crouch.append(1 if me.get("crouched") else 0)
        ground.append(None if ex.get("onground") is None else (1 if ex.get("onground") else 0))
        score_.append(ex.get("score"))
        for ev in (o.get("events") or ()):
            if isinstance(ev, dict) and ev.get("type") == "pickup" and (ev.get("target") == AGENT or ev.get("source") == AGENT):
                pick.append([t, ev.get("detail")])
    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    return owner, rule, fire, weapon, alive, perc, hp, armor, ammo, crouch, ground, score_, pick, kills, deaths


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
            NC._CACHE.clear()                                # never a stale id(stream) entry
            row = {"passes": {}, "agent": {}, "disc": {}, "other_body": {}, "viol": {}, "errors": {}, "fires_all": {}}
            for c in causes:
                try:
                    r = gf(c, s, aset)
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                row["passes"][c.id] = list(r["passes"])
                row["agent"][c.id] = [fi.step for fi in r["fires"] if fi.body == AGENT]
                row["disc"][c.id] = [fi.step for fi in r["discoveries"]]
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = sorted({fi.step for fi in r["fires"]})
                row["viol"][c.id] = len(r["placement_violations"])
            raw, missing, bad, nonempty = channel(s)
            owner, rule, fire, weapon, alive, perc, hp, armor, ammo, crouch, ground, score_, pick, kills, deaths = per_step(ad, g, e, s)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, fire=fire, weapon=weapon,
                       alive=alive, perc=perc, hp=hp, armor=armor, ammo=ammo, crouch=crouch, ground=ground, score=score_, pickups=pick,
                       kill_steps=kills, death_steps_ev=deaths, harness=ep.get("harness"),
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"), stream=os.path.basename(f),
                       raw_acts={b: v for b, v in raw.items() if v}, missing_chan_steps=missing, bad_chan_steps=bad,
                       nonempty_chan_steps=nonempty)
            cache[key] = row
    (out / "eval-rows.json").write_text(json.dumps(cache, default=str))
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "acts_off_gate", "silent_gate", "oracle_off_gate",
        "other_body", "violations", "unexplained", "errors")


def decode(cache):
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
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
                foff = F - G
                d["acts_off_gate"] += len(off)
                d["silent_gate"] += len(sil)
                d["oracle_off_gate"] += len(foff)
                d["unexplained"] += len(off) + len(sil) + len(foff) + nb
                if off or sil or foff or nb:
                    ex = {"off": sorted(off)[:5], "silent": sorted(sil)[:5], "oracle_off": sorted(foff)[:5], "other_body": nb}
            if ex and len(d["examples"]) < 8:
                d["examples"].append({"group": r["group"], "ep": r["ep"], **ex})
    for arm, A in list(out.items()):
        rows = [r for r in cache.values() if r["arm"] == arm]
        tot = {k: sum(v[k] for b, v in A.items() if b in CLS) for k in COLS if k != "episodes"}
        tot["episodes"] = len(rows)
        tot["unarmed_unexplained"] = sum(A[b]["unexplained"] for b in UNARMED if b in A)
        tot["unarmed_gate_steps"] = sum(A[b]["gate_steps"] for b in UNARMED if b in A)
        tot["missing_chan_steps"] = sum(len(r.get("missing_chan_steps") or ()) for r in rows)
        tot["bad_chan_steps"] = sum(len(r.get("bad_chan_steps") or ()) for r in rows)
        tot["nonempty_chan_steps"] = sum(int(r.get("nonempty_chan_steps") or 0) for r in rows)
        tot["unexplained_total"] = tot["unexplained"] + tot["unarmed_unexplained"] + tot["missing_chan_steps"] + tot["bad_chan_steps"]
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
    (Path(out or root) / "decode.json").write_text(json.dumps(dec, indent=1))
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
