r"""REFILL COPY (last_line, 2026-12-14) of mix_ll8_eval.py. Changes, nothing else: (1) BWT = the refill worktree, TAG = the refill
commit 66c3a33e95842f93942c3de7f01a2b888afb7cf5, SPEC_REL = armed_set-refill-2026-12-14.json (47 frozen causes unchanged + 8 LL-RF-P; kept_armed 53: R 15,
P 23, RP 15); (2) the tier of a new cause is its refill_2026_12_14.tier (the frozen complex count is asserted on the 45 frozen ids
only); (3) the default outputs are <root>/eval-rows-refill.json and <root>/decode-refill.json (same row format). Original docstring
follows.

EIGHT ARM check on last_line freeze3 (2026-12-10): copy of mix_ll_eval.py (the five arm check's evaluator, cross proof 401/401 on
the bug worker's L3) with two additions, nothing else changed: (1) the spec is loaded with the catalogue check ON, against
C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv (read only); (2) the EVERY STEP DECODE summary per bug
is printed and written to <root>/decode.json (or <out stem>-decode.json beside --out): oracle firing steps of any body (the oracle reads its own bit of extra.kills at every
step), gate pass steps, agent firings, ACTS OFF GATE (agent firings on a step that is not a gate pass step, plus every firing of
another body), SILENT GATE PASSES (gate pass steps with no agent firing at that step; the design fires inside the gated step, lag 0),
placement violations, UNEXPLAINED = acts off gate + silent gate passes (must be 0), and firings of the two unarmed bits (must be 0).

Original header follows. Score arm folders of a mix_ll batch with the FROZEN last_line bug set (tag bugs-last_line-freeze3 on fe58362b4; spec
ufa/adapters/last_line/bugs/armed_set-2026-12-08-frozen3.json; 47 causes in the file, ONLY the 45 of "kept_armed" are scored: R 15,
P 15, RP 15, kind from the cause's "class", strict tier from "tier_2026_12_07" (asserted complex R 6, P 6, RP 15, the freeze record);
gates, oracles and the plugins custom and custom_2026_12_07r3 read only from D:\wt\bugs-last_line, whose ufa folder must equal the tag,
with no untracked file under it). Ported from mix_bn_eval.py, 2026-12-08.

A discovery is the frozen attribution rule (ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or after the
agent's first pass of the bug's own gate in the same episode. Per cause and episode the row keeps: gate pass steps, agent firing steps,
discovery steps, firings by other bodies, placement violations (firings before the first pass), firings outside every gate pass step
("outside", i.e. firings on steps where the gate had not passed) and gate pass steps with no agent firing at that step ("without"; the
design fires inside the gated step, lag 0, as the bug worker's strict_r3.py reads it). For the two causes in the file that are NOT armed
(LL-RP8-11, LL-RP8-12) only their oracle firings are counted ("unarmed_fires", must be 0 everywhere). Per step: owner and rule (core rows).
Per episode, read with the plugin's own link table (custom_2026_12_07r3.links, the links the prefixes use): link counts by kind, own hits and
kills by the weapon held, pickups by item kind, weapon switches. kills, deaths, hits, shots and restarts are copied from episodes.jsonl
(kill events, not the bit carrying extra.kills counter; armed counts are checked equal to the clean run of the same arm and seed).

  mix_ll_eval.py <root> [arm ...] [--out f]   writes <root>/eval-rows.json (or f), prints a short table (mix_ll_stats.py makes the readings)
"""
import glob, gzip, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

BWT = r"D:\wt\bugs-last_line-refill"   # REFILL
TAG = "66c3a33e95842f93942c3de7f01a2b888afb7cf5"   # REFILL: the refill commit
SPEC_REL = "ufa/adapters/last_line/bugs/armed_set-refill-2026-12-14.json"
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the bug worktree's ufa folder differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
sys.path.insert(1, r"D:\wt\core-reflex\_deps")
from ufa.bugs import load_armed_set                                       # noqa: E402
from ufa.bugs.stream import load_stream, AGENT, get_path                 # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
from ufa.bugs.oracles import evaluate_oracle                             # noqa: E402
import ufa                                                               # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__

