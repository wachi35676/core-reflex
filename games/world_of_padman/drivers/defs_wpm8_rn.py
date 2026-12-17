r"""REFILL RN COPY (refill world_of_padman W9-RF, 2026-12-15) of defs_wpm8.py, written by D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\world_of_padman\make_rn_eval.py. Changes: the R class gains W9-RF-R01..R08 and the RP class W9-RF-RP01..RP10 (45 counted:
R 17, P 9, RP 19), ARMED is the refill spec order (frozen 27, then the 18 new ids), three descriptive families are added for the new
ids; the bug worktree is the refill worktree D:\wt\bugs-world_of_padman-refill at the pinned refill commit e8f8365ae, spec
armed_set-refill-2026-12-14.json (58 causes), the refill module among the key files. Original header follows.
Bug readings for the world_of_padman eight arm mix check on the FREEZE3 set (2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-world_of_padman-freeze3 (65c2c8f2f) of D:\wt\bugs-world_of_padman, spec ufa/adapters/world_of_padman/bugs/armed_set-2026-12-09.json
(key "armed", the 27 ids in arming order; key "causes", class and tier), tracker ufa/adapters/world_of_padman/bugs/custom_2026_12_09.py (the predicates).

ARMED and COUNTED: the 27 of the spec's armed key (R 9, P 9, RP 9), all armed, all counted. The spec holds 40 causes; the 10 spares
(W9-R02, R03, R04, R05, R06, R07, R08, R16, RP13, RP12) and the 3 dropped (W9-P09, RP05, RP08) are never armed and are evaluated only
to check that their bits stay silent.

FAMILIES (descriptive): taken from the frozen record (BUGS-WORLD_OF_PADMAN-2026-12-09-more.md section 1 and section 6, "Families"),
fixed from the predicate text by the bug job, never from data: R rests on 2 base events (Nipper kill: R01, R09, R10, R15; Nipper hit:
R11, R12, R13, R14, R17), P on 2 mechanisms (the picked weapon inventory ladder: P01, P02, P03, P04, P05, P06, P08, P10; armour: P07),
RP on 1 prefix (picked weapon: RP01, RP02, RP03, RP04, RP06, RP07, RP09, RP10, RP11). 5 families: R 2, P 2, RP 1.

STRICT READING (descriptive; D18, D30, frozen record section 1.1, BUG-SETS-SUMMARY-2026-12-10.md world_of_padman row, "unchanged" under
the summary's recomputation): W9-P07 (armour stacked on armour) reads as A. Strict counts of the 27: R 9, P 8 (P01, P02, P03, P04, P05,
P06, P08, P10), RP 9 (RP01 to RP04, RP06, RP07, RP09, RP10, RP11), A 1. "strict26" counts the 26 non-A bugs, "Pstrict" the 8 strict P,
"RPstrict" the 9 strict RP. The summary's alt column (9/5/9 A4, weapon switch not counted as a step) is noted in the plan and report.
"""
CLASSES = {
    "R": ["W9-R09", "W9-R10", "W9-R11", "W9-R12", "W9-R13", "W9-R14", "W9-R15", "W9-R17", "W9-R01"],
    "P": ["W9-P01", "W9-P02", "W9-P03", "W9-P06", "W9-P08", "W9-P10", "W9-P04", "W9-P05", "W9-P07"],
    "RP": ["W9-RP01", "W9-RP02", "W9-RP03", "W9-RP04", "W9-RP06", "W9-RP07", "W9-RP09", "W9-RP10", "W9-RP11"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
NEW_R = ["W9-RF-R01", "W9-RF-R02", "W9-RF-R03", "W9-RF-R04", "W9-RF-R05", "W9-RF-R06", "W9-RF-R07", "W9-RF-R08"]   # REFILL RN COPY
NEW_RP = ["W9-RF-RP01", "W9-RF-RP02", "W9-RF-RP03", "W9-RF-RP04", "W9-RF-RP05", "W9-RF-RP06", "W9-RF-RP07", "W9-RF-RP08", "W9-RF-RP09", "W9-RF-RP10"]   # REFILL RN COPY
ARMED = ARMED + NEW_R + NEW_RP                    # REFILL RN COPY: the spec order (frozen 27, then the 18 new ids)
CLASSES["R"] = CLASSES["R"] + NEW_R               # REFILL RN COPY
CLASSES["RP"] = CLASSES["RP"] + NEW_RP            # REFILL RN COPY
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R Nipper kill": ["W9-R01", "W9-R09", "W9-R10", "W9-R15"],
    "R Nipper hit": ["W9-R11", "W9-R12", "W9-R13", "W9-R14", "W9-R17"],
    "P picked weapon": ["W9-P01", "W9-P02", "W9-P03", "W9-P04", "W9-P05", "W9-P06", "W9-P08", "W9-P10"],
    "P armour": ["W9-P07"],
    "RP picked weapon": ["W9-RP01", "W9-RP02", "W9-RP03", "W9-RP04", "W9-RP06", "W9-RP07", "W9-RP09", "W9-RP10", "W9-RP11"],
    "R Nipper hit in motion": ["W9-RF-R01", "W9-RF-R02", "W9-RF-R03", "W9-RF-R04", "W9-RF-R05", "W9-RF-R06", "W9-RF-R08"],   # REFILL RN COPY
    "R Nipper kill in motion": ["W9-RF-R07"],   # REFILL RN COPY
    "RP worn down Nipper kill": ["W9-RF-RP01", "W9-RF-RP02", "W9-RF-RP03", "W9-RF-RP04", "W9-RF-RP05", "W9-RF-RP06", "W9-RF-RP07", "W9-RF-RP08", "W9-RF-RP09", "W9-RF-RP10"],   # REFILL RN COPY
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("W9-P07",)
STRICT_R_FROM_P = ()
STRICT_R_FROM_RP = ()
SPARES_EXPECTED = ["W9-R02", "W9-R03", "W9-R04", "W9-R05", "W9-R06", "W9-R07", "W9-R08", "W9-R16", "W9-RP13", "W9-RP12"]
DROPPED_EXPECTED = ["W9-P09", "W9-RP05", "W9-RP08"]
UNARMED_EXPECTED = SPARES_EXPECTED + DROPPED_EXPECTED
SPAWN_WEAPONS = ("nipper", "punchy")              # given at every FFA spawn (g_client.c:1261-1269); any other named weapon is picked
assert len(CLS) == 45 and [len(CLASSES[k]) for k in ("R", "P", "RP")] == [17, 9, 19]   # REFILL RN COPY
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 8   # REFILL RN COPY
BWT = r"D:\wt\bugs-world_of_padman-refill"   # REFILL RN COPY
TAG = "e8f8365ae8af7b03fc058d39fa1bd1482f3e1755"   # REFILL RN COPY: pinned refill commit
TAG_PREFIX = "e8f8365ae"   # REFILL RN COPY
SPEC_REL = "ufa/adapters/world_of_padman/bugs/armed_set-refill-2026-12-14.json"   # REFILL RN COPY
KEY_FILES = ["ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/world_of_padman/__init__.py",
             "ufa/adapters/world_of_padman/bugs/__init__.py",
             "ufa/adapters/world_of_padman/bugs/custom_2026_12_09.py",
             "ufa/adapters/world_of_padman/bugs/custom_2026_12_14_refill.py", SPEC_REL]   # REFILL RN COPY
KEY_DIRS = ["ufa/bugs"]
NOT_IMPORTED = ["ufa.adapters.world_of_padman.bugs.custom_1203", "ufa.adapters.world_of_padman.bugs.custom_1206",
                "ufa.adapters.world_of_padman.bugs.custom"]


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
    assert sorted(sp["spares"]) == sorted(SPARES_EXPECTED) and sorted(sp["dropped"]) == sorted(DROPPED_EXPECTED)
    assert sorted(sp["precedent_only"]) == sorted(["W9-P07"])
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 58 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)   # REFILL RN COPY
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
