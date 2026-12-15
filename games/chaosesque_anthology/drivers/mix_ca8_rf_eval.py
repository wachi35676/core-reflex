r"""REFILL COPY (chaosesque_anthology, 2026-12-15) of mix_ca8_eval.py (sha256 93cea91dc94bfd12cc55c3015651d92d02f2522702c2af010c9dd4becbf0349a). Changes, nothing else:
  (1) the bug set is the refill spec armed_set-refill-2026-12-14.json of the refill worktree D:\wt\bugs-chaosesque_anthology-refill
      at the refill commit bc88d94974a244e9ef4093f18ba6edf3282b445f (its ufa/bugs, spec, frozen tracker and refill plugin must equal that commit, no untracked file under ufa); 45 causes: the 28
      frozen ones (asserted equal to the freeze tag) and the 17 CE8-RF ones (gates CE8RF and CE8RF_PART, oracle CE8RF_BIT, plugin
      custom_refill_2026_12_14); counted = the 15 frozen armed plus the 17 CE8-RF (class from the refill spec); the 13 frozen
      unarmed causes stay unarmed and are checked silent;
  (2) the channel decode covers bits 0..47 (frozen 0..30, refill 31..47; the refill bits use the frozen channel, same suffix);
  (3) defs_ca8 is imported from the ORIGINAL driver folder (it checks the frozen tag in D:\wt\bugs-chaosesque_anthology);
  (4) output files eval-rows-refill.json and decode-refill.json (same row format).
Original docstring follows.

EIGHT ARM check on chaosesque_anthology freeze1 (2026-12-11): evaluator, port of mix_rz8_eval.py to the CE8 set. Written BEFORE any run.

Score arm folders with the FROZEN chaosesque_anthology freeze1 bug set (tag bugs-chaosesque_anthology-freeze1, 236046e88, spec
armed_set-2026-12-08.json; gates CE8, oracle CE8_BIT and plugin custom_2026_12_08 read only from D:\wt\bugs-chaosesque_anthology,
whose ufa/bugs, spec and tracker must equal the tag, with no untracked file under ufa). All 28 causes of the spec are evaluated; the
15 of the armed key are counted (drivers/defs_ca8.py); the 12 spares and CE8-P21 (not counted) are only checked silent. The catalogue
check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only). A discovery is the frozen
attribution rule (ufa.bugs.attribution.gate_and_fire).

THE BUG CHANNEL DECODED AT EVERY STEP (the bug job's mirror8.py / custom_2026_12_08.decode logic): the step's code is the suffix
"#<a>.<b>" (two decimal integers, a = bits 24..47, b = bits 0..23; code = (a << 24) | b) every listed bot carries in actors[].name;
bots disagreeing is a channel fault; a cause ACTS at step t when its bit (custom_2026_12_08.BIT) is set. UNEXPLAINED = acts off gate
+ silent passes + unarmed bits + disagree steps + malformed suffix steps + oracle firings off gate + firings by another body. Must be
0 on armed. On clean and disarmed: 0 raw acts, 0 oracle firings of all 28 causes, 0 suffixed names.

Per step (at stream record t, record 0 = reset): owner and rule (core rows, owner[t-1] = owner of control step t), held weapon, alive,
enemies perceived, hp, armour, position, ammo_mag, ammo_reserve, extra.ammo, weapon_id, reloading, shots, hits, pickups, agent kill
events with victim distance, agent deaths; applied action presses reload_press, next_weapon_press, use_press; and from the frozen
tracker's feature trace (custom_2026_12_08.feature_trace): inP, magR, RL (pistol reload completion), fire, resout, armabs, rlrecent,
lifekills; plus harness counters.

  mix_ca8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, math, os, re, subprocess, sys
from pathlib import Path

BWT = r"D:\wt\bugs-chaosesque_anthology-refill"   # REFILL
TAG = "bc88d94974a244e9ef4093f18ba6edf3282b445f"   # REFILL: the refill commit
SPEC_REL = "ufa/adapters/chaosesque_anthology/bugs/armed_set-refill-2026-12-14.json"   # REFILL
TRACKER_REL = "ufa/adapters/chaosesque_anthology/bugs/custom_2026_12_08.py"
for _rel in ("ufa/bugs", SPEC_REL, TRACKER_REL, "ufa/adapters/chaosesque_anthology/bugs/custom_refill_2026_12_14.py"):   # REFILL: the refill plugin too
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", _rel]).returncode != 0:
        raise SystemExit(f"refused: the bug worktree differs from {TAG} on {_rel}")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ufa.bugs.spec import load_armed_set                                     # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                               # noqa: E402
from ufa.bugs.attribution import gate_and_fire                               # noqa: E402
from ufa.adapters.chaosesque_anthology.bugs import custom_2026_12_08 as XC   # noqa: E402
from ufa.adapters.chaosesque_anthology.bugs import custom_refill_2026_12_14 as RFM   # noqa: E402  REFILL
import ufa                                                                   # noqa: E402
sys.path.insert(0, r"D:\wt\core-reflex-mix-chaosesque_anthology-8arms\drivers")   # REFILL: the original defs_ca8
from defs_ca8 import CLS as _CLS_FROZEN, check_against_tag                  # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS_FROZEN = check_against_tag()
_RFSPEC = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)   # REFILL
_FZSPEC = json.loads(subprocess.run(["git", "-C", BWT, "show", "bugs-chaosesque_anthology-freeze1:ufa/adapters/chaosesque_anthology/bugs/armed_set-2026-12-08.json"], capture_output=True, check=True).stdout)
assert _RFSPEC["causes"][:28] == _FZSPEC["causes"] and _RFSPEC["armed"][:15] == _FZSPEC["armed"]
RF_IDS = [c for c, _k in RFM.CAUSES]
assert _RFSPEC["armed"][15:] == RF_IDS and [c["id"] for c in _RFSPEC["causes"][28:]] == RF_IDS
CLS = {**_CLS_FROZEN, **{c["id"]: c["class"] for c in _RFSPEC["causes"][28:]}}
TIER = {**TIER, **{c["id"]: ("C" if c["tier"] in ("complex", "C") else "S") for c in _RFSPEC["causes"][28:]}}
ALL_IDS = list(ALL_IDS_FROZEN) + RF_IDS
BIT = {**XC.BIT, **RFM.BIT}
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 45 and len(UNARMED) == 13 and len(XC.CAUSES) == 28 and len(CLS) == 32
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL
    return json.loads(p.read_text()) if p.exists() else {}


def _parse_dec_pair(x: str):
    """'<a>.<b>' -> (a << 24) | b, or None if malformed."""
    j = x.find(".")
    if j <= 0 or j == len(x) - 1:
        return None
    sa, sb = x[:j], x[j + 1:]
    if not (sa.isdigit() and sb.isdigit()):
        return None
    a, b = int(sa), int(sb)
    if a < 0 or b < 0 or a >= (1 << 24) or b >= (1 << 24):
        return None
    return (a << 24) | b


def channel(s):
    """Per stream record: (code or None, flags). Code from bots' name suffixes '#<a>.<b>' (custom_2026_12_08.decode)."""
    codes, no_actor, disagree, bad, suffixed = [], [], [], [], 0
    for t in range(len(s)):
        o = s.obs(t)
        acts = o.get("actors") or []
        if not acts:
            no_actor.append(t)
            codes.append(None)
            continue
        sf = set()
        for a in acts:
            n = str(a.get("name") or "")
            i = n.rfind("#")
            sf.add(n[i + 1:] if i >= 0 else "")
        if any(x for x in sf):
            suffixed += 1
        if len(sf) > 1:
            disagree.append(t)
            codes.append(None)
            continue
        x = sf.pop()
        if not x:
            codes.append(0)
            continue
        val = _parse_dec_pair(x)
        if val is None:
            bad.append(t)
            codes.append(None)
            continue
        codes.append(val)
    return codes, no_actor, disagree, bad, suffixed


