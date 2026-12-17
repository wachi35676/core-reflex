r"""EIGHT ARM check on sandstorm_cla_go freeze6 (2026-12-10): evaluator with the BUG CHANNEL DECODED AT EVERY STEP. The role of
mix_re8_eval.py (red_eclipse eight arm check) on this game's channel. Read only over run folders; writes <out>/eval-rows.json and
<out>/decode.json.

Set: tag bugs-sandstorm_cla_go-freeze6 (8ef2a1b3), armed_set-2026-12-08.json (58 causes, gate SS9, oracle SS9_BIT, plugins custom and
custom_2026_12_08) read only from D:\wt\bugs-sandstorm_cla_go, whose ufa folder must equal the tag with no untracked file. The 39 of the
frozen "armed" key are counted (drivers/defs_ss8.py); the 19 others are only checked silent.
CATALOGUE: the check is tried ON first (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv); at the tag it
refuses all 58 causes on one field (spec truelove_type 'Value' against the catalogue row's 'Interaction of Object Properties'), which the
frozen spec cannot change and the bug record already states (RUNPY-CHECK-2026-12-08.md line 79: "The spec loads with
check_catalogue=False only"). So the set is loaded with the check OFF, and every run of this script prints the ON refusal count first.

Per cause and episode (the frozen attribution rule ufa.bugs.attribution.gate_and_fire): gate pass steps, agent firing steps, discovery
steps (own oracle on body self at or after the first own gate pass), firing steps of any body, firings by other bodies, placement
violations. Per step: owner and rule (core rows), weapon (stream obs self.weapon). Per episode: kills, deaths, hits, shots, steps from
episodes.jsonl.

THE CHANNEL AT EVERY STEP (raw, independent of the oracle code): the patch writes counter = natural + code into the agent's
obs.extra.deaths and obs.extra.kills, code = sum of 2**b over the armed causes whose predicate holds at this step, REPLACED every step
(custom_2026_12_08.py header). For every stream record t and both counters: natural = value & 63, code bits = the set bits from 6 up.
Each code bit maps to exactly one of the 58 spec causes by (counter, bit); a set bit no cause maps to is UNMAPPED. A non integer or
negative counter value is BADVALUE. The natural part must never decrease within a life and stay below 64.
Classes per armed cause (fixed in the plan before any run):
  raw acts:        ON_PASS (a gate pass of the cause at t), NEXT (no pass at t, a pass at t-1; listed apart but COUNTED in UNEXPLAINED,
                   because this design acts on the gate step itself), OFF_GATE (neither; split at a death or last step and elsewhere);
  gate passes:     ANSWERED (raw act at t), SILENT (none; split at a life ending step and elsewhere);
  oracle firings:  on pass, off gate; firings by another body.
  UNEXPLAINED = raw NEXT + raw OFF_GATE + SILENT passes + oracle firings off gate + firings by another body + any act or firing of an
  unarmed cause + UNMAPPED bits + BADVALUE values. It must be 0 on the armed build. On the clean and disarmed builds: 0 oracle firings of
  all 58, 0 raw acts, 0 unmapped, 0 badvalue.

  mix_ss8_eval.py <root> [--out <dir>] [arm ...]
"""
import glob, gzip, json, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs_ss8 import BWT, TAG, SPEC_REL, CLS, check_against_tag   # noqa: E402
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the bug worktree's ufa folder differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(1, BWT)
from ufa.bugs.spec import load_armed_set, SpecError                     # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
import ufa                                                               # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS, CODE = check_against_tag()
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 58 and len(UNARMED) == 19 and len(CODE) == 58
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_set():
    try:
        load_armed_set(SPEC, catalogue=CAT)
        on = "loaded with the check ON"
    except SpecError as ex:
        on = f"check ON refused: {str(ex).count('catalogue truelove_type')} truelove_type mismatches, {len(str(ex).splitlines()) - 1} problem lines"
    print("CATALOGUE", on, "-> loading with check_catalogue=False", flush=True)
    return load_armed_set(SPEC, check_catalogue=False), on


def load_cache(out):
    p = Path(out) / "eval-rows.json"
    return json.loads(p.read_text()) if p.exists() else {}


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon = []
    for t in range(len(s)):
        try:
            weapon.append((s.obs(t).get("self") or {}).get("weapon"))
        except Exception:                                    # noqa: BLE001
            weapon.append(None)
    return owner, rule, weapon


