r"""REFILL COPY (vortex_arena, 2026-12-15) of arming_va8.py; one change: the armed count is 72 in mode armed and 36 in mode armed36.

arming_va8.py <arm folder> (EIGHT ARM check, vortex_arena freeze1, 2026-12-11): after-run summary of the per-launch arming proof.

Every row of <arm>/arming.jsonl (one per VortexArena.exe launch, written by mix_va8_run.py from ProcessGroup.start) must have ok=True;
boots >= 1 and episodes > 0; mix_run.json must have rc == 0 and matching pins before and after the run. Exit 0 and
<arm>/arming.json {"ok": true} only if every check passes."""
import json
import sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()] if (d / "arming.jsonl").exists() else []
eps = len([l for l in open(d / "episodes.jsonl", encoding="utf-8") if l.strip()]) if (d / "episodes.jsonl").exists() else 0
mr = json.loads((d / "mix_run.json").read_text(encoding="utf-8")) if (d / "mix_run.json").exists() else {}
res = [{"at": r["at"], "boot": r.get("boot"), "mode": r.get("mode"), "game_dir": Path(str(r.get("cwd") or "")).name,
        "tree_sha": (r.get("tree_sha256") or "")[:8], "host_dll": (r.get("host_dll_sha256") or "")[:8],
        "exe_sha": (r.get("exe_sha256") or "")[:8], "ufa_bugs_n": r.get("ufa_bugs_n"), "ok": r["ok"]} for r in rows]
want_n = {"armed": 72, "armed36": 36}.get(mr.get("mode"), 0)   # REFILL
pins_ok = (mr.get("rc") == 0 and mr.get("arm_module_sha256_lf") == mr.get("arm_module_sha256_lf_after_run")
           and mr.get("build_tree_sha256") == mr.get("build_tree_sha256_after_run")
           and mr.get("host_dll_sha256") == mr.get("host_dll_sha256_after_run")
           and mr.get("exe_sha256") == mr.get("exe_sha256_after_run"))
allok = bool(res) and all(x["ok"] and x["ufa_bugs_n"] == want_n for x in res) and eps > 0 and pins_ok
(d / "arming.json").write_text(json.dumps({
    "ok": allok, "boots": len(res), "episodes": eps, "pins_ok": pins_ok, "mode": mr.get("mode"),
    "game_dir": Path(str(mr.get("game_dir") or "")).name, "tree_sha": (mr.get("build_tree_sha256") or "")[:12],
    "host_dll": (mr.get("host_dll_sha256") or "")[:12], "rows_sample": res[:5],
}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED",
      f"boots {len(res)} eps {eps} mode {mr.get('mode')} dir {Path(str(mr.get('game_dir') or '')).name} "
      f"bugs_n {res[0]['ufa_bugs_n'] if res else None} pins_ok {pins_ok}")
sys.exit(0 if allok else 1)
