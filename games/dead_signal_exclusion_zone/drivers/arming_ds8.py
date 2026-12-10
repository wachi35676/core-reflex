r"""arming_ds8.py <arm folder> (EIGHT ARM check, dead_signal_exclusion_zone freeze1, 2026-12-11; copy of arming_as8.py of the ashworth eight arm check): the after run summary of the
per launch arming proof. Every row of <arm>/arming.jsonl (one per launch, written by mix_ds8_run.py right after each launch from the page's
own location.search and the DS8 tap record globalThis.__UFA8_T, the served folder and its tree hash) must be ok: armed = search ?ufa&ufa_bugs=<the 27 frozen ids in order>
and the taps present on build8 patched d2f5cd35, disarmed = search ?ufa and no taps on build8 patched, clean = search ?ufa and no taps on the CORE dist-ufa 5dea708a;
the Edge profile under this check's build folder. The number of rows must equal the number of launches run.py recorded
in <arm>/arm.json. Exit 0 and <arm>/arming.json {"ok": true} only if every launch passes."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
def nb(r):
    q = (r.get("page") or {}).get("search") or ""
    return len(q.split("ufa_bugs=")[1].split(",")) if "ufa_bugs=" in q else 0
res = [{"at": r["at"], "mode": r.get("mode"), "tree": (r.get("tree_sha256") or "")[:8], "ufa_bugs_n": nb(r), "taps": (r.get("page") or {}).get("ufa8_taps"),
        "ok": r["ok"]} for r in rows]
allok = bool(res) and all(x["ok"] for x in res) and arm_launches == len(res)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(res), "launches_run_py": arm_launches, "rows": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", len(res), "launches", [(x["mode"], x["tree"], x["ufa_bugs_n"]) for x in res])
sys.exit(0 if allok else 1)
