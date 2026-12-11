r"""Bug readings for the openfire eight arm mix check on the FREEZE2 set (OF8, 2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-openfire-freeze2 (557e2d934) of D:\wt\bugs-openfire, spec ufa/adapters/openfire/bugs/armed_set_2026-12-08.json (key
"armed", the 15 ids in arming order; key "causes", class, tier, bit and number), plugin ufa/adapters/openfire/bugs/custom_2026_12_08.py.

ARMED and COUNTED: the 15 of the spec's armed key (R 5, P 5, RP 5), all armed, all counted. The spec holds 34 causes; the 15 spares
(OF8-R03, R04, R05, R09, R11, R12, R13, RP01, RP02, RP06, RP07, RP08, RP09, RP10, RP14) and the 4 struck by the blind audit
(OF8-R10, P06, P07, RP12) are never armed and are evaluated only to check that their bits and bug_events stay silent.

FAMILIES (descriptive): exact family mapping of the bug job's own reach8.py (bugs-work/more1208/reach8.py lines 17-23), keyed by
(class, FAM[full_predicate]) over the 15 armed causes, fixed from the predicate text by the bug job, never from data:
  R strafe (R01, R02), R track (R06, R07), R motion (R08);
  P select (P01, P02), P reload (P03, P04, P05);
  RP strafe (RP03, RP05), RP reload (RP04, RP11), RP distance (RP13).
8 families: R 3, P 2, RP 3.

STRICT READING (descriptive; D18, D39, D54, BUG-SETS-SUMMARY-2026-12-10.md openfire row, and BUGS-OPENFIRE-2026-12-08-more.md section 1):
- Cross-game summary recomputation (D39/D54 R3): R 5, P 5, RP 5, A 0 (strict15 = all15; every armed cause keeps its frozen class).
- Frozen record / blind auditor reading (alt column of the summary): R 8, P 5, RP 2, A 0 (OF8-RP04, OF8-RP05, OF8-RP13 read as R because
  the rifle needs no weapon switch and the reload precedes the kill only by gate order). Both readings have A = 0; Rstrict_rec (8),
  Pstrict_rec (5) and RPstrict_rec (2) are printed beside the frozen R, P, RP columns.
"""
CLASSES = {
    "R": ["OF8-R01", "OF8-R02", "OF8-R06", "OF8-R07", "OF8-R08"],
    "P": ["OF8-P01", "OF8-P02", "OF8-P03", "OF8-P04", "OF8-P05"],
    "RP": ["OF8-RP03", "OF8-RP04", "OF8-RP05", "OF8-RP11", "OF8-RP13"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R strafe": ["OF8-R01", "OF8-R02"],
    "R track": ["OF8-R06", "OF8-R07"],
    "R motion": ["OF8-R08"],
    "P select": ["OF8-P01", "OF8-P02"],
    "P reload": ["OF8-P03", "OF8-P04", "OF8-P05"],
    "RP strafe": ["OF8-RP03", "OF8-RP05"],
    "RP reload": ["OF8-RP04", "OF8-RP11"],
    "RP distance": ["OF8-RP13"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
# Record / blind-auditor strict reading (R 8, P 5, RP 2, A 0): RP04, RP05, RP13 read as R
STRICT_REC_R_FROM_RP = ("OF8-RP04", "OF8-RP05", "OF8-RP13")
SPARES_EXPECTED = [
    "OF8-R03", "OF8-R04", "OF8-R05", "OF8-R09", "OF8-R11", "OF8-R12", "OF8-R13",
    "OF8-RP01", "OF8-RP02", "OF8-RP06", "OF8-RP07", "OF8-RP08", "OF8-RP09", "OF8-RP10", "OF8-RP14",
]
STRUCK_EXPECTED = ["OF8-R10", "OF8-P06", "OF8-P07", "OF8-RP12"]
UNARMED_EXPECTED = SPARES_EXPECTED + STRUCK_EXPECTED
WEAPONS = ("rifle", "shotgun", "pistol")
SPAWN_WEAPON = "rifle"

assert len(CLS) == 15 and all(len(v) == 5 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 8

BWT = r"D:\wt\bugs-openfire"
TAG = "bugs-openfire-freeze2"
TAG_PREFIX = "557e2d934"
SPEC_REL = "ufa/adapters/openfire/bugs/armed_set_2026-12-08.json"
KEY_FILES = [
    "ufa/__init__.py",
    "ufa/adapters/__init__.py",
    "ufa/adapters/openfire/__init__.py",
    "ufa/adapters/openfire/bugs/__init__.py",
    "ufa/adapters/openfire/bugs/custom_2026_12_08.py",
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
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids, meta)."""
    import json, subprocess
    tag_commit()
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert sorted(sp["spares"]) == sorted(SPARES_EXPECTED)
    assert sorted(sp["struck_by_blind_audit"]) == sorted(STRUCK_EXPECTED)
    assert sorted(sp["built_not_armed"]) == sorted(UNARMED_EXPECTED)
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 34 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)
    meta = {c["id"]: {"bit": int(c["bit"]), "number": int(c["number"]), "class": c["class"], "tier": c["tier"],
                      "full_predicate": c["full_predicate"]} for c in sp["causes"]}
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc, meta


if __name__ == "__main__":
    tier, allc, _meta = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