def channel(s):
    """Every step decode of extra.deaths and extra.kills: acts per cause id, unmapped bits, bad values, natural part checks."""
    acts, unmapped, bad, natdrop, natmax = {}, [], [], [], {"deaths": 0, "kills": 0}
    prev = {"deaths": None, "kills": None}
    prev_life = None
    for t in range(len(s)):
        try:
            life = s.life_id(t)
        except Exception:                                    # noqa: BLE001
            life = None
        if life != prev_life:
            prev = {"deaths": None, "kills": None}
            prev_life = life
        for key in ("deaths", "kills"):
            v = s.extra(t, key)
            if v is None:
                continue
            if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 or float(v) != int(v):
                bad.append([t, key, v])
                continue
            n = int(v)
            nat = n & 63
            natmax[key] = max(natmax[key], nat)
            if prev[key] is not None and nat < prev[key]:
                natdrop.append([t, key, prev[key], nat])
            prev[key] = nat
            code = n >> 6
            b = 6
            while code:
                if code & 1:
                    cid = CODE.get((key, b))
                    if cid is None:
                        unmapped.append([t, key, b])
                    else:
                        acts.setdefault(cid, []).append(t)
                code >>= 1
                b += 1
    return acts, unmapped, bad, natdrop, natmax


def score(root, out=None, arms_sel=None):
    root = Path(root)
    out = Path(out) if out else root
    out.mkdir(parents=True, exist_ok=True)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)
    aset, cat_on = load_set()
    causes = [aset.cause(b) for b in ALL_IDS]
    cache = load_cache(out)
    for arm in arms:
        ad = root / arm
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, open(ad / "episodes.jsonl"))}
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            if ".cut-" in f:
                continue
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
                row["passes"][c.id] = sorted(r["passes"])
                row["agent"][c.id] = sorted(fi.step for fi in r["fires"] if fi.body == AGENT)
                row["disc"][c.id] = sorted(fi.step for fi in r["discoveries"])
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = sorted({fi.step for fi in r["fires"]})
                row["viol"][c.id] = len(r["placement_violations"])
            acts, unmapped, bad, natdrop, natmax = channel(s)
            owner, rule, weapon = per_step(ad, g, e, s)
            n = len(s)
            life_end = sorted(t for t in range(n) if t + 1 >= n or s.life_id(t + 1) != s.life_id(t))
            death = sorted(t for t in range(n) if (not s.alive(t)) or s.events(t, "death", target=AGENT) or t >= n - 1)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=n, lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), damage=ep.get("damage"), stream=os.path.basename(f),
                       raw_acts={b: sorted(v) for b, v in acts.items()}, unmapped=unmapped, badvalue=bad, natural_drop=natdrop,
                       natural_max=natmax, death_steps=death, life_end_steps=life_end, catalogue=cat_on)
            cache[key] = row
    (out / "eval-rows.json").write_text(json.dumps(cache, default=str))
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "on_pass", "next", "off_gate_death", "off_gate_other", "answered",
        "silent_life_end", "silent_other", "oracle_on_pass", "oracle_off_gate", "other_body", "violations", "unexplained", "errors")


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
            if b not in CLS:
                u = len(Ar) + len(F) + nb
                d["unexplained"] += u
                if u:
                    ex = {"raw": sorted(Ar)[:5], "oracle": sorted(F)[:5], "other_body": nb}
            else:
                on = Ar & G
                nxt = {t for t in Ar - G if t - 1 in G}
                off = Ar - G - nxt
                d["on_pass"] += len(on)
                d["next"] += len(nxt)
                d["off_gate_death"] += len(off & D)
                d["off_gate_other"] += len(off - D)
                sil = G - Ar
                d["answered"] += len(G) - len(sil)
                d["silent_life_end"] += len(sil & LE)
                d["silent_other"] += len(sil - LE)
                fon, foff = F & G, F - G
                d["oracle_on_pass"] += len(fon)
                d["oracle_off_gate"] += len(foff)
                d["unexplained"] += len(nxt) + len(off) + len(sil) + len(foff) + nb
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
        tot["unmapped_bits"] = sum(len(r.get("unmapped") or ()) for r in rows)
        tot["badvalue"] = sum(len(r.get("badvalue") or ()) for r in rows)
        tot["natural_drop"] = sum(len(r.get("natural_drop") or ()) for r in rows)
        tot["natural_max"] = {k: max([(r.get("natural_max") or {}).get(k, 0) for r in rows] or [0]) for k in ("deaths", "kills")}
        tot["unexplained_all"] = tot["unexplained"] + tot["unarmed_unexplained"] + tot["unmapped_bits"] + tot["badvalue"]
        tot["examples_unmapped"] = [[r["group"], r["ep"], x] for r in rows for x in (r.get("unmapped") or ())][:8]
        tot["examples_natural_drop"] = [[r["group"], r["ep"], x] for r in rows for x in (r.get("natural_drop") or ())][:8]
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
    (Path(out or root) / "decode.json").write_text(json.dumps(dec, indent=1))
    for k, v in dec.items():
        if k.endswith("|total"):
            print("DECODE", k, {x: y for x, y in v.items() if not x.startswith("examples")})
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
