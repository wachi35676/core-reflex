r"""arming_ll.py <arm folder>: after an arm of the last_line mix check, every launch (arm.json launches, crash relaunches included) must have
exactly one arming row in arming.jsonl (written by mix_ll_run.py before the launch plays), and every row must be ok (bundle hash, the
bundle named on the node command line, UFA_BUGS handed to the node process); writes <arm>/arming.json, exits non zero on any failure."""
import json
import sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(x) for x in (d / "arming.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
arm = json.loads((d / "arm.json").read_text(encoding="utf-8"))
launches = arm.get("launches") or []
bad = [r for r in rows if not r.get("ok")]
res = {"arm": d.name, "launches": len(launches), "arming_rows": len(rows), "not_ok": len(bad),
       "modes": sorted({r["mode"] for r in rows}), "env": sorted({str(r["ufa_bugs_env"])[:40] for r in rows}),
       "bundles": sorted({r["argv"][1] for r in rows if len(r.get("argv") or []) > 1}), "sha": sorted({r["bundle_sha256"] for r in rows}),
       "node_pids": [[r["node_pid"], r["node_created"]] for r in rows]}
res["ok"] = bool(rows) and not bad and len(rows) == len(launches)
(d / "arming.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res))
sys.exit(0 if res["ok"] else 1)
