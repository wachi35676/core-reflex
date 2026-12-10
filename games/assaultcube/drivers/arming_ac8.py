r"""arming_ac8.py (EIGHT ARM check, assaultcube freeze4, 2026-12-10; copy of arming_ac.py, unchanged logic; the 60 ids are the freeze4
spec's armed key, the same ids as freeze3). arming_ac.py <arm folder>: the after run summary of the per launch arming proof (assaultcube mix check 2026-12-08). Every row of
<arm>/arming.jsonl (one per launch, written by mix_ac_run.py right after the launch from the game process's own /proc environ and cmdline)
must be ok: the binary hash checked before the launch, the binary the process runs, and UFA_BUGS equal to the 60 armed ids (armed) or
absent (disarmed, clean). The number of launches must equal the number of launches run.py recorded in <arm>/arm.json.
Exit 0 and <arm>/arming.json {"ok": true} only if every launch passes."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
res = [{"at": r["at"], "mode": r["mode"], "binary_ok": r["binary_ok"], "ufa_bugs_ok": r["ufa_bugs_ok"], "ufa_bugs_n": r["ufa_bugs_n"],
        "ok": r["ok"]} for r in rows]
allok = bool(res) and all(x["ok"] for x in res) and arm_launches == len(res)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(res), "launches_run_py": arm_launches, "rows": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", len(res), "launches", [(x["mode"], x["ufa_bugs_n"]) for x in res])
sys.exit(0 if allok else 1)
