r"""REFILL COPY (xo_beta, 2026-12-15) of mix_xo8_eval.py. Changes, nothing else:
  (1) the frozen 30 are read exactly as before (the export of tag bugs-xo_beta-freeze1); the 28 XO2-RF causes are read from the
      refill worktree D:\wt\bugs-xo_beta-refill at the refill commit 1a46c47cf70045370982359d47c5dfc6555ae887 (ufa equal to it and no untracked file, asserted):
      ufa/adapters/xo_beta/bugs/xorf_eval.py (run_stream, the Python reference of the refill core) and xorf_causes.py (PREDS);
      the module sha256s are recorded;
  (2) gate passes per row = the frozen run_stream ids then the refill run_stream ids; the mark rise rule, the oracle and every
      fault check unchanged, over the 58 armed ids (the meta list must equal the frozen 30 + the 28 new, or be empty);
  (3) per row also "viol" (per armed cause: acts off gate + silent gate passes, the field refill_confirm reads);
  (4) outputs eval-rows-refill.json and eval-summary-refill.json (the frozen eval-rows.json / eval-summary.json are never written).
Original docstring follows.

mix_xo8_eval.py <mode root> [--export DIR] (EIGHT ARM check on xo_beta freeze1, 2026-12-10). Reads the bug channel at EVERY step.

Gates and the decoder are read ONLY from this check's own git archive export of tag bugs-xo_beta-freeze1
(D:\fps-slr\core-mix-2026-12-06\xo_beta\freeze1-8arms\export, EXPORT.json): bugs-work/more/xo2_eval.py (run_stream, the line by line
Python port of the JS step evaluator), bugs-work/more/xo2_causes.py (PREDS) and the spec. The rules are the bug job's check_live.py and
table_groups.py, unchanged:
  gate pass at row i   the cause's Python predicate holds on observation row i (row 0 is the reset observation)
  mark rise at row i   extra.stats.ufa_marks[id] at row i is above its value at row i-1 and row i is not a Match start (round_start)
  DISCOVERY            the oracle XO2_MARK: a mark rise (same row as the gate: the evaluator runs at the end of the control step and the
                       reply carries the count; there is no t+1 lag on this game). Every XO2 gate is on the agent's own body.
  ACT OFF GATE         a rise where the gate is false (must be 0); SILENT GATE PASS: a gate pass with no rise (must be 0); also a count
                       that rises by more than 1, a count above 0 at a Match start, a row with wrong mark keys (each must be 0);
                       UNEXPLAINED = acts off gate + silent + those faults.
For every episode (armed, disarmed or clean): gate passes of all 30 (gate reach on the clean build), rows carrying ufa_marks (must be 0
off the armed build). Owner and coach rule at each first discovery: the arm's CoreMeter row of the step whose applied action led to the
observation (core row i-1 for observation row i; alignment checked by the fire flag against the action file).
Writes <mode root>/eval-rows.json (one row per episode) and eval-summary.json (per arm and per bug)."""
import collections, gzip, json, sys
from pathlib import Path

EXP = Path(r"D:\fps-slr\core-mix-2026-12-06\xo_beta\freeze1-8arms\export")
args = sys.argv[1:]
if "--export" in args:
    EXP = Path(args[args.index("--export") + 1]); del args[args.index("--export"):args.index("--export") + 2]
