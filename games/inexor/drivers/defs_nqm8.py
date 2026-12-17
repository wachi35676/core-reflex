r"""Bug readings for the nquake eight arm mix check on the FREEZE2 set (2026-12-12). Fixed BEFORE any run of this check.

Source: tag bugs-nquake-freeze2 (42f6c2b5c) of D:\wt\bugs-nquake, spec ufa/adapters/nquake/bugs/armed_set_2026-12-09.json
(key "armed", the 30 ids in arming order; key "causes", class and tier), tracker ufa/adapters/nquake/bugs/custom_2026_12_09.py (the predicates).

ARMED and COUNTED: the 30 of the spec's armed key (R 10, P 10, RP 10), all armed, all counted. The spec holds 64 causes; the 19 spares
(R: R01, R02, R04, R05, R06, R12, R17; RP: RP05..RP15, RP17) and the 15 dropped (R03, P02, P08, P09, P12, P14..P19, RP16, RP22, RP25, RP26)
are never armed and are evaluated only to check that their channel numbers stay silent.

FAMILIES (descriptive): taken from the frozen record (BUGS-NQUAKE-2026-12-09-more.md section 1, "Families"), fixed from the predicate text
by the bug job, never from data: R rests on 2 base events of the spawn shotgun (shotgun hit: R07, R08, R09, R10, R11, R13, R14, R15, R18;
shotgun kill: R16); P rests on 4 map weapons plus backpack weapon (lightning gun: P01; rocket launcher: P03, P07; grenade launcher: P04,
P06, P10, P13; super nailgun: P05, P11; backpack weapon: P20); RP rests on 2 owned weapon prefixes (lightning gun: RP01, RP02, RP03, RP04,
RP18, RP19, RP20; rocket launcher: RP21, RP23, RP24). 9 families: R 2, P 5, RP 2.

STRICT READING (descriptive; D18, D30, D36, frozen record section 1 and section 8, BUG-SETS-SUMMARY-2026-12-10.md nquake row, "unchanged"
under the summary's recomputation): strict counts equal the frozen 10/10/10 A 0 (strict30 = all30, Pstrict = P, RPstrict = RP). The summary's
alt reading (10/9/10 A 1: NQ9-P13 read as A because the self-splash predicate is not ownership-filtered at step start) is reported as alt29
and Palt beside all30.
"""
CLASSES = {
    "R": ["NQ9-R07", "NQ9-R08", "NQ9-R09", "NQ9-R10", "NQ9-R11", "NQ9-R13", "NQ9-R14", "NQ9-R15", "NQ9-R16", "NQ9-R18"],
    "P": ["NQ9-P01", "NQ9-P03", "NQ9-P04", "NQ9-P05", "NQ9-P06", "NQ9-P07", "NQ9-P10", "NQ9-P11", "NQ9-P13", "NQ9-P20"],
    "RP": ["NQ9-RP18", "NQ9-RP19", "NQ9-RP20", "NQ9-RP21", "NQ9-RP23", "NQ9-RP24", "NQ9-RP01", "NQ9-RP02", "NQ9-RP03", "NQ9-RP04"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R shotgun hit": ["NQ9-R07", "NQ9-R08", "NQ9-R09", "NQ9-R10", "NQ9-R11", "NQ9-R13", "NQ9-R14", "NQ9-R15", "NQ9-R18"],
    "R shotgun kill": ["NQ9-R16"],
    "P lightning gun": ["NQ9-P01"],
    "P rocket launcher": ["NQ9-P03", "NQ9-P07"],
    "P grenade launcher": ["NQ9-P04", "NQ9-P06", "NQ9-P10", "NQ9-P13"],
    "P super nailgun": ["NQ9-P05", "NQ9-P11"],
    "P backpack weapon": ["NQ9-P20"],
    "RP lightning gun": ["NQ9-RP01", "NQ9-RP02", "NQ9-RP03", "NQ9-RP04", "NQ9-RP18", "NQ9-RP19", "NQ9-RP20"],
    "RP rocket launcher": ["NQ9-RP21", "NQ9-RP23", "NQ9-RP24"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ()
ALT_A = ("NQ9-P13",)
SPARES_EXPECTED = [
    "NQ9-R01", "NQ9-R02", "NQ9-R04", "NQ9-R05", "NQ9-R06", "NQ9-R12", "NQ9-R17",
    "NQ9-RP05", "NQ9-RP06", "NQ9-RP07", "NQ9-RP08", "NQ9-RP09", "NQ9-RP10", "NQ9-RP11",
    "NQ9-RP12", "NQ9-RP13", "NQ9-RP14", "NQ9-RP15", "NQ9-RP17",
]
DROPPED_EXPECTED = [
    "NQ9-R03", "NQ9-P02", "NQ9-P08", "NQ9-P09", "NQ9-P12",
    "NQ9-P14", "NQ9-P15", "NQ9-P16", "NQ9-P17", "NQ9-P18", "NQ9-P19",
    "NQ9-RP16", "NQ9-RP22", "NQ9-RP25", "NQ9-RP26",
]
UNARMED_EXPECTED = SPARES_EXPECTED + DROPPED_EXPECTED
# Given at every spawn in deathmatch 3 (InGameParams client.c 304-317: IT_AXE | IT_SHOTGUN, 25 shells, 0 nails/rockets/cells).
SPAWN_WEAPONS = ("shotgun", "axe")
PICKED_WEAPONS = ("super_shotgun", "nailgun", "super_nailgun", "grenade_launcher", "rocket_launcher", "lightning")
assert len(CLS) == 30 and all(len(v) == 10 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 9
BWT = r"D:\wt\bugs-nquake"
TAG = "bugs-nquake-freeze2"
TAG_PREFIX = "42f6c2b5c"
SPEC_REL = "ufa/adapters/nquake/bugs/armed_set_2026-12-09.json"
HARNESS_REL = "bugs-work/more9/nq9_harness.py"
HARNESS_LF_SHA = "5604a7c821a2b5c49f90422818b71afbe47f47298dcdff7c3591bdf7ea851f6c"
KEY_FILES = [
    "ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/nquake/__init__.py",
    "ufa/adapters/nquake/bugs/__init__.py",
    "ufa/adapters/nquake/bugs/custom_2026_12_09.py", SPEC_REL, HARNESS_REL,
]
KEY_DIRS = ["ufa/bugs"]
NOT_IMPORTED = ["ufa.adapters.nquake.bugs.custom_2026_12_03", "ufa.adapters.nquake.bugs.custom"]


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
    spares_flat = [b for vs in sp["spares"].values() for b in vs]
    dropped_flat = list(sp["dropped"].keys())
    assert sorted(spares_flat) == sorted(SPARES_EXPECTED), (spares_flat, SPARES_EXPECTED)
    assert sorted(dropped_flat) == sorted(DROPPED_EXPECTED), (dropped_flat, DROPPED_EXPECTED)
    assert sp["strict_counts"]["R"] == 10 and sp["strict_counts"]["P"] == 10 and sp["strict_counts"]["RP"] == 10
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 64 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
