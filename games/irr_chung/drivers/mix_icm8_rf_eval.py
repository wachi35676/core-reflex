r"""REFILL COPY (irr_chung, 2026-12-15) of mix_icm8_eval.py (sha256 70ac6c10c84e3a24a9ec89ddf7c2f75606363bd672bfcdfc521703c4d7fa10ae). Changes, nothing else:
  (1) BWT = the refill worktree D:\wt\bugs-irr_chung-refill (ufa, ufa.bugs and the plugins imported from there), SPEC_REL = the refill
      spec armed_set-refill-2026-12-14.json (44 causes: the 27 frozen, unchanged, then the 17 IC-RF); defs_icm8 (imported from the ORIGINAL
      driver folder) still checks the FROZEN worktree and tag; the refill worktree's spec at HEAD must equal its blob at the refill commit;
  (2) the refill plugin custom_refill_2026_12_14 is imported beside the frozen custom_2026_12_10; the channel decoder knows numbers 1..44;
  (3) ALL_IDS = the 44 ids; CLS = the 12 frozen plus the 17 IC-RF ids (all armed in the refill armed leg); UNARMED = the frozen 15;
  (4) the rows go to eval-rows-refill.json and the decode to decode-refill.json (the frozen file names are never written).
Original docstring follows.

EIGHT ARM check on irr_chung freeze1 (2026-12-13): the evaluator, a port of mix_rpm8_eval.py (red_planet_rampage) to the IC10 set.
Written BEFORE any run.

Score arm folders with the FROZEN irr_chung freeze1 bug set (tag bugs-irr_chung-freeze1, 46b818156, spec armed_set_2026-12-10.json;
gates IC10 and IC10_PART, oracle IC10_CHAN, plugin custom_2026_12_10 and gate module ic10_gate_2026_12_10 read only from
D:\wt\bugs-irr_chung, whose key files and ufa/bugs folder must equal the tag, checked by defs_icm8.check_worktree and check_imports).
All 27 causes of the spec are evaluated; the 12 of the armed key are counted (drivers/defs_icm8.py); the 15 unarmed (the spare IC-RP06
and the 14 dropped) are only checked silent. The catalogue check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\
bugs-with-sources.csv, read only). A discovery is the frozen attribution rule (ufa.bugs.attribution.gate_and_fire, the RP gates as the
spec's two link chains, prefix IC10_PART then IC10): the bug's oracle fired for body self at or after the agent's first pass of the bug's
own gate in the same episode. Per cause and episode the row keeps gate pass steps, agent firing steps, discovery steps, firing steps of
any body, firings by other bodies, placement violations.

THE BUG CHANNEL DECODED AT EVERY STEP (custom_2026_12_10.chan_of and mirror logic, the bug job's eval_ic10.py): obs extra.ufa_chan is
the list of 1 based cause numbers (IDS order) of ARMED causes whose gate passes at this step, [] otherwise (copied from the hook reply
key "bc" by live_ic10.install_channel). Per armed cause: gate steps (the frozen gate), raw act steps, ACTS OFF GATE (number without the
gate), SILENT GATE PASSES (gate without the number); any number of an unarmed cause; numbers outside 1..27 (unknown); steps where
extra.ufa_chan is missing or not a list (missing channel); crash rows (an "error" event) are left out of the mirror as the plugin does
and counted. UNEXPLAINED = acts off gate + silent passes + unarmed numbers + unknown + missing + oracle firings off gate + firings by
another body. It must be 0 on the armed build. On the disarmed and clean builds: 0 raw acts, 0 oracle firings of all 27 causes, 0
non empty channel steps (the disarmed hook sends no "bc"; the clean pin's shipped hook has no channel at all, so its ufa_chan is []).

LIVES: the agent never stays dead (a death and respawn pair in place, alive always true); a life ends at a death event of the agent.

Per step (for the play and diagnosis readers): owner, rule and fire (core rows, owner[t-1] = owner of control step t), the held weapon
(self.weapon: gun2 or one of the nine melee weapons, ladder position), health, pool (self.ammo_mag, the gun's one pool, 230 at start),
air (|self.vel z| >= 300 units/s, defs_icm8.AIR_VZ), horizontal speed, perceived enemy count, own gun shots (weapon_fired detail gun2),
own melee blows (weapon_fired detail melee), own hits (damage_dealt by self, the gate's hit), damage taken from a monster, pickups (with
pool and health change at the step), weapon switches (weapon at t differs from t-1); own kills with the target, the weapon class (gun
when gun2 held at t and t-1, melee when the same melee weapon held at t and t-1, switch otherwise, the gate's own rule), the 3D distance
from own position at t-1 to the victim's at t-1 (the gate's d), the prior own kills of that target in the episode, whether it was a
travel kill (prior >= 1 and no agent death since the last kill of it), the agent's health at t, the blow amount (air blow when >= 24),
shots so far; death steps; the APPLIED action presses of every control step from the run's actions file ("applied" rows: fire, jump,
next_weapon, move, turn); per episode the harness counters of episodes.jsonl, the episode's steps and done reason.

  mix_icm8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, math, os, re, sys
from pathlib import Path

BWT = r"D:\wt\bugs-irr_chung-refill"   # REFILL
SPEC_REL = "ufa/adapters/irr_chung/bugs/armed_set-refill-2026-12-14.json"   # REFILL
REFILL_COMMIT = "44024d758626ffefa5aa621c1b8d9821cd09cd53"
sys.path.insert(0, r"D:\wt\core-reflex-mix-irr_chung-8arms\drivers")   # REFILL: defs_icm8 from the original folder
from defs_icm8 import CLS, AIR_VZ, LADDER, GUN, check_against_tag, check_worktree, check_imports  # noqa: E402
check_worktree()
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                                     # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                               # noqa: E402
from ufa.bugs.attribution import gate_and_fire                               # noqa: E402
from ufa.adapters.irr_chung.bugs import custom_2026_12_10 as NC              # noqa: E402
from ufa.adapters.irr_chung.bugs import custom_refill_2026_12_14 as RF       # noqa: E402  REFILL
import ufa                                                                   # noqa: E402
check_imports()
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS = check_against_tag()
assert len(ALL_IDS) == 27 and NC.IDS == ALL_IDS
# REFILL: the refill spec at HEAD equals its blob at the refill commit; 27 frozen ids then the 17 IC-RF ids; numbers 1..44
import subprocess as _sp, hashlib as _hl
_head = (Path(BWT) / SPEC_REL).read_bytes().replace(b"\r\n", b"\n")
_atc = _sp.run(["git", "-C", BWT, "show", f"{REFILL_COMMIT}:{SPEC_REL}"], capture_output=True, check=True).stdout.replace(b"\r\n", b"\n")
assert _head == _atc, "refill spec differs from its blob at the refill commit"
_RSPEC = json.loads(_atc)
assert [c["id"] for c in _RSPEC["causes"]] == ALL_IDS + RF.IDS and RF.IDS == ['IC-RF-R01', 'IC-RF-R02', 'IC-RF-R03', 'IC-RF-R04', 'IC-RF-R05', 'IC-RF-P01', 'IC-RF-P02', 'IC-RF-P03', 'IC-RF-P04', 'IC-RF-P05', 'IC-RF-RP01', 'IC-RF-RP02', 'IC-RF-RP03', 'IC-RF-RP04', 'IC-RF-RP05', 'IC-RF-RP06', 'IC-RF-RP07']
CLS = {**CLS, **{c["id"]: c["class"] for c in _RSPEC["causes"] if c["id"] in RF.IDS}}
ALL_IDS = ALL_IDS + list(RF.IDS)
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 44 and len(UNARMED) == 15 and len(CLS) == 29
NAME_OF = {**{v: k for k, v in NC.NUM.items()}, **{v: k for k, v in RF.NUM.items()}}
assert sorted(NAME_OF) == list(range(1, 45)) and all(int(_RSPEC["channel"]["numbers"][k]) == v for v, k in NAME_OF.items())
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
AIR_DMG = 24.0


def gf(c, s, aset):
    return gate_and_fire(c, s, aset)


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL
    return json.loads(p.read_text()) if p.exists() else {}


def _crash(o):
    return any(e.get("type") == "error" for e in (o.get("events") or []))


def channel(s):
    """Per stream record: decode obs.extra.ufa_chan (1 based IDS numbers)."""
    raw = {b: [] for b in ALL_IDS}
    missing, unknown, nonempty, crash = [], [], [], []
    for t in range(len(s)):
        o = s.obs(t) or {}
        if _crash(o):
            crash.append(t)
            continue
        v = (o.get("extra") or {}).get("ufa_chan")
        if not isinstance(v, list):
            missing.append(t)
            continue
        if v:
            nonempty.append(t)
        for n in v:
            try:
                n = int(n)
            except (TypeError, ValueError):
                unknown.append(t)
                continue
            if n not in NAME_OF:
                unknown.append(t)
            else:
                raw[NAME_OF[n]].append(t)
    return raw, missing, unknown, nonempty, crash


def applied_presses(stream_path, n):
    """Applied fire, jump, next_weapon, move, turn per control step (record i), from <arm>/actions/<stream>.jsonl(.gz) "applied" rows."""
    d, b = os.path.split(stream_path)
    c = sorted(glob.glob(os.path.join(os.path.dirname(d), "actions", b.replace(".jsonl.gz", ".jsonl") + "*")))
    out = {k: [0] * n for k in ("fire", "jump", "next_weapon", "move", "turn")}
    if not c:
        return out, None
    op = gzip.open if c[0].endswith(".gz") else open
    with op(c[0], "rt", encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            ap, i = r.get("applied"), r.get("i")
            if isinstance(ap, dict) and isinstance(i, int) and 0 <= i < n:
                for k in out:
                    if ap.get(k):
                        out[k][i] = 1
    return out, os.path.basename(c[0])


def _ev(o, typ, src="self"):
    return [e for e in (o.get("events") or []) if e.get("type") == typ and (src is None or e.get("source") == src)]


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    fire = [r.get("f") for r in crow]
    P = {k: [] for k in ("weapon", "lpos", "alive", "perc", "hp", "pool", "air", "speed", "vz", "nshot", "nblow", "hit", "dmg_taken",
                         "switch", "pickup")}
    kill_info, deaths, pickups = [], [], []
    killed, death_since = {}, {}
    shots = 0
    for t in range(len(s)):
        o = s.obs(t) or {}
        me = o.get("self") or {}
        vel = me.get("vel") or [0, 0, 0]
        prev = (s.obs(t - 1) or {}) if t > 0 else None
        ps = (prev or {}).get("self") or {}
        w = me.get("weapon")
        ns = sum(1 for x in _ev(o, "weapon_fired") if x.get("detail") == GUN)
        nb = sum(1 for x in _ev(o, "weapon_fired") if x.get("detail") == "melee")
        shots += ns
        P["weapon"].append(w)
        P["lpos"].append(LADDER.index(w) if w in LADDER else -1)
        P["alive"].append(1 if me.get("alive") else 0)
        P["perc"].append(len(o.get("perceived") or []))
        P["hp"].append(me.get("hp"))
        P["pool"].append(me.get("ammo_mag"))
        vz = float(vel[2] or 0) if len(vel) > 2 and vel[2] is not None else 0.0
        P["vz"].append(round(vz, 2))
        P["air"].append(1 if abs(vz) >= AIR_VZ else 0)
        P["speed"].append(round(math.hypot(float(vel[0] or 0), float(vel[1] or 0)), 3))
        P["nshot"].append(ns)
        P["nblow"].append(nb)
        dd = _ev(o, "damage_dealt")
        P["hit"].append(len(dd))
        P["dmg_taken"].append(round(sum(float(x.get("amount") or 0) for x in _ev(o, "damage_taken", None) if isinstance(x.get("source"), int)), 2))
        P["switch"].append(1 if prev is not None and ps.get("weapon") is not None and ps.get("weapon") != w else 0)
        pk = _ev(o, "pickup", None)
        P["pickup"].append(len(pk))
        for x in pk:
            pickups.append([t, x.get("amount"), (me.get("ammo_mag") or 0) - (ps.get("ammo_mag") or 0) if prev else None,
                            round(float(me.get("hp") or 0) - float(ps.get("hp") or 0), 2) if prev else None])
        died = bool(_ev(o, "death", None))
        if died:
            deaths.append(t)
        if prev is not None:
            acts_prev = {a["id"]: a for a in (prev.get("actors") or [])}
            dmg_now = {}
            for x in dd:
                dmg_now[x["target"]] = max(dmg_now.get(x["target"], 0.0), float(x.get("amount") or 0.0))
            same_w = ps.get("weapon") == w
            cls = "gun" if (w == GUN and same_w) else ("melee" if (w != GUN and same_w) else "switch")
            for x in _ev(o, "kill"):
                tid = x.get("target")
                d = round(math.dist(ps["pos"], acts_prev[tid]["pos"]), 2) if tid in acts_prev and ps.get("pos") else -1.0
                prior = killed.get(tid, 0)
                travel = prior >= 1 and not death_since.get(tid, True)
                kill_info.append([t, tid, cls, d, prior, int(travel), me.get("hp"), round(dmg_now.get(tid, 0.0), 2), shots, w])
        if died:
            for k in death_since:
                death_since[k] = True
        for x in _ev(o, "kill"):
            tid = x.get("target")
            killed[tid] = killed.get(tid, 0) + 1
            death_since[tid] = False
    kills = [k[0] for k in kill_info]
    return owner, rule, fire, P, kills, kill_info, deaths, pickups


def score(root, out=None, arms_sel=None):
    root = Path(root)
    out = Path(out) if out else root
    out.mkdir(parents=True, exist_ok=True)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists()
                              and ".cut-" not in p.name and ".void-" not in p.name)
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
            raw, missing, unknown, nonempty, crash = channel(s)
            owner, rule, fire, P, kills, kill_info, deaths, pickups = per_step(ad, g, e, s)
            presses, actions_file = applied_presses(f, len(s))
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), owner=owner, rule=rule, fire=fire, **P,
                       press=presses, actions_file=actions_file, kill_steps=kills, kill_info=kill_info, pickups=pickups,
                       death_steps_ev=deaths, harness=ep.get("harness"), dead=ep.get("dead"), done_reason=ep.get("done_reason"),
                       restarts=ep.get("restarts"), kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"),
                       visible_hits=ep.get("visible_hits"), shots=ep.get("shots"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"),
                       stream=os.path.basename(f), raw_acts={b: v for b, v in raw.items() if v}, missing_chan_steps=missing,
                       unknown_num_steps=unknown, nonempty_chan_steps=nonempty, crash_steps=crash)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "acts_off_gate", "silent_gate", "oracle_off_gate",
        "other_body", "violations", "unexplained", "errors")


def decode(cache):
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
        crash = set(r.get("crash_steps") or ())
        for b in ALL_IDS:
            d = A.setdefault(b, {**{k: 0 for k in COLS}, "kind": CLS.get(b) or "unarmed", "armed": b in CLS, "examples": []})
            d["episodes"] += 1
            if b in r["errors"]:
                d["errors"] += 1
                continue
            G = set(r["passes"].get(b) or ()) - crash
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
        for k in ("missing_chan_steps", "unknown_num_steps", "nonempty_chan_steps", "crash_steps"):
            tot[k] = sum(len(r.get(k) or ()) for r in rows)
        tot["unexplained_total"] = tot["unexplained"] + tot["unarmed_unexplained"] + tot["missing_chan_steps"] + tot["unknown_num_steps"]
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
    (Path(out or root) / "decode-refill.json").write_text(json.dumps(dec, indent=1))   # REFILL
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
