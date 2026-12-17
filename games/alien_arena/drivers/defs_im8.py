r"""Bug readings for the ironsight eight arm mix check on the FREEZE2 set (IS8, 2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-ironsight-freeze2 (b707df346) of D:\wt\bugs-ironsight, spec ufa/adapters/ironsight/bugs/armed_set_2026-12-08.json (key
"armed", the 12 ids in arming order; key "causes", class, tier), plugin ufa/adapters/ironsight/bugs/custom_2026_12_08.py.

ARMED and COUNTED: the 12 of the spec's armed key (R 4, P 4, RP 4), all armed, all counted. The spec holds 37 causes; the 13 spares
(IS8-R01..R08, R13..R15, P07, P08) and the 12 dropped/struck causes (IS8-P01, P03, P04, P05, P09, RP01..RP06, RP08) are never armed and
are evaluated only to check that their bits stay silent.

FAMILIES (descriptive): exact family mapping of the bug job's own extra8.py (bugs-work/more8/extra8.py lines 8-10 and
BUGS-IRONSIGHT-2026-12-08-more.md section 15.9), fixed from the predicate text by the bug job, never from data:
  R hit (R09, R10, R11, R12);
  P reload (P02, P10, P11), P downing (P06);
  RP reload (RP07, RP09), RP downing (RP10, RP11).
5 families: R 1, P 2, RP 2.

STRICT READINGS (descriptive; D18, D32, D39, D54, BUG-SETS-SUMMARY-2026-12-10.md ironsight row, BUGS-IRONSIGHT-2026-12-08-more.md 1.1):
- Cross-game summary recomputation under D39/D54: R 4, P 3, RP 4, A 1 (strict11; only IS8-P02 is A; Pstrict = P06, P10, P11;
  RPstrict = RP10, RP07, RP11, RP09).
- Frozen record / blind auditor strict reading (alt_reading, D32, without D39): R 6, P 1, RP 2, A 3 (strict9_rec; A = P02, P10, P11;
  RP07 and RP09 read as R; Pstrict_rec = P06; RPstrict_rec = RP10, RP11).
Both strict readings are printed beside the primary all12 and frozen R, P, RP columns.
"""
CLASSES = {
    "R": ["IS8-R09", "IS8-R10", "IS8-R11", "IS8-R12"],
    "P": ["IS8-P06", "IS8-P02", "IS8-P10", "IS8-P11"],
    "RP": ["IS8-RP10", "IS8-RP07", "IS8-RP11", "IS8-RP09"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R hit": ["IS8-R09", "IS8-R10", "IS8-R11", "IS8-R12"],
    "P reload": ["IS8-P02", "IS8-P10", "IS8-P11"],
    "P downing": ["IS8-P06"],
    "RP reload": ["IS8-RP07", "IS8-RP09"],
    "RP downing": ["IS8-RP10", "IS8-RP11"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
# Recomputed strict reading (D39/D54): R 4, P 3, RP 4, A 1
STRICT_A = frozenset({"IS8-P02"})
# Record / blind auditor strict reading (D32, alt_reading): R 6, P 1, RP 2, A 3
STRICT_REC_A = frozenset({"IS8-P02", "IS8-P10", "IS8-P11"})
STRICT_REC_R_FROM_RP = frozenset({"IS8-RP07", "IS8-RP09"})
# Resource-state causes: empty-magazine reload ladder (P02, P10, P11, RP07, RP09)
RESOURCE = ("IS8-P02", "IS8-P10", "IS8-P11", "IS8-RP07", "IS8-RP09")
SPARES_EXPECTED = [
    "IS8-R01", "IS8-R02", "IS8-R03", "IS8-R04", "IS8-R05", "IS8-R06", "IS8-R07", "IS8-R08",
    "IS8-R13", "IS8-R14", "IS8-R15", "IS8-P07", "IS8-P08",
]
DROPPED_EXPECTED = [
    "IS8-P09", "IS8-RP02", "IS8-RP03", "IS8-RP04", "IS8-RP05", "IS8-RP06", "IS8-RP08",
    "IS8-P04", "IS8-P05", "IS8-P01", "IS8-P03", "IS8-RP01",
]
UNARMED_EXPECTED = SPARES_EXPECTED + DROPPED_EXPECTED

assert len(CLS) == 12 and all(len(v) == 4 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 5

BWT = r"D:\wt\bugs-ironsight"
TAG = "bugs-ironsight-freeze2"
TAG_PREFIX = "b707df346"
SPEC_REL = "ufa/adapters/ironsight/bugs/armed_set_2026-12-08.json"
KEY_FILES = [
    "ufa/__init__.py",
    "ufa/adapters/__init__.py",
    "ufa/adapters/ironsight/__init__.py",
    "ufa/adapters/ironsight/bugs/__init__.py",
    "ufa/adapters/ironsight/bugs/custom_2026_12_08.py",
    SPEC_REL,
]
KEY_DIRS = ["ufa/bugs"]


def tag_commit():
    import subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc.startswith(TAG_PREFIX), tc
    return tc


def check_worktree():
    """Every key file and every file under the key folders equals its blob at the tag, and no untracked file lies under the key folders."""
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


def check_against_tag():
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids)."""
    import json, subprocess
    tag_commit()
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert sorted(sp["spares"]) == sorted(SPARES_EXPECTED)
    assert sorted(sp["dropped"].keys()) == sorted(DROPPED_EXPECTED)
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 37 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
