r"""RUNNER F4 COPY (runner lead, 2026-12-16 evening) of mix_ds8_pb_eval.py (sha256 472760ef87f11a58da2e0c7648be877317f6ab3e945cb3a9a64d8fb96200da7d), for the v4 row of runner F4,
by review REVIEW-dead_signal-v4.md points F1 and F2. Changes, nothing else: (a) every player folder is scored, as in the v3 evaluator
(the PB copy opened the five lone bodies only); (b) the output files are eval-rows-refill-pb.json and decode-refill-pb.json, so that the
runner's standing check reads the decode totals. Gates, decode, counting and everything else are the PB copy unchanged.

PLAN BUG ROUND EVALUATOR COPY (2026-12-16) of mix_ds8_rf_eval.py (sha256 94dc07a3ff46cde18606a09ada77446dfcfb26299a74f07fbb30e55fae1ed906). Changes, nothing else:
(1) worktree bugs-dead_signal_exclusion_zone-pb at the plan bug build commit a6603d2b1288c0fc2b8906437bdf9bfa2dc71fd9, spec armed_set-planbugs-2026-12-16.json
(78 causes, 67 armed; the refill's 74 causes, its armed list and the 7 support blocks asserted unchanged); (2) the new ids DS8-PB-R01..R04 (numbers 74..77;
an index above 77 is unmapped); (3) only the five lone bodies of the round are ever opened; (4) output files eval-rows-pb.json and decode-pb.json.
REFILL COPY (dead_signal_exclusion_zone, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_ds8_eval.py. Changes, nothing else:
  (1) BWT = the refill worktree D:\wt\bugs-dead_signal_exclusion_zone-refill; its ufa folder must equal the refill commit 9b8bb50ed138
      with no untracked file; SPEC_REL = armed_set-refill-2026-12-14.json (74 causes: the frozen 38 equal to tag
      bugs-dead_signal_exclusion_zone-freeze1 of D:\wt\bugs-dead_signal_exclusion_zone, asserted, plus 36 DS8-RF); the frozen
      defs_ds8 check (class map against the freeze tag, of the frozen worktree) still runs;
  (2) CLS = the frozen 27 plus the 36 new ids with their spec class; ALL_IDS the 74 spec causes; the channel decode maps the refill
      index 38..73 (custom_refill_2026_12_15.IDX) beside the frozen 0..37; an index above 73 is unmapped;
  (3) the outputs are <out>/eval-rows-refill.json and <out>/decode-refill.json (the frozen evaluator's files are never written).
Original docstring follows.

EIGHT ARM check on dead_signal_exclusion_zone freeze1 (2026-12-11): evaluator with the BUG CHANNEL DECODED AT EVERY STEP. Port of
mix_as8_eval.py of the ashworth_station eight arm check to this game's channel. Read only over run folders; writes <out>/eval-rows.json and
<out>/decode.json.

Set: tag bugs-dead_signal_exclusion_zone-freeze1 (9e1995f0), armed_set-2026-12-08.json (38 causes, gate DS8, oracle DS8_CODE, plugin
custom_2026_12_08) read only from D:\wt\bugs-dead_signal_exclusion_zone, whose ufa folder must equal the tag with no untracked file.
CATALOGUE: loaded with the check ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only); a refusal
stops the script. The 27 armed causes are counted (drivers/defs_ds8.py). The 11 built but never armed (8 spares, 3 out of count) are
evaluated with the frozen rule too (they are causes of the spec, gate DS8 and oracle DS8_CODE), and they must stay silent.

Per cause and episode (the frozen attribution rule ufa.bugs.attribution.gate_and_fire): gate pass steps, agent firing steps, discovery
steps (own oracle on body self at or after the first own gate pass), firing steps of any body, firings by other bodies, placement
violations. Per step: owner and rule (core rows), weapon (stream obs self.weapon). Per episode: kills, deaths, hits, shots, steps from
episodes.jsonl.

THE CHANNEL AT EVERY STEP (raw, independent of the oracle code): the patched page puts the index n of every armed cause whose predicate
holds at this control step into mission.stats.ufa8, emptied at the first tick of every step; the stream carries it as obs.extra.stats.ufa8
(custom_2026_12_08.py header). For every stream record t: v = obs.extra.stats.ufa8 (absent on the clean build and with nothing armed);
each element must be an integer index 0..37 naming one of the 38 patched ids (defs_ds8.IDS order); an element outside that range is
UNMAPPED; a non list value or a non integer element is BADVALUE; an index listed twice at one step is DUPLICATE.
Classes per armed cause (fixed in the plan before any run):
  raw acts:        ON_PASS (a gate pass of the cause at t), NEXT (no pass at t, a pass at t-1; listed apart but COUNTED in UNEXPLAINED,
                   because this design acts on the gate step itself), OFF_GATE (neither; split at a death or last step and elsewhere);
  gate passes:     ANSWERED (raw act at t), SILENT (none; split at a life ending step and elsewhere);
  oracle firings:  on pass, off gate; firings by another body.
  UNEXPLAINED = raw NEXT + raw OFF_GATE + SILENT passes + oracle firings off gate + firings by another body + any act or firing of an
  unarmed cause + UNMAPPED + BADVALUE + DUPLICATE. It must be 0 on the armed build. On the clean and disarmed builds: 0 oracle firings of
  all 38, 0 raw acts, 0 unmapped, 0 badvalue, and the key absent on every step (gate passes there are expected and are all "silent").

Also per episode (descriptive, the play readers map steps to owners): kills with the weapon held at that step and the target distance,
completed reloads (same weapon, magazine up, the plugin's own reading) with the magazine before, weapon switches, ammunition drop pickups.

  mix_ds8_eval.py <root> [--out <dir>] [arm ...]
"""
import glob, gzip, json, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, r"D:\wt\core-reflex-mix-dead_signal_exclusion_zone-8arms\drivers")   # REFILL: the original defs_ds8
from defs_ds8 import CLS as CLS_FROZEN, check_against_tag   # noqa: E402
BWT = r"D:\wt\bugs-dead_signal_exclusion_zone-pb"   # PB
TAG = "a6603d2b1288c0fc2b8906437bdf9bfa2dc71fd9"   # PB: the plan bug build commit
SPEC_REL = "ufa/adapters/dead_signal_exclusion_zone/bugs/armed_set-planbugs-2026-12-16.json"   # PB
NEW = ['DS8-RF-R01', 'DS8-RF-R02', 'DS8-RF-R03', 'DS8-RF-R04', 'DS8-RF-R05', 'DS8-RF-R06', 'DS8-RF-R07', 'DS8-RF-R08', 'DS8-RF-R09', 'DS8-RF-R10', 'DS8-RF-R11', 'DS8-RF-R12', 'DS8-RF-R13', 'DS8-RF-R14', 'DS8-RF-R15', 'DS8-RF-R16', 'DS8-RF-RP01', 'DS8-RF-RP02', 'DS8-RF-RP03', 'DS8-RF-RP04', 'DS8-RF-RP05', 'DS8-RF-RP06', 'DS8-RF-RP07', 'DS8-RF-RP08', 'DS8-RF-RP09', 'DS8-RF-RP10', 'DS8-RF-RP11', 'DS8-RF-RP12', 'DS8-RF-RP13', 'DS8-RF-RP14', 'DS8-RF-RP15', 'DS8-RF-RP16', 'DS8-RF-RP17', 'DS8-RF-RP18', 'DS8-RF-RP19', 'DS8-RF-RP20']
NEW_PB = ['DS8-PB-R01', 'DS8-PB-R02', 'DS8-PB-R03', 'DS8-PB-R04']   # PB
NEW += NEW_PB
LONE = ("coach", "coach5l_v3", "coach7_v3", "reflex_v3", "random")   # PB: no other folder is opened
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the bug worktree's ufa folder differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(1, BWT)
from ufa.bugs.spec import load_armed_set                                # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
from ufa.bugs.gates import evaluate_gate                                 # noqa: E402
from ufa.bugs.oracles import evaluate_oracle                             # noqa: E402
from ufa.adapters.dead_signal_exclusion_zone.bugs import custom_refill_2026_12_15 as RFC   # noqa: E402  REFILL
from ufa.adapters.dead_signal_exclusion_zone.bugs import custom_planbugs_2026_12_16 as PBC   # noqa: E402  PB
import ufa                                                               # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER_F, ALL_F, CODE_F = check_against_tag()
_SP = json.loads(open(os.path.join(BWT, SPEC_REL), encoding="utf-8").read())
_FZ = json.loads(subprocess.run(["git", "-C", r"D:\wt\bugs-dead_signal_exclusion_zone", "show", "bugs-dead_signal_exclusion_zone-freeze1:ufa/adapters/dead_signal_exclusion_zone/bugs/armed_set-2026-12-08.json"], capture_output=True, check=True).stdout)
assert _SP["causes"][:38] == _FZ["causes"] and _SP["support"][:7] == _FZ["support"], "frozen causes or support changed"
_RF = json.loads(subprocess.run(["git", "-C", BWT, "show", "bugs-dead_signal_exclusion_zone-refill-v1-2026-12-14:ufa/adapters/dead_signal_exclusion_zone/bugs/armed_set-refill-2026-12-14.json"], capture_output=True, check=True).stdout)   # PB
assert _SP["causes"][:74] == _RF["causes"] and list(_SP["armed"])[:63] == list(_RF["armed"]) and "DS8-R10" not in _SP["armed"]
assert list(_SP["armed"]) == list(_FZ["armed"]) + NEW
ALL_IDS = [c["id"] for c in _SP["causes"]]
assert ALL_IDS[38:] == NEW and list(RFC.IDS) + list(PBC.IDS) == NEW and sorted(ALL_IDS[:38]) == sorted(ALL_F)
ALL_IDS = list(ALL_F) + NEW                      # index order: the frozen 0..37, then 38..73, then 74..77
CLS = {**CLS_FROZEN, **{c["id"]: c["class"] for c in _SP["causes"][38:]}}
TIER = {**TIER_F, **{b: "refill" for b in NEW}, **{b: "planbugs" for b in NEW_PB}}
CODE = {**CODE_F, **{{**RFC.IDX, **PBC.IDX}[b]: b for b in NEW}}
UNARMED = [b for b in ALL_IDS if b not in CLS]
assert len(ALL_IDS) == 78 and len(UNARMED) == 11 and len(CLS) == 67 and sorted(CODE) == list(range(78)) and set(CODE.values()) == set(ALL_IDS)
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_set():
    aset = load_armed_set(SPEC, catalogue=CAT)           # the check ON; a refusal raises and stops the script
    print("CATALOGUE loaded with the check ON", flush=True)
    return aset, {}