SP = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
SPEC = os.path.join(BWT, SPEC_REL)
assert Path(SPEC).read_bytes().replace(b"\r\n", b"\n") == subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout.replace(b"\r\n", b"\n")
CC = {c["id"]: c for c in SP["causes"]}
KEPT = list(SP["kept_armed"])
UNARMED = sorted(set(CC) - set(KEPT))
CLS = {b: CC[b]["class"] for b in KEPT}
TIER = {b: (CC[b]["tier_2026_12_07"] if "tier_2026_12_07" in CC[b] else CC[b]["refill_2026_12_14"]["tier"]) for b in KEPT}   # REFILL
assert len(CLS) == 53 and Counter(CLS.values()) == Counter({"R": 15, "P": 23, "RP": 15}) and UNARMED == ["LL-RP8-11", "LL-RP8-12"]   # REFILL
assert KEPT[45:] == ['LL-RF-P01', 'LL-RF-P02', 'LL-RF-P03', 'LL-RF-P04', 'LL-RF-P05', 'LL-RF-P06', 'LL-RF-P07', 'LL-RF-P08']   # REFILL
assert Counter(CLS[b] for b in KEPT[:45] if TIER[b] == "complex") == Counter(SP["freeze"]["complex"]) == Counter({"R": 6, "P": 6, "RP": 15})   # REFILL: frozen 45 only
from ufa.adapters.last_line.bugs import custom_2026_12_07r3 as LLC      # noqa: E402  (registered by the spec's plugins too)
CATALOGUE = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_cache(root, out=None):
    p = Path(out) if out else Path(root) / "eval-rows-refill.json"   # REFILL
    return json.loads(p.read_text()) if p.exists() else {}


def per_step(arm_dir, g, e):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    return [r.get("ow") for r in crow], [r.get("rule") for r in crow]       # owner[t-1] = owner of control step t


def prefixes(s, P):
    lk = Counter(l["k"] for life in LLC.links(s, P) for l in life)
    hw, kw, pk, sw = Counter(), Counter(), Counter(), 0
    for t in range(1, len(s)):
        if not LLC._pair(s, t):
            continue
        w = str(s.me(t - 1).get("weapon"))
        for e in LLC._own(s, t, "damage_dealt"):
            if (LLC._n(e.get("amount")) or 0) > 0:
                hw[w] += 1
        for e in LLC._own(s, t, "kill"):
            kw[str(get_path(e, "detail.weapon") or w)] += 1
        for e in LLC._own(s, t, "pickup"):
            pk[str(get_path(e, "detail.item") or "").split(".")[0]] += 1
        if int(s.action(t).get("next_weapon", 0) or 0) == 1 and LLC._slot(s, t - 1) != LLC._slot(s, t):
            sw += 1
    return {"links": dict(lk), "hits_by_weapon": dict(hw), "kills_by_weapon": dict(kw), "pickups": dict(pk), "switches": sw}


