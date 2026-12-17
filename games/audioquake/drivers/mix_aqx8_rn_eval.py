# REFILL COPY (refill audioquake 2026-12-14, brief BRIEF-NEWCAUSES-2026-12-14.md) of mix_aqx8_eval.py (sha256 ac65a8dd). Changes, each an exact
# substitution in refill/audioquake/make_rn_eval.py: (1) bug worktree D:\wt\bugs-audioquake-refill, its ufa folder must equal the refill
# spec's build record commit d2f5e511 with no untracked file under it (in place of the frozen tag check); (2) spec
# ufa/adapters/audioquake/bugs/armed_set-refill-2026-12-14.json from that commit, 31 causes (R 14, P 8, RP 9: the frozen 24 unchanged plus
# AQ8-RF-R01..R06, AQ8-RF-RP01); (3) the plugin module is custom_refill_2026_12_14 (the frozen module's tracker with three added features,
# its channel simulation over all 31 causes, slots 25..31); (4) it writes eval-rows-refill.json and decode-refill.json, never the frozen
# evaluator's eval-rows.json. The row format, the attribution rule (ufa.bugs.attribution.gate_and_fire) and every other line are unchanged.
r"""EIGHT ARM check on audioquake freeze1 (task MIX-CHECK-8ARMS-2026-12-10): the evaluator of this check (new file, prefix aqx8; the
structure of the librequake eight arm mix_lq8a_eval.py, 6ff229a, with this set's own channel reading).

Frozen set: tag bugs-audioquake-freeze1 (5b90e6c57) of D:\wt\bugs-audioquake, spec ufa/adapters/audioquake/bugs/armed_set-2026-12-08.json,
24 armed (R 8, P 8, RP 8); the bug worktree's ufa folder must equal the tag with no untracked file under it (checked); the spec is loaded
with the catalogue check ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog, no fallback: a refusal stops the script).

Per cause and episode the row keeps (frozen rule ufa.bugs.attribution.gate_and_fire, gate AQ8, oracle AQ8_CHAN): passes (first gate pass
of each life), agent (agent firing steps), disc (own oracle on body self at or after the first own gate pass), other_body, viol, fires_all.

THE EVERY STEP DECODE of the bug channel extra.ufa_chan (the agent edict's flags >> 13: slot = bits 0..4, the cause's guard bit + 1, 0 none;
step field = bits 5..10, t mod 64): at every step t >= 1 the recorded value is decoded and compared with the channel the plugin's own
simulation predicts for the leg's armed list (custom_2026_12_08.mirror: the QuakeC FIFO, at most one cause popped per step, printed at
t + 1). Counted per arm and per cause: RAW ACTS (steps whose recorded slot names the cause), ON PASS (the act's step field names the step
of that cause's own gate pass), NEXT (the act's step field is a later step than the gate pass, because the FIFO held it), OFF GATE (a
recorded slot the simulation does not predict), SILENT (a predicted slot not recorded), ALIGN (step field faults), MISSING (no channel
value), UNMAPPED (a slot 25..31). END PENDING = first gate passes of an armed cause whose act would print after the last recorded step
(a pass on the last step, or one still queued at the end): not silent, they have no step to print on. UNEXPLAINED = off gate + silent +
align + missing + unmapped + other body firings + placement violations + (oracle firing steps not equal to raw act steps); must be 0
armed. On clean and disarmed every recorded slot must be 0 and every oracle firing 0.

Per step, for the play readers: owner and rule (core rows), weapon, ammo [shells, nails, rockets, cells] (extra.ammo), hp, alive, pos,
and the step's events (kill by self, death, damage_taken by an opponent, hit by self, pickup, weapon_fired, respawn); per episode the
archive runner's episode fields (kills, deaths, hits, shots, harness counters, dead record).

  mix_aqx8_eval.py <root> [--out <dir>] [arm ...]   writes <out or root>/eval-rows.json and decode.json
"""
import glob, gzip, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

