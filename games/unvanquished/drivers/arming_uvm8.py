r"""arming_uvm8.py <arm folder> (EIGHT ARM check, unvanquished freeze1, 2026-12-11; port of arming_bsm8.py of the bserene_alifegames eight
arm check): the after run summary of the per BOOT arming proof. Every row of <arm>/arming.jsonl (one per daemonded start, written by
mix_uvm8_run.py) must be ok: armed = runtime /root/bugs-unv/un8/rt (sgame a3211ac3), home /root/mix-uvm8/home-armed, cvar ufa_bugs = the
33 frozen ids in spec order; disarmed = the same runtime, home /root/mix-uvm8/home-disarmed, cvar ufa_bugs ","; clean = /root/ufa-N0035/rt
(sgame 9ad3bbe3), home /root/ufa-N0035/home, no cvar. The game's own readback: in the server log of every boot (the log path the adapter
gave the process) the patched game prints "ufa_bugs: armed <ids>"; armed must print exactly the 33 ids, disarmed an empty list, clean no
such line (the clean sgame has no reader). Boots must be at least the episodes of the arm (each reset is a fresh server). Exit 0 and
<arm>/arming.json {"ok": true} only if every boot passes."""
import json, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in open(d / "arming.jsonl", encoding="utf-8") if l.strip()]
eps = len([l for l in open(d / "episodes.jsonl", encoding="utf-8") if l.strip()]) if (d / "episodes.jsonl").exists() else 0
mode = rows[0]["mode"] if rows else None


def readback(p):
    try:
        txt = Path(p).read_text(errors="replace")
    except OSError:
        return "no log"
    got = None
    for ln in txt.splitlines():
        if "ufa_bugs: armed" in ln:
            got = sorted(x for x in ln.split("ufa_bugs: armed", 1)[1].strip().split(",") if x)
    return got


res = []
for r in rows:
    rb = readback(r["log_path"])
    want = sorted(r["want_cvar"].split(",")) if r["want_cvar"] not in (None, ",") else ([] if r["want_cvar"] == "," else None)
    want = [x for x in want if x] if isinstance(want, list) else want
    res.append({"at": r["at"], "mode": r["mode"], "sgame": (r["hashes"].get("sgame-native-exe") or "")[:8], "home": r["homepath"],
                "cvar_n": len([x for x in (r["cvar_ufa_bugs"] or "").split(",") if x]), "readback_n": len(rb) if isinstance(rb, list) else rb,
                "readback_ok": rb == want, "ok": bool(r["ok"] and rb == want)})
allok = bool(res) and all(x["ok"] for x in res) and len(res) >= eps and len({x["mode"] for x in res}) == 1
(d / "arming.json").write_text(json.dumps({"ok": allok, "boots": len(res), "episodes": eps, "mode": mode, "rows": res}, indent=1))
print(d.name, "arming", "ok" if allok else "FAILED", len(res), "boots for", eps, "episodes", sorted({(x["mode"], x["sgame"], x["cvar_n"], x["readback_n"]) for x in res}, key=str))
sys.exit(0 if allok else 1)
