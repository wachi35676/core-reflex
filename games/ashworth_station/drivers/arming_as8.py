r"""arming_as8.py <arm folder> (EIGHT ARM check, ashworth_station freeze1, 2026-12-10; copy of arming_ss8.py of the sandstorm eight arm check): the after run summary of the
per launch arming proof. Every row of <arm>/arming.jsonl (one per launch, written by mix_as8_run.py at the first reset after each launch from the page's
own window.UFA_BUGS, the served root and its tree hash) must be ok: armed = the 30 frozen ids in order on build8 patched bd108a6c, disarmed = ufa_bugs [] asked, page null (the adapter injects nothing for an empty list) on
build8 patched, clean = no list (null or empty) on build8 hook_only ae380992; the Edge profile under this check's build folder. The number of rows must equal the number of launches run.py recorded
in <arm>/arm.json. Exit 0 and <arm>/arming.json {"ok": true} only if every launch passes."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
res = [{"at": r["at"], "mode": r.get("mode"), "tree": (r.get("tree_sha256") or "")[:8], "ufa_bugs_n": None if r.get("ufa_bugs_seen") is None else len(r["ufa_bugs_seen"]),
        "ok": r["ok"]} for r in rows]
allok = bool(res) and all(x["ok"] for x in res) and arm_launches == len(res)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(res), "launches_run_py": arm_launches, "rows": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", len(res), "launches", [(x["mode"], x["tree"], x["ufa_bugs_n"]) for x in res])
sys.exit(0 if allok else 1)
