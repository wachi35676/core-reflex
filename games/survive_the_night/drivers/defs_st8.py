r"""Bug readings for the survive_the_night EIGHT ARM mix check on the FREEZE7 set (2026-12-10). Fixed BEFORE any run of this check.

Source: tag bugs-survive_the_night-freeze7 (61fbe8cd0), spec ufa/adapters/survive_the_night/bugs/armed_set-2026-12-08-frozen7.json
(key "armed": class lists R 14, P 14, RP 14; key "causes": 46 causes, gate and oracle of each), labels bugs-work/more/labels-more.json at
the tag (tier per id) with STN-AMM-01 and STN-N20 taken at the LOWER tier (simple) as DESIGN-R9.md section 2 decides; results file
BUGS-SURVIVE_THE_NIGHT-2026-12-08-repair.md (complex tier R 6, P 7, RP 14).

ARMED and COUNTED: the 42 of the spec's armed key, all armed, all counted.
The spec holds 46 causes; the 4 spares never armed (spare_ids_off: STN-DMG-03, STN-RP-23, STN-RP-33, STN-N25) are evaluated too, only to
check that their markers and oracles stay silent.

FAMILIES (descriptive; the record has NO family count for this set, BUG-SETS-SUMMARY-2026-12-10.json "families": "not in record"; so
they are fixed HERE from the gate text only, never from data, before any run of this check). A family is (kind, the prefix link of the
gate, the final act): prefix one of none, reload done (STN_RELDONE), reserve emptied (STN_AMMOSTATE res 0), magazine low (STN_AMMOSTATE
mag_below); final act one of knife hit, knife kill, knife or pistol hit, pistol hit, pistol kill, kill with any weapon, reload done,
reload from empty, last round. Treated as FILTERS of an act, not as acts: distance, head, Runner or Walker, in the air, reaction window
after damage taken, a second hit within a window, the agent's health, the target's health, reserve and magazine levels, the reload tax.
17 families: R 2, P 10, RP 5.
STRICT READING (descriptive, D30 and D54; BUG-SETS-SUMMARY-2026-12-10.md section 3 row and the per bug table): strict R 14, P 9, RP 14,
A 5; the five frozen P read as A are STN-HAZ-02, STN-HAZ-04, STN-HAZ-05 (damage taken, then a kill under a health state) and STN-N22,
STN-N23 (wear a Walker down, then a knife hit or kill). Every kept P and RP of the strict reading rests on drawing the pistol (SW); the
alternative reading (SW no step) gives R 28, P 0, RP 0, A 14 and is printed beside it, not computed as a reading here.
"""
import json
import subprocess
from collections import Counter

BWT = r"D:\wt\bugs-survive_the_night"
TAG = "bugs-survive_the_night-freeze7"
SPEC_REL = "ufa/adapters/survive_the_night/bugs/armed_set-2026-12-08-frozen7.json"
CLASSES = {
    "R": ["STN-N27", "STN-N18", "STN-N14", "STN-N01", "STN-N32", "STN-N33", "STN-N05", "STN-N28", "STN-N06", "STN-N30", "STN-N29",
          "STN-N08", "STN-N15", "STN-N09"],
    "P": ["STN-AMM-13", "STN-AMM-14", "STN-AMM-01", "STN-RP-15", "STN-HAZ-02", "STN-HAZ-04", "STN-RP-22", "STN-HAZ-05", "STN-RP-30",
          "STN-N23", "STN-N20", "STN-RP-32", "STN-N22", "STN-RP-36"],
    "RP": ["STN-RP-24", "STN-RP-20", "STN-RP-26", "STN-RP-27", "STN-RP-17", "STN-RP-19", "STN-RP-29", "STN-RP-35", "STN-RP-28",
           "STN-RP-21", "STN-RP-34", "STN-RP-16", "STN-RP-18", "STN-RP-25"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
SPARES = ["STN-DMG-03", "STN-RP-23", "STN-RP-33", "STN-N25"]
LOWER_TIER = ("STN-AMM-01", "STN-N20")          # DESIGN-R9.md section 2: tier taken as the lower (simple)
FAMILIES = {
    "R knife hit": ["STN-N27", "STN-N14", "STN-N01", "STN-N32", "STN-N33", "STN-N28", "STN-N06", "STN-N30", "STN-N29", "STN-N08",
                    "STN-N15", "STN-N09"],
    "R knife or pistol hit": ["STN-N18", "STN-N05"],
    "P reload done": ["STN-AMM-13"],
    "P last round": ["STN-AMM-14"],
    "P reload from empty": ["STN-AMM-01"],
    "P reload done, pistol kill": ["STN-RP-15", "STN-RP-36"],
    "P reserve emptied, pistol kill": ["STN-RP-22", "STN-RP-32"],
    "P reserve emptied, pistol hit": ["STN-RP-30"],
    "P kill with any weapon": ["STN-HAZ-02", "STN-HAZ-04", "STN-HAZ-05"],
    "P knife kill": ["STN-N23"],
    "P knife hit": ["STN-N22"],
    "P pistol kill": ["STN-N20"],
    "RP reserve emptied, pistol hit": ["STN-RP-24", "STN-RP-26", "STN-RP-29", "STN-RP-35", "STN-RP-21"],
    "RP reserve emptied, pistol kill": ["STN-RP-17"],
    "RP reload done, pistol hit": ["STN-RP-20", "STN-RP-27", "STN-RP-28", "STN-RP-19", "STN-RP-34", "STN-RP-18"],
    "RP reload done, pistol kill": ["STN-RP-25"],
    "RP magazine low, pistol hit": ["STN-RP-16"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = ("STN-HAZ-02", "STN-HAZ-04", "STN-HAZ-05", "STN-N22", "STN-N23")
assert sorted(FAM_OF) == sorted(ARMED) and len(FAM_OF) == 42
assert all(f.split()[0] == CLS[b] for b, f in FAM_OF.items())
assert Counter(f.split()[0] for f in FAMILIES) == Counter({"R": 2, "P": 10, "RP": 5})
assert all(CLS[b] == "P" for b in STRICT_A)


def git_show(rel):
    return subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{rel}"], capture_output=True, check=True).stdout


def check_against_tag():
    """Classes equal the spec at the tag; returns (tier per armed id 'C' or 'S', all 46 cause ids in spec order, spec dict)."""
    spec = json.loads(git_show(SPEC_REL))
    assert {k: list(v) for k, v in spec["armed"].items()} == CLASSES, "classes differ from the spec at the tag"
    assert list(spec["spare_ids_off"]) == SPARES
    ids = [c["id"] for c in spec["causes"]]
    assert len(ids) == 46 and set(ARMED) | set(SPARES) == set(ids)
    lab = json.loads(git_show("bugs-work/more/labels-more.json"))
    tier = {b: ("S" if b in LOWER_TIER else ("C" if lab[b]["tier"] == "complex" else "S")) for b in ARMED}
    assert Counter(CLS[b] for b in ARMED if tier[b] == "C") == Counter({"R": 6, "P": 7, "RP": 14}), Counter(CLS[b] for b in ARMED if tier[b] == "C")
    assert all(c["oracle"] == {"type": "STN_MARK9", "id": c["id"]} for c in spec["causes"])
    return tier, ids, spec


if __name__ == "__main__":
    t, ids, _ = check_against_tag()
    print("ok", len(ids), "causes;", Counter((CLS[b], t[b]) for b in ARMED))
