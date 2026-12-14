r"""REFILL EVALUATOR COPY (astra_floor, 2026-12-14, BRIEF-NEWCAUSES-2026-12-14) of mix_afm8_eval.py (sha256 be579570da748653e3ccba17a17811c522b67389d349ad9d2328f8b6eb681374). Changes, nothing else:
  (1) bug worktree D:\wt\bugs-astra_floor-refill at the refill commit f3a9880f4c55dc81b9c3ec91b795b25b1f3b4e68, spec armed_set-refill-2026-12-14.json
      (51 causes: the 42 frozen causes unchanged plus AF9-RF-R01..R06, AF9-RF-P01..P03, gate AF9RF of custom_refill_2026_12_14.py,
      also checked equal to the commit);
  (2) the counted map CLS = the frozen 18 (defs_afm8, unchanged) plus the 9 new ids with their designed class; ALL_IDS and BIT from
      the refill spec at the refill commit (bits 0..50); unarmed = the same 24 frozen spares and struck causes;
  (3) output files eval-rows-refill.json and decode-refill.json (same row format).
Original docstring follows.

EIGHT ARM check on astra_floor freeze2 (AF9, 2026-12-12): evaluator, port of mix_im8_eval.py and mix_ofm8_eval.py to the AF9 set.
Written BEFORE any run.

Score arm folders with the FROZEN astra_floor freeze2 bug set (tag bugs-astra_floor-freeze2, 484925572, spec
armed_set_2026-12-09.json; gates AF9 and chain gates, oracle AF9_BIT and plugin custom_2026_12_09 read only from
D:\wt\bugs-astra_floor, whose ufa/bugs, spec and tracker must equal the tag, with no untracked file under ufa). All 42 causes of
the spec are evaluated; the 18 of the armed key are counted (drivers/defs_afm8.py); the 22 spares and 2 struck causes are only
checked silent. The catalogue check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only).
A discovery is the frozen attribution rule (ufa.bugs.attribution.gate_and_fire).

THE BUG CHANNEL DECODED AT EVERY STEP (custom_2026_12_09.code_at / spec bit 0..41): the step's code is
`int(round(float(extra.grenades))) - 3` (clean value 3 on every step; bit `b` set when cause acts).
UNEXPLAINED = acts off gate + silent passes + unarmed bits + bad channel steps + page_errors steps + oracle firings off gate +
firings by another body. Must be 0 on armed. On clean and disarmed: 0 raw acts, 0 oracle firings of all 42 causes, 0 nonzero
channel steps (extra.grenades == 3 on every step), 0 bad channel steps, 0 page_errors steps.

Supports both CORE arm layout (<root>/<arm>/episodes.jsonl + streams/*.jsonl.gz) and the bug job's harness9 layout
(<root>/<arm>/<arm>_g<g>_e<e>/stream.jsonl.gz + run.json) in place, with NO directory junctions.

  mix_afm8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, math, os, re, subprocess, sys
from pathlib import Path

BWT = r"D:\wt\bugs-astra_floor-refill"
TAG = "f3a9880f4c55dc81b9c3ec91b795b25b1f3b4e68"
SPEC_REL = "ufa/adapters/astra_floor/bugs/armed_set-refill-2026-12-14.json"
TRACKER_REL = "ufa/adapters/astra_floor/bugs/custom_2026_12_09.py"
RF_REL = "ufa/adapters/astra_floor/bugs/custom_refill_2026_12_14.py"
for _rel in ("ufa/bugs", SPEC_REL, TRACKER_REL, RF_REL):
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", _rel]).returncode != 0:
        raise SystemExit(f"refused: the bug worktree differs from {TAG} on {_rel}")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
sys.path.insert(0, r"D:\wt\core-reflex-mix-astra_floor-8arms\drivers")   # REFILL: defs_afm8 of the original drivers folder
from ufa.bugs.spec import load_armed_set                                     # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                               # noqa: E402
from ufa.bugs.attribution import gate_and_fire                               # noqa: E402
from ufa.adapters.astra_floor.bugs import custom_2026_12_09 as AF9           # noqa: E402
from ufa.adapters.astra_floor.bugs import custom_refill_2026_12_14 as AF9RF  # noqa: E402,F401
import ufa                                                                   # noqa: E402
from defs_afm8 import CLS as _CLS18, check_against_tag                        # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
_TIER18, _ALL42, _BIT42 = check_against_tag()            # the FROZEN tag checks (D:\wt\bugs-astra_floor), unchanged
_RSPEC = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
NEW = {"AF9-RF-R01": "R", "AF9-RF-R02": "R", "AF9-RF-R03": "R", "AF9-RF-R04": "R", "AF9-RF-R05": "R", "AF9-RF-R06": "R",
       "AF9-RF-P01": "P", "AF9-RF-P02": "P", "AF9-RF-P03": "P"}
assert _RSPEC["armed"] == list(_CLS18) + list(NEW) or sorted(_RSPEC["armed"]) == sorted(list(_CLS18) + list(NEW)), _RSPEC["armed"]
CLS = {**_CLS18, **NEW}
ALL_IDS = [c["id"] for c in _RSPEC["causes"]]
BIT = {c["id"]: int(c["bit"]) for c in _RSPEC["causes"]}
assert ALL_IDS[:42] == _ALL42 and all(BIT[b] == _BIT42[b] for b in _ALL42), "frozen causes changed"
assert all({c["id"]: c for c in _RSPEC["causes"]}[b]["class"] == k for b, k in NEW.items())
TIER = {b: ("C" if {c["id"]: c for c in _RSPEC["causes"]}[b]["tier"] in ("complex", "C") else "S") for b in CLS}
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 51 and len(UNARMED) == 24
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
GREN_CLEAN = AF9.GREN_CLEAN


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"
    return json.loads(p.read_text()) if p.exists() else {}


def channel(s):
    """Per stream record: (codes, bad_steps, page_err_steps, nonzero_steps). Channel is extra.grenades - 3."""
    codes, bad, perr, nonzero = [], [], [], 0
    for t in range(len(s)):
        ex = s.obs(t).get("extra") or {}
        if ex.get("page_errors"):
            perr.append(t)
        g = ex.get("grenades")
        if g is None or isinstance(g, bool) or not isinstance(g, (int, float)) or int(round(float(g))) != float(g):
            bad.append(t)
            codes.append(None)
            continue
        c = int(round(float(g))) - GREN_CLEAN
        if c < 0:
            bad.append(t)
            codes.append(None)
            continue
        if c > 0:
            nonzero += 1
        codes.append(c)
    return codes, bad, perr, nonzero


def _read_applied_presses(stream_path, n):
    """Read applied reload, use, fire, jump, next_weapon, crouch presses per control step t (0..n-1) from matching actions file."""
    d, b = os.path.split(stream_path)
    if os.path.basename(d) == "streams":
        base = b.replace(".jsonl.gz", ".jsonl")
        c = sorted(glob.glob(os.path.join(os.path.dirname(d), "actions", base + "*")))
        fp = c[0] if c else None
    else:
        cand = os.path.join(d, "actions.jsonl")
        fp = cand if os.path.exists(cand) else None
    rl, us, fi, jp, nw, cr = [0] * n, [0] * n, [0] * n, [0] * n, [0] * n, [0] * n
    if not fp:
        return rl, us, fi, jp, nw, cr
    op = gzip.open if fp.endswith(".gz") else open
    with op(fp, "rt", encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            ap = r.get("applied") if isinstance(r.get("applied"), dict) else (r.get("a") if isinstance(r.get("a"), dict) else None)
            i = r.get("i")
            if isinstance(ap, dict) and isinstance(i, int) and 0 <= i < n:
                if ap.get("reload"):
                    rl[i] = 1
                if ap.get("use"):
                    us[i] = 1
                if ap.get("fire"):
                    fi[i] = 1
                if ap.get("jump"):
                    jp[i] = 1
                if ap.get("next_weapon"):
                    nw[i] = 1
                if ap.get("crouch"):
                    cr[i] = 1
    return rl, us, fi, jp, nw, cr


def per_step(arm_dir, g, e, s, stream_path):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon, alive, crouched, air, moving, perc, hp, pos, mag, res, rlg, wave, medkits = [], [], [], [], [], [], [], [], [], [], [], [], []
    shots, hits, own_hits, own_kills, kill_dist, dmg_taken, rend_step = [], [], [], [], [], [], []
    ed_now, ro_now, dry_now, bl_hit, bl_kill, ed_cum = [], [], [], [], [], []
    tr = AF9.Tracker()
    for t, rec in enumerate(s.records):
        o = rec["obs"]
        me = o.get("self") or {}
        ex = o.get("extra") or {}
        weapon.append(me.get("weapon"))
        alive.append(1 if me.get("alive") else 0)
        crouched.append(me.get("crouched"))
        p_ = me.get("pos")
        pos.append([round(float(v), 2) for v in p_[:3]] if p_ else None)
        air.append(1 if (p_ and p_[2] > 0) else 0)
        perc.append(len(o.get("perceived") or []))
        hp.append(me.get("hp"))
        mag.append(me.get("ammo_mag"))
        res.append(me.get("ammo_reserve"))
        rlg.append(1 if ex.get("reloading") else 0)
        wave.append(int(ex.get("wave") or 1))
        medkits.append(ex.get("medical_kits"))
        nf = nh = 0
        for ev in o.get("events") or []:
            ty = ev.get("type")
            if ty == "weapon_fired" and ev.get("source") in ("self", None):
                nf += 1
            elif ty == "hit" and ev.get("source") == "self":
                nh += 1
        shots.append(nf)
        hits.append(nh)
        F = tr.step(rec)
        if F is not None:
            moving.append(1 if F["v2"] >= AF9.V3 else 0)
            own_hits.append(len(F["hits"]))
            own_kills.append(len(F["kills"]))
            for krec in F["kills"]:
                kill_dist.append([t, round(math.sqrt(krec["d2"]), 2), krec["kind"], F["wave"]])
            dmg_taken.append(1 if F["dmg"] else 0)
            rend_step.append(1 if F["rend"] else 0)
            ed_now.append(1 if F["empty_done"] else 0)
            ro_now.append(1 if F["reserve_out"] else 0)
            dry_now.append(1 if F["dry"] else 0)
            bl_hit.append(1 if any(h["kind"] == AF9.BLOAT for h in F["hits"]) else 0)
            bl_kill.append(1 if any(k["kind"] == AF9.BLOAT for k in F["kills"]) else 0)
            ed_cum.append(int(F["ed"]))
        else:
            moving.append(0)
            own_hits.append(0)
            own_kills.append(0)
            dmg_taken.append(0)
            rend_step.append(0)
            ed_now.append(0)
            ro_now.append(0)
            dry_now.append(0)
            bl_hit.append(0)
            bl_kill.append(0)
            ed_cum.append(int(tr.ed))
    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    rl_p, us_p, fi_p, jp_p, nw_p, cr_p = _read_applied_presses(stream_path, len(s))
    return dict(owner=owner, rule=rule, weapon=weapon, alive=alive, crouched=crouched, air=air, moving=moving, perc=perc, hp=hp, pos=pos,
                mag=mag, res=res, reloading=rlg, wave=wave, medkits=medkits, shots_step=shots, hits_step=hits, own_hits_step=own_hits,
                own_kills_step=own_kills, kill_dist=kill_dist, dmg_taken_step=dmg_taken, round_end_step=rend_step, empty_done_now=ed_now,
                reserve_out_now=ro_now, dry_now=dry_now, bloat_hit_now=bl_hit, bloat_kill_now=bl_kill, empty_done=ed_cum,
                kill_steps=kills, death_steps_ev=deaths, reload_press=rl_p, use_press=us_p, fire_press=fi_p, jump_press=jp_p,
                next_weapon_press=nw_p, crouch_press=cr_p)


def iter_arm_streams(ad, arm):
    """Yield (g, e, stream_path, ep_meta) for either CORE layout or harness9 layout, in place (no junctions)."""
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
            ps = per_step(ad, g, e, s, f)
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], **ps,
                       kills=ep.get("kills", len(ps["kill_steps"])), deaths=ep.get("deaths", len(ps["death_steps_ev"])),
                       hits=ep.get("hits", sum(ps["hits_step"])), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots", sum(ps["shots_step"])), steps=ep.get("steps", len(s) - 1),
                       owner_steps=ep.get("owner_steps"), stream=os.path.basename(f),
                       stream_path=str(Path(f).resolve()), harness=ep.get("harness"),
                       raw_acts={b: v for b, v in raw.items() if v}, bad_channel_steps=bad,
                       page_errors_steps=perr, nonzero_channel_steps=nonzero)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))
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
        tot["unexplained_total"] = tot["unexplained"] + tot["unarmed_unexplained"] + tot["bad_channel_steps"] + tot["page_errors_steps"]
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
