r"""REFILL COPY (xonotic, 2026-12-15) of mix_xn8_eval.py (sha256 4fccc4105c88e9c9a257a339505646baa8d209dee036c99200ba18dd527218e8). Changes, nothing else:
  (1) the bug set is the refill spec armed_set-refill-2026-12-14.json of the refill worktree D:\wt\bugs-xonotic-refill at the
      refill commit 12a0a32a4e0e870220b6669c9551691b3237da64 (its ufa folder must equal that commit, no untracked file under it); 36 causes: the 22 frozen ones
      (asserted equal to the freeze tag) and the 14 XN8-RF ones (gates XN8RF and XN8RF_PART, oracle XN8RF_BIT, plugin
      custom_refill_2026_12_14); counted = the 15 frozen armed plus the 14 XN8-RF (class from the refill spec); the 7 frozen spares
      stay unarmed and are checked silent;
  (2) the channel decode covers bits 0..35 (the refill bits use the frozen channel, same suffix);
  (3) output files eval-rows-refill.json and decode-refill.json (same row format).
Original docstring follows.

EIGHT ARM check on xonotic freeze1 (2026-12-11): the evaluator, a port of mix_re8_eval.py (red_eclipse eight arm check) to the
Xonotic set. Written BEFORE any run.

Score arm folders with the FROZEN xonotic freeze1 bug set (tag bugs-xonotic-freeze1, 6c26a94d1, spec armed_set-2026-12-08.json; gates
XN8, oracle XN8_BIT and the plugin custom_2026_12_08 read only from D:\wt\bugs-xonotic, whose ufa folder must equal the tag, with no
untracked file under it). All 22 causes of the spec are evaluated; the 15 of the armed key are counted (drivers/defs_xn8.py); the 7
spares are only checked silent. The catalogue check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv,
read only). A discovery is the frozen attribution rule (ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or
after the agent's first pass of the bug's own gate in the same episode. Per cause and episode the row keeps gate pass steps, agent
firing steps, discovery steps, firing steps of any body, firings by other bodies, placement violations.

THE BUG CHANNEL DECODED AT EVERY STEP (the bug job's mirror8.py "causes" logic): the step's code is the suffix "#<12 hex>" every listed
bot carries in actors[].name (one code per step; bots disagreeing is a channel fault); a cause ACTS at step t when its bit is set. Per
armed cause: gate steps (the Python tracker, the frozen gate), raw act steps, ACTS OFF GATE (bit without the gate), SILENT GATE PASSES
(gate without the bit); any bit of an unarmed cause; steps where bots disagree; steps with a malformed suffix; steps with no bot listed
(counted apart: the code cannot be read there, and a gate pass on such a step is listed). UNEXPLAINED = acts off gate + silent passes +
unarmed bits + disagree steps + malformed suffix steps + oracle firings off gate + firings by another body. It must be 0 on the armed
build. On the clean and disarmed builds: 0 raw acts and 0 oracle firings of all 22 causes, 0 suffixed names.

Per step (for the play and diagnosis readers): owner and rule (core rows, owner[t-1] = owner of control step t), the held weapon, alive,
an enemy perceived (obs perceived non empty), agent kill events and agent death events per stream record.

  mix_xn8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, subprocess, sys
from pathlib import Path

BWT = r"D:\wt\bugs-xonotic-refill"   # REFILL
TAG = "12a0a32a4e0e870220b6669c9551691b3237da64"   # REFILL: the refill commit
SPEC_REL = "ufa/adapters/xonotic/bugs/armed_set-refill-2026-12-14.json"   # REFILL
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the bug worktree's ufa folder differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ufa.bugs.spec import load_armed_set                                 # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
from ufa.adapters.xonotic.bugs import custom_2026_12_08 as XC            # noqa: E402
from ufa.adapters.xonotic.bugs import custom_refill_2026_12_14 as RFM    # noqa: E402  REFILL
import ufa                                                               # noqa: E402
sys.path.insert(0, r"D:\wt\core-reflex-mix-xonotic-8arms\drivers")   # REFILL: the original defs_xn8 (it checks the FROZEN tag in D:\wt\bugs-xonotic)
from defs_xn8 import CLS as _CLS_FROZEN, check_against_tag              # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS_FROZEN = check_against_tag()
_RFSPEC = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)   # REFILL
_FZSPEC = json.loads(subprocess.run(["git", "-C", BWT, "show", "bugs-xonotic-freeze1:ufa/adapters/xonotic/bugs/armed_set-2026-12-08.json"], capture_output=True, check=True).stdout)
assert _RFSPEC["causes"][:22] == _FZSPEC["causes"] and _RFSPEC["armed"][:15] == _FZSPEC["armed"]
RF_IDS = [c for c, _k in RFM.CAUSES]
assert _RFSPEC["armed"][15:] == RF_IDS and [c["id"] for c in _RFSPEC["causes"][22:]] == RF_IDS
CLS = {**_CLS_FROZEN, **{c["id"]: c["class"] for c in _RFSPEC["causes"][22:]}}
ALL_IDS = list(ALL_IDS_FROZEN) + RF_IDS
BIT = {**XC.BIT, **RFM.BIT}
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 36 and len(UNARMED) == 7 and len(XC.CAUSES) == 22 and len(CLS) == 29
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
HEX = set("0123456789abcdef")


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL
    return json.loads(p.read_text()) if p.exists() else {}


def channel(s):
    """Per stream record: (code or None, flags). Code from the bots' name suffixes (mirror8.py causes logic)."""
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
        if x and (len(x) != 12 or any(ch not in HEX for ch in x)):
            bad.append(t)
            codes.append(None)
            continue
        codes.append(int(x, 16) if x else 0)
    return codes, no_actor, disagree, bad, suffixed


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon, alive, perc, hp = [], [], [], []
    for t in range(len(s)):                                  # at stream record t (record 0 = the reset)
        o = s.obs(t)
        me = o.get("self") or {}
        weapon.append(me.get("weapon"))
        alive.append(1 if me.get("alive") else 0)
        perc.append(len(o.get("perceived") or []))
        hp.append(me.get("hp"))
    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    return owner, rule, weapon, alive, perc, hp, kills, deaths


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
            raw = {b: [t for t, c in enumerate(codes) if c and (c >> BIT[b] & 1)] for b in ALL_IDS}   # REFILL: BIT covers 0..35
            owner, rule, weapon, alive, perc, hp, kills, deaths = per_step(ad, g, e, s)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       alive=alive, perc=perc, hp=hp, kill_steps=kills, death_steps_ev=deaths,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"), stream=os.path.basename(f),
                       raw_acts={b: v for b, v in raw.items() if v}, no_actor_steps=no_actor, disagree_steps=disagree,
                       bad_suffix_steps=bad, suffixed_steps=suffixed)
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "acts_off_gate", "silent_gate", "silent_gate_no_actor", "oracle_off_gate",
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