BWT = r"D:\wt\bugs-audioquake-refill"   # REFILL COPY
TAG = "d2f5e51175d33ab64d341631e1c284e2bcf49cef"   # REFILL COPY: the refill build record commit
TAG_COMMIT = "d2f5e51175d33ab64d341631e1c284e2bcf49cef"
SPEC_REL = "ufa/adapters/audioquake/bugs/armed_set-refill-2026-12-14.json"   # REFILL COPY
NOWIN = 0x08000000
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"], creationflags=NOWIN).returncode != 0:
    raise SystemExit("refused: the refill worktree's ufa folder differs from the refill build record commit")   # REFILL COPY
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True,
                  creationflags=NOWIN).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
assert subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True,
                      creationflags=NOWIN).stdout.strip() == TAG_COMMIT
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                                 # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
from ufa.adapters.audioquake.bugs import custom_refill_2026_12_14 as C   # noqa: E402  REFILL COPY
import ufa                                                               # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__

SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
SP = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True, creationflags=NOWIN).stdout)
CLS = {c["id"]: c["class"] for c in SP["causes"]}
assert list(CLS) == SP["armed"] and len(CLS) == 31 and Counter(CLS.values()) == Counter({"R": 14, "P": 8, "RP": 9})   # REFILL COPY
assert [cid for cid, *_r in C.SPEC] == list(CLS)                       # plugin order = spec order = guard bit order
assert all(int(SP["launch"]["config"]["bugs_bits"][b]) == C.BIT[b] for b in CLS)
SLOT = {C.BIT[b] + 1: b for b in CLS}
EVK = ("kill", "death", "damage_taken", "hit", "pickup", "weapon_fired", "respawn")


def armed_of(arm_dir):
    """the leg's armed list from the run driver's own record (mix_run.json bugs: list armed, [] disarmed, None clean) or a recorded
    root's live.json (the bug job's L8 folders)."""
    mj, lj = arm_dir / "mix_run.json", arm_dir / "live.json"
    if mj.exists():
        b = json.loads(mj.read_text(encoding="utf-8")).get("bugs")
        return list(b) if b else []
    if lj.exists():
        return list(json.loads(lj.read_text(encoding="utf-8")).get("armed") or [])
    if (arm_dir / "run_f3.json").exists():
        return list((json.loads((arm_dir / "run_f3.json").read_text(encoding="utf-8")).get("bugs_block") or {}).get("bugs") or [])
    return []


def decode_ep(obs, armed):
    """the every step decode against the simulation: per cause raw act steps, on pass, next, plus totals and end pending"""
    m = C.mirror(obs, armed=armed) if armed else None
    first = {}                                                         # cause -> list of first pass steps (per life) of armed causes
    tr = C.Tracker()
    order = []
    for t, o in enumerate(obs):
        for cid in tr.step(o):
            first.setdefault(cid, []).append(t)
            order.append((t, cid))
    raw = {}
    tot = Counter()
    for t in range(1, len(obs)):
        v = (obs[t].get("extra") or {}).get("ufa_chan")
        if v is None:
            tot["missing_raw"] += 1
            continue
        s, mstep = C.decode(v)
        if s:
            if s not in SLOT:
                tot["unmapped"] += 1
                continue
            raw.setdefault(SLOT[s], []).append((t, mstep))
    per = {}
    exp = C.channel_codes(obs, armed) if armed else [0] * len(obs)
    for b in CLS:
        acts = raw.get(b, [])
        onp = nxt = 0
        for t, ms in acts:
            src = t - 1                                               # printed at t, written at the evaluation of step t - 1
            if src in (first.get(b) or []):
                onp += 1
            else:
                nxt += 1
        printed = sum(1 for t in range(1, len(exp)) if exp[t] is not None and (int(exp[t]) & 31) == C.BIT[b] + 1)
        npass = len(first.get(b) or []) if (armed and b in armed) else 0
        per[b] = {"acts": [t for t, _ in acts], "on_pass": onp, "next": nxt, "first_passes": first.get(b) or [],
                  "end_pending": max(0, npass - printed) if armed and b in armed else 0}
    res = {"per": per, "unmapped": tot["unmapped"], "missing": tot["missing_raw"],
           "off_gate": m["off_gate"] if m else sum(len(raw.get(b, [])) for b in CLS),
           "silent": m["silent"] if m else 0, "align": m["align_bad"] if m else 0, "diffs": (m or {}).get("diffs", [])}
    return res


