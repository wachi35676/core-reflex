r"""RUNNER F4 COPY (runner lead, 2026-12-16 evening) of mix_lq8a_pb_eval.py (sha256 cbd74c4f72427afe7b816693089bb2def4da734988e6bc36b3b770f2bb88f60c), for the v4 row of runner F4 (as for
dead_signal v4, review REVIEW-dead_signal-v4.md F1 and F2). Changes, nothing else: (a) every player folder is scored, as in the round 2 evaluator
(the PB copy opened the five lone bodies only); (b) the output files keep the round 2 names eval-rows-refill2.json and decode-refill2.json, which the
runner's standing check and its published list detector for librequake read. Gates, decode and counting are the PB copy unchanged.

PLAN BUG ROUND EVALUATOR COPY (2026-12-16) of mix_lq8a_rf2_eval.py (sha256 cd355ac0fa54b703d9147f77340a6ecbe7331a2accd50df46ff968433a36c8a6). Changes, nothing else:
(1) worktree bugs-librequake-pb at the plan bug build commit 6b6cbe830192dd785998dded716f9d42f5c02512, spec armed_set-planbugs-2026-12-16.json (37 causes);
(2) LQ8-PB-R01 to R03 are judged by custom_planbugs_2026_12_16 (gate LQ8PB, total_secrets fields 14 to 16), every older cause by its own module as before;
(3) only the five lone bodies of the round are ever opened; (4) output files eval-rows-pb.json and decode-pb.json.
REFILL ROUND 2 COPY (librequake, 2026-12-15/16, ROUND2-NOTES-2026-12-15) of the round 1 copy mix_lq8a_rf_eval.py (sha256 45e92eea9a65c81011981ddd0ff2da143be02007d8cb95e2b0320d6a551ea5b7).
Changes, nothing else:
  (1) the round 2 commit eb9bfaeb3899bfe80383d27ec43b75f008a5cb5e and spec armed_set-refill2-2026-12-15.json, 34 causes (R 16, P 9, RP 9);
  (2) judge and evaluate: the frozen module for the 12 frozen, the round 1 module for LQ8-RF, custom_refill2_2026_12_15 for LQ8-RF2;
  (3) the raw decode reads total_monsters and total_secrets, raw key = guard bit; (4) outputs eval-rows-refill2.json, decode-refill2.json.
Docstring of the source follows.

REFILL EVALUATOR COPY (librequake, 2026-12-14/15, BRIEF-NEWCAUSES-2026-12-14) of mix_lq8a_eval.py (sha256 cdd69a7e3ba26aead75cc897cf23e7e62ab5d37cca9433eb32f2fc8e0fd278c3).
Changes, nothing else:
  (1) bug worktree D:\wt\bugs-librequake-refill at the refill commit 5983ba3304e7b62c537a52f58a811b0ae456ffee (its ufa folder must equal that commit, no
      untracked file under it); spec armed_set-refill-2026-12-14.json: 22 causes, the 12 frozen ones (asserted equal to the spec at tag
      bugs-librequake-freeze3 of D:\wt\bugs-librequake, read only) followed by LQ8-RF-R01..R05 and LQ8-RF-RP01..RP05 (gate LQ8RF of
      custom_refill_2026_12_14.py, oracle LQ8_COUNTER of the frozen module, fields 4, 7, 14 to 21);
  (2) the class, tier and family assertions are those of the 22 causes (R 9, P 4, RP 9); WHOLE accepts gate type LQ8RF;
  (3) judge and evaluate: the frozen module custom_2026_12_08 for the 12 frozen causes (as frozen), the refill module for the 10 new;
  (4) output files eval-rows-refill.json and decode-refill.json (same row format).
Original docstring follows.

EIGHT ARM check on librequake freeze3 (task MIX-CHECK-8ARMS-2026-12-10): port of the seven arm check's mix_lq8_eval.py (branch
mix-librequake-2026-12-08, 3c293fc) with
(a) the tag commit asserted (260d248c0) and the catalogue check ON with no fallback (a missing catalogue refuses);
(b) --out <dir>, so recorded roots of the seven arm check are only read (rows and decode go to <out>, default <root>);
(c) "fires_all" per cause (oracle firing steps of any body) beside the frozen rule's fields;
(d) per step: shells (extra.ammo[0]), the applied next_weapon press of the seat (actions file), and the episode's harness counters,
    aim_err_median and toward_share (episodes.jsonl), for the play readers;
(e) the RAW EVERY STEP DECODE of the bug channel extra.total_monsters, with the oracle's own reading (LQ8_COUNTER: rise over the previous
    step, or over step 0 on a step holding respawn, round_end or level_change; falling steps skipped and counted; low_bits 2): every set
    field of every rise at every step is read. A field of an armed cause (spec launch.config.bugs_bits) is a RAW ACT of that cause; any
    other field is UNMAPPED; the natural low part (rise mod 4) is counted apart. Per cause the raw act steps must equal the oracle firing
    steps (RAWDIFF counts the steps where they differ). Written to <out>/decode.json together with the plugin judge layer:
    UNEXPLAINED = judge unexplained + late + double + silent + other body firings + UNMAPPED + RAWDIFF; must be 0 on the armed build; on
    clean and disarmed every raw field and every oracle firing must be 0.

Seven arm header (mix_lq8_eval.py) follows.
Score arm folders of a mix_lq8 batch with the FROZEN librequake freeze3 bug set (tag bugs-librequake-freeze3, 260d248c0, spec
armed_set-2026-12-08.json, 12 armed causes R 4 P 4 RP 4; gates, oracle and plugin custom_2026_12_08 read only from D:\wt\bugs-librequake,
whose ufa folder must equal the tag, with no untracked file under it). New file (2026-12-08), from mix_lq_eval.py of the freeze2 check.

Per cause and episode the row keeps:
  passes, agent, disc, other_body, viol   the frozen attribution rule (ufa.bugs.attribution.gate_and_fire): gate pass steps (for this set
          a pass step is the first allowed firing step of a certain chain completion, the control step holding frame F+1), agent firing
          steps, discoveries (own oracle on body self at or after the first own gate pass), firings by other bodies, placement violations
  judge   the bug plugin's own per life judge (custom_2026_12_08.judge on the whole chain, as the bug worker's eval_lq8.py): pass_fired,
          maybe_fired, maybe_silent counts and the lists silent (a certain gate pass with no firing in that life), unexplained (a firing no
          candidate allows), late, double. ACTS OFF GATE = unexplained + late + double. SILENT GATE PASSES = silent.
  cands   every candidate of the whole chain (life, status pass or maybe, allowed firing steps, event step)
plus per step owner and rule (core rows), the held weapon per stream record, lives, kills and deaths.

  mix_lq8_eval.py <root> [--out <file>] [arm ...]   writes <root>/eval-rows.json (or --out), prints a short table
"""
import glob, gzip, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

