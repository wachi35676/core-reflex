r"""REFILL COPY (theasis, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_thm8_eval.py. Changes, nothing else:
  (1) BWT = the refill worktree D:\wt\bugs-theasis-refill pinned at the refill commit 75efc52919f2 (ufa/bugs, both
      plugins, both trackers, the gates and the refill spec must equal that commit, no untracked file under ufa); SPEC_REL =
      armed_set-refill-2026-12-14.json (53 causes: the frozen 37 equal to tag bugs-theasis-freeze2 of D:\wt\bugs-theasis, asserted,
      plus 16 TH10-RF); the frozen defs_thm8 checks (class map against the freeze tag) still run, from the original drivers folder;
  (2) CLS = the frozen 30 plus the 16 new ids with their spec class; ALL_IDS the 53 spec causes; BIT the 53 spec bits (0..52, one
      per cause, asserted); a step whose code carries a bit of no spec cause counts in unknown_bit_steps, added to unexplained_total;
  (3) the outputs are <out>/eval-rows-refill.json and <out>/decode-refill.json (the frozen evaluator's files are never written).
Original docstring follows.

EIGHT ARM check on theasis freeze2 (TH10, 2026-12-13): evaluator, port of mix_afm8_eval.py to the TH10 set. Written BEFORE any run.

Score arm folders with the FROZEN theasis freeze2 bug set (tag bugs-theasis-freeze2, 09b1ebbb8, spec armed_set_2026-12-10.json; gate
TH10 with RP chains PFX-id then id, oracle TH10_BIT and plugin custom_2026_12_10, tracker th10_track, predicates th10_gates read only
from D:\wt\bugs-theasis, whose ufa/bugs and theasis bug files must equal the tag, with no untracked file under ufa). All 37 causes of
the spec are evaluated; the 30 of the armed key are counted (drivers/defs_thm8.py); the 7 spares are only checked silent. The
catalogue check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only). A discovery is
the frozen attribution rule (ufa.bugs.attribution.gate_and_fire).

THE BUG CHANNEL DECODED AT EVERY STEP (custom_2026_12_10.code_at, spec bit 0..36): the step's code is
`int(round(float(extra.energy))) - 20` (clean value 20.0 on every step; bit `b` set when cause b acts). A step whose extra.energy is
missing, not a number, not integral, or below 20 is a bad channel step.
UNEXPLAINED = acts off gate + silent passes + unarmed bits + bad channel steps + page_errors steps + oracle firings off gate +
firings by another body. Must be 0 on armed. On clean and disarmed: 0 raw acts, 0 oracle firings of all 37 causes, 0 nonzero
channel steps (extra.energy == 20.0 on every step), 0 bad channel steps, 0 page_errors steps.

Per step also (from the stream and the tracker th10_track, the same features the gates read): owner and rule (core file), weapon name
and index, alive, hp, perceived count, posture (crouched flag, z, airborne z > 0.05), pos, moving (tracker own2 >= 1.0, the gates'
own motion), the five gun ammo pools (extra.ammo_all), pickups by name, shots by gun (tracker fired), own hits and kills, hit and kill
distance and gun, damage taken, and applied presses (fire, aim, next_weapon, jump, crouch, use, reload, zoom).

Supports both CORE arm layout (<root>/<arm>/episodes.jsonl + streams/*.jsonl.gz) and the bug job's harness10 layout
(<root>/<arm>/<arm>_g<g>_e<e>/stream.jsonl.gz + run.json) in place, with NO directory junctions.

  mix_thm8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, math, os, re, subprocess, sys
from pathlib import Path

BWT = r"D:\wt\bugs-theasis-refill"   # REFILL
TAG = "75efc52919f21b1a6a9b651065214acb3c70059c"   # REFILL: the refill commit
REFILL_COMMIT = TAG
SPEC_REL = "ufa/adapters/theasis/bugs/armed_set-refill-2026-12-14.json"   # REFILL
NEW = ['TH10-RF-R01', 'TH10-RF-R02', 'TH10-RF-R03', 'TH10-RF-R04', 'TH10-RF-R05', 'TH10-RF-R06', 'TH10-RF-R07', 'TH10-RF-R08', 'TH10-RF-R09', 'TH10-RF-RP01', 'TH10-RF-RP02', 'TH10-RF-RP03', 'TH10-RF-RP04', 'TH10-RF-RP05', 'TH10-RF-RP06', 'TH10-RF-RP07']
assert subprocess.run(["git", "-C", BWT, "merge-base", "--is-ancestor", TAG, "HEAD"]).returncode == 0
for _rel in ("ufa/bugs", SPEC_REL, "ufa/adapters/theasis/bugs/custom_2026_12_10.py", "ufa/adapters/theasis/bugs/th10_track.py",
             "ufa/adapters/theasis/bugs/th10_gates.py", "ufa/adapters/theasis/bugs/custom_refill_2026_12_14.py",
             "ufa/adapters/theasis/bugs/thrf_track.py", "ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/theasis/__init__.py",
             "ufa/adapters/theasis/bugs/__init__.py"):
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", _rel]).returncode != 0:
        raise SystemExit(f"refused: the bug worktree differs from {TAG} on {_rel}")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
sys.path.insert(0, r"D:\wt\core-reflex-mix-theasis-8arms\drivers")   # REFILL: the original defs_thm8
from ufa.bugs.spec import load_armed_set                                     # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                               # noqa: E402
from ufa.bugs.attribution import gate_and_fire                               # noqa: E402
from ufa.adapters.theasis.bugs import custom_2026_12_10 as TH10              # noqa: E402
from ufa.adapters.theasis.bugs import th10_track as TT                       # noqa: E402
import ufa                                                                   # noqa: E402
from ufa.adapters.theasis.bugs import custom_refill_2026_12_14 as THRF      # noqa: E402,F401  REFILL
from defs_thm8 import CLS as CLS_FROZEN, check_against_tag, check_worktree   # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
check_worktree()                                                             # REFILL: the FROZEN worktree at the freeze tag
TIER_F, ALL_F, BIT_F = check_against_tag()
_SP = json.loads(open(os.path.join(BWT, SPEC_REL), encoding="utf-8").read())
_FZ = json.loads(subprocess.run(["git", "-C", r"D:\wt\bugs-theasis", "show", "bugs-theasis-freeze2:ufa/adapters/theasis/bugs/armed_set_2026-12-10.json"], capture_output=True, check=True).stdout)
assert _SP["causes"][:37] == _FZ["causes"] and _SP["spares"] == _FZ["spares"], "REFILL: frozen causes or spares changed"
assert list(_SP["armed"]) == list(_FZ["armed"]) + NEW
ALL_IDS = [c["id"] for c in _SP["causes"]]
assert ALL_IDS[:37] == ALL_F and ALL_IDS[37:] == NEW
CLS = {**CLS_FROZEN, **{c["id"]: c["class"] for c in _SP["causes"][37:]}}
TIER = {**TIER_F, **{c["id"]: ("C" if c["tier"] in ("complex", "C") else "S") for c in _SP["causes"][37:]}}
BIT = {c["id"]: int(c["bit"]) for c in _SP["causes"]}
assert all(BIT[b] == BIT_F[b] for b in ALL_F) and sorted(BIT.values()) == list(range(53)), "REFILL: bits 0..52, one per cause"
KNOWN_MASK = sum(1 << v for v in BIT.values())
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 53 and len(UNARMED) == 7 and len(CLS) == 46
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
ENERGY_CLEAN = TH10.ENERGY_CLEAN
assert ENERGY_CLEAN == 20


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL
    return json.loads(p.read_text()) if p.exists() else {}


def channel(s):
    """Per stream record: (codes, bad_steps, page_err_steps, nonzero_steps). Channel is extra.energy - 20."""
    codes, bad, perr, nonzero = [], [], [], 0
    for t in range(len(s)):
        ex = s.obs(t).get("extra") or {}
        if ex.get("page_errors"):
            perr.append(t)
        g = ex.get("energy")
        if g is None or isinstance(g, bool) or not isinstance(g, (int, float)) or int(round(float(g))) != float(g):
            bad.append(t)
            codes.append(None)
            continue
        c = int(round(float(g))) - ENERGY_CLEAN
        if c < 0:
            bad.append(t)
            codes.append(None)
            continue
        if c > 0:
            nonzero += 1
        codes.append(c)
    return codes, bad, perr, nonzero


PRESS_KEYS = ("fire", "aim", "next_weapon", "jump", "crouch", "use", "reload", "zoom")


def _read_applied_presses(stream_path, n):
    """Applied presses per control step t (0..n-1) from the matching actions file: {key: [0/1]*n} for PRESS_KEYS."""
    d, b = os.path.split(stream_path)
    if os.path.basename(d) == "streams":
        base = b.replace(".jsonl.gz", ".jsonl")
        c = sorted(glob.glob(os.path.join(os.path.dirname(d), "actions", base + "*")))
        fp = c[0] if c else None
    else:
        cand = os.path.join(d, "actions.jsonl")
        fp = cand if os.path.exists(cand) else None
    out = {k: [0] * n for k in PRESS_KEYS}
    if not fp:
        return out
    op = gzip.open if fp.endswith(".gz") else open
    with op(fp, "rt", encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            ap = r.get("applied") if isinstance(r.get("applied"), dict) else (r.get("a") if isinstance(r.get("a"), dict) else None)
            i = r.get("i")
            if isinstance(ap, dict) and isinstance(i, int) and 0 <= i < n:
                for k in PRESS_KEYS:
                    if ap.get(k):
                        out[k][i] = 1
    return out


def per_step(arm_dir, g, e, s, stream_path):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    F_all = TT.run_rows(s.records)
    weapon, widx, alive, crouched, zpos, air, pos, perc, hp, ammo, picks = [], [], [], [], [], [], [], [], [], [], []
    moving, fired, fired_gun, own_hits, own_kills, dmg_taken, hit_info, kill_info = [], [], [], [], [], [], [], []
    for t, rec in enumerate(s.records):
        o = rec["obs"]
        me = o.get("self") or {}
        ex = o.get("extra") or {}
        weapon.append(me.get("weapon"))
        widx.append(ex.get("weapon_index"))
        alive.append(1 if me.get("alive") else 0)
        crouched.append(1 if me.get("crouched") else 0)
        p_ = me.get("pos")
        pos.append([round(float(v), 2) for v in p_[:2]] if p_ else None)
        z = float(p_[2]) if p_ and len(p_) > 2 else 0.0
        zpos.append(round(z, 3))
        air.append(1 if z > 0.05 else 0)
        perc.append(len(o.get("perceived") or []))
        hp.append(me.get("hp"))
        ammo.append(list(ex.get("ammo_all") or []))
        picks.append([ev.get("detail") for ev in o.get("events") or [] if ev.get("type") == "pickup"])
        F = F_all[t] if t < len(F_all) else None
        if F is not None:
            moving.append(1 if F["own2"] >= 1.0 else 0)
            fired.append(1 if F["fired"] else 0)
            fired_gun.append(F["w"] if F["fired"] else None)
            own_hits.append(len(F["hits"]))
            own_kills.append(len(F["kills"]))
            dmg_taken.append(1 if F["dmg"] else 0)
            for j in range(len(F["hits"])):
                hit_info.append([t, F["w"], round(math.sqrt(max(F["hd2"][j], 0.0)), 2)])
            for j in range(len(F["kills"])):
                kill_info.append([t, F["w"], round(math.sqrt(max(F["kd2"][j], 0.0)), 2)])
        else:
            moving.append(0)
            fired.append(0)
            fired_gun.append(None)
            own_hits.append(0)
            own_kills.append(0)
            dmg_taken.append(0)
    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    pr = _read_applied_presses(stream_path, len(s))
    return dict(owner=owner, rule=rule, weapon=weapon, widx=widx, alive=alive, crouched=crouched, z=zpos, air=air, pos=pos, perc=perc,
                hp=hp, ammo=ammo, picks=picks, moving=moving, fired=fired, fired_gun=fired_gun, own_hits_step=own_hits,
                own_kills_step=own_kills, dmg_taken_step=dmg_taken, hit_info=hit_info, kill_info=kill_info, kill_steps=kills,
                death_steps_ev=deaths, **{f"{k}_press": v for k, v in pr.items()})


def iter_arm_streams(ad, arm):
    """Yield (g, e, stream_path, ep_meta) for either CORE layout or harness10 layout, in place (no junctions)."""
    ep_file = ad / "episodes.jsonl"
    if ep_file.exists():
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, open(ep_file))}
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
            if not m or ".cut-" in f:
                continue
            g, e = int(m.group(1)), int(m.group(2))
            if (g, e) not in eps:
                continue
            ep = eps[(g, e)]
            if not str(ep.get("stream", ep.get("stream_file", ""))).replace("\\", "/").endswith(os.path.basename(f)):
                continue
            yield g, e, f, ep
    else:
        for f in sorted(glob.glob(str(ad / "*" / "stream.jsonl.gz"))):
            if ".cut-" in f:
                continue
            m = re.search(r"_g(\d+)_e(\d+)$", os.path.basename(os.path.dirname(f)))
            if not m:
                continue
            g, e = int(m.group(1)), int(m.group(2))
            rj = Path(f).parent / "run.json"
            ep = json.loads(rj.read_text(encoding="utf-8")) if rj.exists() else {}
            yield g, e, f, ep


def has_arm_data(p):
    return p.is_dir() and ".cut-" not in p.name and ((p / "episodes.jsonl").exists() or bool(list(p.glob("*/stream.jsonl.gz"))))


def score(root, out=None, arms_sel=None):
    root = Path(root)
    out = Path(out) if out else root
    out.mkdir(parents=True, exist_ok=True)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if has_arm_data(p))
    aset = load_armed_set(SPEC, catalogue=CAT)                # catalogue check ON, no fallback
    causes = [aset.cause(b) for b in ALL_IDS]
    cache = load_cache(out)
    for arm in arms:
        ad = root / arm
        for g, e, f, ep in iter_arm_streams(ad, arm):
            key = f"{arm}|{g}|{e}"
            if key in cache:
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
            codes, bad, perr, nonzero = channel(s)
            raw = {b: [t for t, c in enumerate(codes) if c and ((c >> BIT[b]) & 1)] for b in ALL_IDS}
            unknown = [t for t, c in enumerate(codes) if c and (c & ~KNOWN_MASK)]   # REFILL
            ps = per_step(ad, g, e, s, f)
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], **ps,
                       kills=ep.get("kills", len(ps["kill_steps"])), deaths=ep.get("deaths", len(ps["death_steps_ev"])),
                       hits=ep.get("hits", sum(ps["own_hits_step"])), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots", sum(ps["fired"])), steps=ep.get("steps", len(s) - 1),
                       owner_steps=ep.get("owner_steps"), stream=os.path.basename(f),
                       stream_path=str(Path(f).resolve()), harness=ep.get("harness"),
                       raw_acts={b: v for b, v in raw.items() if v}, bad_channel_steps=bad,
                       page_errors_steps=perr, nonzero_channel_steps=nonzero, unknown_bit_steps=unknown)   # REFILL
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "acts_off_gate", "next", "silent_gate", "oracle_off_gate",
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
                d["next"] += len({t for t in off if t - 1 in G})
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
        tot["bad_channel_steps"] = sum(len(r.get("bad_channel_steps") or ()) for r in rows)
        tot["page_errors_steps"] = sum(len(r.get("page_errors_steps") or ()) for r in rows)
        tot["nonzero_channel_steps"] = sum(int(r.get("nonzero_channel_steps") or 0) for r in rows)
        tot["unknown_bit_steps"] = sum(len(r.get("unknown_bit_steps") or ()) for r in rows)   # REFILL
        tot["oracle_fires_all"] = sum(len(v) for r in rows for v in r["fires_all"].values())     # REFILL: all 53 causes
        tot["unexplained_total"] = (tot["unexplained"] + tot["unarmed_unexplained"] + tot["bad_channel_steps"] + tot["page_errors_steps"]
                                    + tot["unknown_bit_steps"])   # REFILL: + unknown bits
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
        print("REFUSED: no arm folder with episodes.jsonl or harness streams and no episode scored under", root)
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
