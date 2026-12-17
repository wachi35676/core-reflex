r"""arming_wpm8.py <arm folder> (EIGHT ARM check, world_of_padman freeze3, 2026-12-11; port of arming_om8.py): the after run summary of
the per boot arming proof. <arm>/arming.jsonl holds, per server boot, a "boot" row (written by mix_wpm8_run.py right after the boot:
the served game module qagame_x86_64.so and server binary wopded.x86_64 hashed before the boot, /proc/<pid>/exe hash and path, cwd,
loaded qagame_x86_64.so in /proc/<pid>/maps, UFA_BUGS of /proc/<pid>/environ, the boot seed) and a "stop" row (written right after that
server stopped: the "[w9]" lines of its server.log). Pass conditions: every row ok; every boot has its stop row; every episode of
<arm>/episodes.jsonl has at least one boot with its episode seed; the number of boots with the launch seed is at least the number of
launches run.py recorded in <arm>/arm.json. Exit 0 and <arm>/arming.json {"ok": true} only if all hold."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
boots = {r["boot"]: r for r in rows if r.get("kind") == "boot"}
stops = {r["boot"]: r for r in rows if r.get("kind") == "stop"}
arm = json.loads((d / "arm.json").read_text(encoding="utf-8")) if (d / "arm.json").exists() else {}
launches = len(arm.get("launches", [])) if arm else None
launch_seed = arm.get("launch_seed")
eps = [json.loads(l) for l in open(d / "episodes.jsonl", encoding="utf-8") if l.strip()] if (d / "episodes.jsonl").exists() else []
ep_seeds = sorted({int(e["seed"]) for e in eps})
boot_seeds = [r.get("seed") for r in boots.values()]
missing_eps = [s for s in ep_seeds if s not in boot_seeds]
launch_boots = sum(1 for s in boot_seeds if launch_seed is not None and s == int(launch_seed))
problems = []
if not boots:
    problems.append("no boot row")
problems += [f"boot {b} not ok" for b, r in boots.items() if not r.get("ok")]
problems += [f"stop {b} not ok" for b, r in stops.items() if not r.get("ok")]
problems += [f"boot {b} has no stop row" for b in boots if b not in stops]
problems += [f"stop {b} has no boot row" for b in stops if b not in boots]
if missing_eps:
    problems.append(f"episode seeds with no boot: {missing_eps}")
if launches is None or launch_boots < launches:
    problems.append(f"launch boots {launch_boots} < launches {launches}")
allok = not problems
summary = {"ok": allok, "boots": len(boots), "stops": len(stops), "episodes": len(eps), "launches_run_py": launches,
           "launch_boots": launch_boots, "problems": problems,
           "modes": sorted({r.get("mode") for r in rows}), "exe": sorted({(r.get("exe_sha256") or "")[:8] for r in boots.values()}),
           "ufa_bugs_env_n": sorted({str(r.get("ufa_bugs_env_n")) + ("" if r.get("ufa_bugs_env") is not None else " (absent)") for r in boots.values()}),
           "mod": sorted({(r.get("mod_sha256_checked") or "")[:8] for r in boots.values()}),
           "maps_so": sorted({str(r.get("maps_so") or "") for r in boots.values()}),
           "server_log_w9": sorted({"; ".join(r.get("server_log_w9") or []) or "none" for r in stops.values()})}
(d / "arming.json").write_text(json.dumps({**summary, "rows": rows}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", json.dumps(summary))
sys.exit(0 if allok else 1)
