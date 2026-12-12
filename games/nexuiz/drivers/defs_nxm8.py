r"""Bug readings for the nexuiz eight arm mix check on the FREEZE1 set (2026-12-13). Fixed BEFORE any run of this check.

Source: tag bugs-nexuiz-freeze1 (50e20e53b) of D:\wt\bugs-nexuiz, spec ufa/adapters/nexuiz/bugs/armed_set-2026-12-10.json (key
"armed", the 18 ids in arming order; key "causes", class and tier), tracker ufa/adapters/nexuiz/bugs/custom_2026_12_10.py (the
predicates; ported unchanged from the Rexuiz RX8 set, ids renamed, evaluator in the DarkPlaces engine, D41).

ARMED and COUNTED: the 18 of the spec's armed key (R 6, P 6, RP 6), all armed, all counted. The spec holds 28 causes; the 10 spares
(NX10-R01..R07, R16, RP13, RP15) are never armed and are evaluated only to check that their bits stay silent. No cause is "not counted".

FAMILIES (descriptive): a family is (kind, the ordered chain of game events of the gate), the design the xonotic XN8 and rexuiz RX8
checks used. Events: a direct kill (K), a damage dealt step (H), a hit burst (three hit steps of a life within 11 steps), a pickup of
a non start weapon that is the held weapon (inP; "picked weapon"), the picked weapon's reserve emptied by firing, a reserve refill of
the held picked weapon, a third kill of a life, a death while holding a picked weapon followed by the respawn. FILTERS, not events:
the agent's horizontal speed (hs >= 250), vertical speed (|vz| >= 30, airborne), victim distance (>= 500), nearest damaged bot
distance (hdmin >= 400), the victim's own movement (vmove >= 30), damage taken in the last 7 steps (react). Fixed from the predicate
text only, never from data. 12 families: R 3, P 6, RP 3. (The bug record's own dependency column groups R as hit events and kill
events, and RP by prefix plus filter; that grouping is not used here so the reading matches the RX8 and XN8 checks.)

STRICT READING (descriptive; D18, D30, D36; BUGS-NEXUIZ-2026-12-10-more.md section 3.1, BUG-SETS-SUMMARY-2026-12-10.md nexuiz rows):
NX10-P03, NX10-P05 and NX10-P08 read as A, NX10-RP07 and NX10-RP10 read as R; strict counts R 8, P 3, RP 4, A 3. "strict15" counts the
15 non A bugs, "Pstrict" the 3 strict P (P01, P04, P11), "RPstrict" the 4 strict RP (RP02, RP04, RP06, RP11).

RESOURCE STATE causes (named for the diagnosis, D101 family; fixed from the predicate text): NX10-P04 (fire while holding a picked
weapon until its reserve reaches 0) and NX10-P08 (a reserve refill while holding a picked weapon). Both need a picked weapon held
for a while in one life; P04 needs its reserve drained by the body's own firing. DEATH STATE cause (named apart): NX10-P05 (respawn
after a life that ended while holding a weapon picked up in it).
"""
CLASSES = {
    "R": ["NX10-R08", "NX10-R09", "NX10-R10", "NX10-R11", "NX10-R13", "NX10-R14"],
    "P": ["NX10-P01", "NX10-P03", "NX10-P04", "NX10-P05", "NX10-P08", "NX10-P11"],
    "RP": ["NX10-RP02", "NX10-RP04", "NX10-RP06", "NX10-RP07", "NX10-RP10", "NX10-RP11"],
}
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
# arming order = the spec's armed key at the tag (checked in check_against_tag); the runner F3 "all" option passes this order too
ARMED = ["NX10-R08", "NX10-R09", "NX10-R10", "NX10-R11", "NX10-R13", "NX10-R14", "NX10-P01", "NX10-P03", "NX10-P04", "NX10-P05",
         "NX10-P08", "NX10-P11", "NX10-RP02", "NX10-RP04", "NX10-RP06", "NX10-RP07", "NX10-RP10", "NX10-RP11"]
FAMILIES = {
    "R kill": ["NX10-R09", "NX10-R10"],
    "R hit": ["NX10-R08", "NX10-R13", "NX10-R14"],
    "R hit burst": ["NX10-R11"],
    "P pickup, kill": ["NX10-P01"],
    "P pickup, hit": ["NX10-P11"],
    "P pickup, reserve emptied": ["NX10-P04"],
    "P pickup, refill": ["NX10-P08"],
    "P three kills in a life": ["NX10-P03"],
    "P death holding a picked weapon, respawn": ["NX10-P05"],
    "RP pickup, kill": ["NX10-RP02", "NX10-RP06"],
    "RP pickup, hit": ["NX10-RP04", "NX10-RP11"],
    "RP three kills in a life": ["NX10-RP07", "NX10-RP10"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("NX10-P03", "NX10-P05", "NX10-P08")
STRICT_R_FROM_RP = ("NX10-RP07", "NX10-RP10")
RESOURCE = ("NX10-P04", "NX10-P08")
DEATH_STATE = ("NX10-P05",)
SPARES = ["NX10-R01", "NX10-R02", "NX10-R03", "NX10-R04", "NX10-R05", "NX10-R06", "NX10-R07", "NX10-R16", "NX10-RP13", "NX10-RP15"]
# the engine's arming record (server log, one line per reset): bit n = cause n of the spec list; 18 armed ids -> 000003ffdf80
MASK_ARMED = "000003ffdf80"
MASK_NONE = "000000000000"
assert len(CLS) == 18 and all(len(v) == 6 for v in CLASSES.values()) and sorted(ARMED) == sorted(CLS)
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 12
BWT = r"D:\wt\bugs-nexuiz"
TAG = "bugs-nexuiz-freeze1"
SPEC_REL = "ufa/adapters/nexuiz/bugs/armed_set-2026-12-10.json"


def check_against_tag():
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids)."""
    import json, subprocess
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert list(sp["spares"]) == SPARES, sp["spares"]
    assert len(cs) == 28 and not sp.get("not_counted")
    ids = [c["id"] for c in sp["causes"]]
    mask = sum(1 << ids.index(b) for b in ARMED)
    assert f"{mask:012x}" == MASK_ARMED, f"{mask:012x}"
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, ids


if __name__ == "__main__":
    tier, allc = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