def per_step(arm_dir, g, e, s, stream_file):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                               # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon, ammo, hp, alive, pos, ev = [], [], [], [], [], []
    for t in range(len(s)):
        o = s.obs(t)
        sf = o.get("self") or {}
        weapon.append(sf.get("weapon"))
        ammo.append((o.get("extra") or {}).get("ammo"))
        hp.append(sf.get("hp"))
        alive.append(sf.get("alive"))
        p = sf.get("pos") or [None, None, None]
        pos.append([round(x, 1) if isinstance(x, (int, float)) else None for x in p[:3]])
        es = Counter()
        for x in o.get("events") or []:
            ty = x.get("type")
            if ty in ("kill", "hit", "weapon_fired") and x.get("source") not in ("self", None):
                continue
            if ty == "damage_taken" and x.get("detail") != "opponent":
                es["self_damage"] += 1
                continue
            if ty in EVK:
                es[ty] += 1
        ev.append(dict(es))
    acts = arm_dir / "actions" / os.path.basename(stream_file).replace(".jsonl.gz", ".jsonl")
    nw, fire = {}, {}
    if acts.exists():
        for l in open(acts, encoding="utf-8"):
            d = json.loads(l)
            if "applied" in d:
                ap = d["applied"] or {}
                nw[d["i"]] = int(bool(ap.get("next_weapon")))
                fire[d["i"]] = int(bool(ap.get("fire")))
    press = [nw.get(t, 0) for t in range(len(s))]
    firep = [fire.get(t, 0) for t in range(len(s))]
    return dict(owner=owner, rule=rule, weapon=weapon, ammo=ammo, hp=hp, alive=alive, pos=pos, ev=ev, press=press, firep=firep)


def score(root, arms_sel=None, outp=None):
    root = Path(root)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name
                              and ".failed" not in p.name)
    if not os.path.exists(CAT):
        raise SystemExit(f"refused: catalogue {CAT} missing (the check stays ON)")
    aset = load_armed_set(SPEC, catalogue=CAT)
    causes = [aset.cause(b) for b in CLS]
    outp = Path(outp) if outp else root
    outp.mkdir(parents=True, exist_ok=True)
    fp = outp / "eval-rows-refill.json"   # REFILL COPY
    cache = json.loads(fp.read_text()) if fp.exists() else {}
    for arm in arms:
        ad = root / arm
        armed = armed_of(ad)
        eps = {(int(r["group"]), int(r["episode"])): r for r in map(json.loads, [x for x in open(ad / "episodes.jsonl") if x.strip()])}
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
                continue
            seen += 1
            if key in cache:
                continue
            s = load_stream(f)
            obs = [s.obs(t) for t in range(len(s))]
            row = {"passes": {}, "agent": {}, "disc": {}, "other_body": {}, "viol": {}, "errors": {}, "fires_all": {}}
            for c in causes:
                try:
                    r = gate_and_fire(c, s, aset)
                except Exception as ex:                               # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                row["passes"][c.id] = list(r["passes"])
                row["agent"][c.id] = [fi.step for fi in r["fires"] if fi.body == AGENT]
                row["disc"][c.id] = [fi.step for fi in r["discoveries"]]
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = [fi.step for fi in r["fires"]]
                row["viol"][c.id] = len(r["placement_violations"])
            row["decode"] = decode_ep(obs, armed)
            row["armed_n"] = len(armed)
            row.update(per_step(ad, g, e, s, f))
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], kills=ep.get("kills"), deaths=ep.get("deaths"),
                       hits=ep.get("hits"), shots=ep.get("shots"), steps=ep.get("steps"), harness=ep.get("harness"), dead=ep.get("dead"),
                       owner_steps=ep.get("owner_steps"), stream=os.path.basename(f), stream_sha256=ep.get("stream_sha256"))
            cache[key] = row
        assert seen == len(eps), (arm, seen, len(eps))
    fp.write_text(json.dumps(cache, default=str))
    summarize(cache, outp / "decode-refill.json")   # REFILL COPY
    return cache


