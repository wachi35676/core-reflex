r"""arming_aqx8.py <arm folder> (EIGHT ARM check on audioquake freeze1): the post run half of the per launch arming proof (port of the
librequake eight arm arming_lq8a.py). For every row of <arm>/arming.jsonl (one per launch, written by mix_aqx8_run.py at launch) the
launch's own server log must hold the engine's own printout of the guard cvar ('"ufa_bugs" is "V"', printed by the bare "C ufa_bugs" sent
after the launch reset) and V must equal the row's mask_wanted (16777215 armed, 0 disarmed). Clean sets no ufa_bugs cvar: the printout must
be absent or 0 (any other value fails). The row's own launch checks (command line data dir, qwprogs hash) must be ok, and the number of rows
must equal the number of launches run.py recorded in <arm>/arm.json. Exit 0 and <arm>/arming.json {"ok": true} only if every launch passes."""
import json, re, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
res = []
for r in rows:
    p = Path(r["server_log"])
    txt = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    vals = [int(float(v)) for v in re.findall(r'"ufa_bugs" is "([-0-9.]+)"', txt)]
    if r["mask_wanted"] is None:
        ok = bool(r["ok"] and all(v == 0 for v in vals))
    else:
        ok = bool(r["ok"] and vals and all(v == r["mask_wanted"] for v in vals))
    res.append({"server_log": r["server_log"], "read_back": vals, "want": r["mask_wanted"], "launch_ok": r["ok"], "ok": ok})
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
allok = bool(res) and all(x["ok"] for x in res) and arm_launches == len(res)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(res), "launches_run_py": arm_launches, "launches": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", [x["read_back"] for x in res], "rows", len(res), "run.py launches", arm_launches)
sys.exit(0 if allok else 1)
