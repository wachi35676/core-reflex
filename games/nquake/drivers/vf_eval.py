# VIEW FIX COPY (2026-12-16) made by make_vf_drivers.py; every change is in drivers.diff
# REFILL ROUND 2 COPY (2026-12-16) made by make_rf2_drivers.py; every change is in drivers.diff
r"""EIGHT ARM check on nquake freeze2 (2026-12-12): the evaluator, a port of mix_wpm8_eval.py to the nQuake NQ9 set.
Written BEFORE any run.

Score arm folders with the FROZEN nquake freeze2 bug set (tag bugs-nquake-freeze2, 42f6c2b5c, spec armed_set_2026-12-09.json;
gates NQ9 and NQ9_PART, oracle NQ9_CHAN and the plugin custom_2026_12_09 read only from D:\wt\bugs-nquake, whose key files and
ufa/bugs folder must equal the tag, checked by defs_nqm8.check_worktree and check_imports). All 64 causes of the spec are evaluated;
the 30 of the armed key are counted (drivers/defs_nqm8.py); the 34 unarmed (19 spares, 15 dropped) are only checked silent.
The catalogue check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only). A discovery is
the frozen attribution rule (ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or after the agent's first
pass of the bug's own gate in the same episode. Per cause and episode the row keeps gate pass steps, agent firing steps, discovery
steps, firing steps of any body, firings by other bodies, placement violations.

THE BUG CHANNEL DECODED AT EVERY STEP (the bug job's eval_nq9.py / custom_2026_12_09.mirror logic): the observation key
extra.ufa_chan carries the list of 1-based channel numbers (custom_2026_12_09.NUM) of armed causes whose gate first passed in the
current life at step t ([] when none). Per armed cause: gate steps (the Python tracker, the frozen gate), raw act steps, ACTS OFF
GATE (channel number without the gate), SILENT GATE PASSES (gate without the channel number); any channel number of an unarmed cause;
steps with missing extra.ufa_chan key; steps with a malformed channel number (outside 1..64). UNEXPLAINED = acts off gate + silent
passes + unarmed channel acts + missing channel steps + bad channel steps + oracle firings off gate + firings by another body. It
must be 0 on the armed build. On the clean and disarmed builds: 0 raw acts, 0 oracle firings of all 64 causes, 0 non-empty channel
steps, 0 missing channel keys.

Per step (for the play and diagnosis readers): owner and rule (core rows, owner[t-1] = owner of control step t), the held weapon,
alive, perceived enemy count, health, armour, the held weapon's ammo (self.ammo_reserve; nQuake has no magazine reload, ammo_mag is
null), the four ammo pools [shells, nails, rockets, cells] from extra.ammo, extra.items weapon bitmask, agent kill, death and pickup
events per stream record; per episode the harness counters of episodes.jsonl (handover starts, survival rule S0, S1, S2 and weapon
rule W counters of the handover8 arms).

  mix_nqm8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, sys
from pathlib import Path

BWT = r"D:\wt\bugs-nquake-viewfix"
SPEC_REL = "ufa/adapters/nquake/bugs/armed_set-viewfix-2026-12-16.json"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs_vf import CLS, check_against_tag, check_worktree, check_imports  # noqa: E402
check_worktree()
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                                     # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                               # noqa: E402
from ufa.bugs.attribution import gate_and_fire                               # noqa: E402
from ufa.adapters.nquake.bugs import custom_2026_12_09 as NC                 # noqa: E402
from ufa.adapters.nquake.bugs import custom_refill2_2026_12_15 as N2          # noqa: E402
import ufa                                                                   # noqa: E402
check_imports()
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS = check_against_tag()
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 82 and len(UNARMED) == 33 and len(NC.CAUSES) == 64
NAME_OF = dict(N2.NAME)          # channel numbers 1..64 frozen, 65..82 new
assert sorted(NAME_OF.values()) == sorted(ALL_IDS)
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"
    return json.loads(p.read_text()) if p.exists() else {}


def channel(s):
    """Per stream record: decode obs.extra.ufa_chan (1-based numbers in custom_2026_12_09.NUM)."""
    raw = {b: [] for b in ALL_IDS}
    missing, bad, nonempty = [], [], 0
    for t in range(len(s)):
        o = s.obs(t)
        rec = NC.chan_of(o)
        if rec is None:
            missing.append(t)
            continue
        if rec:
            nonempty += 1
        for x in rec:
            cid = NAME_OF.get(x)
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
    weapon, alive, perc, hp, armor, ammo, ammo_all, items = [], [], [], [], [], [], [], []
    pick = []
    for t in range(len(s)):                                  # at stream record t (record 0 = the reset)
        o = s.obs(t)
        me = o.get("self") or {}
        ex = o.get("extra") or {}
        am = ex.get("ammo") or {}
        weapon.append(me.get("weapon"))
        alive.append(1 if me.get("alive") else 0)
        perc.append(len(o.get("perceived") or []))
        hp.append(me.get("hp"))
        armor.append(me.get("armor"))
        ammo.append(me.get("ammo_reserve"))                  # nQuake sends ammo in self.ammo_reserve (ammo_mag is null)
        ammo_all.append([int(am.get(k) or 0) for k in ("shells", "nails", "rockets", "cells")])
        items.append(int(ex.get("items") or 0))
        for ev in (o.get("events") or ()):
            if isinstance(ev, dict) and ev.get("type") == "pickup" and (ev.get("target") == AGENT or ev.get("source") == AGENT):
                pick.append([t, ev.get("detail")])
    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    return owner, rule, weapon, alive, perc, hp, armor, ammo, ammo_all, items, pick, kills, deaths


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
            raw, missing, bad, nonempty = channel(s)
            owner, rule, weapon, alive, perc, hp, armor, ammo, ammo_all, items, pick, kills, deaths = per_step(ad, g, e, s)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       alive=alive, perc=perc, hp=hp, armor=armor, ammo=ammo, ammo_all=ammo_all, items=items, pickups=pick,
                       kill_steps=kills, death_steps_ev=deaths, harness=ep.get("harness"),
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"), stream=os.path.basename(f),
                       raw_acts={b: v for b, v in raw.items() if v}, missing_chan_steps=missing, bad_chan_steps=bad,
                       nonempty_chan_steps=nonempty)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))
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
    (Path(out or root) / "decode-refill.json").write_text(json.dumps(dec, indent=1))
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
