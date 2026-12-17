r"""REFILL COPY (2026-12-14, refill by adding D164 D167(d) D169, brief BRIEF-NEWCAUSES-2026-12-14.md) of defs_ixm8.py. Changes, nothing else:
  1. The refill worktree D:\wt\bugs-inexor-refill at the pinned refill commit REFILL_COMMIT (TAG below is that commit, not a tag name),
     spec ufa/adapters/inexor/bugs/armed_set-refill-2026-12-14.json; KEY_FILES add the refill plugin custom_2026_12_14.py.
  2. The three NEW causes IXN-RF-R01, IXN-RF-R02, IXN-RF-R03 (designed class R) are added to CLASSES["R"], BITS (65536, 131072, 262144)
     and ARCH (DMG, FIR, KIL); FROZEN_CLASSES keeps the 15 frozen ids. The spec's frozen labels must equal FROZEN_CLASSES and its
     refill_designed labels must name the three new ids as R; armed = the 15 frozen ids then the 3 new ids.
  3. The check of the FROZEN worktree D:\wt\bugs-inexor against bugs-inexor-freeze3 is kept as well (check_frozen_worktree).
Original docstring follows.

Bug readings for the inexor eight arm mix check on the FREEZE3 set (2026-12-13). Fixed BEFORE any run of this check.

Source: tag bugs-inexor-freeze3 (217428342) of D:\wt\bugs-inexor, spec ufa/adapters/inexor/bugs/armed_set-2026-12-10-freeze3.json
(key "armed", the 15 ids in arming order; key "causes", class and archetype; key "labels", the frozen labels and strict counts), gate
plugins ufa/adapters/inexor/bugs/custom_2026_12.py and custom_2026_12_06.py (the predicates).
Inexor stays at its N5 status (student ruling of 2026-12-06, D31, D34): the 15 repaired causes, 5 per kind, are used exactly as frozen;
nothing is rebuilt, dropped or refrozen by this check. Flags carried (D39, D52, D55): "precedent only" and "lane A only".

ARMED and COUNTED: the 15 of the spec's armed key (R 5, P 5, RP 5), all armed, all counted. The spec holds exactly these 15 causes; the
freeze2 spares IXN-HPU-R12 and IXN-RLA-P23 are not built into the patched client (no patch), never armed, and not in the cause list.

THE BUG CHANNEL: the symptom of every cause is one power of two added to the fist's ammunition count extra.ammo_all[0] on the gate step
(oracle IXN6_FISTBIT, bit per cause in BITS). The fist count is 1 at every respawn and nothing in play changes it otherwise.

FAMILIES (descriptive): the catalogue archetype of each cause, from the frozen spec ("archetype"), fixed by the bug job, never from data:
KIL (R11, P26, RP41, RP45, RP47), AMM (R13, R17, P24, P25, RP44, RP48), LAT (R15), HAZ (R16, P21, P22). 4 families; per kind: R 4
(KIL, AMM, LAT, HAZ), P 3 (HAZ, AMM, KIL), RP 2 (KIL, AMM).

STRICT READINGS (descriptive; D5, D18, D30, D36, D39, D54, D55, frozen record section 7, spec labels.strict_counts):
  - Frozen primary: all15 (5 R, 5 P, 5 RP).
  - Label rule with the magazine chain (spec label_rule_magazine_chain [5, 0, 9]): the four distance P gates (P22, P24, P25, P26) read
    RP, and P21 (an unbounded kill under a magazine state) is the D18 precedent form, read A: counted 14 = R 5, P 0, RP 9 (lrRP = 9).
  - Strictest (ammunition held is a resource state, spec strictest_resource_state [14, 0, 0], the D39/D55 reading that flags inexor
    "precedent only"): counted 14 = R 14, P 0, RP 0, A 1 (P21).
  Both strict readings count the same 14 ids (all15 without P21) and differ only in the class split; reported as strict14 and lrRP.
  No complex tier field exists in this spec; no cx reading is made.
"""
FROZEN_CLASSES = {
    "R": ["IXN-DMG-R11", "IXN-RFA-R13", "IXN-ARU-R15", "IXN-MXU-R16", "IXN-SGA-R17"],
    "P": ["IXN-HPD-P21", "IXN-MXD-P22", "IXN-GLA-P24", "IXN-CGA-P25", "IXN-DTH-P26"],
    "RP": ["IXN-FRG-RP41", "IXN-PSA-RP44", "IXN-DTD-RP45", "IXN-FRD-RP47", "IXN-FST-RP48"],
}
NEW_IDS = ["IXN-RF-R01", "IXN-RF-R02", "IXN-RF-R03"]   # REFILL COPY
CLASSES = {
    "R": ["IXN-DMG-R11", "IXN-RFA-R13", "IXN-ARU-R15", "IXN-MXU-R16", "IXN-SGA-R17"] + NEW_IDS,
    "P": ["IXN-HPD-P21", "IXN-MXD-P22", "IXN-GLA-P24", "IXN-CGA-P25", "IXN-DTH-P26"],
    "RP": ["IXN-FRG-RP41", "IXN-PSA-RP44", "IXN-DTD-RP45", "IXN-FRD-RP47", "IXN-FST-RP48"],
}
FROZEN_ARMED = FROZEN_CLASSES["R"] + FROZEN_CLASSES["P"] + FROZEN_CLASSES["RP"]
ARMED = FROZEN_ARMED + NEW_IDS                                   # REFILL COPY: spec order, frozen then new
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
BITS = {"IXN-DMG-R11": 64, "IXN-RFA-R13": 2, "IXN-ARU-R15": 128, "IXN-MXU-R16": 256, "IXN-SGA-R17": 4,
        "IXN-HPD-P21": 512, "IXN-MXD-P22": 1024, "IXN-GLA-P24": 2048, "IXN-CGA-P25": 16, "IXN-DTH-P26": 4096,
        "IXN-FRG-RP41": 8192, "IXN-PSA-RP44": 16384, "IXN-DTD-RP45": 32768, "IXN-FRD-RP47": 32, "IXN-FST-RP48": 1,
        "IXN-RF-R01": 65536, "IXN-RF-R02": 131072, "IXN-RF-R03": 262144}
