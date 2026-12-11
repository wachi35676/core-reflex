r"""Bug readings for the chaosesque_anthology eight arm mix check on the FREEZE1 set (2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-chaosesque_anthology-freeze1 (236046e88) of D:\wt\bugs-chaosesque_anthology, spec
ufa/adapters/chaosesque_anthology/bugs/armed_set-2026-12-08.json (key "armed", the 15 ids in arming order; key "causes", class and
tier), tracker ufa/adapters/chaosesque_anthology/bugs/custom_2026_12_08.py (the predicates).

ARMED and COUNTED: the 15 of the spec's armed key (R 5, P 5, RP 5; complex tier R 5, P 3, RP 5), all armed, all counted. The spec holds
28 causes; the 12 spares (CE8-R01..R07, R13, R14, RP27, RP28, RP30) and the not counted CE8-P21 (F8 random rate 0.667) are never armed
and are evaluated only to check that their bits stay silent.

FAMILIES (descriptive): a family is (kind, the ordered chain of game events of the gate). Events: a direct kill (K), a damage dealt step
(H), a hit burst (three hit steps of a life within 11 steps), a third kill of a life (lifekills >= 3), a completed pistol reload held
(magR), a pickup of a non start weapon held (inP), and a shot (fire). FILTERS, not events: horizontal speed (hs >= 250), vertical speed
(|vz| >= 30, airborne), victim distance (vdist >= 500), nearest damaged bot distance (hdmin >= 400), victim movement (vmove >= 30),
damage taken in the last 7 steps (react). Fixed from the predicate text only, never from data. 11 families: R 3, P 5, RP 3.

STRICT READING (descriptive; D30, D36, D39, D54; BUG-SETS-SUMMARY-2026-12-10.md lines 67 and 312 to 317): CE8-P15, P17, P18 read as A;
CE8-RP22..RP26 read as R; strict counts R 10, P 2 (P20, P31), RP 0, A 3. "strict12" counts the 12 non A bugs, "Pstrict" the 2 strict P
(P20, P31), "RPstrict" the 0 strict RP (kept for uniform reporting; always 0 by construction). Strict RP 0 is noted per D30 (not flagged).

RESOURCE STATE causes (named for the diagnosis, D101 family; fixed from the predicate text): the reloaded pistol magazine chain
(CE8-P17, CE8-P18, CE8-RP24, CE8-RP25, CE8-RP26: fire pistol, complete reload in this life, then hit or kill with reloaded pistol held)
and the picked weapon held chain (CE8-P20, CE8-P31: pick up a weapon in this life and fire or hit with it held).
"""
CLASSES = {
    "R": ["CE8-R08", "CE8-R09", "CE8-R10", "CE8-R11", "CE8-R12"],
    "P": ["CE8-P15", "CE8-P17", "CE8-P18", "CE8-P20", "CE8-P31"],
    "RP": ["CE8-RP22", "CE8-RP23", "CE8-RP24", "CE8-RP25", "CE8-RP26"],
}
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
# arming order = the spec's armed key at the tag (checked in check_against_tag; note CE8-P31 is last)
ARMED = [
    "CE8-R08", "CE8-R09", "CE8-R10", "CE8-R11", "CE8-R12",
    "CE8-P15", "CE8-P17", "CE8-P18", "CE8-P20",
    "CE8-RP22", "CE8-RP23", "CE8-RP24", "CE8-RP25", "CE8-RP26",
    "CE8-P31",
]
FAMILIES = {
    "R hit": ["CE8-R08", "CE8-R12"],
    "R kill": ["CE8-R09", "CE8-R10"],
    "R hit burst": ["CE8-R11"],
    "P three kills in a life": ["CE8-P15"],
    "P reload, kill": ["CE8-P17"],
    "P reload, hit": ["CE8-P18"],
    "P pickup, fire": ["CE8-P20"],
    "P pickup, hit": ["CE8-P31"],
    "RP three kills in a life": ["CE8-RP22", "CE8-RP23"],
    "RP reload, kill": ["CE8-RP24"],
    "RP reload, hit": ["CE8-RP25", "CE8-RP26"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("CE8-P15", "CE8-P17", "CE8-P18")
STRICT_R_FROM_RP = ("CE8-RP22", "CE8-RP23", "CE8-RP24", "CE8-RP25", "CE8-RP26")
RESOURCE = ("CE8-P17", "CE8-P18", "CE8-P20", "CE8-P31", "CE8-RP24", "CE8-RP25", "CE8-RP26")
SPARES = [
    "CE8-R01", "CE8-R02", "CE8-R03", "CE8-R04", "CE8-R05", "CE8-R06", "CE8-R07",
    "CE8-R13", "CE8-R14", "CE8-RP27", "CE8-RP28", "CE8-RP30",
]
assert len(CLS) == 15 and all(len(v) == 5 for v in CLASSES.values()) and sorted(ARMED) == sorted(CLS)
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 11
BWT = r"D:\wt\bugs-chaosesque_anthology"
TAG = "bugs-chaosesque_anthology-freeze1"
TAG_COMMIT = "236046e887169e98c83d9dbeadd472fbb26ad5bf"
SPEC_REL = "ufa/adapters/chaosesque_anthology/bugs/armed_set-2026-12-08.json"
TRACKER_REL = "ufa/adapters/chaosesque_anthology/bugs/custom_2026_12_08.py"


def check_against_tag():
    """Verify tag commit, spec file, tracker file, ufa/bugs framework, armed order, classes, spares and 28 causes."""
    import json, subprocess
    from pathlib import Path
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    # Verify ufa/bugs and the CE8 spec and tracker equal the freeze tag (note: the unused 2026-12-03 custom.py carries a pre-existing dirty diff)
    for rel in ("ufa/bugs", SPEC_REL, TRACKER_REL):
        r = subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", rel])
        assert r.returncode == 0, f"bug worktree differs from {TAG} on {rel}"
    untr = subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip()
    assert not untr, f"untracked files under ufa: {untr}"
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    disk = (Path(BWT) / SPEC_REL).read_bytes()
    assert disk.replace(b"\r\n", b"\n") == t.replace(b"\r\n", b"\n"), "spec on disk differs from tag"
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert list(sp["spares"]) == SPARES, sp["spares"]
    assert len(cs) == 28 and "CE8-P21" in cs and "CE8-P21" not in ARMED and "CE8-P21" not in SPARES
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, [c["id"] for c in sp["causes"]]


if __name__ == "__main__":
    tier, allc = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
