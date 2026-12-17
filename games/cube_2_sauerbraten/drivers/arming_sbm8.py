r"""arming_sbm8.py <arm folder> (EIGHT ARM check, cube_2_sauerbraten freeze1, 2026-12-13; port of arming_cum8.py): the after run summary of
the per launch and per reset arming proof. <arm>/arming.jsonl holds, per launch, a "launch" row (served binary hashed before launch,
/proc/<pid>/exe hash and path, cwd, UFA_BUGS of /proc/<pid>/environ), and per reset, a "reset" row (same process exe path and UFA_BUGS env,
with reset seed). Pass conditions: every launch and reset row ok; at least as many launches as arm.json recorded; every episode seed of
episodes.jsonl has at least one ok reset row. Exit 0 and <arm>/arming.json {"ok": true} only if all hold."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
launches_rows = [r for r in rows if r.get("kind") == "launch"]
reset_rows = [r for r in rows if r.get("kind") == "reset"]
arm = json.loads((d / "arm.json").read_text(encoding="utf-8")) if (d / "arm.json").exists() else {}
launches = len(arm.get("launches", [])) if arm else None
eps = [json.loads(l) for l in open(d / "episodes.jsonl", encoding="utf-8") if l.strip()] if (d / "episodes.jsonl").exists() else []
ep_seeds = sorted({int(e["seed"]) for e in eps})
reset_ok_seeds = {r.get("seed") for r in reset_rows if r.get("ok")}
missing_eps = [s for s in ep_seeds if s not in reset_ok_seeds]
problems = []
if not launches_rows:
    problems.append("no launch row")
problems += [f"launch {r.get('launch')} not ok" for r in launches_rows if not r.get("ok")]
problems += [f"reset {r.get('reset')} not ok" for r in reset_rows if not r.get("ok")]
if missing_eps:
    problems.append(f"episode seeds with no ok reset: {missing_eps}")
if launches is None or len(launches_rows) < launches:
    problems.append(f"launch rows {len(launches_rows)} < arm.json launches {launches}")
allok = not problems
summary = {"ok": allok, "launches": len(launches_rows), "resets": len(reset_rows), "episodes": len(eps),
           "launches_run_py": launches, "problems": problems,
           "modes": sorted({r.get("mode") for r in rows}),
           "exe": sorted({(r.get("exe_sha256") or "")[:8] for r in launches_rows}),
           "ufa_bugs_env_n": sorted({str(r.get("ufa_bugs_env_n")) + ("" if r.get("ufa_bugs_env") is not None else " (absent)") for r in launches_rows}),
           "binary": sorted({str(r.get("binary") or "") for r in launches_rows})}
(d / "arming.json").write_text(json.dumps({**summary, "rows": rows}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", json.dumps(summary))
sys.exit(0 if allok else 1)
