r"""arming_xo8.py <arm folder> (EIGHT ARM check on xo_beta freeze1, 2026-12-10). Arming proof of one arm, run by the batch after the arm:
  1. every launch row of <arm>/arming.jsonl is ok (served tree hash equal to the mode's pin before the launch, launch config game_root
     and ufa_bugs as asked, node's own command line runs tsx from the mode's build folder, no UFA_BUG* in the driver process);
  2. arm.json: tree hash after the last episode equal to the pin; launches equal arming rows;
  3. the BUG CHANNEL in every stream named by episodes.jsonl: meta ufa_bugs equal to the asked list; armed: every observation row
     carries extra.stats.ufa_marks with exactly the 30 armed keys; disarmed and clean: no row carries ufa_marks at all.
Writes <arm>/arming-check.json; exit 0 only when every check holds."""
import gzip, json, sys
from pathlib import Path

d = Path(sys.argv[1])
rec = json.loads((d / "arm.json").read_text(encoding="utf-8"))
rows = [json.loads(x) for x in (d / "arming.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
eps = [json.loads(x) for x in (d / "episodes.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] if (d / "episodes.jsonl").exists() else []
armed = list(rec.get("armed") or [])
probs = []
if not rows or not all(r.get("ok") for r in rows):
    probs.append("an arming row is not ok")
if len(rows) != len(rec.get("launches") or []):
    probs.append(f"arming rows {len(rows)} != launches {len(rec.get('launches') or [])}")
for r in rows:
    if (r.get("tree_sha256_before") or {}).get("sha256") != rec["want_tree_sha256"]:
        probs.append("tree before a launch differs from the pin")
if (rec.get("tree_sha256_after") or {}).get("sha256") != rec["want_tree_sha256"]:
    probs.append("tree after the run differs from the pin")
nrows = nmarks = 0
for e in eps:
    p = Path(e["stream_file"])
    meta = None
    with gzip.open(p, "rt", encoding="utf-8") as f:
        for ln in f:
            if not ln.strip():
                continue
            o = json.loads(ln)
            if "meta" in o and "obs" not in o:
                meta = o["meta"]
                continue
            nrows += 1
            m = ((o["obs"].get("extra") or {}).get("stats") or {}).get("ufa_marks")
            if armed:
                if not isinstance(m, dict) or set(m) != set(armed):
                    probs.append(f"{p.name} row {o.get('i')}: ufa_marks keys wrong")
                else:
                    nmarks += 1
            elif m is not None:
                nmarks += 1
                probs.append(f"{p.name} row {o.get('i')}: ufa_marks present on a {rec['mode']} run")
    if meta is None or list(meta.get("ufa_bugs") or []) != armed:
        probs.append(f"{p.name}: meta ufa_bugs differs from the asked list")
res = {"arm": rec["arm"], "mode": rec["mode"], "launches": len(rows), "episodes": len(eps), "obs_rows": nrows,
       "rows_with_ufa_marks": nmarks, "armed_n": len(armed), "coach_class": rec.get("coach_class"),
       "arm_class": rec.get("arm_class"), "problems": probs[:50], "n_problems": len(probs), "ok": not probs}
(d / "arming-check.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k != "problems"}))
sys.exit(0 if not probs else 1)
