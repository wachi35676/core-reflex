r"""Bug readings for the vortex_arena eight arm mix check on the FREEZE1 set (2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-vortex_arena-freeze1 (b1424e15a91b1dbc0d6fce57edc952634e233897) of D:\wt\bugs-vortex_arena, spec
ufa/adapters/vortex_arena/bugs/armed_set_2026-12-08.json (key "armed", the 36 ids in arming order; key "causes", class, tier, family and bit),
plugin ufa/adapters/vortex_arena/bugs/custom_2026_12_08.py (gate VA8, oracle VA8_BIT).

ARMED and COUNTED: all 36 causes of the spec's armed key (R 12, P 12, RP 12), all armed, all counted. 0 spares (built_not_armed = []).

FAMILIES (descriptive, matching BUGS-VORTEX_ARENA-2026-12-08-more.md section 14.6 and the spec's family field): 18 (kind, family) pairs
(R 6, P 7, RP 5):
  R:  distance (R01, R02), hit window (R03, R09, R12), distance and motion (R04, R05), reaction (R06, R08, R10), motion (R07), kill (R11).
  P:  armour (P01, P09), health (P02), pickup order (P03, P04), push credit (P05, P07, P08), armour and health (P06), kill (P10, P12),
      teleport (P11).
  RP: armour (RP01, RP03, RP07, RP08), health (RP02, RP04, RP05, RP11), armour and health (RP06, RP09), kill (RP10), teleport (RP12).

STRICT READING (descriptive; D30, D33, D54; BUG-SETS-SUMMARY-2026-12-10.md line 70):
D33 governs this game: NOT flagged "precedent only" under D30 because strict P = 3 (VA8-P05, VA8-P07, VA8-P08, push-window credited kills),
and noted "strict RP 0". Strict counts: R 24 (all 12 R + all 12 RP), P 3 (P05, P07, P08), RP 0, A 9 (P01, P02, P03, P04, P06, P09, P10, P11,
P12). Alternative reading A2 (BUG-SETS-SUMMARY-2026-12-10.md line 618): R 24, P 0, RP 0, A 12.
"strict27" counts the 27 non-A causes under D33; "Pstrict" counts {P05, P07, P08}; "RPstrict" is 0 by construction.

RESOURCE STATE causes (named for the diagnosis, D101 family; fixed from the predicate text):
  - Armour state (prev_armor > 0): VA8-P01, P04, P06, P08, P09, P10, P11, RP01, RP03, RP06, RP07, RP08, RP09, RP10.
  - Overhealth state (prev_hp > 100): VA8-P02, P03, P06, P07, P12, RP02, RP04, RP05, RP06, RP09, RP11.
  - Push-window world kill (ekill): VA8-P05, P07, P08.
  - Teleport/warp passage: VA8-P11, RP12.
"""
CLASSES = {
    "R": [f"VA8-R{i:02d}" for i in range(1, 13)],
    "P": [f"VA8-P{i:02d}" for i in range(1, 13)],
    "RP": [f"VA8-RP{i:02d}" for i in range(1, 13)],
}
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
FAMILIES = {
    "R distance": ["VA8-R01", "VA8-R02"],
    "R hit window": ["VA8-R03", "VA8-R09", "VA8-R12"],
    "R distance and motion": ["VA8-R04", "VA8-R05"],
    "R reaction": ["VA8-R06", "VA8-R08", "VA8-R10"],
    "R motion": ["VA8-R07"],
    "R kill": ["VA8-R11"],
    "P armour": ["VA8-P01", "VA8-P09"],
    "P health": ["VA8-P02"],
    "P pickup order": ["VA8-P03", "VA8-P04"],
    "P push credit": ["VA8-P05", "VA8-P07", "VA8-P08"],
    "P armour and health": ["VA8-P06"],
    "P kill": ["VA8-P10", "VA8-P12"],
    "P teleport": ["VA8-P11"],
    "RP armour": ["VA8-RP01", "VA8-RP03", "VA8-RP07", "VA8-RP08"],
    "RP health": ["VA8-RP02", "VA8-RP04", "VA8-RP05", "VA8-RP11"],
    "RP armour and health": ["VA8-RP06", "VA8-RP09"],
    "RP kill": ["VA8-RP10"],
    "RP teleport": ["VA8-RP12"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_P = ("VA8-P05", "VA8-P07", "VA8-P08")
STRICT_A = ("VA8-P01", "VA8-P02", "VA8-P03", "VA8-P04", "VA8-P06", "VA8-P09", "VA8-P10", "VA8-P11", "VA8-P12")
STRICT_R_FROM_RP = tuple(CLASSES["RP"])
RESOURCE = tuple(CLASSES["P"] + CLASSES["RP"])
SPARES = []
assert len(CLS) == 36 and all(len(v) == 12 for v in CLASSES.values()) and ARMED == CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ", 1)[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 18
assert len(STRICT_P) == 3 and len(STRICT_A) == 9 and set(STRICT_P) | set(STRICT_A) == set(CLASSES["P"])

BWT = r"D:\wt\bugs-vortex_arena"
TAG = "bugs-vortex_arena-freeze1"
TAG_COMMIT = "b1424e15a91b1dbc0d6fce57edc952634e233897"
SPEC_REL = "ufa/adapters/vortex_arena/bugs/armed_set_2026-12-08.json"


def check_against_tag():
    """The class and family maps above must equal the spec AT THE FREEZE TAG; returns (tier, all ids, bits)."""
    import json
    import subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    assert list(sp.get("built_not_armed") or []) == SPARES
    cs = {c["id"]: c for c in sp["causes"]}
    assert len(cs) == 36
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert all(f"{cs[b]['class']} {cs[b]['family']}" == FAM_OF[b] for b in ARMED)
    bits = {c["id"]: int(c["bit"]) for c in sp["causes"]}
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, [c["id"] for c in sp["causes"]], bits


if __name__ == "__main__":
    tier, allc, bits = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ", 1)[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