BWT = r"D:\wt\bugs-librequake-pb"   # REFILL (1)
TAG = "6b6cbe830192dd785998dded716f9d42f5c02512"
SPEC_REL = "ufa/adapters/librequake/bugs/armed_set-planbugs-2026-12-16.json"
FROZEN_WT, FROZEN_TAG = r"D:\wt\bugs-librequake", "bugs-librequake-freeze3"
FROZEN_SPEC_REL = "ufa/adapters/librequake/bugs/armed_set-2026-12-08.json"
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the bug worktree's ufa folder differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                                 # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
from ufa.adapters.librequake.bugs import custom_2026_12_08 as C          # noqa: E402
from ufa.adapters.librequake.bugs import custom_refill_2026_12_14 as CR  # noqa: E402  REFILL (3)
from ufa.adapters.librequake.bugs import custom_refill2_2026_12_15 as CR2  # noqa: E402  ROUND 2
from ufa.adapters.librequake.bugs import custom_planbugs_2026_12_16 as CPB  # noqa: E402  PB
import ufa                                                               # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__

TAG_COMMIT = "6b6cbe830192dd785998dded716f9d42f5c02512"   # REFILL (1)
assert subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip() == TAG_COMMIT
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
SP = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
CLS = {c["id"]: c["class"] for c in SP["causes"]}
TIER = {c["id"]: c["tier"] for c in SP["causes"]}
FAM = {c["id"]: c["family"] for c in SP["causes"]}
WHOLE = {c["id"]: (c["gate"] if c["gate"]["type"] in ("LQ8", "LQ8RF", "LQ8RF2", "LQ8PB") else c["gate"]["links"][-1]) for c in SP["causes"]}
# REFILL (2): the 12 frozen causes equal to the frozen tag's spec, then the 10 new ids
_FZ = json.loads(subprocess.run(["git", "-C", FROZEN_WT, "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
V1 = {'LQ8-RF-R01': 'R', 'LQ8-RF-R02': 'R', 'LQ8-RF-R03': 'R', 'LQ8-RF-R04': 'R', 'LQ8-RF-R05': 'R', 'LQ8-RF-RP01': 'RP', 'LQ8-RF-RP02': 'RP', 'LQ8-RF-RP03': 'RP', 'LQ8-RF-RP04': 'RP', 'LQ8-RF-RP05': 'RP'}
V2 = {'LQ8-RF2-R01': 'R', 'LQ8-RF2-R02': 'R', 'LQ8-RF2-R03': 'R', 'LQ8-RF2-R04': 'R', 'LQ8-RF2-R05': 'R', 'LQ8-RF2-R06': 'R', 'LQ8-RF2-R07': 'R', 'LQ8-RF2-P01': 'P', 'LQ8-RF2-P02': 'P', 'LQ8-RF2-P03': 'P', 'LQ8-RF2-P04': 'P', 'LQ8-RF2-P05': 'P'}
NEW = {'LQ8-PB-R01': 'R', 'LQ8-PB-R02': 'R', 'LQ8-PB-R03': 'R'}   # PB
LONE = ("coach", "coach5l_v3", "coach7_v3", "reflex_v3", "random")   # PB: no other folder is opened
assert SP["causes"][:12] == _FZ["causes"] and SP["armed"][:12] == _FZ["armed"], "frozen causes changed"
assert {c["id"]: c["class"] for c in SP["causes"][12:]} == {**V1, **V2, **NEW}
FROZEN_IDS = set(_FZ["armed"])
assert list(CLS) == SP["armed"] and len(CLS) == 37 and Counter(CLS.values()) == Counter({"R": 19, "P": 9, "RP": 9})
assert len(set(FAM.values())) == 37
# ROUND 2: two oracle counters. The raw key of a cause is its guard bit (bugs_bits): field k of total_monsters is key k, field k of
# total_secrets is key 24 + k.
FIELD = {b: int(v) for b, v in SP["launch"]["config"]["bugs_bits"].items()}
COUNTERS = {"total_monsters": 0, "total_secrets": 24}
assert all(c["oracle"]["type"] == "LQ8_COUNTER" and int(c["oracle"]["low_bits"]) == 2
           and int(c["oracle"]["field"]) + COUNTERS[c["oracle"]["counter"]] == FIELD[c["id"]]
           and c["oracle"]["counter"] == ("total_secrets" if c["id"] in V2 or c["id"] in NEW else "total_monsters") for c in SP["causes"]) and set(FIELD) == set(CLS)
BY_FIELD = {k: b for b, k in FIELD.items()}


def raw_decode(s):
    """bug channel at every step, the LQ8_COUNTER reading of both counters: {step: {"rise": {counter: d}, "fields": [key...]}} for rises with a
    set field, plus counts."""
    out, falls, natural, unknown = {}, 0, 0, 0
    for name, off in COUNTERS.items():
        base = s.extra(0, name)
        for t in range(1, len(s)):
            c1 = s.extra(t, name)
            restart = bool(s.events(t, ("respawn", "round_end", "level_change")))
            c0 = base if restart else s.extra(t - 1, name)
            if c0 is None or c1 is None:
                unknown += 1
                continue
            if c1 < c0:
                falls += 1
                continue
            d = int(round(c1 - c0))
            natural += (d & 3) != 0
            f = [off + k for k in range(0, 40) if (d >> (2 + k)) & 1]
            assert all(x < 24 for x in f) or off, (t, name, d)
            if f:
                o = out.setdefault(t, {"rise": {}, "fields": []})
                o["rise"][name] = d
                o["fields"] += f
    return out, {"falls": falls, "natural_low_steps": natural, "unknown": unknown}
KINDS = ("R", "P", "RP")


def per_step(arm_dir, g, e, s, stream_file):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon, shells = [], []
    for t in range(len(s)):                                  # weapon[t] at stream record t (record 0 = the reset)
        try:
            weapon.append((s.obs(t).get("self") or {}).get("weapon"))
        except Exception:                                    # noqa: BLE001
            weapon.append(None)
        try:
            shells.append(((s.obs(t).get("extra") or {}).get("ammo") or [None])[0])
        except Exception:                                    # noqa: BLE001
            shells.append(None)
    acts = arm_dir / "actions" / os.path.basename(stream_file).replace(".jsonl.gz", ".jsonl")
    nw = {}
    if acts.exists():
        for l in open(acts, encoding="utf-8"):
            d = json.loads(l)
            if "applied" in d:
                nw[d["i"]] = int(bool((d["applied"] or {}).get("next_weapon")))
    press = [nw.get(t, 0) for t in range(len(s))]           # press[t] = next_weapon applied on control step t
    return owner, rule, weapon, shells, press


def score(root, arms_sel=None, outp=None):
    root = Path(root)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name
                              and ".failed" not in p.name)   # RUNNER F4 (a): every player folder, as the round 2 evaluator
    if not os.path.exists(CAT):
        raise SystemExit(f"refused: catalogue {CAT} missing (the check stays ON)")
    aset = load_armed_set(SPEC, catalogue=CAT)
    causes = [aset.cause(b) for b in CLS]
    outp = Path(outp) / "eval-rows-refill2.json" if outp else root / "eval-rows-refill2.json"   # RUNNER F4 (b)   # REFILL (4)
    outp.parent.mkdir(parents=True, exist_ok=True)
    cache = json.loads(outp.read_text()) if outp.exists() else {}
    for arm in arms:
        ad = root / arm
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, [x for x in open(ad / "episodes.jsonl") if x.strip()])}
        seen = 0
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
            g, e = int(m.group(1)), int(m.group(2))
            key = f"{arm}|{g}|{e}"
            if (g, e) not in eps:
                continue
            ep = eps[(g, e)]
            sf = str(ep.get("stream") or ep.get("stream_file") or "").replace("\\", "/")
            if not sf.endswith(os.path.basename(f)):
                continue                                     # an earlier attempt of the episode
            seen += 1
            if key in cache:
                continue
            s = load_stream(f)
            tl = C.Timeline(s)
            tlr = CR.Timeline(s)                              # REFILL (3)
            tl2 = CR2.Timeline(s)                             # ROUND 2
            tlp = CPB.Timeline(s)                             # PB
            row = {"passes": {}, "agent": {}, "disc": {}, "other_body": {}, "viol": {}, "errors": {}, "judge": {}, "cands": {}, "fires_all": {}}
            for c in causes:
                try:
                    r = gate_and_fire(c, s, aset)
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                row["passes"][c.id] = list(r["passes"])
                fires = [fi.step for fi in r["fires"] if fi.body == AGENT]
                row["agent"][c.id] = fires
                row["disc"][c.id] = [fi.step for fi in r["discoveries"]]
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = [fi.step for fi in r["fires"]]
                row["viol"][c.id] = len(r["placement_violations"])
                M_, T_ = (C, tl) if c.id in FROZEN_IDS else (CR, tlr) if c.id in V1 else (CPB, tlp) if c.id in NEW else (CR2, tl2)   # PB
                j = M_.judge(s, WHOLE[c.id], fires, T_)
                row["judge"][c.id] = {k: (v if isinstance(v, int) else [list(x) if isinstance(x, tuple) else x for x in v]) for k, v in j.items()}
                row["cands"][c.id] = [[x["life"], x["status"], list(x["steps"]), x["event_step"]] for x in M_.evaluate(s, WHOLE[c.id], T_)]
            owner, rule, weapon, shells, press = per_step(ad, g, e, s, f)
            raw, rawc = raw_decode(s)
            row.update(raw={str(t): v for t, v in raw.items()}, raw_counts=rawc, shells=shells, press=press,
                       harness=ep.get("harness"), aim_err_median=ep.get("aim_err_median"), toward_share=ep.get("toward_share"),
                       macro=ep.get("macro"))
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), shots=ep.get("shots"), steps=ep.get("steps"),
                       owner_steps=ep.get("owner_steps"), stream=os.path.basename(f), stream_sha256=ep.get("stream_sha256"))
            cache[key] = row
        assert seen == len(eps), (arm, seen, len(eps))      # every finished episode has exactly one scored stream
    outp.write_text(json.dumps(cache, default=str))
    decode(cache, outp.parent / "decode-refill2.json")   # RUNNER F4 (b)   # REFILL (4)
    return cache


