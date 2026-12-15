r"""REFILL COPY (assaultcube, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_ac8_eval.py. Changes, nothing else:
  (1) BWT = the refill worktree D:\wt\bugs-assaultcube-refill, whose ufa folder must equal the refill commit f6d91ff64304
      (in place of the freeze tag), no untracked file under it; SPEC_REL = armed_set-refill-2026-12-14.json (90 causes: the frozen 64
      byte equal to tag bugs-assaultcube-freeze4 of D:\wt\bugs-assaultcube, asserted, plus the 26 AC-RF);
  (2) ARMED = the refill spec's armed lists (86: frozen 60 plus 26 new); CLS and TIER from the spec for all 86; UNARMED stays the frozen
      4 (checked silent); the list named ALL64 now holds all 90 spec causes (ARMED then UNARMED; the name is kept); the frozen 57 counted
      check is kept on the frozen part (COUNTED = the frozen counted 57 plus the 26 new);
  (3) outputs <root>/eval-rows-refill.json and <root>/decode-refill.json (the frozen evaluator's files are never written).
Decode logic unchanged: ACM_DIGIT causes (frozen and AC-RF-R01..R04, RP01..RP04) by their frag code digit, ACRF_DEATHS causes
(AC-RF-R05..R12, RP05..RP14) by their death code digit (plugin custom_refill_2026_12_15).
Original docstring follows.

EIGHT ARM check on assaultcube freeze4 (2026-12-10): copy of mix_ac_eval.py with (a) the freeze4 tag and spec (counted 57 read from the
spec's own "counted" key and asserted equal to the 60 armed minus AC-RP18, AC-P17, AC-R18), (b) the catalogue check ON (the thesis-bug-study
catalogue, read only), (c) ALL 64 designed causes evaluated, so the oracles of the four causes that are NOT armed (AC-R20, AC-R22, AC-P18,
AC-RP02) are read at every step too (they must never fire), and (d) the EVERY STEP DECODE per arm and cause, written to <root>/decode.json:
gate pass steps, agent firing steps, ACTS OFF GATE (agent firing steps that are not gate pass steps, plus every firing step of another
body; for an unarmed cause every firing), SILENT GATE PASSES (for an armed cause, gate pass steps with no agent firing at that step; the
patch acts at the gate pass step, lag 0; an unarmed cause's gate passes are counted apart as unarmed_gate_steps, not silent),
placement violations, UNEXPLAINED = acts off gate + silent gate passes, and firings of the unarmed causes. The oracle (ACM_DIGIT) decodes
its own balanced ternary digit of the carrier's frag change at every step, so the decode covers every step of every stream. On clean and
disarmed builds the check is 0 firings of all 64 (gate passes there have no firing by construction).

Original header of mix_ac_eval.py follows.
Score arm folders of a mix_ac batch with the FROZEN assaultcube bug set (tag bugs-assaultcube-freeze3, 93ccd0807, spec
armed_set_2026-12-07.json; gates, oracles and the plugin custom_2026_12_07 read only from D:\wt\bugs-assaultcube, whose ufa folder must
equal the tag, with no untracked file under it). Ported from mix_lq_eval.py (librequake), 2026-12-08.

Every one of the 60 ARMED causes (spec key "armed") is evaluated; the readings (mix_ac_stats.py) score the COUNTED 57 (the 60 without
AC-RP18, AC-P17 and AC-R18; 19 per kind) and give the 60 as a secondary line.

A discovery is the frozen attribution rule (ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or after the
agent's first pass of the bug's own gate in the same episode. Per cause and episode the row keeps: gate pass steps, agent firing steps,
discovery steps, firings by other bodies, placement violations; plus per step owner and rule (core rows), the held weapon per stream record,
lives, kills and deaths.

  mix_ac_eval.py <root> [arm ...]     writes <root>/eval-rows.json, prints a short table
"""
import glob, gzip, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