def load_cache(out):
    p = Path(out) / "eval-rows-refill-pb.json"   # RUNNER F4 (F2)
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
    """Every step decode of extra.stats.ufa8: acts per cause id, unmapped indices, bad values, duplicates, steps where the key is present."""
    acts, unmapped, bad, dup = {}, [], [], []
    present = 0
    for t in range(len(s)):
        ex = s.obs(t).get("extra") or {}
        st = ex.get("stats")
        if not isinstance(st, dict) or "ufa8" not in st:
            continue
        present += 1
        v = st["ufa8"]
        if not isinstance(v, list):
            bad.append([t, v])
            continue
        seen = set()
        for x in v:
            if isinstance(x, bool) or not isinstance(x, int):
                bad.append([t, x])
                continue
            if x in seen:
                dup.append([t, x])
                continue
            seen.add(x)
            cid = CODE.get(x)
            if cid is None:
                unmapped.append([t, x])
            else:
                acts.setdefault(cid, []).append(t)
    return acts, unmapped, bad, dup, present


def play_game(s):
    """Descriptive measures per step (the steps where they happen; the readers map steps to owners): kills with the weapon held at that
    step and the horizontal distance to the target (when it is still listed), completed reloads (same weapon, magazine up: the plugin's
    own reading) with the weapon and the magazine before, weapon switches (weapon field changes while alive), ammo drop pickups."""
    w = {"kills": [], "reloads": [], "switches": [], "pickups": []}
    prev = None
    for t in range(len(s)):
        o = s.obs(t)
        me = o.get("self") or {}
        acts = {a.get("id"): a for a in (o.get("actors") or [])}
        for e in o.get("events") or []:
            ty, det = e.get("type"), (e.get("detail") or {})
            if ty == "kill" and e.get("source") == "self":
                a = acts.get(e.get("target"))
                d = None
                if a and me.get("pos"):
                    d = round(((a["pos"][0] - me["pos"][0]) ** 2 + (a["pos"][1] - me["pos"][1]) ** 2) ** 0.5, 1)
                w["kills"].append([t, me.get("weapon"), d, bool(det.get("headshot") or det.get("head"))])
            elif ty == "pickup" and det.get("item") == "ammo_drop":
                w["pickups"].append([t, det.get("item")])
        if prev is not None and me.get("alive") and prev.get("alive"):
            if me.get("weapon") != prev.get("weapon"):
                w["switches"].append([t, prev.get("weapon"), me.get("weapon")])
            elif (isinstance(me.get("ammo_mag"), (int, float)) and isinstance(prev.get("ammo_mag"), (int, float))
                  and me["ammo_mag"] > prev["ammo_mag"]):
                w["reloads"].append([t, me.get("weapon"), prev.get("ammo_mag")])
        prev = me
    return w


