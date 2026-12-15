r"""REFILL COPY (2026-12-15) of mix_nz8_eval.py. Changes, nothing else:
  * gates, oracles and the step evaluator mirror are read from the git archive export of the REFILL build commit c05b83b3c
    (D:\fps-slr\bugs-2026-12\nazi_zombies_portable\refill-2026-12-14\ufa-refill-c05b83b3c, EXPORT.json names the commit and the ufa tree id; refused if they differ), spec armed_set-refill-2026-12-14.json:
    the frozen 48 causes (unchanged, type NZE) plus the 16 NZRF causes (plugin custom_refill_2026_12_14, type NZRF);
  * IDS = the 64 ids; each cause's step predicate is evaluated by its own oracle type (NZE: custom_2026_12_08.passes on the frozen
    features; NZRF: custom_refill_2026_12_14.passes on the refill features), for the mirror, acts, silent, unexplained and exclusivity;
  * writes eval-rows-refill.json and eval-summary-refill.json/.txt (same row format) so the frozen evaluator's eval-rows.json is never
    overwritten. The catalogue check of load_armed_set is skipped for the NZRF ids only by loading with check_catalogue=False (the 48
    frozen ids carry the frozen catalogue rows unchanged; the NZRF ids cite the same row).
Original docstring follows.
mix_nz8_eval.py (EIGHT ARM check 2026-12-10, copy of mix_nz4_eval.py; reads this check's own export of the tag, made with
git archive into freeze4-8arms\ufa-freeze4, same tree id; it also records the coach rule of the action behind each first discovery).
Original: mix_nz4_eval.py <root> [--out <dir>]: evaluate every arm folder under <root> (folders named *.cut-* or *.failed* are skipped) for the
nazi_zombies_portable freeze4 mix check (2026-12-08). Gates, oracles and the step evaluator mirror are read ONLY from the git archive export of
the tag bugs-nazi_zombies_portable-freeze4 (D:\fps-slr\core-mix-2026-12-06\nazi_zombies_portable\freeze4-8arms\ufa-freeze4, EXPORT.json names the
tag, its commit and the ufa tree id; the evaluator refuses if they differ).

Per episode (the last attempt recorded in episodes.jsonl; for the bug worker's live trees, live.json and every stream):
  * attribution by the frozen rule (ufa.bugs.attribution.gate_and_fire): gate pass steps, firings, discoveries (own oracle on body self at
    or after the first own gate pass), placement violations, for all 48 causes, armed or not (on a clean or disarmed run a firing is an error).
  * THE BUG CHANNEL AT EVERY STEP. code(t+1) = the 12 bit code in the fraction of extra.score at t+1 (custom_2026_12_08.code_at).
    MIRROR: predicted(t) = OR of bit(b) over the ARMED causes b whose step predicate (oracle atoms) passes at t; code(t+1) must equal
    predicted(t) for every t < n-1 (on clean and disarmed runs nothing is armed, so every code must be 0).
    Per armed cause b, its bit j:
      acts           steps t with bit j set at t+1 and b's own predicate at t (the acts attributed to b)
      acts_off_gate  of those, steps where b's framework gate (the chain) had NOT passed at t       (must be 0)
      silent         gate passes at t < n-1 with bit j NOT set at t+1                               (must be 0)
      last_step      gate passes at t = n-1 (no t+1 telemetry can carry their code; listed apart, not acts and not silent)
    UNEXPLAINED (must be 0): a set bit j at t+1 with no armed owner of j whose GATE passed at t (fixed in the plan: only a pass on the final
    step is explained; nothing else is reclassified afterwards), and every code on a run with nothing armed.
    EXCLUSIVITY: steps where two armed owners of one bit both pass their predicate (must be 0).
    CAP: max extra.score and steps with floor(score) >= 3500 (the evaluator writes nothing there).
  * owner of the action that produced the gate step of each first discovery (core meter row t-1 = action t) and of the action before.
Writes <out>/eval-rows.json (one row per episode) and <out>/eval-summary.json/.txt (per arm totals)."""
import glob, gzip, json, math, os, re, subprocess, sys
from pathlib import Path

EXP = Path(r"D:\fps-slr\bugs-2026-12\nazi_zombies_portable\refill-2026-12-14\ufa-refill-c05b83b3c")   # REFILL COPY
TAG_COMMIT, UFA_TREE = "c05b83b3c6b0e8bf6c2717eb8c2a723e9b43057e", "2b92002560177226cc445284d267f52e0b1d01cd"   # REFILL COPY
ex = json.loads((EXP / "EXPORT.json").read_text())
assert (ex["commit"], ex["ufa_tree"]) == (TAG_COMMIT, UFA_TREE), ex
sys.path.insert(0, str(EXP))
from ufa.bugs import load_stream  # noqa: E402
from ufa.bugs.spec import load_armed_set  # noqa: E402
from ufa.bugs.attribution import gate_and_fire  # noqa: E402
from ufa.bugs.gates import evaluate_gate  # noqa: E402
import ufa  # noqa: E402
import ufa.adapters.nazi_zombies_portable.bugs.custom_2026_12_08 as C  # noqa: E402
import ufa.adapters.nazi_zombies_portable.bugs.custom_refill_2026_12_14 as RFC  # noqa: E402   REFILL COPY
assert Path(ufa.__file__).resolve().parent.parent == EXP.resolve(), ufa.__file__