def decode(cache, path):
    """the every step decode summary per arm and per bug (raw layer and judge layer), written to decode.json"""
    tot = {}
    per_bug = {b: Counter() for b in CLS}
    bad = []
    for key, r in cache.items():
        A = tot.setdefault(r["arm"], Counter())
        A["episodes"] += 1
        raw = {int(t): v for t, v in r["raw"].items()}
        for k_ in ("falls", "natural_low_steps", "unknown"):
            A[k_] += r["raw_counts"][k_]
        for t, v in raw.items():
            for f in v["fields"]:
                if f not in BY_FIELD:
                    A["unmapped"] += 1
                    bad.append([key, "UNMAPPED", t, f, v["rise"]])
        for b in CLS:
            rawb = sorted(t for t, v in raw.items() if FIELD[b] in v["fields"])
            orc = sorted(r["fires_all"].get(b) or [])
            j = r["judge"].get(b) or {}
            c = per_bug[b]
            c["raw_acts"] += len(rawb)
            c["oracle_firings"] += len(orc)
            c["rawdiff"] += len(set(rawb) ^ set(orc))
            c["gate_pass_steps"] += len(r["passes"].get(b) or [])
            for k_ in ("pass_fired", "maybe_fired", "maybe_silent"):
                c[k_] += int(j.get(k_, 0))
            for k_ in ("silent", "unexplained", "late", "double"):
                c[k_] += len(j.get(k_) or [])
                for x in j.get(k_) or []:
                    bad.append([key, b, k_.upper(), x])
            c["other_body"] += r["other_body"].get(b, 0)
            c["placement"] += r["viol"].get(b, 0)
            if set(rawb) ^ set(orc):
                bad.append([key, b, "RAWDIFF", rawb, orc])
            for k_ in ("raw_acts", "oracle_firings", "rawdiff", "gate_pass_steps", "pass_fired", "maybe_fired", "maybe_silent", "silent",
                       "unexplained", "late", "double", "other_body", "placement"):
                pass
            A["raw_acts"] += len(rawb); A["oracle_firings"] += len(orc); A["rawdiff"] += len(set(rawb) ^ set(orc))
            A["gate_pass_steps"] += len(r["passes"].get(b) or [])
            A["pass_fired"] += int(j.get("pass_fired", 0)); A["maybe_fired"] += int(j.get("maybe_fired", 0))
            A["maybe_silent"] += int(j.get("maybe_silent", 0))
            for k_ in ("silent", "unexplained", "late", "double"):
                A[k_] += len(j.get(k_) or [])
            A["other_body"] += r["other_body"].get(b, 0); A["placement"] += r["viol"].get(b, 0)
    for A in list(tot.values()) + list(per_bug.values()):
        A["UNEXPLAINED"] = A["unexplained"] + A["late"] + A["double"] + A["silent"] + A["other_body"] + A["rawdiff"] + A.get("unmapped", 0)
    out = {"per_arm": {a: dict(v) for a, v in sorted(tot.items())}, "per_bug": {b: dict(v) for b, v in per_bug.items()}, "bad": bad}
    Path(path).write_text(json.dumps(out, indent=1, default=str))
    for a, v in sorted(tot.items()):
        print(f"DECODE {a:18s} eps {v['episodes']:3d} raw acts {v['raw_acts']:4d} oracle firings {v['oracle_firings']:4d} gate pass steps "
              f"{v['gate_pass_steps']:4d} on pass {v['pass_fired']} maybe {v['maybe_fired']} | unexplained {v['unexplained']} late {v['late']} "
              f"double {v['double']} silent {v['silent']} other body {v['other_body']} rawdiff {v['rawdiff']} unmapped {v.get('unmapped', 0)} "
              f"falls {v['falls']} natural-low steps {v['natural_low_steps']} | UNEXPLAINED {v['UNEXPLAINED']}")
    print("DECODE bad items", len(bad), bad[:10])
    return out


