r"""REFILL COPY (ashworth_station, 2026-12-15) of defs_as8.py for the refill evaluator. Changes, nothing else: CLASSES gets the
46 AS8-RF ids (R 20 appended to R, RP 26 appended to RP; armed and counted); BWT, TAG, TAG_COMMIT, SPEC_REL point at the refill
worktree, commit 3b1c99f7a8a712eaac2eada225b47d6fc11777ae and spec armed_set-refill-2026-12-14.json; the frozen spec is still checked at the frozen tag in the frozen
worktree; check_against_tag returns (tier, all 79 ids, code map of the score channel over the 33 frozen ids, code map of the hits
channel over refill ids 0..32, code map of the shots channel over refill ids 33..45). FAMILIES, COMPLEX and the strict readings stay
frozen only (descriptive tables of the eight arm check, not used by the refill evaluator). PATCHED_SHA is the refill build.
Original docstring follows.

Bug readings for the EIGHT ARM mix check on ashworth_station FREEZE1 (2026-12-10, D25, D86, D87). Fixed BEFORE any run of this check.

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
FROZEN_CLASSES = {k: list(v) for k, v in CLASSES.items()}
FROZEN_ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
NEW_IDS = ['AS8-RF-R01', 'AS8-RF-R02', 'AS8-RF-R03', 'AS8-RF-R04', 'AS8-RF-R05', 'AS8-RF-R06', 'AS8-RF-R07', 'AS8-RF-R08', 'AS8-RF-R09', 'AS8-RF-R10', 'AS8-RF-R11', 'AS8-RF-R12', 'AS8-RF-R13', 'AS8-RF-R14', 'AS8-RF-R15', 'AS8-RF-R16', 'AS8-RF-R17', 'AS8-RF-R18', 'AS8-RF-R19', 'AS8-RF-R20', 'AS8-RF-RP01', 'AS8-RF-RP02', 'AS8-RF-RP03', 'AS8-RF-RP04', 'AS8-RF-RP05', 'AS8-RF-RP06', 'AS8-RF-RP07', 'AS8-RF-RP08', 'AS8-RF-RP09', 'AS8-RF-RP10', 'AS8-RF-RP11', 'AS8-RF-RP12', 'AS8-RF-RP13', 'AS8-RF-RP14', 'AS8-RF-RP15', 'AS8-RF-RP16', 'AS8-RF-RP17', 'AS8-RF-RP18', 'AS8-RF-RP19', 'AS8-RF-RP20', 'AS8-RF-RP21', 'AS8-RF-RP22', 'AS8-RF-RP23', 'AS8-RF-RP24', 'AS8-RF-RP25', 'AS8-RF-RP26']   # REFILL
CLASSES = {"R": CLASSES["R"] + NEW_IDS[:20], "P": list(CLASSES["P"]), "RP": CLASSES["RP"] + NEW_IDS[20:]}   # REFILL
ARMED = FROZEN_ARMED + NEW_IDS   # REFILL: the refill spec's armed order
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
assert len(CLS) == 76 and [len(v) for v in CLASSES.values()] == [30, 10, 36]   # REFILL
assert sorted(FAM_OF) == sorted(FROZEN_ARMED), "every frozen counted bug in exactly one family"   # REFILL
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 19
assert [sum(CLS[b] == k for b in COMPLEX) for k in ("R", "P", "RP")] == [6, 7, 7]
assert all(CLS[b] == "P" for b in STRICT_A) and all(CLS[b] == "RP" for b in STRICT_R_FROM_RP)

BWT = r"D:\wt\bugs-ashworth_station-refill"   # REFILL
TAG = "3b1c99f7a8a712eaac2eada225b47d6fc11777ae"   # REFILL
TAG_COMMIT = "3b1c99f7a8a712eaac2eada225b47d6fc11777ae"   # REFILL
SPEC_REL = "ufa/adapters/ashworth_station/bugs/armed_set-refill-2026-12-14.json"   # REFILL
FROZEN_BWT = r"D:\wt\bugs-ashworth_station"
FROZEN_TAG = "bugs-ashworth_station-freeze1"
FROZEN_COMMIT = "ec3b3eab56b184f7701deecf0d7e62c53cdc56fc"
FROZEN_SPEC_REL = "ufa/adapters/ashworth_station/bugs/armed_set-2026-12-08.json"
RF_PLUGIN_REL = "ufa/adapters/ashworth_station/bugs/custom_refill_2026_12_15.py"
PLUGIN_REL = "ufa/adapters/ashworth_station/bugs/custom_2026_12_08.py"
PATCHED_SHA = "9a8b5cfe08acfec318521c1ab0879931874f7988b2b44be08755dea80c685493"   # REFILL
FROZEN_PATCHED_SHA = "bd108a6ce9723323ac698c34a438de2a5127e914939fe3441e8f4be78d210c4f"
HOOK_SHA = "ae38099261d39ee5492c35d89912d398e21f8d679cfa7e15b647a467d217242e"
BIT0 = 20
#: the plugin's id order (custom_2026_12_08.IDS): bit 20 + n
IDS = (["AS8-R%02d" % i for i in range(1, 12)] + ["AS8-P%02d" % i for i in range(1, 12)] + ["AS8-RP%02d" % i for i in range(1, 12)])


def check_against_tag():
    """REFILL: the frozen part at the frozen tag (frozen worktree) and the refill spec at the refill commit. Returns (tier of the armed,
    all 79 ids (frozen 33 in bit order, then the 46 refill ids), code map of extra.score_value {bit: frozen id}, code map of extra.hits
    {bit: refill id 0..32}, code map of extra.shots {bit: refill id 33..45})."""
    import json, subprocess
    fc = subprocess.run(["git", "-C", FROZEN_BWT, "rev-parse", f"{FROZEN_TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert fc == FROZEN_COMMIT, fc
    fz = json.loads(subprocess.run(["git", "-C", FROZEN_BWT, "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert list(fz["armed"]) == FROZEN_ARMED, "armed order differs from the frozen tag"
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    sp = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
    assert list(sp["armed"]) == ARMED, "armed order differs from the refill commit"
    assert sp["causes"][:30] == fz["causes"] and sp["support"][:10] == fz["support"] and sp["spares"] == fz["spares"]
    cs = {c["id"]: c for c in sp["causes"]}
    assert sorted(cs) == sorted(ARMED) and all(cs[b]["class"] == CLS[b] for b in ARMED)
    spares = [c["id"] for c in sp["spares"]]
    assert sorted(spares) == ["AS8-P11", "AS8-R03", "AS8-RP09"], spares
    assert sp["builds"]["patched"]["sha256"] == PATCHED_SHA and sp["builds"]["hook_only"]["sha256"] == HOOK_SHA, sp["builds"]
    assert fz["builds"]["patched"]["sha256"] == FROZEN_PATCHED_SHA
    plug = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{PLUGIN_REL}"], capture_output=True, check=True, text=True).stdout
    assert 'IDS = (["AS8-R%02d" % i for i in range(1, 12)] + ["AS8-P%02d" % i for i in range(1, 12)] + ["AS8-RP%02d" % i for i in range(1, 12)])' in plug
    assert "BIT0 = 20" in plug
    rfp = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{RF_PLUGIN_REL}"], capture_output=True, check=True, text=True).stdout
    assert "BIT0 = 20" in rfp and "assert len(IDS) == 46" in rfp
    for c in list(sp["causes"]) + list(sp["spares"]):
        want = {"type": "ASRF_BIT", "cid": c["id"]} if c["id"] in NEW_IDS else {"type": "AS8_BIT", "cid": c["id"]}
        assert c["oracle"] == want, c["id"]
    code = {BIT0 + n: cid for n, cid in enumerate(IDS)}
    code2 = {BIT0 + n: cid for n, cid in enumerate(NEW_IDS[:33])}
    code3 = {BIT0 + n: cid for n, cid in enumerate(NEW_IDS[33:])}
    assert sp["refill"]["channels"] == {"hits": NEW_IDS[:33], "shots": NEW_IDS[33:]}
    assert set(code.values()) == set(FROZEN_ARMED) | set(spares) and set(code2.values()) | set(code3.values()) == set(NEW_IDS)
    return {b: ("complex" if b in COMPLEX else "simple") for b in ARMED}, list(IDS) + list(NEW_IDS), code, code2, code3


if __name__ == "__main__":
    tier, allc, code, code2, code3 = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| patched ids", len(allc), "| code bits", len(code), len(code2), len(code3), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "complex"))
