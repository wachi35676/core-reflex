r"""Bug readings for the theasis eight arm mix check on the FREEZE2 set (TH10, 2026-12-13). Fixed BEFORE any run of this check.

Source: tag bugs-theasis-freeze2 (09b1ebbb8) of D:\wt\bugs-theasis, spec ufa/adapters/theasis/bugs/armed_set_2026-12-10.json (key
"armed", the 30 ids in arming order; key "counted" R/P/RP lists; key "causes": class, tier, family, bit, strict_class), plugin
ufa/adapters/theasis/bugs/custom_2026_12_10.py (gate TH10, RP gates as the chain PFX-id then id, oracle TH10_BIT on extra.energy - 20).
The tag bugs-theasis-freeze1 (68c490354) lacks the spec and is refused (D68, runner F3 entry).

ARMED and COUNTED (frozen): the 30 of the spec's armed key (R 10, P 10, RP 10). The spec holds 37 causes; the 7 spares
(R09, R11, R12, RP09, RP12, RP13, RP14) are never armed and are evaluated only to check that their bits stay silent.

FAMILIES (descriptive, the spec's own family field, BUGS-THEASIS-2026-12-10-more.md section 1 "one per family R 9, P 3, RP 7"):
19 (kind, family) pairs.

KEEP9 (D68, descriptive, derived HERE before any run): D68 rules that every summary counts Theasis as 3/3/3 (the keep rule as committed,
KEEP-RULE-TH10-2026-12-10.md, applied to the audit's same kind groups 7 = P05..P09 and 8 = P01..P04; groups 1 to 6 and 9 are cross
kind R/RP and do not nest under its item 2). Item 2 per group: more enforced steps, then containment, then lower id: group 8 -> P01,
group 7 -> P06 (P06..P09 carry pack, select, hit; P05 pack, hit; then lower id), P10 alone. Item 3: n = 3, per kind complex first then
id: R03, R04, R05 / P06, P01, P10 / RP04, RP05, RP06. This member list is this check's reading of the rule (the bug job did not name
the members); it is printed beside the primary everywhere and never promoted.

STRICT (D30, D36, D39, D54; spec strict_class): R 10, P 9, RP 10, A 1 (TH10-P10 is strict A, the health pack only sets a state).
"""
CLASSES = {
    "R": ["TH10-R03", "TH10-R04", "TH10-R05", "TH10-R08", "TH10-R10", "TH10-R13", "TH10-R01", "TH10-R02", "TH10-R06", "TH10-R07"],
    "P": ["TH10-P06", "TH10-P07", "TH10-P08", "TH10-P09", "TH10-P01", "TH10-P02", "TH10-P03", "TH10-P04", "TH10-P05", "TH10-P10"],
    "RP": ["TH10-RP04", "TH10-RP05", "TH10-RP06", "TH10-RP07", "TH10-RP10", "TH10-RP11", "TH10-RP01", "TH10-RP02", "TH10-RP03",
           "TH10-RP08"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R long hit": ["TH10-R01"],
    "R long kill": ["TH10-R02"],
    "R moving hit": ["TH10-R03"],
    "R moving kill": ["TH10-R04"],
    "R fast target": ["TH10-R05", "TH10-R06"],
    "R kill streak": ["TH10-R07"],
    "R reaction to damage": ["TH10-R08"],
    "R backing away": ["TH10-R10"],
    "R hit streak": ["TH10-R13"],
    "P gun selection": ["TH10-P01", "TH10-P02", "TH10-P03", "TH10-P04"],
    "P ammo pack refill": ["TH10-P05", "TH10-P06", "TH10-P07", "TH10-P08", "TH10-P09"],
    "P health above 20": ["TH10-P10"],
    "RP distance, other gun": ["TH10-RP01", "TH10-RP02", "TH10-RP03"],
    "RP moving, other gun": ["TH10-RP04", "TH10-RP07"],
    "RP reaction to damage, other gun": ["TH10-RP05"],
    "RP follow up, other gun": ["TH10-RP06"],
    "RP kill at distance, other gun": ["TH10-RP08"],
    "RP refill at distance": ["TH10-RP10"],
    "RP fast target, other gun": ["TH10-RP11"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = frozenset({"TH10-P10"})
KEEP9 = ("TH10-R03", "TH10-R04", "TH10-R05", "TH10-P06", "TH10-P01", "TH10-P10", "TH10-RP04", "TH10-RP05", "TH10-RP06")
# Resource state causes: every P and RP needs a gun other than the starting pistol (selection), a pack refill after a gun's starting
# rounds, or the health pack state. Gun of each gun bound cause (0 pistol, 1 shotgun, 2 ak47, 3 rayGun, 4 lightingGun).
RESOURCE = tuple(CLASSES["P"] + CLASSES["RP"])
GUN_OF = {"TH10-P01": 1, "TH10-P02": 2, "TH10-P03": 3, "TH10-P04": 4, "TH10-P05": 0, "TH10-P06": 1, "TH10-P07": 2, "TH10-P08": 3,
          "TH10-P09": 4, "TH10-RP01": 1, "TH10-RP02": 2, "TH10-RP03": 3, "TH10-RP04": 1, "TH10-RP05": 1, "TH10-RP07": 2,
          "TH10-RP08": 1, "TH10-RP10": 2}
REFILL = ("TH10-P05", "TH10-P06", "TH10-P07", "TH10-P08", "TH10-P09", "TH10-RP10")
GUNS = ["pistol", "shotgun", "ak47", "rayGun", "lightingGun"]
START = [50, 25, 25, 30, 10]
SPARES_EXPECTED = ["TH10-R09", "TH10-R11", "TH10-R12", "TH10-RP09", "TH10-RP12", "TH10-RP13", "TH10-RP14"]
UNARMED_EXPECTED = list(SPARES_EXPECTED)

assert len(CLS) == 30 and all(len(v) == 10 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ", 1)[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 19
assert all(b in CLS for b in KEEP9) and [sum(CLS[b] == k for b in KEEP9) for k in ("R", "P", "RP")] == [3, 3, 3]

BWT = r"D:\wt\bugs-theasis"
TAG = "bugs-theasis-freeze2"
TAG_PREFIX = "09b1ebbb8"
SPEC_REL = "ufa/adapters/theasis/bugs/armed_set_2026-12-10.json"
KEY_FILES = [
    "ufa/__init__.py",
    "ufa/adapters/__init__.py",
    "ufa/adapters/theasis/__init__.py",
    "ufa/adapters/theasis/bugs/__init__.py",
    "ufa/adapters/theasis/bugs/custom_2026_12_10.py",
    "ufa/adapters/theasis/bugs/th10_track.py",
    "ufa/adapters/theasis/bugs/th10_gates.py",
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
    assert {k: list(v) for k, v in sp["counted"].items()} == CLASSES, "counted lists differ from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert all(f"{cs[b]['class']} {cs[b]['family']}" == FAM_OF[b] for b in ARMED), "family mismatch against tag spec"
    assert sorted(b for b in ARMED if cs[b]["strict_class"] == "A") == sorted(STRICT_A)
    assert all(cs[b]["strict_class"] == CLS[b] for b in ARMED if b not in STRICT_A)
    assert sorted(sp["spares"]) == sorted(SPARES_EXPECTED)
    assert list(sp.get("struck_by_blind_audit") or []) == []
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 37 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)
    bits = {c["id"]: int(c["bit"]) for c in sp["causes"]}
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc, bits


if __name__ == "__main__":
    tier, allc, bits = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ", 1)[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"),
          "| keep9", KEEP9)
