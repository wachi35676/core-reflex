r"""arming_st8.py <arm folder> (EIGHT ARM check, survive_the_night freeze7, 2026-12-10; port of arming_re8.py): the after run summary of
the per launch arming proof. Every row of <arm>/arming.jsonl (one per launch, written by mix_st8_run.py right after the launch from the
node server's own command line and environment block, peb_env) must be ok: --work names the asked tree (build9 patched for armed and
disarmed, its tree sha256 05541526 checked before the launch; the CORE work copy R26731 for clean), UFA_BUGS equal to the 42 armed ids in
spec order (armed) or ABSENT (disarmed, clean), no other UFA_BUG* variable, bug_obs not set. The number of rows must equal the number of
launches run.py recorded in <arm>/arm.json. Exit 0 and <arm>/arming.json {"ok": true} only if every launch passes."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
res = [{"at": r["at"], "mode": r.get("mode"), "tree_sha256": (r.get("tree_sha256") or "")[:8], "work_in_cmdline": r.get("work_in_cmdline"),
        "ufa_bugs_n": r.get("UFA_BUGS_n"), "ufa_bugs_present": r.get("UFA_BUGS_raw_present"), "ok": r["ok"]} for r in rows]
allok = bool(res) and all(x["ok"] for x in res) and arm_launches == len(res)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(res), "launches_run_py": arm_launches, "rows": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", len(res), "launches", [(x["mode"], x["tree_sha256"], x["ufa_bugs_n"]) for x in res])
sys.exit(0 if allok else 1)
