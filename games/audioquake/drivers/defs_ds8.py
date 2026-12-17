r"""Bug readings for the EIGHT ARM mix check on dead_signal_exclusion_zone FREEZE1 (2026-12-11, D25, D86, D87). Fixed BEFORE any run of this check.

Source: tag bugs-dead_signal_exclusion_zone-freeze1 (commit 9e1995f031b376c4a369ba0f9c067992b2ed8e0f) of D:\wt\bugs-dead_signal_exclusion_zone:
ufa/adapters/dead_signal_exclusion_zone/bugs/armed_set-2026-12-08.json (38 causes in "causes", "spares" empty, key "armed" with the 27 ids
in order, key "spares_off" naming the 11 built but never armed, key "builds" with patched d2f5cd35 and hook_only 5dea708a; gate type DS8,
oracle DS8_CODE, plugin custom_2026_12_08).
ARMED and COUNTED: the 27 of the key "armed" (R 9, P 9, RP 9), all armed, all counted. The 11 others (8 spares DS8-R01, R05, R06, R09,
R10, RP06, RP09, RP11 and 3 out of count DS8-P09, P11, RP13) are patched into build8 patched but never armed; they are evaluated only to
show that they stay silent.
CHANNEL: at the end of every control step the patched page puts the index n of every ARMED cause whose predicate holds at this step into
the list mission.stats.ufa8 (emptied at the first tick of every step); the adapter passes it through as obs.extra.stats.ufa8. n is the
position of the cause in custom_2026_12_08.IDS (DS8-R01..R14, DS8-P01..P11, DS8-RP01..RP13; 38 ids). The key is absent when nothing is
armed (the bug worker's twin recordings and the clean build).

TIERS (complex), from the bug record (BUGS-DEAD_SIGNAL_EXCLUSION_ZONE-2026-12-08-more.md section 4, "tier (audit)"): R04, R07, R08, R11,
R12, R13, R14; P03, P04, P07, P08; RP05, RP07, RP08, RP10, RP12: complex R 7, P 4, RP 5, as the cross game summary ("7/4/5").

FAMILIES (descriptive, fixed from the gate text only, never from data; the red_eclipse and ashworth eight arm convention): a family is
(kind, the ordered chain of game events of the gate). Events: a kill, damage dealt (a hit), a completed reload, an ammunition drop pickup,
a switch to the pistol (the pistol is not the spawn weapon, so a pistol kill or pistol reload needs the switch; summary switch reading).
FILTERS, not events: distance bounds, own speed, head flag, target movement, the magazine level at the reload, the reserve level, the
window lengths. 13 families: R 4, P 5, RP 4.

STRICT READING (descriptive, D30 and D54, BUG-SETS-SUMMARY-2026-12-10.md sections 3 and 5: "record 12/7/6 A2 -> 13/4/5 A5"): strict A =
DS8-P01, P02, P04, P05, P10; strict R adds DS8-RP05, RP07, RP08, RP12. "strict22" counts the 22 non A bugs, "Pstrict" the 4 strict P,
"RPstrict" the 5 strict RP.
"""
CLASSES = {
    "R": ["DS8-R02", "DS8-R03", "DS8-R04", "DS8-R07", "DS8-R08", "DS8-R11", "DS8-R12", "DS8-R13", "DS8-R14"],
    "P": ["DS8-P01", "DS8-P02", "DS8-P03", "DS8-P04", "DS8-P05", "DS8-P06", "DS8-P07", "DS8-P08", "DS8-P10"],
    "RP": ["DS8-RP01", "DS8-RP02", "DS8-RP03", "DS8-RP04", "DS8-RP05", "DS8-RP07", "DS8-RP08", "DS8-RP10", "DS8-RP12"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
COMPLEX = ("DS8-R04", "DS8-R07", "DS8-R08", "DS8-R11", "DS8-R12", "DS8-R13", "DS8-R14", "DS8-P03", "DS8-P04", "DS8-P07", "DS8-P08",
           "DS8-RP05", "DS8-RP07", "DS8-RP08", "DS8-RP10", "DS8-RP12")
FAMILIES = {
    "R kill": ["DS8-R03", "DS8-R04", "DS8-R07", "DS8-R12", "DS8-R13"],
    "R kill burst": ["DS8-R02", "DS8-R11"],
    "R hit": ["DS8-R14"],
    "R split hit": ["DS8-R08"],
    "P completed reload": ["DS8-P01", "DS8-P02", "DS8-P05", "DS8-P10"],
    "P pistol switch, completed reload": ["DS8-P03", "DS8-P08"],
    "P kill": ["DS8-P04"],
    "P pistol switch, kill": ["DS8-P07"],
    "P ammo pickup": ["DS8-P06"],
    "RP pistol switch, kill": ["DS8-RP01", "DS8-RP02", "DS8-RP04", "DS8-RP10"],
    "RP pistol switch, kill burst": ["DS8-RP03"],
    "RP completed reload, kill": ["DS8-RP05", "DS8-RP08"],
    "RP kill": ["DS8-RP07", "DS8-RP12"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("DS8-P01", "DS8-P02", "DS8-P04", "DS8-P05", "DS8-P10")
STRICT_R_FROM_RP = ("DS8-RP05", "DS8-RP07", "DS8-RP08", "DS8-RP12")
assert len(CLS) == 27 and all(len(v) == 9 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 13
assert [sum(CLS[b] == k for b in COMPLEX) for k in ("R", "P", "RP")] == [7, 4, 5]
assert all(CLS[b] == "P" for b in STRICT_A) and all(CLS[b] == "RP" for b in STRICT_R_FROM_RP)

BWT = r"D:\wt\bugs-dead_signal_exclusion_zone"
TAG = "bugs-dead_signal_exclusion_zone-freeze1"
TAG_COMMIT = "9e1995f031b376c4a369ba0f9c067992b2ed8e0f"
SPEC_REL = "ufa/adapters/dead_signal_exclusion_zone/bugs/armed_set-2026-12-08.json"
PLUGIN_REL = "ufa/adapters/dead_signal_exclusion_zone/bugs/custom_2026_12_08.py"
PATCHED_SHA = "d2f5cd35aa4adc02fe7bdbd109d49a9efd08e732fe62173e96915103839408cb"
HOOK_SHA = "5dea708a13c75778880acd6e97ef037ce7717672cc4037449bd9a16e1a51345e"
#: the plugin's id order (custom_2026_12_08.IDS): list index n
IDS = (["DS8-R%02d" % i for i in range(1, 15)] + ["DS8-P%02d" % i for i in range(1, 12)] + ["DS8-RP%02d" % i for i in range(1, 14)])
UNARMED_EXPECTED = sorted(["DS8-R01", "DS8-R05", "DS8-R06", "DS8-R09", "DS8-R10", "DS8-RP06", "DS8-RP09", "DS8-RP11", "DS8-P09",
                           "DS8-P11", "DS8-RP13"])


def check_against_tag():
    """The class map above must equal the spec AT THE FREEZE TAG ("armed" in order, every class); returns (tier, all patched ids in index
    order, code map {list index: cause id} over all 38)."""
    import json, subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    sp = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
    assert list(sp["armed"]) == ARMED, "armed order differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert len(cs) == 38 and all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert sorted(b for b in cs if b not in CLS) == UNARMED_EXPECTED, sorted(b for b in cs if b not in CLS)
    assert sorted(sp["spares_off"]) == UNARMED_EXPECTED and list(sp.get("spares") or []) == []
    assert sp["builds"]["patched"]["sha256"] == PATCHED_SHA and sp["builds"]["hook_only"]["sha256"] == HOOK_SHA, sp["builds"]
    plug = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{PLUGIN_REL}"], capture_output=True, check=True, text=True).stdout
    assert 'IDS = (["DS8-R%02d" % i for i in range(1, 15)] + ["DS8-P%02d" % i for i in range(1, 12)] + ["DS8-RP%02d" % i for i in range(1, 14)])' in plug
    for c in sp["causes"]:
        assert c["oracle"] == {"type": "DS8_CODE", "cid": c["id"]}, c["id"]
    code = {n: cid for n, cid in enumerate(IDS)}
    assert set(code.values()) == set(cs)
    return {b: ("complex" if b in COMPLEX else "simple") for b in ARMED}, list(IDS), code


if __name__ == "__main__":
    tier, allc, code = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| patched ids", len(allc), "| code indices", len(code), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "complex"))
