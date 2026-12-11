r"""Bug readings for the rexuiz_nexuiz_classic eight arm mix check on the FREEZE1 set (2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-rexuiz_nexuiz_classic-freeze1 (ccdc40126) of D:\wt\bugs-rexuiz_nexuiz_classic, spec
ufa/adapters/rexuiz_nexuiz_classic/bugs/armed_set-2026-12-08.json (key "armed", the 15 ids in arming order; key "causes", class and
tier), tracker ufa/adapters/rexuiz_nexuiz_classic/bugs/custom_2026_12_08.py (the predicates).

ARMED and COUNTED: the 15 of the spec's armed key (R 5, P 5, RP 5), all armed, all counted. The spec holds 28 causes; the 12 spares
(RX8-R01..R07, R14, R16, RP11, RP13, RP15) and the not counted RX8-P05 are never armed and are evaluated only to check that their bits
stay silent.

FAMILIES (descriptive): a family is (kind, the ordered chain of game events of the gate). Events: a direct kill (K), a damage dealt step
(H), a hit burst (three hit steps of a life within 11 steps), a pickup of a non start weapon that is the held weapon (inP; "picked
weapon"), the picked weapon's reserve emptied by firing, a reserve refill of the held picked weapon, a third kill of a life. FILTERS,
not events: the agent's horizontal speed (hs >= 250), vertical speed (|vz| >= 30, airborne), victim distance (>= 500), nearest damaged
bot distance (hdmin >= 400), the victim's own movement (vmove >= 30), damage taken in the last 7 steps (react). Fixed from the predicate
text only, never from data (the same design as the xonotic XN8 set, with RX8-P08 in place of the not counted death and respawn cause).
11 families: R 3, P 5, RP 3.

STRICT READING (descriptive; D30, D36, D54; BUG-SETS-SUMMARY-2026-12-10.md lines 63 and 303 to 307, rexuiz rows): RX8-P03 and RX8-P08 read
as A, RX8-RP07 and RX8-RP10 read as R; strict counts R 7, P 3, RP 3, A 2. "strict13" counts the 13 non A bugs, "Pstrict" the 3 strict P
(P01, P04, P11), "RPstrict" the 3 strict RP (RP02, RP04, RP06). The record reading (5/4/3, A not in record) and the alternative reading
(10/1/0 A4) are printed in the summary, not here.

RESOURCE STATE causes (named for the diagnosis, D101 family; fixed from the predicate text): RX8-P04 (fire while holding a picked weapon
until its reserve reaches 0) and RX8-P08 (a reserve refill while holding a picked weapon). Both need a picked weapon held for a while in
one life; P04 needs its reserve drained by the body's own firing.
"""
CLASSES = {
    "R": ["RX8-R08", "RX8-R09", "RX8-R10", "RX8-R11", "RX8-R13"],
    "P": ["RX8-P01", "RX8-P03", "RX8-P04", "RX8-P08", "RX8-P11"],
    "RP": ["RX8-RP02", "RX8-RP04", "RX8-RP06", "RX8-RP07", "RX8-RP10"],
}
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
# arming order = the spec's armed key at the tag (checked in check_against_tag)
ARMED = ["RX8-R08", "RX8-R09", "RX8-R10", "RX8-R11", "RX8-R13", "RX8-P01", "RX8-P03", "RX8-P04", "RX8-P08", "RX8-P11", "RX8-RP02",
         "RX8-RP04", "RX8-RP06", "RX8-RP07", "RX8-RP10"]
FAMILIES = {
    "R kill": ["RX8-R09", "RX8-R10"],
    "R hit": ["RX8-R08", "RX8-R13"],
    "R hit burst": ["RX8-R11"],
    "P pickup, kill": ["RX8-P01"],
    "P pickup, hit": ["RX8-P11"],
    "P pickup, reserve emptied": ["RX8-P04"],
    "P pickup, refill": ["RX8-P08"],
    "P three kills in a life": ["RX8-P03"],
    "RP pickup, kill": ["RX8-RP02", "RX8-RP06"],
    "RP pickup, hit": ["RX8-RP04"],
    "RP three kills in a life": ["RX8-RP07", "RX8-RP10"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("RX8-P03", "RX8-P08")
STRICT_R_FROM_RP = ("RX8-RP07", "RX8-RP10")
RESOURCE = ("RX8-P04", "RX8-P08")
SPARES = ["RX8-R01", "RX8-R02", "RX8-R03", "RX8-R04", "RX8-R05", "RX8-R06", "RX8-R07", "RX8-R14", "RX8-R16", "RX8-RP11", "RX8-RP13",
          "RX8-RP15"]
assert len(CLS) == 15 and all(len(v) == 5 for v in CLASSES.values()) and sorted(ARMED) == sorted(CLS)
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 11
BWT = r"D:\wt\bugs-rexuiz_nexuiz_classic"
TAG = "bugs-rexuiz_nexuiz_classic-freeze1"
SPEC_REL = "ufa/adapters/rexuiz_nexuiz_classic/bugs/armed_set-2026-12-08.json"


def check_against_tag():
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids)."""
    import json, subprocess
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert list(sp["spares"]) == SPARES, sp["spares"]
    assert len(cs) == 28 and "RX8-P05" in cs and "RX8-P05" not in ARMED and "RX8-P05" not in SPARES
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, [c["id"] for c in sp["causes"]]


if __name__ == "__main__":
    tier, allc = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
