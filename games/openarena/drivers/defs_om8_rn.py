r"""REFILL RN COPY (refill openarena OA8-RF, 2026-12-14) of defs_om8.py, written by D:\wt\core-reflex\analysis\bugfix-2026-12-13\refill\openarena\make_rn_eval.py. Changes: the RP class and a family "RP held picked weapon" gain the 6 new ids (36 counted:
R 10, P 10, RP 16); the bug worktree is the refill worktree D:\wt\bugs-openarena-refill at the pinned refill commit 266af8005,
spec armed_set-refill-2026-12-14.json (47 causes), the refill module among the key files. Original header follows.
Bug readings for the openarena eight arm mix check on the FREEZE1 set (2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-openarena-freeze1 (c4eb0265c) of D:\wt\bugs-openarena, spec ufa/adapters/openarena/bugs/armed_set-2026-12-08.json (key
"armed", the 30 ids in arming order; key "causes", class and tier), tracker ufa/adapters/openarena/bugs/custom_2026_12_08.py (the predicates).

ARMED and COUNTED: the 30 of the spec's armed key (R 10, P 10, RP 10), all armed, all counted. The spec holds 41 causes; the 8 spares
(OA8-R04, R05, R06, R07, R08, RP09, RP11, RP12) and the 3 dropped (OA8-P03, P05, P10) are never armed and are evaluated only to check that
their bits stay silent.

FAMILIES (descriptive): taken from the frozen record (BUGS-OPENARENA-2026-12-08-more.md section 1, "Families"), fixed from the predicate
text by the bug job, never from data: R rests on 2 base events (a machinegun kill: R01, R02, R03, R09, R10, R15; a machinegun hit: R11 to
R14), P on 5 mechanisms (the picked weapon inventory ladder P01, P02, P04, P06, P07, P13; the kill streak P08; the death drop P09; health
P11; armour P12), RP on 2 prefixes (picked weapon RP01 to RP07, RP10, RP13; kill streak RP08). 9 families: R 2, P 5, RP 2.

STRICT READING (descriptive; D18, frozen record section 1.1, BUG-SETS-SUMMARY-2026-12-10.md openarena row, "unchanged" under the
summary's recomputation): OA8-P08, P11, P12 read as A; OA8-P09 and OA8-RP08 read as R (simple). Strict counts of the 30: R 12, P 6
(P01, P02, P04, P06, P07, P13), RP 9 (RP01 to RP07, RP10, RP13), A 3. "strict27" counts the 27 non A bugs, "Pstrict" the 6 strict P,
"RPstrict" the 9 strict RP. The summary's alt column (12/4/9 A5, the weapon switch not read as a step) is printed there, not here.
"""
CLASSES = {
    "R": ["OA8-R09", "OA8-R10", "OA8-R11", "OA8-R12", "OA8-R13", "OA8-R14", "OA8-R15", "OA8-R01", "OA8-R02", "OA8-R03"],
    "P": ["OA8-P01", "OA8-P02", "OA8-P07", "OA8-P13", "OA8-P04", "OA8-P06", "OA8-P08", "OA8-P09", "OA8-P11", "OA8-P12"],
    "RP": ["OA8-RP01", "OA8-RP02", "OA8-RP03", "OA8-RP04", "OA8-RP05", "OA8-RP06", "OA8-RP07", "OA8-RP10", "OA8-RP13", "OA8-RP08",
           "OA8-RF-RP01", "OA8-RF-RP02", "OA8-RF-RP03", "OA8-RF-RP04", "OA8-RF-RP05", "OA8-RF-RP06"],   # REFILL RN COPY: the 6 new ids appended
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R machinegun kill": ["OA8-R01", "OA8-R02", "OA8-R03", "OA8-R09", "OA8-R10", "OA8-R15"],
    "R machinegun hit": ["OA8-R11", "OA8-R12", "OA8-R13", "OA8-R14"],
    "P picked weapon inventory ladder": ["OA8-P01", "OA8-P02", "OA8-P04", "OA8-P06", "OA8-P07", "OA8-P13"],
    "P kill streak": ["OA8-P08"],
    "P death drop": ["OA8-P09"],
    "P health": ["OA8-P11"],
    "P armour": ["OA8-P12"],
    "RP picked weapon": ["OA8-RP01", "OA8-RP02", "OA8-RP03", "OA8-RP04", "OA8-RP05", "OA8-RP06", "OA8-RP07", "OA8-RP10", "OA8-RP13"],
    "RP kill streak": ["OA8-RP08"],
    "RP held picked weapon": ["OA8-RF-RP01", "OA8-RF-RP02", "OA8-RF-RP03", "OA8-RF-RP04", "OA8-RF-RP05", "OA8-RF-RP06"],   # REFILL RN COPY
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("OA8-P08", "OA8-P11", "OA8-P12")
STRICT_R_FROM_P = ("OA8-P09",)
STRICT_R_FROM_RP = ("OA8-RP08",)
SPARES_EXPECTED = ["OA8-R04", "OA8-R05", "OA8-R06", "OA8-R07", "OA8-R08", "OA8-RP09", "OA8-RP11", "OA8-RP12"]
DROPPED_EXPECTED = ["OA8-P03", "OA8-P05", "OA8-P10"]
UNARMED_EXPECTED = SPARES_EXPECTED + DROPPED_EXPECTED
SPAWN_WEAPONS = ("machinegun", "gauntlet")         # given at every spawn (g_client.c:1815-1823); any other held weapon is a picked weapon
assert len(CLS) == 36 and [len(CLASSES[k]) for k in ("R", "P", "RP")] == [10, 10, 16]   # REFILL RN COPY
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 10   # REFILL RN COPY
BWT = r"D:\wt\bugs-openarena-refill"   # REFILL RN COPY
TAG = "266af800598f744f8cee5e2bb6408cd0c058fb50"   # REFILL RN COPY: pinned refill commit
TAG_PREFIX = "266af8005"   # REFILL RN COPY
SPEC_REL = "ufa/adapters/openarena/bugs/armed_set-refill-2026-12-14.json"   # REFILL RN COPY
# Files of the bug worktree that the readers import or read; each must equal its blob at the tag. The worktree also holds files
# unrelated to the 12-08 set (modified armed_set-2026-12-03.json and make_armed_set_2026_12_03_patched.py, untracked rp_kill_patch.py,
# all of the 2026-12-03 attempt); none of them is imported (checked by check_imports after every load).
KEY_FILES = ["ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/openarena/__init__.py", "ufa/adapters/openarena/bugs/__init__.py",
             "ufa/adapters/openarena/bugs/custom_2026_12_08.py", "ufa/adapters/openarena/bugs/custom_2026_12_14_refill.py", SPEC_REL]   # REFILL RN COPY
KEY_DIRS = ["ufa/bugs"]
NOT_IMPORTED = ["ufa.adapters.openarena.bugs.rp_kill_patch", "ufa.adapters.openarena.bugs.make_armed_set_2026_12_03_patched"]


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
    assert sorted(sp["precedent_only"]) == sorted(["OA8-P08", "OA8-P09", "OA8-P11", "OA8-P12", "OA8-RP08"])
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 47 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)   # REFILL RN COPY
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
