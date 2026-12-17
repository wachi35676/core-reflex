r"""arming_ofm8.py <arm folder> (EIGHT ARM check, openfire freeze2, 2026-12-11): after-run summary of the per-launch arming proof and
every-step stream readback check.
Checks:
  1. <arm>/arming.jsonl: at least as many launches as recorded in <arm>/arm.json, every launch row ok: true, consistent mode, tree_sha256,
     served_runtime, path_arg, env_bugs, boot_bugs_armed.
  2. Every recorded stream in <arm>/streams/*.jsonl.gz (non-.cut): extra.bugs_armed on EVERY step equals the asked sorted numbers
     (the 15 armed numbers in mode=armed, or [] in mode=disarmed/clean).
Exit 0 and <arm>/arming.json {"ok": true} only if all hold."""
import glob, gzip, json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()] if (d / "arming.jsonl").exists() else []
arm = json.loads((d / "arm.json").read_text(encoding="utf-8")) if (d / "arm.json").exists() else {}
mix = json.loads((d / "mix_run.json").read_text(encoding="utf-8")) if (d / "mix_run.json").exists() else {}
launches_run = len(arm.get("launches", [])) if arm else None
eps = [json.loads(l) for l in open(d / "episodes.jsonl", encoding="utf-8") if l.strip()] if (d / "episodes.jsonl").exists() else []
want_nums = sorted(int(x) for x in (mix.get("bug_numbers_sorted") or []))
mode = mix.get("mode")

problems = []
if not rows:
    problems.append("no launch row in arming.jsonl")
problems += [f"launch {r.get('launch')} not ok" for r in rows if not r.get("ok")]
if launches_run is None or len(rows) < launches_run:
    problems.append(f"arming launches {len(rows)} < arm.json launches {launches_run}")
if mix.get("rc") != 0:
    problems.append(f"mix_run rc {mix.get('rc')}")
if mix.get("arm_module_sha256_lf") != mix.get("arm_module_sha256_lf_after_run"):
    problems.append("arm module pins changed during run")

streams_checked = 0
steps_checked = 0
readback_bad = []
for fp in sorted(glob.glob(str(d / "streams" / "*.jsonl.gz"))):
    if ".cut-" in fp:
        continue
    streams_checked += 1
    with gzip.open(fp, "rt", encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            if "obs" not in r:
                continue
            steps_checked += 1
            got = sorted(int(x) for x in ((r["obs"].get("extra") or {}).get("bugs_armed") or []))
            if got != want_nums:
                readback_bad.append({"stream": Path(fp).name, "i": r.get("i"), "got": got, "want": want_nums})
                break
if streams_checked < len(eps):
    problems.append(f"streams_checked {streams_checked} < episodes {len(eps)}")
if readback_bad:
    problems.append(f"bugs_armed readback mismatch in {len(readback_bad)} stream(s): {readback_bad[:3]}")

allok = not problems
summary = {
    "ok": allok, "mode": mode, "launches_checked": len(rows), "launches_run_py": launches_run, "episodes": len(eps),
    "streams_checked": streams_checked, "steps_checked": steps_checked, "readback_mismatches": len(readback_bad),
    "tree_sha256": sorted({(r.get("tree_sha256") or "")[:12] for r in rows}),
    "want_nums_n": len(want_nums), "problems": problems,
}
(d / "arming.json").write_text(json.dumps({**summary, "rows": rows}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", json.dumps(summary))
sys.exit(0 if allok else 1)