SUPERSET = "--allow-superset" in args          # evaluator cross proof on the bug job's set test L (33 armed) only
args = [x for x in args if x != "--allow-superset"]
root = Path(args[0])
EXPJ = json.loads((EXP / "EXPORT.json").read_text())
assert EXPJ["tag"] == "bugs-xo_beta-freeze1" and EXPJ["commit"] == "0190d16f6d77bc5a968af06f8453183ea50caab5", EXPJ
sys.path.insert(0, str(EXP / "bugs-work" / "more"))
import xo2_eval, xo2_causes  # noqa: E402
assert Path(xo2_eval.__file__).resolve().parent == (EXP / "bugs-work" / "more").resolve()
SPEC = json.loads((EXP / "ufa" / "adapters" / "xo_beta" / "bugs" / "armed_set-2026-12-08-more.json").read_text(encoding="utf-8"))
ARMED = [b for k in ("R", "P", "RP") for b in SPEC["armed"][k]]
assert len(ARMED) == 30
PREDS = [(cid, fn) for cid, fn in xo2_causes.PREDS if cid in ARMED]
assert len(PREDS) == 30
import hashlib, subprocess  # noqa: E401,E402  REFILL
RWT = Path(r"D:\wt\bugs-xo_beta-refill")
RC = "1a46c47cf70045370982359d47c5dfc6555ae887"
NEW = ['XO2-RF-R01', 'XO2-RF-R02', 'XO2-RF-R03', 'XO2-RF-R04', 'XO2-RF-R05', 'XO2-RF-R06', 'XO2-RF-R07', 'XO2-RF-R08', 'XO2-RF-R09', 'XO2-RF-R10', 'XO2-RF-R11', 'XO2-RF-R12', 'XO2-RF-R13', 'XO2-RF-R14', 'XO2-RF-R15', 'XO2-RF-P01', 'XO2-RF-P02', 'XO2-RF-P03', 'XO2-RF-P04', 'XO2-RF-P05', 'XO2-RF-P06', 'XO2-RF-P07', 'XO2-RF-P08', 'XO2-RF-P09', 'XO2-RF-P10', 'XO2-RF-P11', 'XO2-RF-P12', 'XO2-RF-P13']
_d = subprocess.run(["git", "-C", str(RWT), "diff", "--name-only", RC, "--", "ufa"], capture_output=True, text=True, check=True).stdout.split()
_u = subprocess.run(["git", "-C", str(RWT), "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True, check=True).stdout.split()
assert not _d and not _u, ("refill worktree differs from the refill commit", _d, _u)
sys.path.insert(0, str(RWT / "ufa" / "adapters" / "xo_beta" / "bugs"))
import xorf_eval, xorf_causes  # noqa: E402
assert Path(xorf_eval.__file__).resolve().parent == (RWT / "ufa" / "adapters" / "xo_beta" / "bugs").resolve()
assert xorf_causes.IDS == NEW
RF_SHA = {f: hashlib.sha256((RWT / "ufa" / "adapters" / "xo_beta" / "bugs" / f).read_bytes()).hexdigest() for f in ("xorf_eval.py", "xorf_causes.py")}
RF_PREDS = list(xorf_causes.PREDS)
ARMED_ALL = ARMED + NEW


def load(p):
    meta, rows = {}, []
    with gzip.open(p, "rt", encoding="utf-8") as f:
        for ln in f:
            if not ln.strip():
                continue
            d = json.loads(ln)
            if "meta" in d and "obs" not in d:
                meta = d["meta"]
            else:
                rows.append(d)
    return meta, rows


def marks(row):
    m = ((row["obs"].get("extra") or {}).get("stats") or {}).get("ufa_marks")
    return m if isinstance(m, dict) else None


def is_reset(row):
    return any(e.get("type") == "round_start" for e in row["obs"].get("events") or [])


out, summ = {}, collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for ad in sorted(p for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists()):
    if ".cut" in ad.name or ".failed" in ad.name:
        continue
    arm = ad.name
    for ln in (ad / "episodes.jsonl").read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        e = json.loads(ln)
        g, k = e["group"], e["episode"]
        meta, rows = load(Path(e["stream_file"]))
        armed_meta = list(meta.get("ufa_bugs") or [])
        assert not armed_meta or set(armed_meta) == set(ARMED_ALL), armed_meta   # REFILL
        armed = [b for b in ARMED_ALL if b in armed_meta]   # REFILL
        g0 = xo2_eval.run_stream(rows, PREDS)
        g1 = xorf_eval.run_stream(rows, RF_PREDS)   # REFILL
        assert len(g0) == len(rows) == len(g1)
        gates = [(i, list(a[1]) + list(b[1])) for i, (a, b) in enumerate(zip(g0, g1))]
        core = [json.loads(x) for x in gzip.open(ad / "core" / f"{arm}_g{g}_e{k}.jsonl.gz", "rt", encoding="utf-8") if x.strip()]
        acts = [json.loads(x) for x in open(Path(str(e["stream_file"]).replace("\\streams\\", "\\actions\\").replace("/streams/", "/actions/")[:-3]),
                                              encoding="utf-8") if x.strip()]
        applied = {a["i"]: a["applied"] for a in acts if "applied" in a}
        align_bad = sum(1 for j, c in enumerate(core) if "f" in c and applied.get(j + 1) is not None and applied[j + 1].get("fire") != c["f"])  # applied None: a restart step
        passes, disc = collections.defaultdict(list), collections.defaultdict(list)
        cnt = collections.defaultdict(collections.Counter)
        faults = []
        mrows = 0
        prev = None
        for i, row in enumerate(rows):
            g_ids = set(gates[i][1])
            for b in g_ids:
                passes[b].append(i)
            m = marks(row)
            if m is not None:
                mrows += 1
            if not armed:
                continue
            if m is None or set(m) != set(armed_meta):
                faults.append(f"row {i}: mark keys {None if m is None else sorted(m)}")
                prev = None
                continue
            rst = is_reset(row)
            for b in armed:
                if rst and m.get(b, 0) != 0:
                    faults.append(f"row {i}: {b} count {m.get(b)} at a Match start")
                rise = (not rst) and prev is not None and m.get(b, 0) > prev.get(b, 0)
                if rise and m.get(b, 0) - prev.get(b, 0) != 1:
                    faults.append(f"row {i}: {b} rose by {m.get(b, 0) - prev.get(b, 0)}")
                c = cnt[b]
                c["gate"] += b in g_ids
                c["mark"] += rise
                c["off_gate"] += rise and b not in g_ids
                c["silent"] += (b in g_ids) and not rise
                if rise:
                    disc[b].append(i)
            prev = m
        owner = {}
        for b, st in disc.items():
            i = min(st)
            c = core[i - 1] if 1 <= i <= len(core) else {}
            owner[b] = {"step": i, "ow": c.get("ow"), "rule": c.get("rule")}
        row = {"arm": arm, "mode": "armed" if armed else "other", "group": g, "ep": k, "steps": len(rows) - 1,
               "core_rows": len(core), "align_bad": align_bad, "marks_rows": mrows, "armed_n": len(armed),
               "passes": dict(passes), "disc": dict(disc), "counts": {b: dict(v) for b, v in cnt.items()}, "faults": faults[:20],
               "n_faults": len(faults), "owner_disc": owner, "stream": e["stream_file"],
               "viol": {b: cnt[b]["off_gate"] + cnt[b]["silent"] for b in armed}}   # REFILL
        out[f"{arm}|{g}|{k}"] = row
        S = summ[arm]
        S["_"]["episodes"] += 1
        S["_"]["marks_rows"] += mrows
        S["_"]["faults"] += len(faults)
        S["_"]["align_bad"] += align_bad
        for b in ARMED_ALL:
            S[b]["gate_steps"] += len(passes.get(b, []))
            S[b]["gate_eps"] += bool(passes.get(b))
            if armed:
                for kk in ("mark", "off_gate", "silent"):
                    S[b][kk] += cnt[b][kk]
                S[b]["disc_eps"] += bool(disc.get(b))
(root / "eval-rows-refill.json").write_text(json.dumps(out), encoding="utf-8")
res = {}
for arm, S in sorted(summ.items()):
    tot = {k: sum(S[b][k] for b in ARMED_ALL) for k in ("gate_steps", "mark", "off_gate", "silent")}
    res[arm] = {"episodes": S["_"]["episodes"], "marks_rows": S["_"]["marks_rows"], "faults": S["_"]["faults"],
                "align_bad": S["_"]["align_bad"], "totals": tot, "unexplained": tot["off_gate"] + tot["silent"] + S["_"]["faults"],
                "per_bug": {b: dict(S[b]) for b in ARMED_ALL}}
    print(f"{arm:20s} eps {res[arm]['episodes']:3d} gate steps {tot['gate_steps']:6d} mark steps {tot['mark']:6d} off gate {tot['off_gate']} "
          f"silent {tot['silent']} faults {S['_']['faults']} unexplained {res[arm]['unexplained']} rows with ufa_marks {S['_']['marks_rows']} "
          f"core align bad {S['_']['align_bad']}")
(root / "eval-summary-refill.json").write_text(json.dumps({"export": EXPJ, "refill_commit": RC, "refill_module_sha256": RF_SHA, "arms": res}, indent=1), encoding="utf-8")