ARCH = {"IXN-DMG-R11": "KIL", "IXN-RFA-R13": "AMM", "IXN-ARU-R15": "LAT", "IXN-MXU-R16": "HAZ", "IXN-SGA-R17": "AMM",
        "IXN-HPD-P21": "HAZ", "IXN-MXD-P22": "HAZ", "IXN-GLA-P24": "AMM", "IXN-CGA-P25": "AMM", "IXN-DTH-P26": "KIL",
        "IXN-FRG-RP41": "KIL", "IXN-PSA-RP44": "AMM", "IXN-DTD-RP45": "KIL", "IXN-FRD-RP47": "KIL", "IXN-FST-RP48": "AMM",
        "IXN-RF-R01": "DMG", "IXN-RF-R02": "FIR", "IXN-RF-R03": "KIL"}
FAM_OF = dict(ARCH)
FAMILIES = {f: [b for b in ARMED if ARCH[b] == f] for f in ("KIL", "AMM", "LAT", "HAZ", "DMG", "FIR")}
STRICT_A = ("IXN-HPD-P21",)
LR_RP = tuple(CLASSES["RP"]) + ("IXN-MXD-P22", "IXN-GLA-P24", "IXN-CGA-P25", "IXN-DTH-P26")
# Given at every spawn in the free for all of the adapter (fpsstate.hpp spawnstate): fist (count 1), pistol 40 rounds, grenade launcher 1.
SPAWN_WEAPONS = ("pistol", "fist", "grenadelauncher")
GUNS = ("fist", "shotgun", "chaingun", "rocketlauncher", "rifle", "grenadelauncher", "pistol")   # ammo_all[0..6] (guns.hpp order)
PICKED_WEAPONS = ("shotgun", "chaingun", "rocketlauncher", "rifle")
assert len(CLS) == 18 and [len(v) for v in CLASSES.values()] == [8, 5, 5]   # REFILL COPY
assert sorted(BITS) == sorted(CLS) and len(set(BITS.values())) == 18
assert sorted(FAM_OF) == sorted(CLS) and len(FAMILIES) == 6
BWT = r"D:\wt\bugs-inexor-refill"                              # REFILL COPY
REFILL_COMMIT = "4bb6f44bf3235431aab20c417d64d90a154bb37d"
TAG = REFILL_COMMIT                                              # REFILL COPY: the pinned refill commit (git accepts a commit for TAG)
TAG_PREFIX = REFILL_COMMIT[:9]
SPEC_REL = "ufa/adapters/inexor/bugs/armed_set-refill-2026-12-14.json"
FROZEN_BWT, FROZEN_TAG, FROZEN_PREFIX = r"D:\wt\bugs-inexor", "bugs-inexor-freeze3", "217428342"
KEY_FILES = [
    "ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/inexor/__init__.py",
    "ufa/adapters/inexor/bugs/__init__.py", "ufa/adapters/inexor/bugs/custom_2026_12.py",
    "ufa/adapters/inexor/bugs/custom_2026_12_06.py", "ufa/adapters/inexor/bugs/params_2026-12-03.json", SPEC_REL,
    "ufa/adapters/inexor/bugs/custom_2026_12_14.py",            # REFILL COPY
]
KEY_DIRS = ["ufa/bugs"]
NOT_IMPORTED = ["ufa.adapters.inexor.bugs.custom"]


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


