r"""Bug readings for the alien_arena eight arm mix check on the FREEZE2 set (2026-12-13). Fixed BEFORE any run of this check.

Source: tag bugs-alien_arena-freeze2 (b54ad175a) of D:\wt\bugs-alien_arena, spec ufa/adapters/alien_arena/bugs/armed_set_2026-12-10.json
(key "armed", the 45 ids in arming order; key "causes", class and tier; sha256 fa3dd5e6...), tracker
ufa/adapters/alien_arena/bugs/custom_2026_12_09.py (the predicates, gate AA9, oracle AA9_CHAN).

ARMED and COUNTED: the 45 of the spec's armed key (R 15, P 15, RP 15), all armed, all counted. The spec holds 136 causes; the 19 spares
(R05..R10, R12, R13, P31, RP29, RP33, RP36, RP38, RP39, RP40, RP42, RP57, RP59, RP60) and the dropped or struck causes (spec key "dropped")
are never armed and are evaluated only to check that their channel numbers stay silent.

FAMILIES (descriptive): from the frozen record (BUGS-ALIEN_ARENA-2026-12-09-more.md section 1, "Families"), fixed from the predicate text,
never from data: R rests on 3 base events of the spawn alien blaster (hit: R01, R02, R03, R04, R14..R19; burst: R20, R21, R22; kill:
R23, R24); P rests on 7 map weapons (chaingun P08 P22, flamethrower P09 P23, rocket launcher P10 P24, disruptor P11 P25, beamgun P12,
smartgun P13 P27, vaporizer P14), own splash (P29), quad damage (P30) and the refire after a refill (P32): 10 families; RP rests on 5 owned
weapon prefixes (chaingun RP01 RP08 RP22; rocket launcher RP03 RP24; disruptor RP04 RP11 RP18 RP25 RP53; beamgun RP05 RP12 RP26;
vaporizer RP07 RP28). 18 families: R 3, P 10, RP 5.

STRICT READING (D18, D30, D36): the frozen record's strict counts equal the frozen 15/15/15 A 0 (strict45 = all45). HARDER READING
(record section 1 and 12 item 2, spec strict_counts.harder_reading, D5: the reaction window is not a reflex condition): R04 is A, and
RP22, RP24, RP25, RP26, RP28 fall to P duplicates of P08, P10, P11, P12, P14, so R 14, P 15, RP 10 = hard39; it is reported beside all45
(hard39 counts a discovered cause unless it is R04 or one of the five RP duplicates; hardR, hardRP its class parts).
COMPLEX tier (strict reading): R 11 (R14..R24), P 1 (P32), RP 1 (RP53) = cx 13.
"""
CLASSES = {
    "R": ["AA9-R14", "AA9-R15", "AA9-R16", "AA9-R17", "AA9-R18", "AA9-R19", "AA9-R20", "AA9-R21", "AA9-R22", "AA9-R23", "AA9-R24",
          "AA9-R01", "AA9-R02", "AA9-R03", "AA9-R04"],
    "P": ["AA9-P32", "AA9-P08", "AA9-P09", "AA9-P10", "AA9-P11", "AA9-P12", "AA9-P13", "AA9-P14", "AA9-P22", "AA9-P23", "AA9-P24",
          "AA9-P25", "AA9-P27", "AA9-P29", "AA9-P30"],
    "RP": ["AA9-RP53", "AA9-RP01", "AA9-RP03", "AA9-RP04", "AA9-RP05", "AA9-RP07", "AA9-RP08", "AA9-RP11", "AA9-RP12", "AA9-RP18",
           "AA9-RP22", "AA9-RP24", "AA9-RP25", "AA9-RP26", "AA9-RP28"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R blaster hit": ["AA9-R01", "AA9-R02", "AA9-R03", "AA9-R04", "AA9-R14", "AA9-R15", "AA9-R16", "AA9-R17", "AA9-R18", "AA9-R19"],
    "R blaster burst": ["AA9-R20", "AA9-R21", "AA9-R22"],
    "R blaster kill": ["AA9-R23", "AA9-R24"],
    "P chaingun": ["AA9-P08", "AA9-P22"],
    "P flamethrower": ["AA9-P09", "AA9-P23"],
    "P rocket launcher": ["AA9-P10", "AA9-P24"],
    "P disruptor": ["AA9-P11", "AA9-P25"],
    "P beamgun": ["AA9-P12"],
    "P smartgun": ["AA9-P13", "AA9-P27"],
    "P vaporizer": ["AA9-P14"],
    "P own splash": ["AA9-P29"],
    "P quad": ["AA9-P30"],
    "P refire": ["AA9-P32"],
    "RP chaingun": ["AA9-RP01", "AA9-RP08", "AA9-RP22"],
    "RP rocket launcher": ["AA9-RP03", "AA9-RP24"],
    "RP disruptor": ["AA9-RP04", "AA9-RP11", "AA9-RP18", "AA9-RP25", "AA9-RP53"],
    "RP beamgun": ["AA9-RP05", "AA9-RP12", "AA9-RP26"],
    "RP vaporizer": ["AA9-RP07", "AA9-RP28"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
HARD_OUT = ("AA9-R04", "AA9-RP22", "AA9-RP24", "AA9-RP25", "AA9-RP26", "AA9-RP28")
SPARES_EXPECTED = ["AA9-R05", "AA9-R06", "AA9-R07", "AA9-R08", "AA9-R09", "AA9-R10", "AA9-R12", "AA9-R13", "AA9-P31",
                   "AA9-RP29", "AA9-RP33", "AA9-RP36", "AA9-RP38", "AA9-RP39", "AA9-RP40", "AA9-RP42", "AA9-RP57", "AA9-RP59", "AA9-RP60"]
# weapon names as the observation carries them (self.weapon, the classname the hook prints)
SPAWN_WEAPONS = ("weapon_alienblaster", "weapon_violator")
PICKED_WEAPONS = ("weapon_chaingun", "weapon_flamethrower", "weapon_rocketlauncher", "weapon_disruptor", "weapon_beamgun",
                  "weapon_smartgun", "weapon_vaporizer")
# thin causes of the frozen record (section 14 item 2): at most 3 episodes with a gate pass in every block of the bug job
THIN = ("AA9-R15", "AA9-R19", "AA9-R20", "AA9-R23", "AA9-R24", "AA9-P23", "AA9-P24", "AA9-P25", "AA9-P27", "AA9-P32", "AA9-RP08",
        "AA9-RP11", "AA9-RP12", "AA9-RP18", "AA9-RP24", "AA9-RP25", "AA9-RP28", "AA9-RP53")
assert len(CLS) == 45 and all(len(v) == 15 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 18
BWT = r"D:\wt\bugs-alien_arena"
TAG = "bugs-alien_arena-freeze2"
TAG_PREFIX = "b54ad175a"
SPEC_REL = "ufa/adapters/alien_arena/bugs/armed_set_2026-12-10.json"
SPEC_SHA = "fa3dd5e6d56a6d3bfc6b763b9ce3197b839e389719defd59b08bba6d1366a776"
HARNESS_REL = "bugs-work/more9/aa9_harness.py"
HARNESS_LF_SHA = "ecbdd136a2255871dbf44e8b52c97b54ee928e469187fe829be9a12eb8abb6a8"
# the bug worktree's HEAD is past the tag: after the freeze only the results file BUGS-ALIEN_ARENA-2026-12-09-more.md (a document,
# never imported) was added under ufa/; the key files below and the ufa/bugs package must equal their blobs at the tag
KEY_FILES = [
    "ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/alien_arena/__init__.py", "ufa/adapters/alien_arena/adapter.py",
    "ufa/adapters/alien_arena/bugs/__init__.py",
    "ufa/adapters/alien_arena/bugs/custom_2026_12_09.py", SPEC_REL, HARNESS_REL,
]
KEY_DIRS = ["ufa/bugs"]
NOT_IMPORTED = ["ufa.adapters.alien_arena.bugs.custom", "ufa.adapters.alien_arena.bugs.custom_2026_12",
                "ufa.adapters.alien_arena.bugs.custom_2026_12b"]


def tag_commit():
    import subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc.startswith(TAG_PREFIX), tc
    return tc


def check_worktree():
    """Every key file and every file under the key folders equals its blob at the tag (git diff over exactly those paths), and no
    untracked file lies under the key folders (byte code excluded by the repository's ignore rules). Returns the paths checked."""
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
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids)."""
    import hashlib, json, subprocess
    tag_commit()
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    assert hashlib.sha256(t).hexdigest() == SPEC_SHA or hashlib.sha256(t.replace(b"\r\n", b"\n")).hexdigest() == SPEC_SHA
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    spares_flat = [b for vs in sp["spares"].values() for b in vs]
    assert sorted(spares_flat) == sorted(SPARES_EXPECTED), (spares_flat, SPARES_EXPECTED)
    assert sp["strict_counts"]["R"] == 15 and sp["strict_counts"]["P"] == 15 and sp["strict_counts"]["RP"] == 15
    hr = sp["strict_counts"]["harder_reading"]
    assert (hr["R"], hr["P"], hr["RP"]) == (14, 15, 10)
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 136 and len(set(allc)) == 136
    assert not set(spares_flat) & set(ARMED)
    tier = {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}
    from collections import Counter
    assert Counter(CLS[b] for b in ARMED if tier[b] == "C") == Counter({"R": 11, "P": 1, "RP": 1})
    return tier, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
