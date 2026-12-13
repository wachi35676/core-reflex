r"""arming_thm8.py <arm folder> (EIGHT ARM check, theasis freeze2, 2026-12-13; port of arming_im8.py): after run summary of the
per-launch and per-reset arming proof. Every row of <arm>/arming.jsonl (written by mix_thm8_run.py right after every launch and
every page-reload reset including death-restarts) must be ok:
  - armed: patched tree 985be159 before and after launch, ufa_bugs = the 30, window.__th10_armed = the 30 (as a set) and
    window.UFA_BUGS = the 30 in spec order after every reset;
  - disarmed: patched tree 985be159, ufa_bugs = [], window.__th10_armed = null, window.UFA_BUGS = null;
  - clean: CORE clean dist tree 115632cf, src_root absent, ufa_bugs = [], window.__th10_armed = null, window.UFA_BUGS = null.
The number of launch rows must equal len(arm.json["launches"]), and reset rows must be >= len(episodes.jsonl). Exit 0 and
<arm>/arming.json {"ok": true} only if every launch and every reset passes."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
launches = [r for r in rows if r.get("kind") == "launch"]
resets = [r for r in rows if r.get("kind") == "reset"]
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
ep_count = len([l for l in open(d / "episodes.jsonl", encoding="utf-8") if l.strip()]) if (d / "episodes.jsonl").exists() else 0
lres = [{"at": r["at"], "mode": r.get("mode"), "tree": (r.get("tree_before") or "none")[:8],
         "tree_after": (r.get("tree_after") or "none")[:8],
         "cfg_bugs_n": r.get("cfg_bugs_n"), "ok": r["ok"]} for r in launches]
allok = (bool(launches) and all(r["ok"] for r in rows) and arm_launches == len(launches)
         and len(resets) >= ep_count and ep_count > 0)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(launches), "launches_run_py": arm_launches,
                                           "resets_arming": len(resets), "episodes": ep_count, "rows": lres}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", len(launches), "launches", len(resets), "resets",
      [(x["mode"], x["tree"], x["tree_after"], x["cfg_bugs_n"]) for x in lres])
sys.exit(0 if allok else 1)
