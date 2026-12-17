r"""arming_ca8.py <arm folder> (EIGHT ARM check, chaosesque_anthology freeze1, 2026-12-11; port of arming_rz8.py): after run summary of
the per launch arming proof. Every row of <arm>/arming.jsonl (one per launch, written by mix_ca8_run.py right after the launch from the
game process's own /proc cmdline and exe, the adapter's launch record and the user dir's progs file) must be ok: the build tree
(c1421b20, armed and disarmed), engine (2fc1f19a) and mod pk3 (ff110b12) hashed before the launch, the exe the process runs (2fc1f19a),
"+set ufa_bugs" equal to the 15 armed ids in spec order (armed) or absent (disarmed, clean), the adapter's progs_sha256 and the copied
user dir progs.dat equal to 9cd82126 (armed, disarmed) or None and absent (clean). The number of rows must equal the number of launches
run.py recorded in <arm>/arm.json. Exit 0 and <arm>/arming.json {"ok": true} only if every launch passes."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
res = [{"at": r["at"], "mode": r.get("mode"), "exe_sha256": (r.get("exe_sha256") or "")[:8], "ufa_bugs_n": r.get("ufa_bugs_n"),
        "ufa_bugs_on_cmdline": r.get("ufa_bugs_on_cmdline"), "progs": (r.get("adapter_progs_sha256") or "none")[:8],
        "userdir_progs": (r.get("userdir_progs") or "")[:8], "ok": r["ok"]} for r in rows]
allok = bool(res) and all(x["ok"] for x in res) and arm_launches == len(res)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(res), "launches_run_py": arm_launches, "rows": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", len(res), "launches", [(x["mode"], x["exe_sha256"], x["ufa_bugs_n"], x["progs"], x["userdir_progs"]) for x in res])
sys.exit(0 if allok else 1)
