r"""REFILL RN COPY (2026-12-14, refill by adding D164 D167(d) D169) of mix_ixm8_eval.py. Changes:
  1. The refill spec armed_set-refill-2026-12-14.json read from the refill worktree D:\wt\bugs-inexor-refill (key files equal to the
     pinned refill commit, defs_ixm8_rn.check_worktree; the frozen worktree still equal to bugs-inexor-freeze3), its three plugins
     (custom_2026_12, custom_2026_12_06 frozen; custom_2026_12_14 the refill gate IXN8_PHITX). All 18 causes (15 frozen, 3 new) are
     scored with the same row format (passes, agent, disc, other_body, viol, fires_all per cause per episode); BITS and ALLBITS hold
     the 18 bits, so a new cause's bit decodes as its own act, not a bad channel step.
  2. Writes eval-rows-refill.json and decode-refill.json (never the frozen evaluator's eval-rows.json and decode.json).
  3. After scoring, when <root>/eval-rows.json (the frozen evaluator's rows) exists, the 15 frozen causes' passes must equal those rows on
     every episode present in both, and the episode sets must be equal: written to frozen-check-refill.json, exit 3 on any difference.
     --require-frozen makes a missing eval-rows.json a failure (exit 4); the clean leg is read with it.
Original docstring follows.

EIGHT ARM check on inexor freeze3 (2026-12-13): the evaluator, a port of mix_cum8_eval.py (cube) to the Inexor freeze3 set.
Written BEFORE any run.

Score arm folders with the FROZEN inexor freeze3 bug set (tag bugs-inexor-freeze3, 217428342, spec armed_set-2026-12-10-freeze3.json;
gates IXN6_* and the oracle IXN6_FISTBIT of the plugins custom_2026_12 and custom_2026_12_06 read only from D:\wt\bugs-inexor, whose key
files and ufa/bugs folder must equal the tag, checked by defs_ixm8.check_worktree and check_imports). The spec holds exactly the 15
armed and counted causes (drivers/defs_ixm8.py); no spare or dropped cause is built into the patched client. The catalogue check is ON
(C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only). A discovery is the frozen attribution rule
(ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or after the agent's first pass of the bug's own gate in
the same episode. Per cause and episode the row keeps gate pass steps, agent firing steps, discovery steps, firing steps of any body,
firings by other bodies, placement violations.

THE BUG CHANNEL DECODED AT EVERY STEP (the bug job's own reader bugs-work/r9/eval_r9.py decode()): the fist count extra.ammo_all[0]
at stream record u against record u - 1. On a JUDGED step (alive at both records, no respawn event at u) a rise is split into the 15
cause bits (defs_ixm8.BITS): each set bit is a raw act of its cause at u; a rise with a bit no cause owns, or any fall, is a BAD channel
step. On any other step a change to a value other than 1 (the respawn reset) is a BAD channel step. A record without extra.ammo_all is
a MISSING channel step. Per cause: gate steps (the frozen gate through gate_and_fire), raw act steps, ACTS OFF GATE (act without a gate
pass at that step), SILENT GATE PASSES (gate pass without an act), oracle firings off gate, firings by another body.
UNEXPLAINED = acts off gate + silent passes + oracle firings off gate + firings by another body + missing channel steps + bad channel
steps. It must be 0 on the armed build. On the clean and disarmed builds: 0 raw acts, 0 oracle firings, 0 rising channel steps, 0
missing and 0 bad channel steps.

Per step (for the play and diagnosis readers): owner and rule (core rows, owner[t-1] = owner of control step t), the held weapon,
alive, perceived enemy count, health, armour, held weapon ammo (self.ammo_mag; the fist reports null), the seven gun pools
[fist, shotgun, chaingun, rocketlauncher, rifle, grenadelauncher, pistol] from extra.ammo_all (the fist pool with the cause bits
removed is not needed: it is reported as is), posture fields (on_ground from extra.move_state, else the engine's floor test extra.physstate >= 3 (PHYS_SLOPE), physstate, crouched (null: the fork has
no crouch), eye_height_now), agent hits, kills, deaths and pickups per stream record; per episode the harness counters of
episodes.jsonl.

  mix_ixm8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, sys
from pathlib import Path

BWT = r"D:\wt\bugs-inexor-refill"   # REFILL RN COPY
SPEC_REL = "ufa/adapters/inexor/bugs/armed_set-refill-2026-12-14.json"   # REFILL RN COPY
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs_ixm8_rn import CLS, BITS, check_against_tag, check_worktree, check_imports, check_frozen_worktree, FROZEN_ARMED  # noqa: E402
check_worktree()
check_frozen_worktree()                              # REFILL RN COPY
sys.path.insert(0, BWT)
import ufa.adapters.inexor.bugs.custom_2026_12      # noqa: E402,F401  (the frozen spec's plugins)
import ufa.adapters.inexor.bugs.custom_2026_12_06   # noqa: E402,F401
import ufa.adapters.inexor.bugs.custom_2026_12_14   # noqa: E402,F401  (REFILL RN COPY: gate IXN8_PHITX of the three new causes)
from ufa.bugs.spec import load_armed_set            # noqa: E402
from ufa.bugs.stream import load_stream, AGENT      # noqa: E402
from ufa.bugs.attribution import gate_and_fire      # noqa: E402
import ufa                                          # noqa: E402
check_imports()
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
ALL_IDS = check_against_tag()
assert sorted(ALL_IDS) == sorted(CLS)
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
ALLBITS = 0
for _b in BITS.values():
    ALLBITS |= _b


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL RN COPY
    return json.loads(p.read_text()) if p.exists() else {}


def channel(s):
    """Per stream: decode the fist count at every record (eval_r9.decode, plus missing and bad steps)."""
    raw = {b: [] for b in ALL_IDS}
    missing, bad, rising = [], [], 0
    for u in range(len(s)):
        if not (s.extra(u, "ammo_all") or []):
            missing.append(u)
    for u in range(1, len(s)):
        a = (s.extra(u - 1, "ammo_all") or [None])[0]
        b = (s.extra(u, "ammo_all") or [None])[0]
        if a is None or b is None:
            continue
        judged = s.alive(u - 1) and s.alive(u) and not s.events(u, "respawn")
        d = int(b) - int(a)
        if judged:
            if d < 0:
                bad.append(u)
            elif d > 0:
                rising += 1
                for cid, bit in BITS.items():
                    if d & bit:
                        raw[cid].append(u)
                if d & ~ALLBITS:
                    bad.append(u)
        elif b != a and b != 1:
            bad.append(u)
    return raw, missing, bad, rising


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon, alive, perc, hp, armor, ammo, ammo_all = [], [], [], [], [], [], []
    onground, physstate, crouched, eye_h = [], [], [], []
    pick = []
    for t in range(len(s)):                                  # at stream record t (record 0 = the reset)
        o = s.obs(t)
        me = o.get("self") or {}
        ex = o.get("extra") or {}
        am = ex.get("ammo_all") or []
        weapon.append(me.get("weapon"))
        alive.append(1 if me.get("alive") else 0)
        perc.append(len(o.get("perceived") or []))
        hp.append(me.get("hp"))
        armor.append(me.get("armor"))
        ammo.append(me.get("ammo_mag"))
        ammo_all.append([int(x or 0) for x in am[:7]])
        ms = ex.get("move_state") or {}
        ps = ex.get("physstate")
        if ms.get("on_ground") is not None:
            onground.append(1 if ms.get("on_ground") else 0)
        elif isinstance(ps, int) and not isinstance(ps, bool):   # the engine's own floor test physstate >= PHYS_SLOPE (3), as adapters14
            onground.append(1 if ps >= 3 else 0)
        else:
            onground.append(None)
        physstate.append(ex.get("physstate"))
        crouched.append(me.get("crouched"))
        eye_h.append(ex.get("eye_height_now"))
        for ev in (o.get("events") or ()):
            if isinstance(ev, dict) and ev.get("type") == "pickup" and (ev.get("target") == AGENT or ev.get("source") == AGENT):
                det = ev.get("detail")
                it = det.get("item_type") if isinstance(det, dict) else None
                pick.append([t, it])
    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    hits = [t for t in range(len(s)) for _ in s.events(t, "hit", source=AGENT)]
    shots = [t for t in range(len(s)) for _ in s.events(t, "weapon_fired", source=AGENT)]
    return owner, rule, weapon, alive, perc, hp, armor, ammo, ammo_all, onground, physstate, crouched, eye_h, pick, kills, deaths, hits, shots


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
            raw, missing, bad, rising = channel(s)
            (owner, rule, weapon, alive, perc, hp, armor, ammo, ammo_all, onground, physstate, crouched, eye_h, pick, kills, deaths,
             hits, shots) = per_step(ad, g, e, s)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       alive=alive, perc=perc, hp=hp, armor=armor, ammo=ammo, ammo_all=ammo_all,
                       onground=onground, physstate=physstate, crouched=crouched, eye_height=eye_h, pickups=pick,
                       kill_steps=kills, death_steps_ev=deaths, hit_steps=hits, shot_steps=shots, harness=ep.get("harness"),
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"), stream=os.path.basename(f),
                       raw_acts={b: v for b, v in raw.items() if v}, missing_chan_steps=missing, bad_chan_steps=bad,
                       nonempty_chan_steps=rising)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL RN COPY
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "acts_off_gate", "silent_gate", "oracle_off_gate",
        "other_body", "violations", "unexplained", "errors")


def decode(cache):
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
        for b in ALL_IDS:
            d = A.setdefault(b, {**{k: 0 for k in COLS}, "kind": CLS[b], "armed": True, "examples": []})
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
            off = Ar - G
            sil = G - Ar
            foff = F - G
            d["acts_off_gate"] += len(off)
            d["silent_gate"] += len(sil)
            d["oracle_off_gate"] += len(foff)
            d["unexplained"] += len(off) + len(sil) + len(foff) + nb
            if (off or sil or foff or nb) and len(d["examples"]) < 8:
                d["examples"].append({"group": r["group"], "ep": r["ep"], "off": sorted(off)[:5], "silent": sorted(sil)[:5],
                                      "oracle_off": sorted(foff)[:5], "other_body": nb})
    for arm, A in list(out.items()):
        rows = [r for r in cache.values() if r["arm"] == arm]
        tot = {k: sum(v[k] for b, v in A.items()) for k in COLS if k != "episodes"}
        tot["episodes"] = len(rows)
        tot["missing_chan_steps"] = sum(len(r.get("missing_chan_steps") or ()) for r in rows)
        tot["bad_chan_steps"] = sum(len(r.get("bad_chan_steps") or ()) for r in rows)
        tot["nonempty_chan_steps"] = sum(int(r.get("nonempty_chan_steps") or 0) for r in rows)
        tot["unexplained_total"] = tot["unexplained"] + tot["missing_chan_steps"] + tot["bad_chan_steps"]
        out[arm + "|total"] = tot
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    req_frozen = "--require-frozen" in args            # REFILL RN COPY
    args = [x for x in args if x != "--require-frozen"]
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
    for k, v in dec.items():
        if k.endswith("|total"):
            print("DECODE", k, v)
    arms = sorted({r["arm"] for r in c.values()})
    for arm in arms:
        rows = [r for r in c.values() if r["arm"] == arm]
        fires = sum(1 for r in rows for b in CLS if r["agent"].get(b) or r["other_body"].get(b))
        disc = sum(1 for r in rows for b in CLS if r["disc"].get(b))
        gates = sum(1 for r in rows for b in CLS if r["passes"].get(b))
        print(f"{arm:22s} eps {len(rows):3d} ep-bug gate passes {gates:4d} discoveries {disc:4d} firings any body {fires:4d} "
              f"other-body {sum(r['other_body'].get(b, 0) for r in rows for b in CLS)} "
              f"errors {sum(len(r['errors']) for r in rows)} violations {sum(sum(r['viol'].values()) for r in rows)} "
              f"raw acts {sum(len(v) for r in rows for v in (r.get('raw_acts') or {}).values())}")
    # ---- REFILL RN COPY: the frozen causes' passes against the frozen evaluator's own rows of this root
    fz = Path(root) / "eval-rows.json"
    if not fz.exists():
        print("FROZEN CHECK: no eval-rows.json in", root, "(frozen evaluator not run)")
        if req_frozen:
            sys.exit(4)
    else:
        fr = json.loads(fz.read_text())
        keys_r, keys_f = set(c), set(fr)
        diffs = []
        for k in sorted(keys_r & keys_f):
            for b in FROZEN_ARMED:
                a1, a2 = list(c[k]["passes"].get(b) or []), list((fr[k].get("passes") or {}).get(b) or [])
                if a1 != a2 or (b in c[k]["errors"]) != (b in (fr[k].get("errors") or {})):
                    diffs.append({"key": k, "cause": b, "refill": a1[:10], "frozen": a2[:10]})
        res = {"root": str(root), "episodes_refill": len(keys_r), "episodes_frozen": len(keys_f), "common": len(keys_r & keys_f),
               "only_refill": sorted(keys_r - keys_f), "only_frozen": sorted(keys_f - keys_r), "frozen_causes": len(FROZEN_ARMED),
               "differences": diffs, "equal": not diffs and keys_r == keys_f}
        (Path(out or root) / "frozen-check-refill.json").write_text(json.dumps(res, indent=1))
        print("FROZEN CHECK", "EQUAL" if res["equal"] else "DIFFERENT", {k: v for k, v in res.items() if k != "differences"} | {"n_diff": len(diffs)})
        if not res["equal"]:
            sys.exit(3)
