r"""Bug readings for the linkinland eight arm mix check on the FREEZE1 set (2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-linkinland-freeze1 (64e9a63d9) of D:\wt\bugs-linkinland, spec ufa/adapters/linkinland/bugs/armed_set_2026-12-08.json
(key "armed", the 18 ids in arming order; key "causes", class and tier; key "set_aside", the 4 built but never armed causes), plugin
ufa/adapters/linkinland/bugs/custom_2026_12_08.py (the predicates, IDS order and the bit layout of extra.shots / extra.objects_destroyed).

ARMED and COUNTED: the 18 of the spec's armed key (R 6, P 6, RP 6), all armed, all counted. The spec holds 22 causes; the 4 set aside
(LL8-P05, LL8-P08, LL8-P09, LL8-RP07) are never armed and are evaluated only to check that their bits stay silent.

FAMILIES (descriptive, 11, the bug record section 1, by mechanic): far kill (R01, RP01), streak (R02, RP02), fresh monster (R03, RP04),
kill burst (R04, RP03, RP06), moving kill (R05, RP05), air kill (R06), magazine cycle (P01, P02), crate kit reload (P03), kit (P04),
reload then crate (P06), crate (P07). Families here mix kinds (the record's own grouping), so famR, famP, famRP count the families of
the bugs of each kind found.

STRICT READING (descriptive; D30, D36, D39, D54; BUG-SETS-SUMMARY-2026-12-10.md linkinland row "strict new 12/1/0 A5"): LL8-P01, P03,
P04, P06, P07 read as A; every RP (RP01..RP06) reads as R; strict counts R 12, P 1 (P02), RP 0, A 5. "strict13" counts the 13 non A
bugs, "Pstrict" the 1 strict P (P02), "RPstrict" 0 by construction. The alternative reading in the summary (6/4/6 A2) is printed there.
"""
CLASSES = {
    "R": ["LL8-R01", "LL8-R02", "LL8-R03", "LL8-R04", "LL8-R05", "LL8-R06"],
    "P": ["LL8-P01", "LL8-P02", "LL8-P03", "LL8-P04", "LL8-P06", "LL8-P07"],
    "RP": ["LL8-RP01", "LL8-RP02", "LL8-RP03", "LL8-RP04", "LL8-RP05", "LL8-RP06"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "far kill": ["LL8-R01", "LL8-RP01"],
    "streak": ["LL8-R02", "LL8-RP02"],
    "fresh monster": ["LL8-R03", "LL8-RP04"],
    "kill burst": ["LL8-R04", "LL8-RP03", "LL8-RP06"],
    "moving kill": ["LL8-R05", "LL8-RP05"],
    "air kill": ["LL8-R06"],
    "magazine cycle": ["LL8-P01", "LL8-P02"],
    "crate kit reload": ["LL8-P03"],
    "kit": ["LL8-P04"],
    "reload then crate": ["LL8-P06"],
    "crate": ["LL8-P07"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("LL8-P01", "LL8-P03", "LL8-P04", "LL8-P06", "LL8-P07")
STRICT_R_FROM_RP = tuple(CLASSES["RP"])
UNARMED_EXPECTED = ["LL8-P05", "LL8-P08", "LL8-P09", "LL8-RP07"]
assert len(CLS) == 18 and all(len(v) == 6 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert len(FAMILIES) == 11
BWT = r"D:\wt\bugs-linkinland"
TAG = "bugs-linkinland-freeze1"
SPEC_REL = "ufa/adapters/linkinland/bugs/armed_set_2026-12-08.json"


def check_against_tag():
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids)."""
    import json, subprocess
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    allc = [c["id"] for c in sp["causes"]]
    assert sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED), allc
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