def score(root, out=None, arms_sel=None):
    root = Path(root)
    out = Path(out) if out else root
    out.mkdir(parents=True, exist_ok=True)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)   # RUNNER F4 (F1): every player folder, as the v3 evaluator
    aset, spares = load_set()
    causes = [aset.cause(b) for b in ALL_IDS]                # all 38 causes of the spec (27 armed, 11 never armed)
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
            for b, c in spares.items():                      # spares: spec gate and oracle evaluated directly (never counted)
                try:
                    ps = sorted(evaluate_gate(c["gate"], s, aset.params))
                    fs = evaluate_oracle(c["oracle"], s, aset.params)
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][b] = repr(ex)[:300]
                    continue
                row["passes"][b] = ps
                row["agent"][b] = sorted(fi.step for fi in fs if fi.body == AGENT)
                row["disc"][b] = []
                row["other_body"][b] = sum(1 for fi in fs if fi.body != AGENT)
                row["fires_all"][b] = sorted({fi.step for fi in fs})
                row["viol"][b] = 0
            acts, unmapped, bad, dup, present = channel(s)
            row["play"] = play_game(s)
            owner, rule, weapon = per_step(ad, g, e, s)
            n = len(s)
            life_end = sorted(t for t in range(n) if t + 1 >= n or s.life_id(t + 1) != s.life_id(t))
            death = sorted(t for t in range(n) if (not s.alive(t)) or s.events(t, "death", target=AGENT) or t >= n - 1)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=n, lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                       shots=ep.get("shots"), steps=ep.get("steps"), damage=ep.get("damage"), stream=os.path.basename(f),
                       raw_acts={b: sorted(v) for b, v in acts.items()}, unmapped=unmapped, badvalue=bad, duplicate=dup,
                       channel_present_steps=present, death_steps=death, life_end_steps=life_end, catalogue="ON")
            cache[key] = row
    (out / "eval-rows-refill-pb.json").write_text(json.dumps(cache, default=str))   # REFILL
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
        tot["spare_unexplained"] = sum(A[b]["unexplained"] for b in UNARMED if b in A)
        tot["spare_gate_steps"] = sum(A[b]["gate_steps"] for b in UNARMED if b in A)
        tot["unmapped_bits"] = sum(len(r.get("unmapped") or ()) for r in rows)
        tot["badvalue"] = sum(len(r.get("badvalue") or ()) for r in rows)
        tot["duplicate"] = sum(len(r.get("duplicate") or ()) for r in rows)
        tot["channel_present_steps"] = sum(r.get("channel_present_steps") or 0 for r in rows)
        tot["unexplained_all"] = tot["unexplained"] + tot["spare_unexplained"] + tot["unmapped_bits"] + tot["badvalue"] + tot["duplicate"]
        tot["examples_unmapped"] = [[r["group"], r["ep"], x] for r in rows for x in (r.get("unmapped") or ())][:8]
        tot["examples_badvalue"] = [[r["group"], r["ep"], x] for r in rows for x in (r.get("badvalue") or ())][:8]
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
    (Path(out or root) / "decode-refill-pb.json").write_text(json.dumps(dec, indent=1))   # REFILL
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
              f"spare firings {unarmed:3d} other-body {sum(r['other_body'].get(b, 0) for r in rows for b in CLS)} "
              f"errors {sum(len(r['errors']) for r in rows)} violations {sum(sum(r['viol'].values()) for r in rows)} "
              f"raw acts {sum(len(v) for r in rows for v in (r.get('raw_acts') or {}).values())}")
