r"""Bug readings for the warsow eight arm mix check on the FREEZE1 set (2026-12-11). Fixed BEFORE any run of this check.

Source: tag bugs-warsow-freeze1 (fb4c907d3) of D:\wt\bugs-warsow, spec ufa/adapters/warsow/bugs/armed_set-2026-12-08.json (key "armed",
the 24 ids in arming order; key "causes", class and tier), tracker ufa/adapters/warsow/bugs/custom_2026_12_08.py (the predicates).

ARMED and COUNTED: the 24 of the spec's armed key (R 8, P 8, RP 8), all armed, all counted. The spec holds 31 causes; the 6 spares
(WS8-R04, R05, R06, R07, R15, P10) and the dropped WS8-P05 are never armed and are evaluated only to check that their bits stay silent.

FAMILIES (descriptive): a family is (kind, the ordered chain of game events of the gate). Events: a gunblade kill credit, a gunblade
damage step, a gunblade hit burst (hit window of the tracker), a pickup of a non start weapon followed by holding it ("picked weapon",
pickup and switch), a hit or kill with the picked weapon, a picked weapon hit burst, the picked weapon's ammo fired to 0, the held
picked weapon picked up again, the held picked weapon refilled by an ammo pickup, a third kill of a life, the ammo pack dropped by the
agent's own victim collected, armour absorbing enemy damage. FILTERS, not events: distance (kdg >= 500, kdP >= 400, kd >= 400, hdg >= 400,
hdP >= 600), own speed (hs >= 250 or 300), own vertical speed (vz >= 30, airborne), the victim's movement (vmoveg >= 30), enemy damage in
the last 0.93 s (react). Fixed from the predicate text only, never from data. 15 families: R 3, P 8, RP 4.

STRICT READING (descriptive; D30, D36, D54; BUG-SETS-SUMMARY-2026-12-10.md warsow row, frozen record section 1.1): WS8-P03, P06, P09 read
as A, WS8-RP06 and RP07 read as R; strict counts R 10, P 5, RP 6, A 3. "strict21" counts the 21 non A bugs, "Pstrict" the 5 strict P
(P01, P02, P04, P07, P08), "RPstrict" the 6 strict RP (RP01..RP05, RP08). The alternative reading of the summary (10/3/6 A5) is printed
there, not here.
"""
CLASSES = {
    "R": ["WS8-R09", "WS8-R10", "WS8-R11", "WS8-R12", "WS8-R13", "WS8-R01", "WS8-R02", "WS8-R03"],
    "P": ["WS8-P01", "WS8-P02", "WS8-P03", "WS8-P04", "WS8-P07", "WS8-P08", "WS8-P06", "WS8-P09"],
    "RP": ["WS8-RP01", "WS8-RP02", "WS8-RP03", "WS8-RP04", "WS8-RP05", "WS8-RP06", "WS8-RP07", "WS8-RP08"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R gunblade kill": ["WS8-R01", "WS8-R02", "WS8-R03", "WS8-R09", "WS8-R10"],
    "R gunblade hit": ["WS8-R12", "WS8-R13"],
    "R gunblade hit burst": ["WS8-R11"],
    "P pickup, switch, hit": ["WS8-P01"],
    "P pickup, switch, kill": ["WS8-P02"],
    "P three kills in a life": ["WS8-P03"],
    "P pickup, switch, ammo fired to 0": ["WS8-P04"],
    "P pickup, switch, picked up again": ["WS8-P07"],
    "P pickup, switch, ammo pickup": ["WS8-P08"],
    "P kill, victim's pack collected": ["WS8-P06"],
    "P armour pickup, absorb": ["WS8-P09"],
    "RP pickup, switch, hit": ["WS8-RP01", "WS8-RP02", "WS8-RP03", "WS8-RP08"],
    "RP pickup, switch, hit burst": ["WS8-RP05"],
    "RP pickup, switch, kill": ["WS8-RP04"],
    "RP three kills in a life": ["WS8-RP06", "WS8-RP07"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("WS8-P03", "WS8-P06", "WS8-P09")
STRICT_R_FROM_RP = ("WS8-RP06", "WS8-RP07")
UNARMED_EXPECTED = ["WS8-R04", "WS8-R05", "WS8-R06", "WS8-R07", "WS8-R15", "WS8-P10", "WS8-P05"]
assert len(CLS) == 24 and all(len(v) == 8 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 15
BWT = r"D:\wt\bugs-warsow"
TAG = "bugs-warsow-freeze1"
TAG_COMMIT = "fb4c907d3f0f8470703544622e0ee10eed8128cf"
SPEC_REL = "ufa/adapters/warsow/bugs/armed_set-2026-12-08.json"


def check_against_tag():
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids)."""
    import json, subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert sorted(sp["spares"]) == sorted(UNARMED_EXPECTED[:6]) and list(sp["dropped"]) == ["WS8-P05"]
    allc = [c["id"] for c in sp["causes"]]
    assert sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)
    return {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