BWT = r"D:\wt\bugs-assaultcube-refill"   # REFILL
TAG = "f6d91ff643043216ca3f99ce9ccc2d007cfe9505"   # REFILL: the refill commit
SPEC_REL = "ufa/adapters/assaultcube/bugs/armed_set-refill-2026-12-14.json"   # REFILL
NEW = ['AC-RF-R01', 'AC-RF-R02', 'AC-RF-R03', 'AC-RF-R04', 'AC-RF-R05', 'AC-RF-R06', 'AC-RF-R07', 'AC-RF-R08', 'AC-RF-R09', 'AC-RF-R10', 'AC-RF-R11', 'AC-RF-R12', 'AC-RF-RP01', 'AC-RF-RP02', 'AC-RF-RP03', 'AC-RF-RP04', 'AC-RF-RP05', 'AC-RF-RP06', 'AC-RF-RP07', 'AC-RF-RP08', 'AC-RF-RP09', 'AC-RF-RP10', 'AC-RF-RP11', 'AC-RF-RP12', 'AC-RF-RP13', 'AC-RF-RP14']
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the refill worktree's ufa folder differs from the refill commit")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                                 # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
import ufa                                                               # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__

SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
SP = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
ARMED = list(SP["armed"]["R"]) + list(SP["armed"]["P"]) + list(SP["armed"]["RP"])
_C = {c["id"]: c for c in SP["causes"]}
CLS = {b: _C[b]["class"] for b in ARMED}
TIER = {b: _C[b]["label"]["tier"] for b in ARMED}
NOT_COUNTED = ("AC-RP18", "AC-P17", "AC-R18")
COUNTED = [b for b in ARMED if b not in NOT_COUNTED]
_FZ = json.loads(subprocess.run(["git", "-C", r"D:\wt\bugs-assaultcube", "show", "bugs-assaultcube-freeze4:ufa/adapters/assaultcube/bugs/armed_set_2026-12-08.json"], capture_output=True, check=True).stdout)
assert SP["causes"][:64] == _FZ["causes"] and SP["armed_frozen"] == _FZ["armed"] and SP["counted"] == _FZ["counted"], "REFILL: frozen part changed"
assert [c["id"] for c in SP["causes"][64:]] == NEW
assert set(COUNTED) == set(SP["counted"]["R"]) | set(SP["counted"]["P"]) | set(SP["counted"]["RP"]) | set(NEW)   # REFILL
UNARMED = [c["id"] for c in SP["causes"] if c["id"] not in ARMED]
assert sorted(UNARMED) == sorted(["AC-R20", "AC-R22", "AC-P18", "AC-RP02"]), UNARMED
ALL64 = ARMED + UNARMED   # REFILL: all 90 spec causes, the name kept
assert len(ALL64) == 90 and sorted(ALL64) == sorted(c["id"] for c in SP["causes"])
assert len(ARMED) == 86 and Counter(CLS.values()) == Counter({"R": 32, "P": 20, "RP": 34})   # REFILL
assert len(COUNTED) == 83 and Counter(CLS[b] for b in COUNTED) == Counter({"R": 31, "P": 19, "RP": 33})   # REFILL
KINDS = ("R", "P", "RP")


def load_cache(root):
    p = Path(root) / "eval-rows-refill.json"   # REFILL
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