def score(root, arms_sel=None, out=None):
    root = Path(root)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)
    aset = load_armed_set(SPEC, catalogue=CATALOGUE, check_catalogue=True)
    causes = [aset.cause(b) for b in KEPT]
    spare = [aset.cause(b) for b in UNARMED]
    cache = load_cache(root, out)
    for arm in arms:
        ad = root / arm
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, open(ad / "episodes.jsonl"))}
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
            g, e = int(m.group(1)), int(m.group(2))
            key = f"{arm}|{g}|{e}"
            if (g, e) not in eps or key in cache or not str(eps[(g, e)].get("stream_file") or eps[(g, e)].get("stream")).replace("\\", "/").endswith(os.path.basename(f)):
                continue
            s = load_stream(f)
            row = {"passes": {}, "agent": {}, "disc": {}, "other_body": {}, "viol": {}, "outside": {}, "without": {}, "errors": {}, "unarmed_fires": {}}
            for c in causes:
                try:
                    r = gate_and_fire(c, s, aset)
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                ps = list(r["passes"])
                ag = [fi.step for fi in r["fires"] if fi.body == AGENT]
                row["passes"][c.id] = ps
                row["agent"][c.id] = ag
                row["disc"][c.id] = [fi.step for fi in r["discoveries"]]
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["viol"][c.id] = len(r["placement_violations"])
                if set(ag) - set(ps):
                    row["outside"][c.id] = sorted(set(ag) - set(ps))
                if set(ps) - set(ag):
                    row["without"][c.id] = sorted(set(ps) - set(ag))
            for c in spare:
                try:
                    n = len(evaluate_oracle(c.oracle, s, aset.params))
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                if n:
                    row["unarmed_fires"][c.id] = n
            owner, rule = per_step(ad, g, e)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule,
                       prefix=prefixes(s, aset.params), kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"),
                       shots=ep.get("shots"), restarts=ep.get("restarts"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"),
                       stream=os.path.basename(f), stream_sha256=ep.get("stream_sha256"))
            cache[key] = row
    (Path(out) if out else root / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
    return cache


def decode(cache, root, out=None):
    """Every step decode summary per arm and bug, from the evaluator rows (all steps of every episode were read by gate_and_fire and
    evaluate_oracle)."""
    outp, res = out, {}
    for arm in sorted({r["arm"] for r in cache.values()}):
        rows = [r for r in cache.values() if r["arm"] == arm]
        per = {}
        for b in KEPT:
            ps = sum(len(r["passes"].get(b) or []) for r in rows)
            ag = sum(len(r["agent"].get(b) or []) for r in rows)
            ob = sum(r["other_body"].get(b, 0) for r in rows)
            off = sum(len(r["outside"].get(b) or []) for r in rows) + ob
            sil = sum(len(r["without"].get(b) or []) for r in rows)
            per[b] = {"kind": CLS[b], "gate_steps": ps, "agent_firings": ag, "other_body_firings": ob, "acts_off_gate": off,
                      "silent_gate_passes": sil, "violations": sum(r["viol"].get(b, 0) for r in rows),
                      "episodes_reached": sum(1 for r in rows if r["passes"].get(b)), "episodes_found": sum(1 for r in rows if r["disc"].get(b)),
                      "unexplained": off + sil}
        tot = {k: sum(v[k] for v in per.values()) for k in ("gate_steps", "agent_firings", "other_body_firings", "acts_off_gate",
                                                          "silent_gate_passes", "violations", "unexplained")}
        tot["unarmed_fires"] = sum(sum(r["unarmed_fires"].values()) for r in rows)
        tot["errors"] = sum(len(r["errors"]) for r in rows)
        tot["episodes"] = len(rows)
        res[arm] = {"total": tot, "per_bug": per}
    (Path(outp).with_name(Path(outp).stem + "-decode.json") if outp else Path(root) / "decode-refill.json").write_text(json.dumps(res, indent=1))   # REFILL
    return res


if __name__ == "__main__":
    args = sys.argv[1:]
    out = None
    if "--out" in args:
        out = args[args.index("--out") + 1]
        del args[args.index("--out"):args.index("--out") + 2]
    root = args[0]
    sel = args[1:] or None
    c = score(root, sel, out)
    arms = sorted({r["arm"] for r in c.values()})
    for arm in arms:
        rows = [r for r in c.values() if r["arm"] == arm]
        fires = sum(1 for r in rows for b in CLS if r["agent"].get(b) or r["other_body"].get(b))
        disc = sum(1 for r in rows for b in CLS if r["disc"].get(b))
        print(f"{arm:22s} eps {len(rows):3d} episode-bug discoveries {disc:4d} episode-bug firings (any body) {fires:4d} "
              f"agent firings {sum(len(v) for r in rows for v in r['agent'].values())} "
              f"errors {sum(len(r['errors']) for r in rows)} violations {sum(sum(r['viol'].values()) for r in rows)} "
              f"outside {sum(len(v) for r in rows for v in r['outside'].values())} without {sum(len(v) for r in rows for v in r['without'].values())} "
              f"gate steps {sum(len(v) for r in rows for v in r['passes'].values())} unarmed {sum(sum(r['unarmed_fires'].values()) for r in rows)}")
    dec = decode(c, root, out)
    for arm, d in dec.items():
        print(f"DECODE {arm:20s} " + " ".join(f"{k} {v}" for k, v in d["total"].items()))
    print("DECODE UNEXPLAINED TOTAL", sum(d["total"]["unexplained"] for d in dec.values()), "UNARMED FIRES TOTAL",
          sum(d["total"]["unarmed_fires"] for d in dec.values()), "ERRORS TOTAL", sum(d["total"]["errors"] for d in dec.values()))
