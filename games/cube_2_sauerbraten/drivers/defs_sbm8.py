r"""Bug readings for the cube_2_sauerbraten eight arm mix check on the FREEZE1 set (2026-12-13). Fixed BEFORE any run of this check.

Source: tag bugs-cube_2_sauerbraten-freeze1 (d498ffbf3) of D:\wt\bugs-cube_2_sauerbraten, spec
ufa/adapters/cube_2_sauerbraten/bugs/armed_set_2026-12-10.json (key "armed", the 36 ids in arming order; key "causes", class and
tier), tracker ufa/adapters/cube_2_sauerbraten/bugs/custom_2026_12_10.py (the predicates). Cube 2 Sauerbraten (slug
cube_2_sauerbraten, NOT the original Cube 2005 whose slug is cube).

ARMED and COUNTED: the 36 of the spec's armed key (R 12, P 12, RP 12), all armed, all counted. The spec holds 51 built causes; the 4
spares (SB-R12, SB-RP15, SB-RP11, SB-RP03) and the 11 dropped (3 of them struck by the blind audit) are never armed and are evaluated only
to check that their channel numbers stay silent.

FAMILIES (descriptive): taken from the frozen record (BUGS-CUBE_2_SAUERBRATEN-2026-12-10-more.md section 1, "Families"), fixed from the
predicate text by the bug job, never from data: R rests on 2 base events of the spawn pistol (pistol hit: R01, R03, R08, R09, R13, R15;
pistol kill: R04, R05, R06, R07, R10, R14); P rests on 4 picked guns and the grenade launcher refill (shotgun: P01, P02, P03; chaingun:
P04, P05, P06; rocket launcher: P07, P08; rifle: P10, P11, P12; grenade launcher: P13); RP rests on the 4 gun prefixes (shotgun: RP01,
RP02, RP04; chaingun: RP05, RP06, RP07, RP08; rocket launcher: RP10, RP12; rifle: RP13, RP14, RP16). 11 families: R 2, P 5, RP 4.

STRICT READINGS (descriptive; D18, D30, D36, frozen record section 1 and section 10, BUG-SETS-SUMMARY-2026-12-10.md cube_2_sauerbraten
row): frozen primary all36 (12 / 12 / 12, also the strict D36 reading); the Cube CU9 convention (unbounded kills after a pickup read as
the D18 precedent form: SB-P02, SB-P05, SB-P08, SB-P11) gives 12 / 8 / 12, reported as strict32 and Pstrict beside all36. Complex tier
(spec field "tier"): R 10, P 0, RP 11, reported as cx.
"""
CLASSES = {
    "R": ["SB-R05", "SB-R08", "SB-R10", "SB-R13", "SB-R03", "SB-R07", "SB-R01", "SB-R06", "SB-R04", "SB-R15", "SB-R14", "SB-R09"],
    "P": ["SB-P04", "SB-P13", "SB-P10", "SB-P07", "SB-P01", "SB-P05", "SB-P11", "SB-P08", "SB-P02", "SB-P06", "SB-P12", "SB-P03"],
    "RP": ["SB-RP05", "SB-RP13", "SB-RP10", "SB-RP01", "SB-RP06", "SB-RP14", "SB-RP12", "SB-RP02", "SB-RP08", "SB-RP16", "SB-RP04",
           "SB-RP07"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R pistol hit": ["SB-R01", "SB-R03", "SB-R08", "SB-R09", "SB-R13", "SB-R15"],
    "R pistol kill": ["SB-R04", "SB-R05", "SB-R06", "SB-R07", "SB-R10", "SB-R14"],
    "P shotgun": ["SB-P01", "SB-P02", "SB-P03"],
    "P chaingun": ["SB-P04", "SB-P05", "SB-P06"],
    "P rocket launcher": ["SB-P07", "SB-P08"],
    "P rifle": ["SB-P10", "SB-P11", "SB-P12"],
    "P grenade launcher": ["SB-P13"],
    "RP shotgun": ["SB-RP01", "SB-RP02", "SB-RP04"],
    "RP chaingun": ["SB-RP05", "SB-RP06", "SB-RP07", "SB-RP08"],
    "RP rocket launcher": ["SB-RP10", "SB-RP12"],
    "RP rifle": ["SB-RP13", "SB-RP14", "SB-RP16"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("SB-P02", "SB-P05", "SB-P08", "SB-P11")
SPARES_EXPECTED = ["SB-R12", "SB-RP15", "SB-RP11", "SB-RP03"]
DROPPED_EXPECTED = ["SB-R02", "SB-R11", "SB-P09", "SB-P14", "SB-P15", "SB-P16", "SB-P17", "SB-P18", "SB-P19", "SB-RP09", "SB-RP17"]
UNARMED_EXPECTED = SPARES_EXPECTED + DROPPED_EXPECTED
# Given at every spawn in free for all (game.h 437-448, 512-518): pistol 40, grenade launcher 1, fist; blue armour 25.
SPAWN_WEAPONS = ("pistol", "fist", "grenadelauncher")
PICKED_WEAPONS = ("shotgun", "chaingun", "rocketlauncher", "rifle")
# extra.ammo_all index of each gun (fpsgame/game.h GUN_*): fist 0, shotgun 1, chaingun 2, rocketlauncher 3, rifle 4, grenadelauncher 5,
# pistol 6 (indices 7..11 are the bot only guns, always 0 for the agent)
GUN_IDX = {"fist": 0, "shotgun": 1, "chaingun": 2, "rocketlauncher": 3, "rifle": 4, "grenadelauncher": 5, "pistol": 6}
# map item types (fpsgame/game.h enum): shells 8, bullets 9, rockets 10, rounds 11, grenades 12, cartridges 13, health 14, boost 15,
# green armour 16, yellow armour 17, quad 18; the gun each ammunition item unlocks: 8 shotgun, 9 chaingun, 10 rocketlauncher, 11 rifle,
# 12 grenadelauncher
ITEM_NAME = {8: "shells", 9: "bullets", 10: "rockets", 11: "rounds", 12: "grenades", 13: "cartridges", 14: "health", 15: "boost",
             16: "green_armour", 17: "yellow_armour", 18: "quad"}
ITEM_GUN = {8: "shotgun", 9: "chaingun", 10: "rocketlauncher", 11: "rifle", 12: "grenadelauncher"}
assert len(CLS) == 36 and all(len(v) == 12 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 11
assert len(SPARES_EXPECTED) == 4 and len(DROPPED_EXPECTED) == 11 and len(UNARMED_EXPECTED) == 15
BWT = r"D:\wt\bugs-cube_2_sauerbraten"
TAG = "bugs-cube_2_sauerbraten-freeze1"
TAG_PREFIX = "d498ffbf3"
SPEC_REL = "ufa/adapters/cube_2_sauerbraten/bugs/armed_set_2026-12-10.json"
HARNESS_REL = "bugs-work/sb10/live_sb10.py"
HARNESS_LF_SHA = "df3f39682dfcf9075c98253ac9596596e735f50f435f6e93b99d51d056d2ddb4"
KEY_FILES = [
    "ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/cube_2_sauerbraten/__init__.py",
    "ufa/adapters/cube_2_sauerbraten/bugs/__init__.py",
    "ufa/adapters/cube_2_sauerbraten/bugs/custom_2026_12_10.py", SPEC_REL, HARNESS_REL,
]
KEY_DIRS = ["ufa/bugs"]
NOT_IMPORTED = []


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
    assert sorted(sp["spares"]) == sorted(SPARES_EXPECTED), sp["spares"]
    assert sorted(sp["dropped"].keys()) == sorted(DROPPED_EXPECTED), list(sp["dropped"])
    sc = sp["strict_counts"]["strict_without_unbounded_kills"]
    assert sc["R"] == 12 and sc["P"] == 8 and sc["RP"] == 12, sc
    assert all(x in sc["note"] for x in STRICT_A), sc["note"]
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 51 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)
    tier = {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}
    from collections import Counter
    cc = Counter(CLS[b] for b in ARMED if tier[b] == "C")
    assert cc == Counter({"R": 10, "RP": 11}) and sp["complex_counts"] == {"R": 10, "P": 0, "RP": 11}, (cc, sp["complex_counts"])
    return tier, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
