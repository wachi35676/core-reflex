r"""REFILL COPY (red_eclipse, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_re8_eval.py. Changes, nothing else:
  (1) BWT = the refill worktree D:\wt\bugs-red_eclipse-refill, whose ufa folder must equal the refill commit ca035cec3fcf
      (in place of the freeze tag), no untracked file under it; SPEC_REL = armed_set-refill-2026-12-14.json (64 causes: the frozen 50
      byte equal to tag bugs-red_eclipse-freeze7 of D:\wt\bugs-red_eclipse, asserted, plus the 14 RE-RF); the frozen defs_re7
      check_against_tag (class map against the freeze tag) still runs, imported from the original drivers folder;
  (2) CLS = the frozen 33 plus the 14 new ids with their spec class; ALL_IDS = the 64 spec causes in spec order; UNARMED stays the
      frozen 17 (checked silent); the clean and disarmed check now reads "all 64 causes";
  (3) outputs <out>/eval-rows-refill.json and <out>/decode-refill.json (the frozen evaluator's files are never written).
The decode logic is unchanged: RE_KILW causes (frozen and RE-RF-RP01..06) by the frag excess bits, RQ_PTSD causes (frozen and
RE-RF-R01..07, RP07) by the points field bits (oracle_ptsx, mod 2^32).
Original docstring follows.

EIGHT ARM check on red_eclipse freeze7 (2026-12-10): copy of mix_re7_eval.py (the five arm check's evaluator) with
(a) the catalogue check ON and NO silent fallback (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read
    only; the five arm evaluator fell back to the check off on any error),
(b) an --out folder (the cache and decode are written there; a recorded root of another check is only read),
(c) the RAW CREDIT DECODE at EVERY step of every stream, per cause (the five arm check's re_raw.py logic, which is a verbatim copy of the
    early act audit's Appendix C decoder, folded in per episode): KILW causes act where the frag excess x = kills(t) - kills(t-1) - (agent
    kill events at t) is above 0, holds the cause's bit and a kill with a wanted weapon is in the step; RQ_PTSD causes act where the raw
    points field shows the cause's bit (oracle_ptsx, no death skip). Steps with frag excess and no agent kill are ORPHAN; excess bits no
    armed KILW cause with a kill of its weapon in the step explains are UNATTRIBUTED.
(d) the every step decode per arm and cause, written to <out>/decode.json, with classes fixed in the plan before any run:
      raw act steps:  ON_PASS (a gate pass of the cause at t), of which UNSEEN (no oracle firing at t: the oracle skips death steps),
                      NEXT (no pass at t, a pass at t-1: the known one control step late act of the emptied reload causes),
                      OFF_GATE (neither; split into at a death or last step and elsewhere),
      gate passes:    ANSWERED (raw act at t or t+1), SILENT (none; split into a death step, life ending at t+1, and elsewhere),
      oracle firings: on pass, next, off gate (same classes), and every firing by another body,
      UNEXPLAINED = raw OFF_GATE acts (any step) + SILENT passes (any step) + oracle firings off gate + firings by another body + any
                    firing of an unarmed cause. It must be 0 on the armed build. NEXT acts are listed apart, per bug, and are not in
                    UNEXPLAINED (they follow their own gate pass, never precede it); ORPHAN and UNATTRIBUTED must be 0.
    On the clean and disarmed builds the check is: 0 oracle firings of all 50 causes, 0 raw acts, 0 orphan and 0 unattributed.

Five arm header (mix_re7_eval.py): score arm folders of a mix_re7 batch with the FROZEN red_eclipse freeze7 bug set (tag
bugs-red_eclipse-freeze7, b9127040e, spec armed_set-2026-12-07-final7.json; gates, oracles (RQ_PTSD included) and plugins read only from
D:\wt\bugs-red_eclipse, whose ufa folder must equal the tag, with no untracked file under it). All 50 causes of the spec are evaluated. The
33 of the armed key are counted (drivers/defs_re7.py); the 17 others are only checked silent. A discovery is the frozen attribution rule
(ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or after the agent's first pass of the bug's own gate in the
same episode. Per cause and episode the row keeps: gate pass steps, agent firing steps, discovery steps, firing steps of any body,
firings by other bodies, placement violations; plus per step owner and rule (core rows), the held weapon per stream record, lives,
kills and deaths.

  mix_re8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, subprocess, sys
from pathlib import Path

BWT = r"D:\wt\bugs-red_eclipse-refill"   # REFILL
TAG = "ca035cec3fcf9cc1de8d79ff555335d36c9e00fd"   # REFILL: the refill commit
SPEC_REL = "ufa/adapters/red_eclipse/bugs/armed_set-refill-2026-12-14.json"   # REFILL
NEW = ['RE-RF-R01', 'RE-RF-R02', 'RE-RF-R03', 'RE-RF-R04', 'RE-RF-R05', 'RE-RF-R06', 'RE-RF-R07', 'RE-RF-RP01', 'RE-RF-RP02', 'RE-RF-RP03', 'RE-RF-RP04', 'RE-RF-RP05', 'RE-RF-RP06', 'RE-RF-RP07']
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the refill worktree's ufa folder differs from the refill commit")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
sys.path.insert(0, r"D:\wt\core-reflex-mix-red_eclipse-8arms\drivers")   # REFILL: the original defs_re7
from ufa.bugs.spec import load_armed_set                                 # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
from ufa.adapters.red_eclipse.bugs.custom_2026_12_07m import oracle_ptsx  # noqa: E402
import ufa                                                               # noqa: E402
from defs_re7 import CLS as CLS_FROZEN, ARMED, check_against_tag         # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER_F, ALL_F = check_against_tag()                                      # the frozen class map against the FROZEN tag
_SP = json.loads(open(os.path.join(BWT, SPEC_REL), encoding="utf-8").read())
_FZ = json.loads(subprocess.run(["git", "-C", r"D:\wt\bugs-red_eclipse", "show", "bugs-red_eclipse-freeze7:ufa/adapters/red_eclipse/bugs/armed_set-2026-12-07-final7.json"], capture_output=True, check=True).stdout)
assert _SP["causes"][:50] == _FZ["causes"] and _SP["armed_frozen"] == _FZ["armed"], "REFILL: frozen causes changed"
ALL_IDS = [c["id"] for c in _SP["causes"]]
assert ALL_IDS[:50] == ALL_F and ALL_IDS[50:] == NEW
CLS = {**CLS_FROZEN, **{c["id"]: c["class"] for c in _SP["causes"][50:]}}
TIER = {**TIER_F, **{c["id"]: c["tier"] for c in _SP["causes"][50:]}}
assert [b for c in ("R", "P", "RP") for b in _SP["armed"][c]] == [b for c in ("R", "P", "RP") for b in _SP["armed"][c] if b in CLS] and len(CLS) == 47
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 64 and len(UNARMED) == 17
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL
    return json.loads(p.read_text()) if p.exists() else {}


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon = []
    for t in range(len(s)):                                  # weapon[t] at stream record t (record 0 = the reset)
        try:
            weapon.append((s.obs(t).get("self") or {}).get("weapon"))
        except Exception:                                    # noqa: BLE001
            weapon.append(None)
    return owner, rule, weapon


def kc(s, t):
    v = (s.extra(t, "score") or {}).get("kills")
    return None if v is None else int(round(float(v)))


def raw_acts(s, causes):
    """Per cause the raw act steps (re_raw.py logic), plus orphan and unattributed excess steps of this stream."""
    n = len(s)
    xs, wk = {}, {}
    orphan, unattr = [], []
    for t in range(1, n):
        a, b = kc(s, t - 1), kc(s, t)
        if a is None or b is None:
            continue
        ks = s.events(t, "kill", source=AGENT)
        x = b - a - len(ks)
        xs[t] = x
        wk[t] = {str((e.get("detail") or {}).get("weapon")) for e in ks}
        if x > 0 and not ks:
            orphan.append([t, x])
    for t, x in xs.items():
        if x <= 0:
            continue
        expl = 0
        for c in causes:
            if c.id in CLS and c.oracle["type"] == "RE_KILW" and (wk[t] & set(c.oracle["weapons"])):
                expl |= int(c.oracle["bit"])
        if x & ~expl:
            unattr.append([t, x, sorted(wk[t]), x & ~expl])
    acts = {}
    for c in causes:
        o = c.oracle
        if o["type"] == "RE_KILW":
            want, bit = set(o["weapons"]), int(o["bit"])
            acts[c.id] = sorted(t for t, x in xs.items() if x > 0 and (x & bit) and (wk[t] & want))
        else:
            acts[c.id] = sorted({x.step for x in oracle_ptsx(s, None, o)})
    death = sorted(t for t in range(n) if (not s.alive(t)) or s.events(t, "death", target=AGENT) or t >= n - 1)
    life_end = sorted(t for t in range(n) if t + 1 >= n or not s.alive(t + 1) or s.life_id(t + 1) != s.life_id(t))
    return acts, orphan, unattr, death, life_end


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
            acts, orphan, unattr, death, life_end = raw_acts(s, causes)
            owner, rule, weapon = per_step(ad, g, e, s)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"), stream=os.path.basename(f),
                       raw_acts={b: v for b, v in acts.items() if v}, orphan=orphan, unattributed=unattr, death_steps=death,
                       life_end_steps=life_end)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "on_pass", "on_pass_unseen", "next", "off_gate_death", "off_gate_other",
        "answered", "silent_death", "silent_other", "oracle_on_pass", "oracle_next", "oracle_off_gate", "other_body", "violations",
        "unexplained", "errors")


def decode(cache):
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
        D = set(r.get("death_steps") or ())
        LE = set(r.get("life_end_steps") or ())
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
                on = Ar & G
                nxt = {t for t in Ar - G if t - 1 in G}
                off = Ar - G - nxt
                d["on_pass"] += len(on)
                d["on_pass_unseen"] += len(on - F)
                d["next"] += len(nxt)
                d["off_gate_death"] += len(off & D)
                d["off_gate_other"] += len(off - D)
                sil = {t for t in G if t not in Ar and t + 1 not in Ar}
                d["answered"] += len(G) - len(sil)
                d["silent_death"] += len(sil & LE)
                d["silent_other"] += len(sil - LE)
                fon = F & G
                fnx = {t for t in F - G if t - 1 in G}
                foff = F - G - fnx
                d["oracle_on_pass"] += len(fon)
                d["oracle_next"] += len(fnx)
                d["oracle_off_gate"] += len(foff)
                d["unexplained"] += len(off) + len(sil) + len(foff) + nb
                if off or sil or foff or nb or nxt:
                    ex = {"off": sorted(off)[:5], "silent": sorted(sil)[:5], "oracle_off": sorted(foff)[:5], "other_body": nb,
                          "next": sorted(nxt)[:5]}
            if ex and len(d["examples"]) < 8:
                d["examples"].append({"group": r["group"], "ep": r["ep"], **ex})
    for arm, A in list(out.items()):
        rows = [r for r in cache.values() if r["arm"] == arm]
        tot = {k: sum(v[k] for b, v in A.items() if b in CLS) for k in COLS if k != "episodes"}
        tot["episodes"] = len(rows)
        tot["unarmed_unexplained"] = sum(A[b]["unexplained"] for b in UNARMED if b in A)
        tot["unarmed_gate_steps"] = sum(A[b]["gate_steps"] for b in UNARMED if b in A)
        tot["orphan_steps"] = sum(len(r.get("orphan") or ()) for r in rows)
        tot["unattributed_steps"] = sum(len(r.get("unattributed") or ()) for r in rows)
        tot["orphan_examples"] = [[r["group"], r["ep"], o] for r in rows for o in (r.get("orphan") or ())][:8]
        tot["unattributed_examples"] = [[r["group"], r["ep"], o] for r in rows for o in (r.get("unattributed") or ())][:8]
        tot["next_by_bug"] = {b: A[b]["next"] for b in CLS if A.get(b, {}).get("next")}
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
    dec = decode(c)
    (Path(out or root) / "decode-refill.json").write_text(json.dumps(dec, indent=1))   # REFILL
    for k, v in dec.items():
        if k.endswith("|total"):
            print("DECODE", k, {x: y for x, y in v.items() if not x.endswith("_examples")})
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
