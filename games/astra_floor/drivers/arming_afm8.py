r"""arming_afm8.py <arm folder> (EIGHT ARM check, astra_floor freeze2, 2026-12-12; port of arming_im8.py): after run summary of the
per-launch and per-reset arming proof. Every row of <arm>/arming.jsonl (written by mix_afm8_run.py right after every launch and
every page-reload reset including death-restarts) must be ok:
  - armed: patched lib/game.ts acc7c531 (lib ae76c568, app dc9c2fa0, components 3fe7eb79), window.__af9_armed = sorted 18 ids,
    location.search carries exact ufa_bugs;
  - disarmed: patched lib/game.ts acc7c531, ufa_bugs = [], window.__af9_armed = null, no ufa_bugs in location.search;
  - clean: CORE clean lib/game.ts e6db1ed1 (lib d5720fe9), src_root absent, window.__af9_armed = null, no ufa_bugs in location.search.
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
lres = [{"at": r["at"], "mode": r.get("mode"), "game_ts": (r.get("game_ts_sha256") or "none")[:8],
         "lib": (r.get("lib_tree") or "none")[:8],
         "cfg_bugs_n": r.get("cfg_bugs_n"), "ok": r["ok"]} for r in launches]
allok = (bool(launches) and all(r["ok"] for r in rows) and arm_launches == len(launches)
         and len(resets) >= ep_count and ep_count > 0)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(launches), "launches_run_py": arm_launches,
                                           "resets_arming": len(resets), "episodes": ep_count, "rows": lres}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", len(launches), "launches", len(resets), "resets",
      [(x["mode"], x["game_ts"], x["lib"], x["cfg_bugs_n"]) for x in lres])
sys.exit(0 if allok else 1)