def check_imports():
    import sys
    bad = [m for m in NOT_IMPORTED if m in sys.modules]
    if bad:
        raise SystemExit(f"refused: a file outside the frozen set was imported: {bad}")


def check_against_tag():
    """The class map, bits and archetypes above must equal the spec AT THE FREEZE TAG; returns the list of all cause ids."""
    import json, subprocess
    tag_commit()
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    assert sp["labels"]["refill_designed"] == {b: "R" for b in NEW_IDS}, sp["labels"].get("refill_designed")   # REFILL COPY
    cs = {c["id"]: c for c in sp["causes"]}
    assert sorted(cs) == sorted(ARMED), sorted(cs)
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert all(int(cs[b]["oracle"]["bit"]) == BITS[b] and cs[b]["oracle"]["type"] == "IXN6_FISTBIT" for b in ARMED)
    assert all(cs[b]["archetype"] == ARCH[b] for b in ARMED)
    assert sp["labels"]["frozen"] == FROZEN_CLASSES                        # REFILL COPY
    sc = sp["labels"]["strict_counts"]
    assert sc["frozen"] == [5, 5, 5] and sc["label_rule_magazine_chain"] == [5, 0, 9] and sc["strictest_resource_state"] == [14, 0, 0], sc
    assert sorted(sp["spares"]["ids"]) == ["IXN-HPU-R12", "IXN-RLA-P23"]
    return list(cs)


def check_frozen_worktree():
    """REFILL COPY: the frozen worktree's key files still equal bugs-inexor-freeze3 (it is read only for this work)."""
    import subprocess
    tc = subprocess.run(["git", "-C", FROZEN_BWT, "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc.startswith(FROZEN_PREFIX), tc
    fk = [p for p in KEY_FILES if p not in (SPEC_REL, "ufa/adapters/inexor/bugs/custom_2026_12_14.py")]
    fk.append("ufa/adapters/inexor/bugs/armed_set-2026-12-10-freeze3.json")
    if subprocess.run(["git", "-C", FROZEN_BWT, "diff", "--quiet", FROZEN_TAG, "--"] + fk + KEY_DIRS).returncode != 0:
        raise SystemExit("refused: the frozen worktree D:/wt/bugs-inexor differs from bugs-inexor-freeze3")
    return tc


if __name__ == "__main__":
    allc = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          {k: Counter(FAM_OF[b] for b in v) for k, v in CLASSES.items()})
