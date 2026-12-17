r"""Bug readings for the red_eclipse mix check on the FREEZE7 set (2026-12-08). Fixed BEFORE any run of this check.

Source: tag bugs-red_eclipse-freeze7 (b9127040e), spec armed_set-2026-12-07-final7.json (key "armed", class lists; key "causes", tier),
results file BUGS-RED_ECLIPSE-2026-12-07-repair.md, section "The kept set" (trigger text).

ARMED and COUNTED: the 33 of the spec's armed key (R 11, P 11, RP 11), all armed, all counted.
The spec holds 50 causes; the 17 not armed (dropped and spares) are evaluated too, only to check that their oracles stay silent.

FAMILIES (descriptive): a family is (kind, the ordered chain of game events of the gate). The events are: smg kill, a second smg kill
within the window, a third smg kill within the window, an smg hit burst (several distinct smg hit steps within a few steps), an smg hit
on the damager, an emptied smg reload, two emptied smg reloads, a switch to the rifle (or a pickup selecting it), a rifle hit, an emptied
rifle reload, a rifle kill, a switch to the pistol, an emptied pistol reload, a pistol hit, a pistol kill. Treated as FILTERS of an event,
not as events: a count of earlier smg hit steps since spawn (0, 3, 5 or 10), the head flag, "within 15 steps of hostile damage", "the
victim is the client that damaged the agent", and the window lengths. Fixed from the trigger text only, never from data.
18 families: R 4, P 7, RP 7.
RELOAD_LAST: the five kept bugs whose last link is an emptied reload (they can act at a step where the agent dies, which the stream
cannot show): RE-AMM-161, 162, 165, 167, 444.
"""
CLASSES = {
    "R": ["RE-KIL-401", "RE-KIL-403", "RE-KIL-102", "RE-KIL-501", "RE-KIL-503", "RE-KIL-504", "RE-KIL-505", "RE-HIT-508", "RE-KIL-509",
          "RE-HIT-510", "RE-KIL-513"],
    "P": ["RE-AMM-161", "RE-AMM-162", "RE-AMM-165", "RE-AMM-167", "RE-KIL-211", "RE-KIL-243", "RE-KIL-182", "RE-KIL-349", "RE-KIL-448",
          "RE-AMM-444", "RE-KIL-545"],
    "RP": ["RE-KIL-425", "RE-KIL-426", "RE-KIL-184", "RE-KIL-422", "RE-KIL-522", "RE-KIL-523", "RE-HIT-525", "RE-HIT-526", "RE-HIT-527",
           "RE-KIL-529", "RE-HIT-531"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R smg kill": ["RE-KIL-401", "RE-KIL-403", "RE-KIL-505", "RE-KIL-501", "RE-KIL-509"],
    "R two smg kills": ["RE-KIL-102", "RE-KIL-504", "RE-KIL-513"],
    "R three smg kills": ["RE-KIL-503"],
    "R smg hit burst": ["RE-HIT-508", "RE-HIT-510"],
    "P emptied smg reload": ["RE-AMM-161", "RE-AMM-162", "RE-AMM-165"],
    "P two emptied smg reloads": ["RE-AMM-167"],
    "P emptied smg reload, smg kill": ["RE-KIL-211", "RE-KIL-243"],
    "P emptied smg reload, rifle kill": ["RE-KIL-182", "RE-KIL-349"],
    "P two emptied smg reloads, smg kill": ["RE-KIL-448"],
    "P rifle switch, rifle hit, emptied rifle reload": ["RE-AMM-444"],
    "P pistol switch, emptied pistol reload, pistol kill": ["RE-KIL-545"],
    "RP emptied smg reload, smg kill": ["RE-KIL-425", "RE-KIL-426", "RE-KIL-522"],
    "RP emptied smg reload, two smg kills": ["RE-KIL-184", "RE-KIL-523"],
    "RP emptied smg reload, smg hit burst": ["RE-HIT-525"],
    "RP emptied smg reload, smg hit on damager": ["RE-HIT-527"],
    "RP rifle switch, rifle kill": ["RE-KIL-422", "RE-KIL-529"],
    "RP pistol switch, emptied pistol reload, pistol hit": ["RE-HIT-526"],
    "RP pistol switch, pistol hit": ["RE-HIT-531"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
RELOAD_LAST = ["RE-AMM-161", "RE-AMM-162", "RE-AMM-165", "RE-AMM-167", "RE-AMM-444"]
assert len(CLS) == 33 and all(len(v) == 11 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 18


def check_against_tag():
    """The class map above must equal the armed key of the spec AT THE FREEZE TAG, in order."""
    import json, subprocess
    t = subprocess.run(["git", "-C", r"D:\wt\bugs-red_eclipse", "show",
                        "bugs-red_eclipse-freeze7:ufa/adapters/red_eclipse/bugs/armed_set-2026-12-07-final7.json"],
                       capture_output=True, check=True).stdout
    sp = json.loads(t)
    assert {c: list(v) for c, v in sp["armed"].items()} == CLASSES, "class map differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    return {b: cs[b]["tier"] for b in ARMED}, [c["id"] for c in sp["causes"]]


if __name__ == "__main__":
    tier, allc = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
