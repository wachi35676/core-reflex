r"""Bug readings for the EIGHT ARM mix check on sandstorm_cla_go FREEZE6 (2026-12-10). Fixed BEFORE any run of this check.

Source: tag bugs-sandstorm_cla_go-freeze6 (8ef2a1b3199320967f65e7c00136b9f58cdaefae) of D:\wt\bugs-sandstorm_cla_go:
frozen_set-2026-12-08-freeze6.json (keys "armed", "classes", "tiers") and armed_set-2026-12-08.json (58 causes, gates SS9, oracles SS9_BIT).
ARMED and COUNTED: the 39 of the frozen key "armed" (R 13, P 13, RP 13), all armed, all counted. The 19 other causes of the spec stay
patched in patched9 and are never armed; they are evaluated only to show that they stay silent.

FAMILIES (descriptive, fixed from the gate text of the spec only, never from data; the red_eclipse eight arm check's convention): a family
is (kind, the ordered chain of game events of the gate). Events: a hit, a kill, a rapid hit burst (rapid N), two usp kills in a window, a
completed reload, a started reload, a shot, a weapon switch that cancels a reload, a weapon draw back (DRAWBACK), damage taken during a
reload, and the spent reserve state reached by reloads (PRE res_le). Treated as FILTERS of an event, not as events: distance bounds
(dmin, dmax), stance, still, airborne (air), head flag, reaction window (react), magazine and reserve levels on the event (mag_eq, mag_lt,
mag_le, rle, take).
13 families: R 3, P 6, RP 4.
STRICT READING (descriptive, D30 and D54, from D:\wt\core-reflex\gemini-night\BUG-SETS-SUMMARY-2026-12-10.md section 4): strict R 26 (the
13 R and the 13 RP, read as R), strict P 2 (SS9-P-08, SS9-P-09), strict A 11 (the other 11 P). "strict28" counts the 28 non A bugs,
"Pstrict" the 2 strict P.
"""
CLASSES = {
    "R": ["SS9-R-01", "SS9-R-02", "SS9-R-03", "SS9-R-04", "SS9-R-05", "SS9-R-06", "SS9-R-07", "SS9-R-08", "SS9-R-09", "SS9-R-10",
          "SS9-R-11", "SS9-R-12", "SS9-R-13"],
    "P": ["SS9-P-01", "SS9-P-02", "SS9-P-03", "SS9-P-04", "SS9-P-05", "SS9-P-06", "SS9-P-07", "SS9-P-08", "SS9-P-09", "SS9-P-10",
          "SS9-P-11", "SS9-P-17", "SS9-P-20"],
    "RP": ["SS9-RP-01", "SS9-RP-02", "SS9-RP-03", "SS9-RP-04", "SS9-RP-05", "SS9-RP-06", "SS9-RP-10", "SS9-RP-12", "SS9-RP-13",
           "SS9-RP-16", "SS9-RP-20", "SS9-RP-21", "SS9-RP-18"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R hit": ["SS9-R-02", "SS9-R-03", "SS9-R-04", "SS9-R-05", "SS9-R-06", "SS9-R-07", "SS9-R-09", "SS9-R-13"],
    "R kill": ["SS9-R-01", "SS9-R-08", "SS9-R-11", "SS9-R-12"],
    "R rapid hit burst": ["SS9-R-10"],
    "P completed reload": ["SS9-P-01", "SS9-P-02", "SS9-P-03", "SS9-P-10"],
    "P started reload": ["SS9-P-04", "SS9-P-17"],
    "P shot": ["SS9-P-05", "SS9-P-06", "SS9-P-11"],
    "P switch cancelling a reload": ["SS9-P-07"],
    "P weapon draw back": ["SS9-P-08", "SS9-P-09"],
    "P damage taken during a reload": ["SS9-P-20"],
    "RP spent reserve, hit": ["SS9-RP-01", "SS9-RP-02", "SS9-RP-03", "SS9-RP-04", "SS9-RP-06", "SS9-RP-10", "SS9-RP-12", "SS9-RP-13",
                              "SS9-RP-18", "SS9-RP-20"],
    "RP spent reserve, kill": ["SS9-RP-05"],
    "RP spent reserve, rapid hit burst": ["SS9-RP-16"],
    "RP spent reserve, two usp kills": ["SS9-RP-21"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("SS9-P-01", "SS9-P-02", "SS9-P-03", "SS9-P-04", "SS9-P-05", "SS9-P-06", "SS9-P-07", "SS9-P-10", "SS9-P-11", "SS9-P-17",
            "SS9-P-20")
assert len(CLS) == 39 and all(len(v) == 13 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 13
assert all(CLS[b] == "P" for b in STRICT_A) and len(STRICT_A) == 11

BWT = r"D:\wt\bugs-sandstorm_cla_go"
TAG = "bugs-sandstorm_cla_go-freeze6"
TAG_COMMIT = "8ef2a1b3199320967f65e7c00136b9f58cdaefae"
SPEC_REL = "ufa/adapters/sandstorm_cla_go/bugs/armed_set-2026-12-08.json"
FROZEN_REL = "ufa/adapters/sandstorm_cla_go/bugs/frozen_set-2026-12-08-freeze6.json"


def check_against_tag():
    """The class map above must equal the frozen key "classes" AT THE FREEZE TAG, and "armed" in order; returns (tier, all spec ids,
    code map {(counter, bit): cause id} over all 58 causes)."""
    import json, subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    fz = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{FROZEN_REL}"], capture_output=True, check=True).stdout)
    sp = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
    assert {c: list(v) for c, v in fz["classes"].items()} == CLASSES, "class map differs from the tag"
    assert list(fz["armed"]) == ARMED, "armed order differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    code = {}
    for c in sp["causes"]:
        k = (c["oracle"]["counter"], int(c["oracle"]["bit"]))
        assert c["oracle"]["type"] == "SS9_BIT" and k not in code, (c["id"], k)
        code[k] = c["id"]
    return {b: fz["tiers"][b] for b in ARMED}, [c["id"] for c in sp["causes"]], code


if __name__ == "__main__":
    tier, allc, code = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| spec causes", len(allc), "| code bits", len(code), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "complex"))
