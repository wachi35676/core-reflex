r"""REFILL COPY (nexuiz, 2026-12-15) of arming_nxm8.py (sha256 bbf50d701a07998872eb37847bf31681151524eebf8a0efb040e95cd7a2e7416). Changes, nothing else: the armed id list is the
18 frozen ids then the 20 NX10-RF ids, and the armed mask line must read fffff3ffdf80 (the frozen 000003ffdf80 plus bits 28..47);
disarmed and clean unchanged; defs_nxm8 is not imported. Original docstring follows.

arming_nxm8.py <arm folder> (EIGHT ARM check, nexuiz freeze1, 2026-12-13; port of arming_rz8.py): the after run summary of the per
launch arming proof. Every row of <arm>/arming.jsonl (one per launch, written by mix_nxm8_run.py right after the launch from the game
process's own /proc cmdline and exe, the adapter's launch record and the user dir) must be ok: the asked engine hashed in WSL before the
launch (9e44d382 armed and disarmed, a6b1da9e clean), the exe the process runs (same hash, resolved to the asked path), "+set ufa_bugs"
equal to the 18 armed ids in spec order (armed) or absent (disarmed, clean), the adapter's progs_sha256 None and no progs.dat in the
user dir (every mode, D42). The number of rows must equal the number of launches run.py recorded in <arm>/arm.json.
Added for this game (the bug job's own arming record, BUGS-NEXUIZ-2026-12-10-more.md section 2): the patched engine prints
`NX10 armed mask <12 hex> ufa_bugs "<list>"` into the launch's server log (<arm>/logs/launch-<n>-server.log) at every reset. Armed:
every such line must read mask 000003ffdf80 (the 18 ids) and the list must hold exactly the 18 ids; disarmed: every line mask
000000000000; at least one line per launch log in both modes. Clean (the frozen engine): any NX10 line at all fails. The number of mask
lines is printed beside the episodes run.py recorded.
Exit 0 and <arm>/arming.json {"ok": true} only if every launch passes."""
import json, re, sys
from pathlib import Path
# REFILL: the 38 armed ids and the refill mask in place of defs_nxm8
ARMED = ["NX10-R08", "NX10-R09", "NX10-R10", "NX10-R11", "NX10-R13", "NX10-R14", "NX10-P01", "NX10-P03", "NX10-P04", "NX10-P05",
         "NX10-P08", "NX10-P11", "NX10-RP02", "NX10-RP04", "NX10-RP06", "NX10-RP07", "NX10-RP10", "NX10-RP11"] + ['NX10-RF-R01', 'NX10-RF-R02', 'NX10-RF-P01', 'NX10-RF-P02', 'NX10-RF-P03', 'NX10-RF-P04', 'NX10-RF-P05', 'NX10-RF-P06', 'NX10-RF-P07', 'NX10-RF-RP01', 'NX10-RF-RP02', 'NX10-RF-RP03', 'NX10-RF-RP04', 'NX10-RF-RP05', 'NX10-RF-RP06', 'NX10-RF-RP07', 'NX10-RF-RP08', 'NX10-RF-RP09', 'NX10-RF-RP10', 'NX10-RF-RP11']
MASK_ARMED = "fffff3ffdf80"
MASK_NONE = "000000000000"

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
res = [{"at": r["at"], "mode": r.get("mode"), "exe_sha256": (r.get("exe_sha256") or "")[:8], "exe_path": r.get("exe_path"),
        "ufa_bugs_n": r.get("ufa_bugs_n"), "ufa_bugs_on_cmdline": r.get("ufa_bugs_on_cmdline"),
        "progs": (r.get("adapter_progs_sha256") or "none")[:8], "userdir_progs": (r.get("userdir_progs") or "")[:8], "ok": r["ok"]} for r in rows]
mode = rows[0].get("mode") if rows else None
LINE = re.compile(r'NX10 armed mask ([0-9a-f]{12}) ufa_bugs "([^"]*)"')
logs = sorted((d / "logs").glob("launch-*-server.log")) if (d / "logs").is_dir() else []
mask_rows, log_ok = [], bool(logs)
for lf in logs:
    txt = lf.read_text(encoding="utf-8", errors="replace")
    found = LINE.findall(txt)
    anyline = "NX10" in txt
    if mode == "clean":
        ok = not anyline
    elif mode == "armed":
        ok = bool(found) and all(m == MASK_ARMED and sorted(x for x in l.split(",") if x) == sorted(ARMED) for m, l in found)
    else:
        ok = bool(found) and all(m == MASK_NONE and not l for m, l in found)
    mask_rows.append({"log": lf.name, "mask_lines": len(found), "masks": sorted({m for m, _ in found}), "ok": ok})
    log_ok &= ok
eps = len([x for x in (d / "episodes.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]) if (d / "episodes.jsonl").exists() else None
allok = bool(res) and all(x["ok"] for x in res) and arm_launches == len(res) and log_ok and len(logs) == len(res)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(res), "launches_run_py": arm_launches, "server_logs": len(logs),
                                           "mask_lines": sum(m["mask_lines"] for m in mask_rows), "episodes": eps, "logs": mask_rows, "rows": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", len(res), "launches", len(logs), "server logs, mask lines",
      sum(m["mask_lines"] for m in mask_rows), "episodes", eps,
      [(x["mode"], x["exe_sha256"], x["ufa_bugs_n"], x["progs"], x["userdir_progs"]) for x in res], [(m["masks"], m["ok"]) for m in mask_rows])
sys.exit(0 if allok else 1)
