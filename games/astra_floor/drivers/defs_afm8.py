r"""Bug readings for the astra_floor eight arm mix check on the FREEZE2 set (AF9, 2026-12-12). Fixed BEFORE any run of this check.

Source: tag bugs-astra_floor-freeze2 (484925572) of D:\wt\bugs-astra_floor, spec ufa/adapters/astra_floor/bugs/armed_set_2026-12-09.json
(key "armed", the 18 ids in arming order; key "causes", class, tier, family, bit), plugin ufa/adapters/astra_floor/bugs/custom_2026_12_09.py.

ARMED and COUNTED: the 18 of the spec's armed key (R 6, P 6, RP 6), all armed, all counted. The spec holds 42 causes; the 22 spares
and 2 blind-audit struck causes (AF9-P04, AF9-P09) are never armed and are evaluated only to check that their bits stay silent.

FAMILIES (descriptive): exact (kind, family) mapping of the frozen spec and the bug job's reach9.py (BUGS-ASTRA_FLOOR-2026-12-09-more.md
section 1 and section 8):
  R: own motion (R02, R09), reaction to damage (R03, R13), hits in a window (R04), target motion (R12) [4];
  P: empty reload (P07), reserve out (P12), last round (P14), Bloat (P08), wave 2 hit or kill (P10), reload cancelled by the clear (P15) [6];
  RP: hits in a window (RP04), target motion (RP06), own motion (RP08, RP09), reaction to own kill (RP16), kill at distance (RP01) [5].
15 families total: R 4, P 6, RP 5.

STRICT READINGS (descriptive; D18, D30, D39, D54, BUG-SETS-SUMMARY-2026-12-10.md astra_floor row line 74 and line 538):
- Cross-game summary recomputation under D39/D54: R 6, P 5, RP 6, A 1 (strict17; only AF9-P15 reads A under addendum A1 because a reload
  refused only at a full magazine is a magazine-level filter and wave clear is a kill count; Pstrict = P minus AF9-P15; RPstrict = RP).
- Frozen record strict reading (BUGS-ASTRA_FLOOR-2026-12-09-more.md section 1, alt reading in summary): R 6, P 6, RP 6, A 0 (equals all18).
Both strict readings are printed beside the primary all18 and frozen R, P, RP columns.
"""
CLASSES = {
    "R": ["AF9-R02", "AF9-R03", "AF9-R04", "AF9-R09", "AF9-R12", "AF9-R13"],
    "P": ["AF9-P07", "AF9-P12", "AF9-P14", "AF9-P08", "AF9-P10", "AF9-P15"],
    "RP": ["AF9-RP04", "AF9-RP06", "AF9-RP08", "AF9-RP09", "AF9-RP16", "AF9-RP01"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R own motion": ["AF9-R02", "AF9-R09"],
    "R reaction to damage": ["AF9-R03", "AF9-R13"],
    "R hits in a window": ["AF9-R04"],
    "R target motion": ["AF9-R12"],
    "P empty reload": ["AF9-P07"],
    "P reserve out": ["AF9-P12"],
    "P last round": ["AF9-P14"],
    "P Bloat": ["AF9-P08"],
    "P wave 2 hit or kill": ["AF9-P10"],
    "P reload cancelled by the clear": ["AF9-P15"],
    "RP hits in a window": ["AF9-RP04"],
    "RP target motion": ["AF9-RP06"],
    "RP own motion": ["AF9-RP08", "AF9-RP09"],
    "RP reaction to own kill": ["AF9-RP16"],
    "RP kill at distance": ["AF9-RP01"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
# Recomputed strict reading (D39/D54, BUG-SETS-SUMMARY line 74 and line 538): R 6, P 5, RP 6, A 1
STRICT_A = frozenset({"AF9-P15"})
# Wave-2 / reload-cycle resource-state causes (all 12 P + RP sit at or behind wave 1 clear; reload subset P07, P12, P14, P15)
RESOURCE = tuple(CLASSES["P"] + CLASSES["RP"])
RELOAD_CAUSES = ("AF9-P07", "AF9-P12", "AF9-P14", "AF9-P15")
SPARES_EXPECTED = [
    "AF9-P01", "AF9-P02", "AF9-P03", "AF9-P05", "AF9-P06",
    "AF9-R01", "AF9-R06", "AF9-R07", "AF9-R11", "AF9-R14", "AF9-R17", "AF9-R18",
    "AF9-RP02", "AF9-RP03", "AF9-RP05", "AF9-RP07", "AF9-RP10", "AF9-RP11", "AF9-RP12", "AF9-RP13", "AF9-RP14", "AF9-RP15",
]
STRUCK_EXPECTED = ["AF9-P04", "AF9-P09"]
UNARMED_EXPECTED = SPARES_EXPECTED + STRUCK_EXPECTED

assert len(CLS) == 18 and all(len(v) == 6 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ", 1)[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 15

BWT = r"D:\wt\bugs-astra_floor"
TAG = "bugs-astra_floor-freeze2"
TAG_PREFIX = "484925572"
SPEC_REL = "ufa/adapters/astra_floor/bugs/armed_set_2026-12-09.json"
KEY_FILES = [
    "ufa/__init__.py",
    "ufa/adapters/__init__.py",
    "ufa/adapters/astra_floor/__init__.py",
    "ufa/adapters/astra_floor/bugs/__init__.py",
    "ufa/adapters/astra_floor/bugs/custom_2026_12_09.py",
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
    """The class and family maps must equal the armed key and causes of the spec AT THE FREEZE TAG; returns (tier, all ids, bits)."""
    import json, subprocess
    tag_commit()
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert all(f"{cs[b]['class']} {cs[b]['family']}" == FAM_OF[b] for b in ARMED), "family mismatch against tag spec"
    assert sorted(sp["spares"]) == sorted(SPARES_EXPECTED)
    assert sorted(sp["struck_by_blind_audit"]) == sorted(STRUCK_EXPECTED)
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 42 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)
    bits = {c["id"]: int(c["bit"]) for c in sp["causes"]}
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc, bits


if __name__ == "__main__":
    tier, allc, bits = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ", 1)[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