def _read_applied_presses(stream_path, n):
    """Read applied reload, next_weapon and use presses per control step t (0..n-1) from the matching actions file."""
    d, b = os.path.split(stream_path)
    base = b.replace(".jsonl.gz", ".jsonl")
    c = sorted(glob.glob(os.path.join(os.path.dirname(d), "actions", base + "*")))
    rl = [0] * n
    nw = [0] * n
    us = [0] * n
    if not c:
        return rl, nw, us
    fp = c[0]
    op = gzip.open if fp.endswith(".gz") else open
    with op(fp, "rt", encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            ap = r.get("applied")
            i = r.get("i")
            if isinstance(ap, dict) and isinstance(i, int) and 0 <= i < n:
                if ap.get("reload"):
                    rl[i] = 1
                if ap.get("next_weapon"):
                    nw[i] = 1
                if ap.get("use"):
                    us[i] = 1
    return rl, nw, us


def per_step(arm_dir, g, e, s, stream_path):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    obs = [s.obs(t) for t in range(len(s))]
    weapon, alive, perc, hp, ar, pos, mag, res, ammo, wid, rlg = [], [], [], [], [], [], [], [], [], [], []
    shots, hits, picks, kill_dist = [], [], [], []
    for t, o in enumerate(obs):                              # at stream record t (record 0 = the reset)
        me = o.get("self") or {}
        ex = o.get("extra") or {}
        weapon.append(me.get("weapon"))
        alive.append(1 if me.get("alive") else 0)
        perc.append(len(o.get("perceived") or []))
        hp.append(me.get("hp"))
        ar.append(me.get("armor"))
        p_ = me.get("pos")
        pos.append([round(float(v), 1) for v in p_[:3]] if p_ else None)
        mag.append(me.get("ammo_mag"))
        res.append(me.get("ammo_reserve"))
        ammo.append(ex.get("ammo"))
        wid.append(ex.get("weapon_id"))
        rlg.append(1 if ex.get("reloading") else 0)
        acts = {a.get("id"): a for a in (o.get("actors") or [])}
        nf = nh = npk = 0
        for ev in o.get("events") or []:
            ty = ev.get("type")
            if ty == "weapon_fired" and ev.get("source") in ("self", None):
                nf += 1
            elif ty == "hit" and ev.get("source") == "self":
                nh += 1
            elif ty == "pickup" and ev.get("source") == "self":
                npk += 1
            elif ty == "kill" and ev.get("source") == "self":
                a = acts.get(ev.get("target"))
                d = math.dist(a["pos"][:3], p_[:3]) if a and a.get("pos") and p_ else None
                kill_dist.append([t, round(d, 1) if d is not None else None, ev.get("detail")])
        shots.append(nf)
        hits.append(nh)
        picks.append(npk)
    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    ft = XC.feature_trace(obs)
    inP = [1 if f.get("inP") else 0 for f in ft]
    magR = [1 if f.get("magR") else 0 for f in ft]
    RL = [1 if f.get("RL") else 0 for f in ft]
    fire = [1 if f.get("fire") else 0 for f in ft]
    resout = [1 if f.get("resout") else 0 for f in ft]
    armabs = [1 if f.get("armabs") else 0 for f in ft]
    rlrecent = [1 if f.get("rlrecent") else 0 for f in ft]
    lifek = [int(f.get("lifekills", 0)) if f else None for f in ft]
    rl_p, nw_p, us_p = _read_applied_presses(stream_path, len(s))
    return dict(owner=owner, rule=rule, weapon=weapon, alive=alive, perc=perc, hp=hp, armor=ar, pos=pos, mag=mag, res=res,
                ammo=ammo, wid=wid, reloading=rlg, shots_step=shots, hits_step=hits, pick_step=picks, kill_dist=kill_dist,
                kill_steps=kills, death_steps_ev=deaths, inP=inP, magR=magR, RL=RL, fire=fire, resout=resout, armabs=armabs,
                rlrecent=rlrecent, lifekills=lifek, reload_press=rl_p, next_weapon_press=nw_p, use_press=us_p)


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
            raw = {b: [t for t, c in enumerate(codes) if c and (c >> BIT[b] & 1)] for b in ALL_IDS}   # REFILL: BIT covers 0..47, frozen bits 0..30 and refill bits 31..47
            ps = per_step(ad, g, e, s, f)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], **ps,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"), stream=os.path.basename(f),
                       stream_path=str(Path(f).resolve()), harness=ep.get("harness"),
                       raw_acts={b: v for b, v in raw.items() if v}, no_actor_steps=no_actor, disagree_steps=disagree,
                       bad_suffix_steps=bad, suffixed_steps=suffixed)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "acts_off_gate", "next", "silent_gate", "silent_gate_no_actor", "oracle_off_gate",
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
                d["next"] += len({t for t in off if t - 1 in G})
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