def score(root, arms_sel=None):
    root = Path(root)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)
    aset = load_armed_set(SPEC, catalogue=CAT)
    causes = [aset.cause(b) for b in ALL64]
    cache = load_cache(root)
    for arm in arms:
        ad = root / arm
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, open(ad / "episodes.jsonl"))}
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
            g, e = int(m.group(1)), int(m.group(2))
            key = f"{arm}|{g}|{e}"
            if (g, e) not in eps or key in cache or not str(eps[(g, e)]["stream"]).replace("\\", "/").endswith(os.path.basename(f)):
                continue
            s = load_stream(f)
            row = {"passes": {}, "agent": {}, "disc": {}, "other_body": {}, "viol": {}, "errors": {}}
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
                row.setdefault("fires_all", {})[c.id] = sorted({fi.step for fi in r["fires"]})
                row["viol"][c.id] = len(r["placement_violations"])
            owner, rule, weapon = per_step(ad, g, e, s)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), shots=ep.get("shots"), steps=ep.get("steps"),
                       owner_steps=ep.get("owner_steps"), stream=os.path.basename(f), stream_sha256=ep.get("stream_sha256"))
            cache[key] = row
    (root / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
    return cache


def decode(cache):
    """Every step decode per arm and cause (see the header). Returns {arm: {cause: {...}}, arm + '|total': {...}}."""
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
        for b in ALL64:
            if b in r["errors"]:
                A.setdefault(b, {}).setdefault("errors", 0)
                A[b]["errors"] += 1
                continue
            ps, ag = set(r["passes"].get(b) or ()), set(r["agent"].get(b) or ())
            fa = set((r.get("fires_all") or {}).get(b) or ())
            other = sorted(fa - ag)
            d = A.setdefault(b, {"kind": CLS.get(b) or "unarmed", "armed": b in ARMED, "episodes": 0, "gate_steps": 0, "agent_fire_steps": 0,
                                 "acts_off_gate": 0, "silent_gate_passes": 0, "other_body_fire_steps": 0, "violations": 0,
                                 "unexplained": 0, "examples": []})
            d["episodes"] += 1
            d["gate_steps"] += len(ps)
            d["agent_fire_steps"] += len(ag)
            off = sorted(ag - ps)
            sil = sorted(ps - ag) if b in ARMED else []        # an unarmed cause's gate passes with no act by design: not silent
            if b not in ARMED:
                d["unarmed_gate_steps"] = d.get("unarmed_gate_steps", 0) + len(ps)
                off = sorted(ag)                                  # any firing of an unarmed cause is off gate and unexplained
            n_other = max(len(other), int(r["other_body"].get(b, 0) or 0))   # every firing of another body, also one on the agent's own firing step
            d["acts_off_gate"] += len(off) + n_other
            d["other_body_fire_steps"] += n_other
            d["silent_gate_passes"] += len(sil)
            d["violations"] += r["viol"].get(b, 0)
            d["unexplained"] += len(off) + n_other + len(sil)
            if (off or n_other or sil) and len(d["examples"]) < 5:
                d["examples"].append({"group": r["group"], "ep": r["ep"], "off": off[:5], "other": other[:5], "silent": sil[:5]})
    for arm, A in list(out.items()):
        out[arm + "|total"] = {k: sum(v.get(k, 0) for b, v in A.items() if b in ARMED) for k in ("gate_steps", "agent_fire_steps", "acts_off_gate",
                                                                                                "silent_gate_passes", "violations", "unexplained", "errors")}
        out[arm + "|total"]["unarmed_gate_steps"] = sum(A[b].get("unarmed_gate_steps", 0) for b in UNARMED if b in A)
        out[arm + "|total"]["unarmed_unexplained"] = sum(A[b]["unexplained"] for b in UNARMED if b in A)
        out[arm + "|total"]["unarmed_fire_steps"] = sum(A[b]["agent_fire_steps"] + A[b]["other_body_fire_steps"] for b in UNARMED if b in A)
        out[arm + "|total"]["episodes"] = sum(1 for r in cache.values() if r["arm"] == arm)
    return out


if __name__ == "__main__":
    root = sys.argv[1]
    sel = sys.argv[2:] or None
    c = score(root, sel)
    dec = decode(c)
    (Path(root) / "decode-refill.json").write_text(json.dumps(dec, indent=1))   # REFILL
    for k, v in dec.items():
        if k.endswith("|total"):
            print("DECODE", k, v)
    arms = sorted({r["arm"] for r in c.values()})
    for arm in arms:
        rows = [r for r in c.values() if r["arm"] == arm]
        fires = sum(1 for r in rows for b in CLS if r["agent"].get(b) or r["other_body"].get(b))
        disc = sum(1 for r in rows for b in CLS if r["disc"].get(b))
        print(f"{arm:22s} eps {len(rows):3d} episode-bug discoveries {disc:4d} episode-bug firings (any body) {fires:4d} "
              f"errors {sum(len(r['errors']) for r in rows)} violations {sum(sum(r['viol'].values()) for r in rows)}")
