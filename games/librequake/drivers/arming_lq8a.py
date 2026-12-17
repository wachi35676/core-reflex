r"""arming_lq8a.py <arm folder> (EIGHT ARM check on librequake freeze3): copy of the seven arm check's arming_lq.py (the post run half of
the per launch arming proof) plus: the number of arming rows must equal the number of launches run.py recorded in <arm>/arm.json. For every
row of <arm>/arming.jsonl (one per launch, written by mix_lq8a_run.py at launch) the launch's own server log, flushed when the engine
exited, must hold the engine's own printout of the four guard cvars ("scratchN" is "V", printed by a bare "C scratchN" sent after the
masks) and the four values must equal the row's want_read_back (16239 0 0 0 armed, zeros disarmed and clean); the row's own launch checks
(cmdline data dir and -game, private progs hash) must be ok. Exit 0 and <arm>/arming.json {"ok": true} only if every launch passes."""
import json, re, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
res = []
for r in rows:
    txt = Path(r["server_log"]).read_text(encoding="utf-8", errors="replace") if Path(r["server_log"]).exists() else ""
    vals = re.findall(r'"scratch([1-4])" is "([-0-9.]+)"', txt)
    seen = {}
    for a, b in vals:
        seen[int(a)] = int(float(b))                        # the last printout of each cvar (they are printed once per launch)
    rb = [seen.get(j) for j in (1, 2, 3, 4)]
    ok = bool(r["ok"] and rb == r["want_read_back"] and len(vals) == 4)
    res.append({"server_log": r["server_log"], "read_back": rb, "printouts": len(vals), "want": r["want_read_back"], "launch_ok": r["ok"], "ok": ok})
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
allok = bool(res) and all(x["ok"] for x in res) and arm_launches == len(res)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(res), "launches_run_py": arm_launches, "launches": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", [x["read_back"] for x in res], "rows", len(res), "run.py launches", arm_launches)
sys.exit(0 if allok else 1)
