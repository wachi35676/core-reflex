r"""arming_bn.py <arm folder>: after an arm of the blue_nebula mix check, every launch of the arm (arm.json launches, crash relaunches
included) must have exactly one arming row in arming.jsonl (written by mix_bn_run.py before the launch plays), and every row must be ok
(served binary hash, sha256 of /proc exe, UFA_BUGS in the game's environment); writes <arm>/arming.json and exits non zero on any failure."""
import json
import sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(x) for x in (d / "arming.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
arm = json.loads((d / "arm.json").read_text(encoding="utf-8"))
launches = arm.get("launches") or []
bad = [r for r in rows if not r.get("ok")]
res = {"arm": d.name, "launches": len(launches), "arming_rows": len(rows), "not_ok": len(bad),
       "modes": sorted({r["mode"] for r in rows}), "env": sorted({r["ufa_bugs_env"][:40] for r in rows}),
       "exe": sorted({r["exe"] for r in rows}), "sha": sorted({r["binary_sha256"] for r in rows})}
res["ok"] = bool(rows) and not bad and len(rows) == len(launches)
(d / "arming.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res))
sys.exit(0 if res["ok"] else 1)
