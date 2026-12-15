r"""REFILL COPY (cube_2_sauerbraten, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_sbm8_eval.py. Changes, nothing else:
  (1) BWT = the refill worktree D:\wt\bugs-cube_2_sauerbraten-refill pinned at the refill commit 2ba27c8558ac (its key files,
      the refill plugin and the ufa/bugs folder must equal that commit, no untracked file there); SPEC_REL = armed_set-refill-2026-12-14.json
      (68 causes: the frozen 51 byte equal to tag bugs-cube_2_sauerbraten-freeze1 of D:\wt\bugs-cube_2_sauerbraten, asserted, plus
      17 SB-RF); the frozen defs_sbm8 checks (class map against the freeze tag, frozen worktree) still run;
  (2) CLS = the frozen 36 plus the 17 new ids with their spec class; ALL_IDS the 68 spec causes; the channel numbers are
      custom_refill_2026_12_14.NUM_ALL (1..51 frozen, 52..68 refill); a number outside 1..68 is a bad channel step;
  (3) the outputs are <out>/eval-rows-refill.json and <out>/decode-refill.json (the frozen evaluator's files are never written).
Original docstring follows.

EIGHT ARM check on cube_2_sauerbraten freeze1 (2026-12-13): the evaluator, a port of mix_cum8_eval.py (original Cube) to the
Sauerbraten SB10 set, with the per step reader of mix_ixm8_eval.py (Inexor, the same engine family). Written BEFORE any run.

Score arm folders with the FROZEN cube_2_sauerbraten freeze1 bug set (tag bugs-cube_2_sauerbraten-freeze1, d498ffbf3, spec
armed_set_2026-12-10.json; gates SB10 and SB10_PART, oracle SB10_CHAN and the plugin custom_2026_12_10 read only from
D:\wt\bugs-cube_2_sauerbraten, whose key files and ufa/bugs folder must equal the tag, checked by defs_sbm8.check_worktree and
check_imports). All 51 causes of the spec are evaluated; the 36 of the armed key are counted (drivers/defs_sbm8.py); the 15 unarmed (4
spares, 11 dropped) are only checked silent. The catalogue check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\
bugs-with-sources.csv, read only). A discovery is the frozen attribution rule (ufa.bugs.attribution.gate_and_fire): the bug's oracle fired
for body self at or after the agent's first pass of the bug's own gate in the same episode. Per cause and episode the row keeps gate pass
steps, agent firing steps, discovery steps, firing steps of any body, firings by other bodies, placement violations.

THE BUG CHANNEL DECODED AT EVERY STEP (the bug job's custom_2026_12_10.mirror logic, as its eval_sb10.py reads it): the observation key
extra.ufa_chan carries the list of 1-based channel numbers (custom_2026_12_10.NUM) of armed causes whose gate first passed in the current
life at step t ([] when none). Per armed cause: gate steps (the frozen gate through gate_and_fire), raw act steps, ACTS OFF GATE (channel
number without the gate), SILENT GATE PASSES (gate without the channel number); any channel number of an unarmed cause; steps with
missing extra.ufa_chan key; steps with a malformed channel number (outside 1..51). UNEXPLAINED = acts off gate + silent passes + unarmed
channel acts + missing channel steps + bad channel steps + oracle firings off gate + firings by another body. It must be 0 on the armed
build. On the clean and disarmed builds: 0 raw acts, 0 oracle firings of all 51 causes, 0 non-empty channel steps, 0 missing channel keys.

Per step (for the play and diagnosis readers): owner and rule (core rows, owner[t-1] = owner of control step t), the held weapon, alive,
perceived enemy count, health, armour, held weapon ammo (self.ammo_mag; Sauerbraten has no magazine or reload, ammo_reserve is null), the
seven agent gun pools [fist, shotgun, chaingun, rocketlauncher, rifle, grenadelauncher, pistol] from extra.ammo_all (12 entries; 7..11 are
bot only guns), posture fields (on_ground from extra.move_state when present, else the engine's floor test extra.physstate >= 3
(PHYS_SLOPE), physstate, crouched (null: Sauerbraten has no crouch input), eye_height_now), agent hits, shots, kills, deaths and pickups
per stream record; per episode the harness counters of episodes.jsonl.

  mix_sbm8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, sys
from pathlib import Path

BWT = r"D:\wt\bugs-cube_2_sauerbraten-refill"   # REFILL
SPEC_REL = "ufa/adapters/cube_2_sauerbraten/bugs/armed_set-refill-2026-12-14.json"   # REFILL
REFILL_COMMIT = "2ba27c8558ac0221ea20e1de12df691a79fe6f27"
NEW = ['SB-RF-R01', 'SB-RF-R02', 'SB-RF-R03', 'SB-RF-R04', 'SB-RF-R05', 'SB-RF-R06', 'SB-RF-R07', 'SB-RF-RP01', 'SB-RF-RP02', 'SB-RF-RP03', 'SB-RF-RP04', 'SB-RF-RP05', 'SB-RF-RP06', 'SB-RF-RP07', 'SB-RF-RP08', 'SB-RF-RP09', 'SB-RF-RP10']
sys.path.insert(0, r"D:\wt\core-reflex-mix-cube_2_sauerbraten-8arms\drivers")   # REFILL: the original defs_sbm8
from defs_sbm8 import CLS as CLS_FROZEN, check_against_tag, check_worktree, check_imports  # noqa: E402
check_worktree()                                                               # the FROZEN worktree at the freeze tag
import subprocess                                                              # noqa: E402  REFILL
_KEY = ["ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/cube_2_sauerbraten/__init__.py",
        "ufa/adapters/cube_2_sauerbraten/bugs/__init__.py", "ufa/adapters/cube_2_sauerbraten/bugs/custom_2026_12_10.py",
        "ufa/adapters/cube_2_sauerbraten/bugs/custom_refill_2026_12_14.py", SPEC_REL, "ufa/bugs"]
assert subprocess.run(["git", "-C", BWT, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip() == REFILL_COMMIT or \
    subprocess.run(["git", "-C", BWT, "merge-base", "--is-ancestor", REFILL_COMMIT, "HEAD"]).returncode == 0
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", REFILL_COMMIT, "--"] + _KEY).returncode != 0:
    raise SystemExit("refused: a key file of the refill worktree differs from the refill commit")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa/bugs", "ufa/adapters/cube_2_sauerbraten/bugs"],
                  capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the refill worktree's ufa/bugs or adapter bugs folder")
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                                     # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                               # noqa: E402
from ufa.bugs.attribution import gate_and_fire                               # noqa: E402
from ufa.adapters.cube_2_sauerbraten.bugs import custom_2026_12_10 as CU     # noqa: E402
from ufa.adapters.cube_2_sauerbraten.bugs import custom_refill_2026_12_14 as RF  # noqa: E402  REFILL
import ufa                                                                   # noqa: E402
check_imports()
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER_F, ALL_F = check_against_tag()
_SP = json.loads(open(os.path.join(BWT, SPEC_REL), encoding="utf-8").read())
_FZ = json.loads(subprocess.run(["git", "-C", r"D:\wt\bugs-cube_2_sauerbraten", "show", "bugs-cube_2_sauerbraten-freeze1:ufa/adapters/cube_2_sauerbraten/bugs/armed_set_2026-12-10.json"], capture_output=True, check=True).stdout)
assert _SP["causes"][:51] == _FZ["causes"], "REFILL: frozen causes changed"
assert list(_SP["armed"]) == list(_FZ["armed"]) + NEW
ALL_IDS = [c["id"] for c in _SP["causes"]]
assert ALL_IDS[:51] == ALL_F and ALL_IDS[51:] == NEW and [c for c, _k in RF.CAUSES] == NEW
CLS = {**CLS_FROZEN, **{c["id"]: c["class"] for c in _SP["causes"][51:]}}
TIER = {**TIER_F, **{c["id"]: ("C" if c["tier"] in ("complex", "C") else "S") for c in _SP["causes"][51:]}}
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 68 and len(UNARMED) == 15 and len(CU.CAUSES) == 51 and len(CLS) == 53
assert [c for c, _k in CU.CAUSES] == ALL_IDS[:51], "channel numbers follow the spec order"
assert all(RF.NUM_ALL[c] == i + 1 for i, c in enumerate(ALL_IDS)), "REFILL: channel numbers 1..68 follow the spec order"
NAME_OF = {v: k for k, v in RF.NUM_ALL.items()}
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL
    return json.loads(p.read_text()) if p.exists() else {}


def channel(s):
    """Per stream record: decode obs.extra.ufa_chan (1-based numbers in custom_2026_12_10.NUM)."""
    raw = {b: [] for b in ALL_IDS}
    missing, bad, nonempty = [], [], 0
    for t in range(len(s)):
        o = s.obs(t)
        rec = CU.chan_of(o)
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
        elif isinstance(ps, int) and not isinstance(ps, bool):   # the engine's own floor test physstate >= PHYS_SLOPE (3)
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
            raw, missing, bad, nonempty = channel(s)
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
                       nonempty_chan_steps=nonempty)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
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
