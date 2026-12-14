r"""REFILL EVALUATOR COPY (openfire, 2026-12-14, BRIEF-NEWCAUSES-2026-12-14) of mix_ofm8_eval.py (sha256 528a3d9b6c0ee89de68ef1b61f9f87bbba82ffe35de31985046768b9125945f2). Changes, nothing else:
  (1) bug worktree D:\wt\bugs-openfire-refill at the refill commit 693afee624d68d377e0d9ad2dd3d3ca1c89c3a1a: ufa/bugs, the refill spec
      armed_set-refill-2026-12-14.json (44 causes: the 34 frozen causes unchanged plus OF8-RF-P01..P04 and OF8-RF-RP01..RP06, gate
      OFRF of custom_refill_2026_12_14.py) and both plugins must equal that commit (git diff --quiet); the FROZEN checks of
      defs_ofm8 (check_worktree and check_against_tag on D:\wt\bugs-openfire at tag bugs-openfire-freeze2) still run unchanged;
  (2) the counted map CLS = the frozen 15 (defs_ofm8, unchanged) plus the 10 new ids with their designed class; ALL_IDS and META
      (bit, number, class, tier, predicate) from the refill spec at the refill commit (bits 0..43); the first 34 asserted equal to the
      frozen META; unarmed = the same 19 frozen spares and struck causes;
  (3) defs_ofm8 imported from the original drivers folder (absolute path);
  (4) output files eval-rows-refill.json and decode-refill.json (same row format).
Original docstring follows.

EIGHT ARM check on openfire freeze2 (OF8, 2026-12-11): the evaluator, a port of mix_om8_eval.py to the OpenFire OF8 set.
Written BEFORE any run.

Score arm folders with the FROZEN openfire freeze2 bug set (tag bugs-openfire-freeze2, 557e2d934, spec armed_set_2026-12-08.json; gate
OF8 and chain gates, oracle OF8_BIT, plugin custom_2026_12_08 read only from D:\wt\bugs-openfire, whose key files and ufa/bugs folder
must equal the tag, checked by defs_ofm8.check_worktree). All 34 causes of the spec are evaluated; the 15 of the armed key are counted
(drivers/defs_ofm8.py); the 19 unarmed (15 spares, 4 struck) are only checked silent. Catalogue check is ON
(C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only). Discovery follows the frozen attribution
rule (ufa.bugs.attribution.gate_and_fire): own oracle firing for body self at or after the agent's first pass of the bug's own gate in
the same episode.

THE BUG CHANNEL DECODED AT EVERY STEP:
  - extra.grenades: clean value 2 on every step (grenades & 3 == 2); code = grenades >> 2; bit c["bit"] set when cause acts.
  - extra.bug_events: list of {"bug": number, "step": t}; cross-checked step for step against the grenade bitmask.
  - Per armed cause: gate steps, raw act steps (grenades bit), event steps (bug_events), oracle fires, acts off gate, silent gate passes,
    events mismatch, oracle off gate, other body, placement violations.
  - Per unarmed cause (19): any raw bit, bug_events entry, or oracle firing is unexplained.
  - UNEXPLAINED_TOTAL = armed unexplained + unarmed unexplained + malformed channel steps + event step mismatches. Must be 0 on armed.
    On clean and disarmed: 0 raw acts, 0 bug_events, 0 oracle firings, 0 nonzero channel steps, 0 malformed steps.

Supports both CORE arm layout (<root>/<arm>/episodes.jsonl + streams/*.jsonl.gz) and the bug job's hrun8 layout
(<root>/<arm>/<arm>_g<g>_e<e>/stream.jsonl.gz + run.json) in place, with NO directory junctions.

  mix_ofm8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import collections, glob, gzip, json, os, re, sys
from pathlib import Path

import subprocess
BWT = r"D:\wt\bugs-openfire-refill"
TAG = "693afee624d68d377e0d9ad2dd3d3ca1c89c3a1a"
SPEC_REL = "ufa/adapters/openfire/bugs/armed_set-refill-2026-12-14.json"
for _rel in ("ufa/bugs", SPEC_REL, "ufa/adapters/openfire/bugs/custom_2026_12_08.py", "ufa/adapters/openfire/bugs/custom_refill_2026_12_14.py"):
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", _rel]).returncode != 0:
        raise SystemExit(f"refused: {_rel} of the refill worktree differs from the refill commit")
sys.path.insert(0, r"D:\wt\core-reflex-mix-openfire-8arms\drivers")   # REFILL: defs_ofm8 of the original drivers folder
from defs_ofm8 import CLS as _CLS15, check_against_tag, check_worktree  # noqa: E402
check_worktree()
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                      # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                # noqa: E402
from ufa.bugs.attribution import gate_and_fire                # noqa: E402
from ufa.adapters.openfire.bugs import custom_2026_12_08 as OF  # noqa: E402
from ufa.adapters.openfire.bugs import custom_refill_2026_12_14 as OFRF  # noqa: E402,F401
import ufa                                                    # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
_TIER15, _ALL34, _META34 = check_against_tag()            # the FROZEN tag checks (D:\wt\bugs-openfire), unchanged
_RSPEC = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
NEW = {"OF8-RF-P01": "P", "OF8-RF-P02": "P", "OF8-RF-P03": "P", "OF8-RF-P04": "P", "OF8-RF-RP01": "RP", "OF8-RF-RP02": "RP",
       "OF8-RF-RP03": "RP", "OF8-RF-RP04": "RP", "OF8-RF-RP05": "RP", "OF8-RF-RP06": "RP"}
assert _RSPEC["armed"] == list(_CLS15) + list(NEW), _RSPEC["armed"]
CLS = {**_CLS15, **NEW}
ALL_IDS = [c["id"] for c in _RSPEC["causes"]]
META = {c["id"]: {"bit": int(c["bit"]), "number": int(c["number"]), "class": c["class"], "tier": c["tier"],
                  "full_predicate": c["full_predicate"]} for c in _RSPEC["causes"]}
assert ALL_IDS[:34] == _ALL34 and all(META[b] == _META34[b] for b in _ALL34), "frozen causes changed"
assert all(META[b]["class"] == k for b, k in NEW.items())
TIER = {b: ("C" if META[b]["tier"] in ("complex", "C") else "S") for b in CLS}
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 44 and len(UNARMED) == 19
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"
    return json.loads(p.read_text()) if p.exists() else {}


def channel(s):
    """Per stream record: (codes, ev_by_num, malformed_steps, ev_step_bad, nonzero_steps)."""
    codes, malformed, ev_step_bad, nonzero = [], [], [], 0
    ev_by_num = collections.defaultdict(list)
    for t in range(len(s)):
        c = OF.code_at(s, t)
        if c is None:
            malformed.append(t)
            c = 0
        codes.append(c)
        evs = s.extra(t, "bug_events") or []
        if c != 0 or evs:
            nonzero += 1
        for e in evs:
            if isinstance(e, dict) and "bug" in e:
                ev_by_num[int(e["bug"])].append(t)
                if e.get("step") is not None and int(e["step"]) != t:
                    ev_step_bad.append(t)
    return codes, {k: sorted(set(v)) for k, v in ev_by_num.items()}, malformed, ev_step_bad, nonzero


def per_step(arm_dir, arm, g, e, s):
    core = arm_dir / "core" / f"{arm}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                       # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon, alive, perc, hp, mag, res, of_act = [], [], [], [], [], [], []
    reloads = []                                              # [step, weapon] on completed reloads (same rule as Eval)
    prev_alive, prev_w, prev_mag, prev_res = False, "", 0, 0
    for t in range(len(s)):
        o = s.obs(t)
        me = o.get("self") or {}
        ex = o.get("extra") or {}
        w = me.get("weapon")
        al = 1 if me.get("alive") else 0
        m1 = int(me.get("ammo_mag") or 0)
        r1 = int(me.get("ammo_reserve") or 0)
        weapon.append(w)
        alive.append(al)
        perc.append(len(o.get("perceived") or []))
        hp.append(me.get("hp"))
        mag.append(m1)
        res.append(r1)
        of_act.append(ex.get("openfire_action"))
        if t > 0 and prev_alive and al and w == prev_w and m1 > prev_mag:
            if w in ("rifle", "shotgun") and r1 < prev_res:
                reloads.append([t, w])
            elif w == "pistol" and r1 == prev_res:
                reloads.append([t, w])
        prev_alive, prev_w, prev_mag, prev_res = bool(al), (w or ""), m1, r1
    pick = [[t, ev.get("detail")] for t in range(len(s)) for ev in s.events(t, "pickup", source=AGENT)]
    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    return owner, rule, weapon, alive, perc, hp, mag, res, of_act, reloads, pick, kills, deaths


def iter_arm_streams(ad, arm):
    """Yield (g, e, stream_path, stream_rel, ep_meta) for either CORE layout or hrun8 layout."""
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
            sf = str(ep.get("stream", ep.get("stream_file", ""))).replace("\\", "/")
            if sf and not sf.endswith(os.path.basename(f)):
                continue
            yield g, e, Path(f), os.path.basename(f), ep
    else:
        for d in sorted(ad.glob("*_g*_e*")):
            sp = d / "stream.jsonl.gz"
            if not d.is_dir() or not sp.exists() or ".cut-" in d.name:
                continue
            m = re.search(r"_g(\d+)_e(\d+)$", d.name)
            if not m:
                continue
            g, e = int(m.group(1)), int(m.group(2))
            rj = json.loads((d / "run.json").read_text()) if (d / "run.json").exists() else {}
            yield g, e, sp, f"{d.name}/stream.jsonl.gz", rj


def score(root, out=None, arms_sel=None):
    root = Path(root)
    out = Path(out) if out else root
    out.mkdir(parents=True, exist_ok=True)
    if arms_sel:
        arms = arms_sel
    else:
        arms = sorted(p.name for p in root.iterdir()
                      if p.is_dir() and ".cut-" not in p.name and ((p / "episodes.jsonl").exists() or any(p.glob("*_g*_e*/stream.jsonl.gz"))))
    aset = load_armed_set(SPEC, catalogue=CAT)                # catalogue check ON, no fallback
    causes = [aset.cause(b) for b in ALL_IDS]
    cache = load_cache(out)
    for arm in arms:
        ad = root / arm
        for g, e, fp, sname, ep in iter_arm_streams(ad, arm):
            key = f"{arm}|{g}|{e}"
            if key in cache:
                continue
            s = load_stream(str(fp))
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
            codes, ev_by_num, malformed, ev_step_bad, nonzero = channel(s)
            raw = {b: [t for t, c in enumerate(codes) if c and ((c >> META[b]["bit"]) & 1)] for b in ALL_IDS}
            ev_acts = {b: ev_by_num.get(META[b]["number"], []) for b in ALL_IDS}
            owner, rule, weapon, alive, perc, hp, mag, res, of_act, reloads, pick, kills, deaths = per_step(ad, arm, g, e, s)
            last_ex = (s.obs(len(s) - 1).get("extra") or {}) if len(s) else {}
            row.update(
                arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()],
                owner=owner, rule=rule, weapon=weapon, alive=alive, perc=perc, hp=hp,
                ammo_mag=mag, ammo_reserve=res, of_action=of_act, reloads=reloads,
                pickups=pick, kill_steps=kills, death_steps_ev=deaths, harness=ep.get("harness"),
                kills=ep.get("kills") if ep.get("kills") is not None else last_ex.get("kills"),
                deaths=ep.get("deaths") if ep.get("deaths") is not None else last_ex.get("deaths"),
                hits=ep.get("hits") if ep.get("hits") is not None else last_ex.get("shots_hit"),
                visible_hits=ep.get("visible_hits"),
                shots=ep.get("shots") if ep.get("shots") is not None else last_ex.get("shots_fired"),
                steps=ep.get("steps"), owner_steps=ep.get("owner_steps"), stream=sname,
                raw_acts={b: v for b, v in raw.items() if v},
                event_acts={b: v for b, v in ev_acts.items() if v},
                malformed_steps=malformed, event_step_bad=ev_step_bad, nonzero_channel_steps=nonzero,
            )
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "event_acts", "oracle_fires", "acts_off_gate", "silent_gate",
        "events_mismatch", "oracle_off_gate", "other_body", "violations", "unexplained", "errors")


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
            Ev = set((r.get("event_acts") or {}).get(b) or ())
            F = set(r["agent"].get(b) or ())
            nb = int(r["other_body"].get(b, 0) or 0)
            d["gate_steps"] += len(G)
            d["raw_acts"] += len(Ar)
            d["event_acts"] += len(Ev)
            d["oracle_fires"] += len(F)
            d["other_body"] += nb
            d["violations"] += r["viol"].get(b, 0)
            ex = {}
            if b not in CLS:
                u = len(Ar) + len(Ev) + len(F) + nb
                d["unexplained"] += u
                if u:
                    ex = {"raw": sorted(Ar)[:5], "events": sorted(Ev)[:5], "oracle": sorted(F)[:5], "other_body": nb}
            else:
                off = Ar - G
                sil = G - Ar
                evmm = Ev ^ Ar
                foff = F - G
                d["acts_off_gate"] += len(off)
                d["silent_gate"] += len(sil)
                d["events_mismatch"] += len(evmm)
                d["oracle_off_gate"] += len(foff)
                d["unexplained"] += len(off) + len(sil) + len(evmm) + len(foff) + nb
                if off or sil or evmm or foff or nb:
                    ex = {"off": sorted(off)[:5], "silent": sorted(sil)[:5], "ev_mismatch": sorted(evmm)[:5],
                          "oracle_off": sorted(foff)[:5], "other_body": nb}
            if ex and len(d["examples"]) < 8:
                d["examples"].append({"group": r["group"], "ep": r["ep"], **ex})
    for arm, A in list(out.items()):
        rows = [r for r in cache.values() if r["arm"] == arm]
        tot = {k: sum(v[k] for b, v in A.items() if b in CLS) for k in COLS if k != "episodes"}
        tot["episodes"] = len(rows)
        tot["unarmed_unexplained"] = sum(A[b]["unexplained"] for b in UNARMED if b in A)
        tot["unarmed_gate_steps"] = sum(A[b]["gate_steps"] for b in UNARMED if b in A)
        tot["malformed_steps"] = sum(len(r.get("malformed_steps") or ()) for r in rows)
        tot["event_step_bad"] = sum(len(r.get("event_step_bad") or ()) for r in rows)
        tot["nonzero_channel_steps"] = sum(int(r.get("nonzero_channel_steps") or 0) for r in rows)
        tot["unexplained_total"] = tot["unexplained"] + tot["unarmed_unexplained"] + tot["malformed_steps"] + tot["event_step_bad"]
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
    if not c:
        print("REFUSED: no arm folder with episodes.jsonl or hrun8 episodes scored under", root)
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
