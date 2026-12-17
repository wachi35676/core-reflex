r"""arming_et8.py <arm folder>: the post run half of the per launch arming proof (EIGHT ARM check on et_legacy freeze3; copy of arming_et.py of
the five arm check, plus: the number of rows must equal the number of launches run.py recorded in <arm>/arm.json). For every row of
<arm>/arming.jsonl (one per launch, written by mix_et8_run.py at launch) the row's own launch checks must be ok (runtime hashes, server
cmdline and exe naming the wanted runtime, UFA_BUGS in the server's environment as asked), and the adapter's own server log of that launch
(adapter._log, written by the server process, complete after it exits) must hold the game's own printout of the guard list:
armed:            at least one "ufa_bugs: armed ,<ids>," line (the game prints it at every G_InitGame, so once per map load and
                  map_restart; an F3 armed launch log holds 20) and every such line holds exactly the 39 ids asked, in that order;
disarmed, clean:  no "ufa_bugs: armed" line (the guard list is empty, or the clean build has no guard).
Exit 0 and <arm>/arming.json {"ok": true} only if every launch passes."""
import json, re, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
res = []
for r in rows:
    lp = r.get("adapter_log")
    txt = Path(lp).read_text(encoding="utf-8", errors="replace") if lp and Path(lp).exists() else None
    lines = re.findall(r"ufa_bugs: armed (,[^\r\n]*,)", txt or "")
    want = r.get("want_bugs")
    if txt is None:
        ok_log = False
    elif want:      # printed at every G_InitGame (each map load and map_restart): at least one line, every line the 39 asked
        ok_log = len(lines) >= 1 and all([x for x in ln.split(",") if x] == want for ln in lines)
    else:
        ok_log = len(lines) == 0
    ok = bool(r["ok"] and ok_log)
    res.append({"adapter_log": lp, "log_bytes": len(txt) if txt is not None else None, "printouts": len(lines),
                "printed": [len([x for x in ln.split(",") if x]) for ln in lines], "want_n": len(want) if want else 0,
                "launch_ok": r["ok"], "log_ok": ok_log, "ok": ok})
arm_launches = len(json.loads((d / "arm.json").read_text(encoding="utf-8")).get("launches", [])) if (d / "arm.json").exists() else None
allok = bool(res) and all(x["ok"] for x in res) and arm_launches == len(res)
(d / "arming.json").write_text(json.dumps({"ok": allok, "launches_arming": len(res), "launches_run_py": arm_launches, "launches": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", [(x["printouts"], x["printed"], x["want_n"]) for x in res])
sys.exit(0 if allok else 1)
