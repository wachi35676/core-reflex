r"""arming_icm8.py <arm folder> (EIGHT ARM check, irr_chung freeze1, 2026-12-13; port of arming_rpm8.py): the after run
summary of the per launch and per reset arming proof. <arm>/arming.jsonl holds a "launch" row per launch (written by mix_icm8_run.py right
after the launch: the served folder hashed before it, the adapter config against the asked game_dir and ufa_bugs, the lane ports), a
"reset" row per reset (every reset starts a fresh game process: the executable and UFA_BUGS value it was given, the hook's own "ba" read
back, the channel changes of the previous episode) and one "end" row (the last episode's "ba" changes). Pass conditions: every row ok; at least one launch row; launch rows >= the
launches run.py recorded in <arm>/arm.json; every episode seed of <arm>/episodes.jsonl has a reset row with that seed; at least one reset
row per launch; the end row ok (when present: a run killed hard writes none, and then the batch fails it anyway). Exit 0 and <arm>/arming.json {"ok": true} only if all hold."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
la = [r for r in rows if r.get("kind") == "launch"]
rs = [r for r in rows if r.get("kind") == "reset"]
arm = json.loads((d / "arm.json").read_text(encoding="utf-8")) if (d / "arm.json").exists() else {}
launches = len(arm.get("launches", [])) if arm else None
eps = [json.loads(l) for l in open(d / "episodes.jsonl", encoding="utf-8") if l.strip()] if (d / "episodes.jsonl").exists() else []
ep_seeds = sorted({int(e["seed"]) for e in eps})
reset_seeds = [r.get("seed") for r in rs]
missing_eps = [s for s in ep_seeds if s not in reset_seeds]
per_launch = {}
for r in rs:
    per_launch[r.get("launch")] = per_launch.get(r.get("launch"), 0) + 1
problems = []
if not la:
    problems.append("no launch row")
problems += [f"launch {r.get('launch')} not ok" for r in la if not r.get("ok")]
problems += [f"reset {r.get('reset')} not ok" for r in rs if not r.get("ok")]
en = [r for r in rows if r.get("kind") == "end"]
problems += ["end row not ok" for r in en if not r.get("ok")]
if not en:
    problems.append("no end row")
if missing_eps:
    problems.append(f"episode seeds with no reset readback: {missing_eps}")
if launches is None or len(la) < launches:
    problems.append(f"launch rows {len(la)} < launches {launches}")
nores = [r.get("launch") for r in la if not per_launch.get(r.get("launch"))]
if nores:
    problems.append(f"launches with no reset readback: {nores}")
allok = not problems


summary = {"ok": allok, "launch_rows": len(la), "reset_rows": len(rs), "episodes": len(eps), "launches_run_py": launches,
           "problems": problems, "modes": sorted({r.get("mode") for r in rows}),
           "exe": sorted({s_.get("exe", "") for r in rs for s_ in r.get("starts") or []}),
           "ufa_bugs_env_n": sorted({(str(len(s_["ufa_bugs_env"].split(","))) if s_.get("ufa_bugs_env") not in ("", "<unset>") else repr(s_.get("ufa_bugs_env")))
                                     for r in rs for s_ in r.get("starts") or []}),
           "served": sorted({json.dumps(r.get("served"), sort_keys=True) for r in la}),
           "hook_ba": sorted({str(r.get("raw_ba")) for r in rs}), "ports": sorted({str(r.get("ports")) for r in la}),
           "process_starts_per_reset": sorted({len(r.get("starts") or []) for r in rs}),
           "prev_episode_ba_changes": sorted({str(r.get("prev_episode_ba_changes")) for r in rs}),
           "end_rows": [{k: r.get(k) for k in ("last_episode_ba_changes", "process_starts", "resets", "ok")} for r in en]}
(d / "arming.json").write_text(json.dumps({**summary, "rows": rows}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", json.dumps(summary))
sys.exit(0 if allok else 1)