if __name__ == "__main__":
    av = sys.argv[1:]
    outp = None
    if "--out" in av:
        outp = av[av.index("--out") + 1]
        del av[av.index("--out"):av.index("--out") + 2]
    root, sel = av[0], av[1:] or None
    c = score(root, sel, outp)
    arms = sorted({r["arm"] for r in c.values()})
    for arm in arms:
        rows = [r for r in c.values() if r["arm"] == arm]
        J = lambda k: sum(len(r["judge"][b][k]) for r in rows for b in r["judge"])   # noqa: E731
        N = lambda k: sum(r["judge"][b][k] for r in rows for b in r["judge"])        # noqa: E731
        print(f"{arm:18s} eps {len(rows):3d} episode-bug discoveries {sum(1 for r in rows for b in CLS if r['disc'].get(b)):4d} "
              f"firings {sum(len(r['agent'].get(b) or ()) for r in rows for b in CLS):4d} other body {sum(sum(r['other_body'].values()) for r in rows)} "
              f"errors {sum(len(r['errors']) for r in rows)} placement {sum(sum(r['viol'].values()) for r in rows)} | judge pass_fired {N('pass_fired')} "
              f"maybe_fired {N('maybe_fired')} maybe_silent {N('maybe_silent')} silent {J('silent')} unexplained {J('unexplained')} late {J('late')} double {J('double')}")
    print("gate pass episodes per arm:")
    for b in CLS:
        print(f"  {b:9s} " + "  ".join(f"{arm} {sum(1 for r in c.values() if r['arm'] == arm and r['passes'].get(b))}/"
                                        f"{sum(len(r['agent'].get(b) or ()) for r in c.values() if r['arm'] == arm)}f" for arm in arms))
