r"""ROUND 2 COPY (2026-12-16) of arming_dq8_rf.py (sha256 255fde58338a09f836662e72fb477b462ae10a11530a84a2986402875ff3468e). Change, nothing else: the round 2 ids are checked on their own
channel, extra.engine_frames bits 32 and up, by the same rule (no bit of a cause that is not armed). Round 1 docstring follows.

REFILL COPY (dungeon_of_quake, 2026-12-15) of arming_dq8.py (sha256 0a34e662a26dfdffb94393591f823b2e754435a30417abe3f42119ef292d9d5b). Change, nothing else: the bit of an
armed cause is read from the refill map (custom_refill_2026_12_14.REFILL_BIT: the 12 frozen armed causes at their frozen bits, the 11
DQ8-RF causes at bits 23 to 30 and 12, 17, 18) instead of the frozen CAUSES index. Original docstring follows.

arming_dq8.py <arm folder> (EIGHT ARM check on dungeon_of_quake freeze2, 2026-12-11; port of arming_xo8.py). Arming proof of one arm,
run by the batch after the arm:
  1. every launch row of <arm>/arming.jsonl is ok (UFAHK.dll and dq_ufa.exe of the served folder equal to the mode's pins before the
     launch, launch config game_dir, wine_prefix and ufa_bugs as asked, UFA_BUGS in the launched process's environ and in every running
     dq_ufa.exe exactly the asked list or absent, no UFA_BUG* in the driver process);
  2. arm.json: hashes after the last episode equal to the pins; launches equal arming rows;
  3. the BUG CHANNEL in every stream named by episodes.jsonl: meta ufa_bugs equal to the asked list; extra.dead_enemies is an integer on
     every observation row; its low byte (the game's own dead count) is at most 9 (ARENA has 9 enemies); armed: no bit of a cause that is
     not armed is ever set; disarmed and clean: no bit at or above 8 is ever set.
Writes <arm>/arming-check.json; exit 0 only when every check holds."""
import gzip, json, sys
from pathlib import Path

CAUSES = ("DQ8-R01", "DQ8-R02", "DQ8-R03", "DQ8-R04", "DQ8-R05", "DQ8-P01", "DQ8-P02", "DQ8-P03", "DQ8-P04", "DQ8-P05",
          "DQ8-RP01", "DQ8-RP02", "DQ8-RP03", "DQ8-RP04", "DQ8-RP05")      # custom_2026_12_08.CAUSES, bit 8 + index
FROZEN_ARMED = ("DQ8-R01", "DQ8-R02", "DQ8-R03", "DQ8-R04", "DQ8-P01", "DQ8-P02", "DQ8-P03", "DQ8-P04",
                "DQ8-RP02", "DQ8-RP03", "DQ8-RP04", "DQ8-RP05")
RF_BIT = {"DQ8-RF-R01": 15, "DQ8-RF-R02": 16, "DQ8-RF-R03": 17, "DQ8-RF-P01": 18, "DQ8-RF-P02": 19, "DQ8-RF-P03": 20,
          "DQ8-RF-P04": 21, "DQ8-RF-RP01": 22, "DQ8-RF-RP02": 4, "DQ8-RF-RP03": 9, "DQ8-RF-RP04": 10}   # = custom_refill_2026_12_14.RF_BIT
REFILL_BIT = {**{c: CAUSES.index(c) for c in FROZEN_ARMED}, **RF_BIT}
assert len(set(REFILL_BIT.values())) == 23
d = Path(sys.argv[1])
rec = json.loads((d / "arm.json").read_text(encoding="utf-8"))
rows = [json.loads(x) for x in (d / "arming.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
eps = [json.loads(x) for x in (d / "episodes.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] if (d / "episodes.jsonl").exists() else []
armed = list(rec.get("armed") or [])
RF2 = {'DQ8-RF2-P01': 0, 'DQ8-RF2-P02': 1, 'DQ8-RF2-P03': 2, 'DQ8-RF2-P04': 3, 'DQ8-RF2-P05': 4, 'DQ8-RF2-P06': 5, 'DQ8-RF2-P07': 6, 'DQ8-RF2-P08': 7, 'DQ8-RF2-RP01': 8, 'DQ8-RF2-RP02': 9, 'DQ8-RF2-RP03': 10, 'DQ8-RF2-RP04': 11, 'DQ8-RF2-RP05': 12, 'DQ8-RF2-RP06': 13, 'DQ8-RF2-RP07': 14, 'DQ8-RF2-RP08': 15, 'DQ8-RF2-RP09': 16}   # ROUND 2: engine_frames bit 32 + index
allowed = allowed2 = 0
for c in armed:
    if c in RF2:
        allowed2 |= 1 << RF2[c]
    else:
        allowed |= 1 << (8 + REFILL_BIT[c])
want_h = {"UFAHK.dll": rec["want_dll_sha256"], "dq_ufa.exe": rec["want_exe_sha256"]}
probs = []
if not rows or not all(r.get("ok") for r in rows):
    probs.append("an arming row is not ok")
if len(rows) != len(rec.get("launches") or []):
    probs.append(f"arming rows {len(rows)} != launches {len(rec.get('launches') or [])}")
for r in rows:
    if r.get("hashes_before") != want_h:
        probs.append("build hashes before a launch differ from the pins")
if rec.get("hashes_after") != want_h:
    probs.append("build hashes after the run differ from the pins")
nrows = nbits = nbits2 = 0
for e in eps:
    p = Path(e["stream_file"])
    meta = None
    with gzip.open(p, "rt", encoding="utf-8") as f:
        for ln in f:
            if not ln.strip():
                continue
            o = json.loads(ln)
            if "meta" in o and "obs" not in o:
                meta = o["meta"]
                continue
            nrows += 1
            v = (o["obs"].get("extra") or {}).get("dead_enemies")
            if not isinstance(v, int) or isinstance(v, bool):
                probs.append(f"{p.name} row {o.get('i')}: dead_enemies not an integer: {v!r}")
                continue
            if (v & 0xFF) > 9:
                probs.append(f"{p.name} row {o.get('i')}: low byte {v & 0xFF} over 9")
            fr = (o["obs"].get("extra") or {}).get("engine_frames")      # ROUND 2 channel
            if not isinstance(fr, int) or isinstance(fr, bool) or fr < 0:
                probs.append(f"{p.name} row {o.get('i')}: engine_frames not a count: {fr!r}")
                continue
            if fr >> 32:
                nbits2 += 1
                if (fr >> 32) & ~allowed2:
                    probs.append(f"{p.name} row {o.get('i')}: engine_frames bit outside the armed list set ({fr}) on a {rec['mode']} run")
            hi = v & ~0xFF
            if hi:
                nbits += 1
                if hi & ~allowed:
                    probs.append(f"{p.name} row {o.get('i')}: bit outside the armed list set ({v}) on a {rec['mode']} run")
    if meta is None or list(meta.get("ufa_bugs") or []) != armed:
        probs.append(f"{p.name}: meta ufa_bugs differs from the asked list")
res = {"arm": rec["arm"], "mode": rec["mode"], "launches": len(rows), "episodes": len(eps), "obs_rows": nrows,
       "rows_with_cause_bits": nbits, "rows_with_round2_bits": nbits2, "armed_n": len(armed), "coach_class": rec.get("coach_class"),
       "arm_class": rec.get("arm_class"), "problems": probs[:50], "n_problems": len(probs), "ok": not probs}
(d / "arming-check.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k != "problems"}))
sys.exit(0 if not probs else 1)
