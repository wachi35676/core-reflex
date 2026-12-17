r"""arming_nz8.py (EIGHT ARM check 2026-12-10, copy of arming_nz4.py; the three new arms carry the coach v5 class CoachV5_on_ShopFighter
of mixlab.coach_v5 around the same s2.9-shop coach, as in the arm improvement records; the old arms ShopFighter; and every arm must carry
the eight LF normalized arm module hashes of ARM-IMPROVE-RESULTS section 7.2). <arm folder>: after an arm of the nazi_zombies_portable freeze4 mix check, every launch (arm.json launches, crash relaunches
included) must have exactly one arming row in arming.jsonl (written by mix_nz4_run.py before the launch plays) and every row must be ok
(manifest, served qwprogs.dat hash, bridge hash, the +set ufa_* words of the server's own command line). Coach bearing arms must carry the
s2.9-shop coach class. Writes <arm>/arming.json, exits non zero on any failure."""
import json
import sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(x) for x in (d / "arming.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
arm = json.loads((d / "arm.json").read_text(encoding="utf-8"))
launches = arm.get("launches") or []
bad = [r for r in rows if not r.get("ok")]
NEW = ("coach5l_v3", "handover8_v3", "noisehandover8_v3")
want_cls = None if arm.get("arm") in ("reflex_v3", "random") else ("CoachV5_on_ShopFighter" if arm.get("arm") in NEW else "ShopFighter")
coach_ok = want_cls is None or (arm.get("coach_class") == want_cls and arm.get("coach_class_version") == "s2.9-shop")
PINS = {"variants_improve8.py": "c02e551744daac509f61409c1b86b0561749356aa4c2a3f55ca18f50d647b35e",
        "variants_improve7.py": "81f233d1408d6e372f12248829061662efb3a3a16db07653c9e8a603516832d3",
        "variants_improve6.py": "13875f4eefa27db299b84ad1695bd547891a392b3fb93de5f0a04a7e022283d9",
        "variants_improve5.py": "dc924de9f1df4cc03d51dd29766a377b1607c5a8b491cfb95c13d6e53d0e140a",
        "coach_v5.py": "7556baeeb1b06405a6b1c400910321c01b1dc62432635c5d36eb23c999c9be87",
        "coach_v4.py": "244ad8d48102cd115225c3d34dabb530b5b547b61b02f41a7007df0c9b011e63",
        "arms_ext.py": "4e992f291a9ae43d1d03590981078c81183fdb76ae426ebbd54ea9203f03f419",
        "__init__.py": "46bc0c8051ece4fe0ca2d4b4cc4f696e0813b17cd6e130a23cc76094a8de65df"}
pins_ok = arm.get("arm_module_sha256_lf") == PINS
res = {"arm": d.name, "launches": len(launches), "arming_rows": len(rows), "not_ok": len(bad),
       "modes": sorted({r["mode"] for r in rows}), "manifests": sorted({str(r["manifest"]) for r in rows}),
       "qwprogs": sorted({str(r["qwprogs_sha256"]) for r in rows}), "bridge": sorted({str(r["bridge_sha256"]) for r in rows}),
       "words": sorted({json.dumps(r["ufa_words"], sort_keys=True) for r in rows}),
       "coach_version": arm.get("coach_version"), "coach_class": arm.get("coach_class"), "coach_class_version": arm.get("coach_class_version"), "coach_ok": coach_ok, "want_coach_class": want_cls, "pins_ok": pins_ok,
       "linux_pids": [r["linux_identity"] for r in rows]}
res["ok"] = bool(rows) and not bad and len(rows) == len(launches) and coach_ok and pins_ok and arm.get("coach_version") == "s2.9-shop"
(d / "arming.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
print(json.dumps(res, default=str))
sys.exit(0 if res["ok"] else 1)
