r"""Bug readings for the irr_chung eight arm mix check on the FREEZE1 set (2026-12-13). Fixed BEFORE any run of this check.

Source: tag bugs-irr_chung-freeze1 (46b818156) of D:\wt\bugs-irr_chung, spec ufa/adapters/irr_chung/bugs/armed_set_2026-12-10.json
(key "armed", the 12 ids in arming order; key "causes", class, class_strict, tier and family; sha256 a67e4194...), plugin
ufa/adapters/irr_chung/bugs/custom_2026_12_10.py over ic10_gate_2026_12_10.py (gates IC10 and IC10_PART, oracle IC10_CHAN).

ARMED and COUNTED: the 12 of the spec's armed key (R 4, P 4, RP 4), all armed, all counted. The spec holds 27 built causes; the spare
IC-RP06 (R) and the 14 dropped causes are never armed here and are evaluated only to check that their channel numbers stay silent. (The
bug job's L10b leg La2 armed 13: the 12 plus the spare IC-RP06, which never passed its gate there; this check arms the frozen 12, as
runner F3 "--bugs all" does.)

FAMILIES (descriptive): the bug record's families are its ELIGIBLE GROUPS (BUGS-IRR_CHUNG-2026-12-10-more.md sections 1 and 4, the
blind audit's literal groups joined where they overlap): A+H monster return (P02, RP01), B+C ammunition (P09, RP09), E+F+G melee ladder
(P06, RP05), D potion (P08, RP07), G-J range (R01), G-I heavy monster (R05), R02 own speed, R04 double kill. 8 families. The spec's own
family field (g-far, g-move, ... and their RP products) gives a distinct family to every counted bug and is not used as a reading; it is
asserted equal at the tag only as an identity check.

STRICT READING (blind auditor, record section 10, the spec's class_strict field; D5: frozen labels stand, the strict reading is printed
beside): R 6 (R01 R02 R04 R05 plus RP01 RP07), P 2 (P06 P09), RP 2 (RP05 RP09), A 2 (P02 P08). Readings sR, sP, sRP and sA count by it;
strict10 = all12 without the two strict A causes. noAH (descriptive, record section 10 "printed beside"): all12 without group A+H
(P02, RP01). COMPLEX tier (spec tier field): R02, R04, P02, RP01 (R 2, P 1, RP 1) = cx 4.
"""
CLASSES = {
    "R": ["IC-R02", "IC-R04", "IC-R01", "IC-R05"],
    "P": ["IC-P02", "IC-P06", "IC-P08", "IC-P09"],
    "RP": ["IC-RP01", "IC-RP05", "IC-RP07", "IC-RP09"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILY_FIELD = {   # the spec's "family" field, asserted equal at the tag by check_against_tag
    "IC-R02": "g-move", "IC-R04": "g-multi", "IC-R01": "g-far", "IC-R05": "g-sustain",
    "IC-P02": "g-life", "IC-P06": "g-ladder", "IC-P08": "g-potion", "IC-P09": "g-box",
    "IC-RP01": "g-life x far", "IC-RP05": "g-ladder x air", "IC-RP07": "g-potion x far", "IC-RP09": "g-box x far",
}
STRICT = {   # the spec's "class_strict" field (blind auditor), asserted equal at the tag
    "IC-R02": "R", "IC-R04": "R", "IC-R01": "R", "IC-R05": "R",
    "IC-P02": "A", "IC-P06": "P", "IC-P08": "A", "IC-P09": "P",
    "IC-RP01": "R", "IC-RP05": "RP", "IC-RP07": "R", "IC-RP09": "RP",
}
NO_AH = ("IC-P02", "IC-RP01")        # group A+H (the monster's return at its range box), printed beside (record section 10)
FAMILY_GROUP = {  # the record's eligible groups (section 1 table, section 4 stop test)
    "IC-R02": "R02 own speed", "IC-R04": "R04 double kill", "IC-R01": "G-J range", "IC-R05": "G-I heavy monster",
    "IC-P02": "A+H return", "IC-P06": "E+F+G melee ladder", "IC-P08": "D potion", "IC-P09": "B+C ammunition",
    "IC-RP01": "A+H return", "IC-RP05": "E+F+G melee ladder", "IC-RP07": "D potion", "IC-RP09": "B+C ammunition",
}
FAM_OF = dict(FAMILY_GROUP)
FAMILIES = {}
for _b, _f in FAM_OF.items():
    FAMILIES.setdefault(_f, []).append(_b)
SPARES_EXPECTED = ["IC-RP06"]
DROPPED_EXPECTED = sorted(["IC-R03", "IC-R06", "IC-R07", "IC-R08", "IC-P01", "IC-P03", "IC-P04", "IC-P05", "IC-P07", "IC-P10",
                           "IC-RP02", "IC-RP03", "IC-RP04", "IC-RP08"])
LADDER = ["gun2", "axe", "axe2", "epee", "marteau", "masse", "epee2", "epee3", "epee4", "axe3"]   # next_weapon order from gun2
GUN = "gun2"                         # the one gun; one pool (self.ammo_mag), 230 at every start, refill only by an ammunition box
POOL0 = 230
AIR_VZ = 300.0                       # |self.vel z| >= 300 units/s counts as AIR (the game sends no ground flag; fixed before any run
                                     # from the spent La2 streams: coach 0.003 of steps (slopes), reflex_v3 0.062, random 0.48)
UNITS_PER_M = 90.625                 # config_games IRR_CHUNG.units_per_m (ruling H46 estimate)
FAR, MID, NEAR = 9000.0, 5000.0, 3000.0   # the gate module's kill distances (game units)
THIN = ("IC-RP09", "IC-P09", "IC-RP07", "IC-P08", "IC-P02", "IC-RP05", "IC-P06")   # record section 16 item 4, plus the ladder pair
assert len(CLS) == 12 and all(len(v) == 4 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS) and sorted(STRICT) == sorted(CLS), "every counted bug in exactly one family"
assert len(FAMILIES) == 8
BWT = r"D:\wt\bugs-irr_chung"
TAG = "bugs-irr_chung-freeze1"
TAG_PREFIX = "46b818156"
SPEC_REL = "ufa/adapters/irr_chung/bugs/armed_set_2026-12-10.json"
SPEC_SHA = "a67e4194333a8307efe2811371c436af0f4ceede3aa694ccd238a2b0ea0c61ba"
# the bug worktree's HEAD (2a94a6c94) is past the tag only by records under bugs-work (never imported); the key files below and the
# ufa/bugs package must equal their blobs at the tag
KEY_FILES = [
    "ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/irr_chung/__init__.py", "ufa/adapters/irr_chung/adapter.py",
    "ufa/adapters/irr_chung/hook/hook.c", "ufa/adapters/irr_chung/hook/apply.py",
    "ufa/adapters/irr_chung/bugs/__init__.py", "ufa/adapters/irr_chung/bugs/custom_2026_12_10.py",
    "ufa/adapters/irr_chung/bugs/ic10_gate_2026_12_10.py", SPEC_REL,
    "bugs-work/ic10/live_ic10.py", "bugs-work/ic10/heights_ic10.py", "bugs-work/ic10/ic10_gate.py", "bugs-work/ic10/eval_ic10.py",
]
KEY_DIRS = ["ufa/bugs"]
NOT_IMPORTED = ["ufa.adapters.irr_chung.bugs.custom"]


def tag_commit():
    import subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc.startswith(TAG_PREFIX), tc
    return tc


def check_worktree():
    """Every key file and every file under the key folders equals its blob at the tag (git diff over exactly those paths), and no
    untracked file lies under the key folders (byte code, __pycache__ and .pyc, left out: this repository does not ignore it). Returns the paths checked."""
    import subprocess
    tag_commit()
    paths = KEY_FILES + KEY_DIRS
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--"] + paths).returncode != 0:
        raise SystemExit(f"refused: a key file of the bug worktree differs from the freeze tag: {paths}")
    unt = subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--"] + KEY_DIRS,
                         capture_output=True, text=True).stdout.strip()
    unt = "\n".join(x for x in unt.splitlines() if "__pycache__/" not in x and not x.endswith(".pyc"))   # byte code is not source
    if unt:
        raise SystemExit(f"refused: untracked files under {KEY_DIRS}: {unt}")
    return paths


def check_imports():
    import sys
    bad = [m for m in NOT_IMPORTED if m in sys.modules]
    if bad:
        raise SystemExit(f"refused: a file outside the frozen set was imported: {bad}")


def check_against_tag():
    """The class map above must equal the armed key and the class, class_strict, tier and family fields of the spec AT THE FREEZE TAG;
    returns (tier, all ids)."""
    import hashlib, json, subprocess
    tag_commit()
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    assert hashlib.sha256(t).hexdigest() == SPEC_SHA or hashlib.sha256(t.replace(b"\r\n", b"\n")).hexdigest() == SPEC_SHA
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED, "armed list differs from the tag"
    assert {k: list(v) for k, v in sp["armed_by_kind"].items()} == CLASSES
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert all(cs[b]["family"] == FAMILY_FIELD[b] for b in ARMED), "family field differs from the tag"
    assert all(cs[b]["class_strict"] == STRICT[b] for b in ARMED), "class_strict differs from the tag"
    spares_flat = list(sp["spares"]) if isinstance(sp["spares"], list) else [b for vs in sp["spares"].values() for b in vs]
    assert sorted(spares_flat) == sorted(SPARES_EXPECTED), (spares_flat, SPARES_EXPECTED)
    dropped = sorted(sp["dropped"]) if isinstance(sp["dropped"], dict) else sorted(x if isinstance(x, str) else x.get("id") for x in sp["dropped"])
    assert dropped == DROPPED_EXPECTED, dropped
    assert sp["strict_counts"]["frozen"] == {"R": 4, "P": 4, "RP": 4}
    assert sp["strict_counts"]["strict_blind_auditor"] == {"R": 6, "P": 2, "RP": 2, "A": 2}
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 27 and len(set(allc)) == 27
    assert not set(spares_flat) & set(ARMED)
    tier = {b: ("C" if cs[b]["tier"] in ("complex", "C") else "S") for b in ARMED}
    from collections import Counter
    assert Counter(CLS[b] for b in ARMED if tier[b] == "C") == Counter({"R": 2, "P": 1, "RP": 1})
    assert sp["complex_counts"] == {"R": 2, "P": 1, "RP": 1}
    assert sp["channel"]["numbers"] == {c: i + 1 for i, c in enumerate(allc)}, "channel numbers are not the IDS order"
    return tier, allc


if __name__ == "__main__":
    tier, allc = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit(), "| counted", len(CLS), "| spec causes", len(allc), "| families", len(FAMILIES),
          "| strict", Counter(STRICT.values()), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "C"))
