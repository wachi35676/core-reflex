r"""Bug readings for the xonotic eight arm mix check on the FREEZE1 set (2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-xonotic-freeze1 (6c26a94d1) of D:\wt\bugs-xonotic, spec ufa/adapters/xonotic/bugs/armed_set-2026-12-08.json (key "armed",
the 15 ids in arming order; key "causes", class and tier), tracker ufa/adapters/xonotic/bugs/custom_2026_12_08.py (the predicates).

ARMED and COUNTED: the 15 of the spec's armed key (R 5, P 5, RP 5), all armed, all counted. The spec holds 22 causes; the 7 spare R
(XN8-R01..R07) are never armed and are evaluated only to check that their bits stay silent.

FAMILIES (descriptive): a family is (kind, the ordered chain of game events of the gate). Events: a kill credit (K), a damage dealt step
(H), a hit burst (three hit steps of a life within 11 steps), a pickup of a non start weapon that is the held weapon (inP; "picked
weapon"), the picked weapon's reserve emptied by firing, a death then the respawn while the last held weapon was a picked one, a third
kill of a life. FILTERS, not events: the agent's horizontal speed (hs >= 250), vertical speed (|vz| >= 30, airborne), victim distance
(>= 500 or >= 640), nearest damaged bot distance (hdmin >= 400), the victim's own movement (vmove >= 30), damage taken in the last 7
steps (react). Fixed from the predicate text only, never from data. 11 families: R 3, P 5, RP 3.

STRICT READING (descriptive; D30, D36, D54; BUG-SETS-SUMMARY-2026-12-10.md, xonotic rows): XN8-P03 and XN8-P05 read as A, XN8-RP07 and
XN8-RP10 read as R; strict counts R 7, P 3, RP 3, A 2. "strict13" counts the 13 non A bugs, "Pstrict" the 3 strict P (P01, P04, P11),
"RPstrict" the 3 strict RP (RP02, RP04, RP06). The alternative reading in the summary (10/1/0 A4) is printed there, not here.
"""
CLASSES = {
    "R": ["XN8-R08", "XN8-R09", "XN8-R10", "XN8-R11", "XN8-R13"],
    "P": ["XN8-P01", "XN8-P03", "XN8-P04", "XN8-P05", "XN8-P11"],
    "RP": ["XN8-RP02", "XN8-RP04", "XN8-RP06", "XN8-RP07", "XN8-RP10"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R kill": ["XN8-R09", "XN8-R10"],
    "R hit": ["XN8-R08", "XN8-R13"],
    "R hit burst": ["XN8-R11"],
    "P pickup, kill": ["XN8-P01"],
    "P pickup, hit": ["XN8-P11"],
    "P pickup, reserve emptied": ["XN8-P04"],
    "P pickup, death, respawn": ["XN8-P05"],
    "P three kills in a life": ["XN8-P03"],
    "RP pickup, kill": ["XN8-RP02", "XN8-RP06"],
    "RP pickup, hit": ["XN8-RP04"],
    "RP three kills in a life": ["XN8-RP07", "XN8-RP10"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("XN8-P03", "XN8-P05")
STRICT_R_FROM_RP = ("XN8-RP07", "XN8-RP10")
assert len(CLS) == 15 and all(len(v) == 5 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 11
BWT = r"D:\wt\bugs-xonotic"
TAG = "bugs-xonotic-freeze1"
SPEC_REL = "ufa/adapters/xonotic/bugs/armed_set-2026-12-08.json"


def check_against_tag():
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids)."""
    import json, subprocess
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert sorted(sp["spares"]) == [f"XN8-R0{i}" for i in range(1, 8)]
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, [c["id"] for c in sp["causes"]]


if __name__ == "__main__":
    tier, allc = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