def summarize(cache, path):
    tot, per_bug, bad = {}, {b: Counter() for b in CLS}, []
    for key, r in cache.items():
        A = tot.setdefault(r["arm"], Counter())
        A["episodes"] += 1
        A["armed_episodes"] += bool(r["armed_n"])
        d = r["decode"]
        for k_ in ("off_gate", "silent", "align", "missing", "unmapped"):
            A[k_] += d[k_]
        if d["off_gate"] or d["silent"] or d["align"] or d["missing"] or d["unmapped"]:
            bad.append([key, {k_: d[k_] for k_ in ("off_gate", "silent", "align", "missing", "unmapped")}, d["diffs"][:5]])
        for b in CLS:
            pb, c = d["per"][b], per_bug[b]
            orc = sorted(r["fires_all"].get(b) or [])
            diff = len(set(orc) ^ set(pb["acts"]))
            for k_, v in (("raw_acts", len(pb["acts"])), ("on_pass", pb["on_pass"]), ("next", pb["next"]), ("end_pending", pb["end_pending"]),
                          ("oracle_firings", len(orc)), ("rawdiff", diff), ("gate_pass_steps", len(r["passes"].get(b) or [])),
                          ("other_body", r["other_body"].get(b, 0)), ("placement", r["viol"].get(b, 0)), ("errors", int(b in r["errors"]))):
                c[k_] += v
                A[k_] += v
            if diff:
                bad.append([key, b, "RAWDIFF", pb["acts"], orc])
    for A in list(tot.values()):
        A["UNEXPLAINED"] = sum(A[k] for k in ("off_gate", "silent", "align", "missing", "unmapped", "other_body", "placement", "rawdiff", "errors"))
    for b, c in per_bug.items():
        c["UNEXPLAINED"] = c["rawdiff"] + c["other_body"] + c["placement"] + c["errors"]
    out = {"per_arm": {a: dict(v) for a, v in sorted(tot.items())}, "per_bug": {b: dict(v) for b, v in per_bug.items()}, "bad": bad}
    Path(path).write_text(json.dumps(out, indent=1, default=str))
    for a, v in sorted(tot.items()):
        print(f"DECODE {a:18s} eps {v['episodes']:3d} (armed {v['armed_episodes']}) raw acts {v['raw_acts']:4d} on pass {v['on_pass']:4d} "
              f"next {v['next']:3d} oracle firings {v['oracle_firings']:4d} gate pass steps {v['gate_pass_steps']:4d} end pending "
              f"{v['end_pending']} | off gate {v['off_gate']} silent {v['silent']} align {v['align']} missing {v['missing']} unmapped "
              f"{v['unmapped']} other body {v['other_body']} placement {v['placement']} rawdiff {v['rawdiff']} errors {v['errors']} | "
              f"UNEXPLAINED {v['UNEXPLAINED']}")
    print("DECODE bad items", len(bad), bad[:6])
    return out


if __name__ == "__main__":
    av = sys.argv[1:]
    outp = None
    if "--out" in av:
        outp = av[av.index("--out") + 1]
        del av[av.index("--out"):av.index("--out") + 2]
    root, sel = av[0], av[1:] or None
    c = score(root, sel, outp)
    for arm in sorted({r["arm"] for r in c.values()}):
        rows = [r for r in c.values() if r["arm"] == arm]
        print(f"{arm:18s} eps {len(rows):3d} episode-bug discoveries {sum(1 for r in rows for b in CLS if r['disc'].get(b)):4d} "
              f"agent firings {sum(len(r['agent'].get(b) or ()) for r in rows for b in CLS):4d} gate pass episodes "
              f"{sum(1 for r in rows for b in CLS if r['passes'].get(b)):4d}")
