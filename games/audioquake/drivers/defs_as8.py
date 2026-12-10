r"""Bug readings for the EIGHT ARM mix check on ashworth_station FREEZE1 (2026-12-10, D25, D86, D87). Fixed BEFORE any run of this check.

Source: tag bugs-ashworth_station-freeze1 (ec3b3eab56b184f7701deecf0d7e62c53cdc56fc) of D:\wt\bugs-ashworth_station:
ufa/adapters/ashworth_station/bugs/armed_set-2026-12-08.json (30 causes "causes", 3 "spares", key "armed" with the 30 ids in order, key
"builds" with patched bd108a6c and hook_only ae380992; gates AS8 or chain, oracles AS8_BIT, plugin custom_2026_12_08).
ARMED and COUNTED: the 30 of the key "armed" (R 10, P 10, RP 10), all armed, all counted. The 3 spares (AS8-R03, AS8-P11, AS8-RP09) are
patched in build8 patched but never armed; they are evaluated only to show that they stay silent.
CHANNEL: the patch writes the game's score as (real score mod 2^20) + code, code = sum of 2^(20+n) over the causes whose predicate holds at
this control step, n = index of the cause in custom_2026_12_08.IDS (R01..R11, P01..P11, RP01..RP11), REPLACED every step; the stream
carries it in obs.extra.score_value (and obs.extra.score.self). Bit 20+n maps to exactly one of the 33 patched ids.

TIERS (complex), from the design table bugs-work/more8/DESIGN-TABLE-2026-12-08.md at the tag (sections 3 to 5): R05, R06, R08, R09, R10,
R11; P02, P03, P04, P05, P06, P08, P10; RP01, RP02, RP03, RP04, RP08, RP10, RP11 (RP09 is a spare): complex R 6, P 7, RP 7, as the cross game
summary (BUG-SETS-SUMMARY-2026-12-10.md section 3, "6/7/7").

FAMILIES (descriptive, fixed from the gate text of the design table only, never from data; the red_eclipse eight arm check's convention): a
family is (kind, the ordered chain of game events of the gate). Events: a kill, a hit, damage taken, a wave clear, the train doors opening,
a completed reload, an ammo box pickup, a medkit pickup, a switch to the SMG. Treated as FILTERS of an event, not as events: distance bounds,
own speed, airborne, head flag, enemy type, the magazine level at the reload, the window lengths, the wave number of a clear.
19 families: R 4, P 9, RP 6.

STRICT READING (descriptive, D30 and D54, BUG-SETS-SUMMARY-2026-12-10.md sections 3 and 5: "frozen 10/10/10 -> 12/7/8 A3"): strict A = AS8-P01,
AS8-P05, AS8-P06; strict R adds AS8-RP01 and AS8-RP02. "strict27" counts the 27 non A bugs, "Pstrict" the 7 strict P, "RPstrict" the 8
strict RP.
"""
CLASSES = {
    "R": ["AS8-R01", "AS8-R02", "AS8-R04", "AS8-R05", "AS8-R06", "AS8-R07", "AS8-R08", "AS8-R09", "AS8-R10", "AS8-R11"],
    "P": ["AS8-P01", "AS8-P02", "AS8-P03", "AS8-P04", "AS8-P05", "AS8-P06", "AS8-P07", "AS8-P08", "AS8-P09", "AS8-P10"],
    "RP": ["AS8-RP01", "AS8-RP02", "AS8-RP03", "AS8-RP04", "AS8-RP05", "AS8-RP06", "AS8-RP07", "AS8-RP08", "AS8-RP10", "AS8-RP11"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
COMPLEX = ("AS8-R05", "AS8-R06", "AS8-R08", "AS8-R09", "AS8-R10", "AS8-R11", "AS8-P02", "AS8-P03", "AS8-P04", "AS8-P05", "AS8-P06",
           "AS8-P08", "AS8-P10", "AS8-RP01", "AS8-RP02", "AS8-RP03", "AS8-RP04", "AS8-RP08", "AS8-RP10", "AS8-RP11")
FAMILIES = {
    "R kill": ["AS8-R01", "AS8-R04", "AS8-R05", "AS8-R06", "AS8-R09", "AS8-R11"],
    "R kill burst": ["AS8-R02", "AS8-R08"],
    "R damage taken, kill": ["AS8-R07"],
    "R hit, hit on a new target": ["AS8-R10"],
    "P wave clear": ["AS8-P01"],
    "P wave clear, wave clear": ["AS8-P02"],
    "P wave clear, wave clear, kill": ["AS8-P03"],
    "P wave clear, train open, kill": ["AS8-P04"],
    "P completed reload": ["AS8-P05", "AS8-P06"],
    "P kill, ammo pickup": ["AS8-P07"],
    "P damage taken, kill, medkit pickup": ["AS8-P08"],
    "P SMG switch, kill": ["AS8-P09"],
    "P SMG switch, completed reload": ["AS8-P10"],
    "RP ammo pickup, kill": ["AS8-RP01"],
    "RP completed reload, kill": ["AS8-RP02", "AS8-RP11"],
    "RP wave clear, wave clear, kill": ["AS8-RP03", "AS8-RP04"],
    "RP SMG switch, kill": ["AS8-RP05", "AS8-RP07"],
    "RP SMG switch, kill burst": ["AS8-RP06"],
    "RP wave clear, train open, kill": ["AS8-RP08", "AS8-RP10"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("AS8-P01", "AS8-P05", "AS8-P06")
STRICT_R_FROM_RP = ("AS8-RP01", "AS8-RP02")
assert len(CLS) == 30 and all(len(v) == 10 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 19
assert [sum(CLS[b] == k for b in COMPLEX) for k in ("R", "P", "RP")] == [6, 7, 7]
assert all(CLS[b] == "P" for b in STRICT_A) and all(CLS[b] == "RP" for b in STRICT_R_FROM_RP)

BWT = r"D:\wt\bugs-ashworth_station"
TAG = "bugs-ashworth_station-freeze1"
TAG_COMMIT = "ec3b3eab56b184f7701deecf0d7e62c53cdc56fc"
SPEC_REL = "ufa/adapters/ashworth_station/bugs/armed_set-2026-12-08.json"
PLUGIN_REL = "ufa/adapters/ashworth_station/bugs/custom_2026_12_08.py"
PATCHED_SHA = "bd108a6ce9723323ac698c34a438de2a5127e914939fe3441e8f4be78d210c4f"
HOOK_SHA = "ae38099261d39ee5492c35d89912d398e21f8d679cfa7e15b647a467d217242e"
BIT0 = 20
#: the plugin's id order (custom_2026_12_08.IDS): bit 20 + n
IDS = (["AS8-R%02d" % i for i in range(1, 12)] + ["AS8-P%02d" % i for i in range(1, 12)] + ["AS8-RP%02d" % i for i in range(1, 12)])


def check_against_tag():
    """The class map above must equal the spec AT THE FREEZE TAG ("armed" in order, every class); returns (tier, all patched ids in bit
    order, code map {bit index: cause id} over all 33)."""
    import json, subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    sp = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
    assert list(sp["armed"]) == ARMED, "armed order differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert sorted(cs) == sorted(ARMED) and all(cs[b]["class"] == CLS[b] for b in ARMED)
    spares = [c["id"] for c in sp["spares"]]
    assert sorted(spares) == ["AS8-P11", "AS8-R03", "AS8-RP09"], spares
    assert sp["builds"]["patched"]["sha256"] == PATCHED_SHA and sp["builds"]["hook_only"]["sha256"] == HOOK_SHA, sp["builds"]
    plug = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{PLUGIN_REL}"], capture_output=True, check=True, text=True).stdout
    assert 'IDS = (["AS8-R%02d" % i for i in range(1, 12)] + ["AS8-P%02d" % i for i in range(1, 12)] + ["AS8-RP%02d" % i for i in range(1, 12)])' in plug
    assert "BIT0 = 20" in plug
    for c in list(sp["causes"]) + list(sp["spares"]):
        assert c["oracle"] == {"type": "AS8_BIT", "cid": c["id"]}, c["id"]
    code = {BIT0 + n: cid for n, cid in enumerate(IDS)}
    assert set(code.values()) == set(ARMED) | set(spares)
    return {b: ("complex" if b in COMPLEX else "simple") for b in ARMED}, list(IDS), code


if __name__ == "__main__":
    tier, allc, code = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| patched ids", len(allc), "| code bits", len(code), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "complex"))