SPECP = EXP / "ufa" / "adapters" / "nazi_zombies_portable" / "bugs" / "armed_set-refill-2026-12-14.json"   # REFILL COPY
SPEC = json.loads(SPECP.read_text(encoding="utf-8"))
ASET = load_armed_set(str(SPECP), check_catalogue=False)   # REFILL COPY
CAUSES = {c.id: c for c in ASET.causes}
RAW = {c["id"]: c for c in SPEC["causes"]}
IDS = list(SPEC["armed"])
assert len(IDS) == 64 and set(IDS) == set(CAUSES)   # REFILL COPY
OTYPE = {b: RAW[b]["oracle"]["type"] for b in IDS}
assert set(OTYPE.values()) == {"NZE", "NZRF"}
BIT = {b: int(RAW[b]["oracle"]["bit"]) for b in IDS}
ATOMS = {b: RAW[b]["oracle"]["atoms"] for b in IDS}


def episodes(armdir):
    """(group, ep, stream path, armed list, episode row) for the last attempt of every episode of an arm folder."""
    d = Path(armdir)
    rec = None
    for nm in ("arm.json", "live.json"):
        if (d / nm).exists():
            rec = json.loads((d / nm).read_text(encoding="utf-8"))
            break
    armed = [b for b in (rec or {}).get("armed") or [] if b in CAUSES]
    out = []
    jl = d / "episodes.jsonl"
    rows = [json.loads(x) for x in jl.read_text(encoding="utf-8").splitlines() if x.strip()] if jl.exists() else []
    for r in rows:
        sp = d / "streams" / os.path.basename(str(r.get("stream_file") or r.get("stream")).replace("\\", "/"))
        if not sp.exists():
            m = sorted(glob.glob(str(d / "streams" / f"*_g{r['group']}_e{r['episode']}.a*.jsonl.gz")))
            sp = Path(m[-1])
        out.append((int(r["group"]), int(r["episode"]), sp, armed, r))
    return out


def core_rows(armdir, sp):
    m = re.search(r"^(.*)_g(\d+)_e(\d+)\.a\d+\.jsonl\.gz$", sp.name)
    f = Path(armdir) / "core" / f"{m.group(1)}_g{m.group(2)}_e{m.group(3)}.jsonl.gz"
    return [json.loads(x) for x in gzip.open(f, "rt")] if f.exists() else None


