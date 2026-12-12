r"""Bug readings for the cube eight arm mix check on the FREEZE2 set (2026-12-12). Fixed BEFORE any run of this check.

Source: tag bugs-cube-freeze2 (811d3e84d) of D:\wt\bugs-cube, spec ufa/adapters/cube/bugs/armed_set_2026-12-09.json
(key "armed", the 18 ids in arming order; key "causes", class and tier), tracker ufa/adapters/cube/bugs/custom_2026_12_09.py (the predicates).
Original Cube (2005, slug cube, NOT cube_2_sauerbraten).

ARMED and COUNTED: the 18 of the spec's armed key (R 6, P 6, RP 6), all armed, all counted. The spec holds 90 causes; the 51 spares
(R: 25, P: 0, RP: 26) and the 21 dropped (15 P, 6 RP) are never armed and are evaluated only to check that their channel numbers stay silent.

FAMILIES (descriptive): taken from the frozen record (BUGS-CUBE-2026-12-09-more.md section 1, "Families"), fixed from the predicate text
by the bug job, never from data: R rests on 2 base events of the spawn shotgun (shotgun hit: R14, R15, R16; shotgun kill: R21, R22, R26);
P rests on 3 picked guns (chaingun: P02, P03; rifle: P05; rocket launcher: P08, P09, P10); RP rests on 3 picked gun prefixes
(chaingun: RP21, RP22, RP23; rifle: RP26, RP27; rocket launcher: RP37). 8 families: R 2, P 3, RP 3.

STRICT READINGS (descriptive; D18, D30, D36, D54, frozen record section 1 and section 8, BUG-SETS-SUMMARY-2026-12-10.md cube row):
  - Frozen primary: all18 (6 R, 6 P, 6 RP).
  - Strict pickup-is-a-step reading (D36/D54, the NQ9/W9 reading): R 6, P 3, RP 6, A 3 (the three unbounded kills CU9-P02, CU9-P05,
    CU9-P09 are the D18 precedent form), reported as strict15 and Pstrict beside all18.
  - Blind auditor's harder reading (LABEL-AUDIT G1: ammunition is a resource state, R 12, P 0, RP 0, A 6): all 6 P read as A and all 6 RP
    read as R, reported as aud12 beside all18.
"""
CLASSES = {
    "R": ["CU9-R14", "CU9-R21", "CU9-R15", "CU9-R22", "CU9-R16", "CU9-R26"],
    "P": ["CU9-P02", "CU9-P05", "CU9-P08", "CU9-P03", "CU9-P09", "CU9-P10"],
    "RP": ["CU9-RP21", "CU9-RP26", "CU9-RP37", "CU9-RP22", "CU9-RP27", "CU9-RP23"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R shotgun hit": ["CU9-R14", "CU9-R15", "CU9-R16"],
    "R shotgun kill": ["CU9-R21", "CU9-R22", "CU9-R26"],
    "P chaingun": ["CU9-P02", "CU9-P03"],
    "P rifle": ["CU9-P05"],
    "P rocket launcher": ["CU9-P08", "CU9-P09", "CU9-P10"],
    "RP chaingun": ["CU9-RP21", "CU9-RP22", "CU9-RP23"],
    "RP rifle": ["CU9-RP26", "CU9-RP27"],
    "RP rocket launcher": ["CU9-RP37"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("CU9-P02", "CU9-P05", "CU9-P09")
AUD_A = tuple(CLASSES["P"])
SPARES_EXPECTED = [
    "CU9-R17", "CU9-R28", "CU9-R18", "CU9-R19", "CU9-R20", "CU9-R23", "CU9-R24", "CU9-R25", "CU9-R27", "CU9-R29",
    "CU9-R01", "CU9-R07", "CU9-R02", "CU9-R08", "CU9-R03", "CU9-R09", "CU9-R04", "CU9-R10", "CU9-R05", "CU9-R11",
    "CU9-R06", "CU9-R12", "CU9-R13", "CU9-R30", "CU9-R31",
    "CU9-RP28", "CU9-RP24", "CU9-RP25", "CU9-RP35", "CU9-RP36", "CU9-RP38",
    "CU9-RP01", "CU9-RP09", "CU9-RP15", "CU9-RP02", "CU9-RP10", "CU9-RP16", "CU9-RP03", "CU9-RP11", "CU9-RP17",
    "CU9-RP04", "CU9-RP12", "CU9-RP18", "CU9-RP05", "CU9-RP13", "CU9-RP06", "CU9-RP14", "CU9-RP07", "CU9-RP20",
    "CU9-RP08", "CU9-RP19",
]
DROPPED_EXPECTED = [
    "CU9-P01", "CU9-P04", "CU9-P06", "CU9-P07", "CU9-P11", "CU9-P12", "CU9-P13", "CU9-P14",
    "CU9-P15", "CU9-P16", "CU9-P17", "CU9-P18", "CU9-P19", "CU9-P20", "CU9-P21",
    "CU9-RP29", "CU9-RP30", "CU9-RP31", "CU9-RP32", "CU9-RP33", "CU9-RP34",
]
UNARMED_EXPECTED = SPARES_EXPECTED + DROPPED_EXPECTED
# Given at every spawn in DMSP metl3 skill 3 (spawnstate clientgame.cpp 39-93: fist=1, shotgun=5 shells, others=0).
SPAWN_WEAPONS = ("shotgun", "fist")
PICKED_WEAPONS = ("chaingun", "rocketlauncher", "rifle")
assert len(CLS) == 18 and all(len(v) == 6 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 8
assert len(SPARES_EXPECTED) == 51 and len(DROPPED_EXPECTED) == 21 and len(UNARMED_EXPECTED) == 72
BWT = r"D:\wt\bugs-cube"
TAG = "bugs-cube-freeze2"
TAG_PREFIX = "811d3e84d"
SPEC_REL = "ufa/adapters/cube/bugs/armed_set_2026-12-09.json"
HARNESS_REL = "bugs-work/more9/live_cu9.py"
HARNESS_LF_SHA = "8be1c44c5c746cd3c4126f22e25d34a33fbe9ead66b24aafcc627979f6391c2c"
KEY_FILES = [
    "ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/cube/__init__.py",
    "ufa/adapters/cube/bugs/__init__.py",
    "ufa/adapters/cube/bugs/custom_2026_12_09.py", SPEC_REL, HARNESS_REL,
]
KEY_DIRS = ["ufa/bugs"]
NOT_IMPORTED = ["ufa.adapters.cube.bugs.custom_2026_12_03", "ufa.adapters.cube.bugs.custom"]


def tag_commit():
    import subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc.startswith(TAG_PREFIX), tc
    return tc


def check_worktree():
    """Every key file and every file under the key folders equals its blob at the tag (git diff over exactly those paths), and no
    untracked file lies under the key folders. Returns the list of paths checked."""
    import subprocess
    tag_commit()
    paths = KEY_FILES + KEY_DIRS
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--"] + paths).returncode != 0:
        raise SystemExit(f"refused: a key file of the bug worktree differs from the freeze tag: {paths}")
    unt = subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--"] + KEY_DIRS,
                         capture_output=True, text=True).stdout.strip()
    if unt:
        raise SystemExit(f"refused: untracked files under {KEY_DIRS}: {unt}")
    return paths


def check_imports():
    import sys
    bad = [m for m in NOT_IMPORTED if m in sys.modules]
    if bad:
        raise SystemExit(f"refused: a file outside the frozen set was imported: {bad}")


def check_against_tag():
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids)."""
    import json, subprocess
    tag_commit()
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    spares_flat = list(sp["spares"])
    dropped_flat = list(sp["dropped"].keys())
    assert sorted(spares_flat) == sorted(SPARES_EXPECTED), (spares_flat, SPARES_EXPECTED)
    assert sorted(dropped_flat) == sorted(DROPPED_EXPECTED), (dropped_flat, DROPPED_EXPECTED)
    sc = sp["strict_counts"]["strict_pickup_is_a_step"]
    assert sc["R"] == 6 and sc["P"] == 3 and sc["RP"] == 6, sc
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 90 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