def eval_episode(armdir, g, k, sp, armed, erow):
    s = load_stream(str(sp))
    n = len(s)
    fs = C.features(s)
    fr = RFC.features(s)   # REFILL COPY
    codes = [C.code_at(s, t) for t in range(n)]
    scores = [C._num((s.obs(t).get("extra") or {}).get("score")) for t in range(n)]
    core = core_rows(armdir, sp)
    row = {"arm": Path(armdir).name, "group": g, "ep": k, "file": sp.name, "n": n, "armed": len(armed),
           "passes": {}, "disc": {}, "fires": {}, "fires_other": {}, "viol": {}, "acts": {}, "acts_off_gate": {}, "silent": {},
           "last_step": {}, "owner_at_disc": {}, "errors": {}}
    gates = {}
    for b in IDS:
        try:
            r = gate_and_fire(CAUSES[b], s, ASET)
        except Exception as e:  # noqa: BLE001
            row["errors"][b] = f"{type(e).__name__}: {e}"
            continue
        gates[b] = set(r["passes"])
        if r["passes"]:
            row["passes"][b] = list(r["passes"])
        if r["fires"]:
            row["fires"][b] = len(r["fires"])
            oth = [f for f in r["fires"] if f not in r["discoveries"]]
            if oth:
                row["fires_other"][b] = len(oth)
        if r["discoveries"]:
            row["disc"][b] = [f.step for f in r["discoveries"]]
            gs = r["discoveries"][0].detail.get("gate_step") if isinstance(r["discoveries"][0].detail, dict) else None
            if core is not None and gs is not None:
                row["owner_at_disc"][b] = [core[gs - 1].get("ow") if 0 <= gs - 1 < len(core) else None,
                                           core[gs - 2].get("ow") if 0 <= gs - 2 < len(core) else None, gs,
                                           core[gs - 1].get("rule") if 0 <= gs - 1 < len(core) else None]
        if r["placement_violations"]:
            row["viol"][b] = len(r["placement_violations"])
    # channel at every step
    pred = [0] * n
    owners = {}
    for b in armed:
        owners.setdefault(BIT[b], []).append(b)
    ph = {b: [(RFC.passes(fr[t], ATOMS[b]) if OTYPE[b] == "NZRF" else C.passes(fs[t], ATOMS[b])) for t in range(n)] for b in armed}   # REFILL COPY
    for b in armed:
        for t in range(n):
            if ph[b][t]:
                pred[t] |= 1 << BIT[b]
    mism = [t for t in range(n - 1) if (codes[t + 1] or 0) != pred[t]]
    row["coded_steps"] = sum(1 for t in range(1, n) if codes[t])
    row["code_none_steps"] = sum(1 for t in range(1, n) if codes[t] is None)
    row["mirror_mismatch"] = len(mism)
    row["mirror_examples"] = [[t, pred[t], codes[t + 1]] for t in mism[:5]]
    unexp = []
    for t in range(n - 1):
        c = codes[t + 1] or 0
        if not c:
            continue
        for j in range(C.NBITS):
            if not (c >> j) & 1:
                continue
            ids = owners.get(j, [])
            if not any(t in gates.get(b, ()) for b in ids):
                unexp.append([t, j, ids, [b for b in ids if ph[b][t]]])
    row["unexplained"] = unexp
    excl = []
    for j, ids in owners.items():
        if len(ids) > 1:
            for t in range(n):
                hit = [b for b in ids if ph[b][t]]
                if len(hit) > 1:
                    excl.append([t, j, hit])
    row["excl_violations"] = excl
    for b in armed:
        j = BIT[b]
        acts = [t for t in range(n - 1) if ((codes[t + 1] or 0) >> j) & 1 and ph[b][t]]
        if acts:
            row["acts"][b] = len(acts)
        off = [t for t in acts if t not in gates.get(b, ())]
        if off:
            row["acts_off_gate"][b] = off
        sil = [t for t in sorted(gates.get(b, ())) if t < n - 1 and not ((codes[t + 1] or 0) >> j) & 1]
        if sil:
            row["silent"][b] = sil
        if (n - 1) in gates.get(b, ()):
            row["last_step"][b] = [n - 1]
    sv = [x for x in scores if x is not None]
    row["max_score"] = max(sv) if sv else None
    row["cap_steps"] = sum(1 for x in sv if math.floor(x) >= C.G_MAX)
    row["owner_steps"] = {}
    if core is not None:
        for c in core:
            row["owner_steps"][str(c.get("ow"))] = row["owner_steps"].get(str(c.get("ow")), 0) + 1
    for key in ("kills", "deaths", "hits", "shots", "restarts", "steps"):
        row[key] = erow.get(key)
    return row


def main():
    root = Path(sys.argv[1])
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else root
    out.mkdir(parents=True, exist_ok=True)
    rows, summ = {}, {}
    for armdir in sorted(p for p in root.iterdir() if p.is_dir() and ".cut-" not in p.name and ".failed" not in p.name
                         and ((p / "episodes.jsonl").exists())):
        S = {"episodes": 0, "armed_ids": None, "gate_steps": 0, "fires": 0, "fires_other": 0, "viol": 0, "disc_eps": 0, "acts": 0,
             "acts_off_gate": 0, "silent": 0, "last_step": 0, "unexplained": 0, "excl": 0, "mirror_mismatch": 0, "coded_steps": 0,
             "code_none_steps": 0, "max_score": 0.0, "cap_steps": 0, "errors": 0}
        for g, k, sp, armed, er in episodes(armdir):
            r = eval_episode(armdir, g, k, sp, armed, er)
            rows[f"{armdir.name}|{g}|{k}"] = r
            S["episodes"] += 1
            S["armed_ids"] = len(armed)
            S["gate_steps"] += sum(len(v) for v in r["passes"].values())
            S["fires"] += sum(r["fires"].values())
            S["fires_other"] += sum(r["fires_other"].values())
            S["viol"] += sum(r["viol"].values())
            S["disc_eps"] += len(r["disc"])
            S["acts"] += sum(r["acts"].values())
            S["acts_off_gate"] += sum(len(v) for v in r["acts_off_gate"].values())
            S["silent"] += sum(len(v) for v in r["silent"].values())
            S["last_step"] += sum(len(v) for v in r["last_step"].values())
            S["unexplained"] += len(r["unexplained"])
            S["excl"] += len(r["excl_violations"])
            S["mirror_mismatch"] += r["mirror_mismatch"]
            S["coded_steps"] += r["coded_steps"]
            S["code_none_steps"] += r["code_none_steps"]
            S["max_score"] = max(S["max_score"], r["max_score"] or 0.0)
            S["cap_steps"] += r["cap_steps"]
            S["errors"] += len(r["errors"])
        summ[armdir.name] = S
        print(armdir.name, json.dumps(S), flush=True)
    (out / "eval-rows-refill.json").write_text(json.dumps(rows, indent=0))   # REFILL COPY
    (out / "eval-summary-refill.json").write_text(json.dumps(summ, indent=1))
    with open(out / "eval-summary-refill.txt", "w") as f:
        for a, S in summ.items():
            f.write(f"{a}: {json.dumps(S)}\n")


if __name__ == "__main__":
    main()
