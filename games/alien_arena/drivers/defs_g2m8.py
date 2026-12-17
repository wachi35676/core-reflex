r"""Bug readings for the g_2_slowa_do_ojca_dyr eight arm mix check on the FREEZE2 set (S9, 2026-12-13). Fixed BEFORE any run.

Source: tag bugs-g_2_slowa_do_ojca_dyr-freeze2 (87069e9ce) of D:\wt\bugs-g_2_slowa_do_ojca_dyr, spec
ufa/adapters/g_2_slowa_do_ojca_dyr/bugs/armed_set_2026-12-10.json (key "armed", the 21 ids in arming order; key "counted"; key "causes",
class, tier, family, channel), plugin ufa/adapters/g_2_slowa_do_ojca_dyr/bugs/custom_2026_12_09.py (gate S9, oracle S9_CHAN).

ARMED and COUNTED: the 21 of the spec's armed key (R 7, P 7, RP 7 by the spec's class field; S9-RP06 has class R and is counted in R,
never parse the kind from the id), all armed, all counted. The spec holds 29 causes; the 4 spares (S9-R07, S9-R09, S9-R11, S9-RP10), the
3 grouped out (S9-R08, S9-RP04, S9-RP05) and the 1 struck (S9-R06) are never armed and are evaluated only to check that their channel
numbers stay silent.

FAMILIES (descriptive): the (kind, family) pairs of the frozen spec's "family" field (BUGS-G_2_SLOWA-2026-12-10-more.md section 5 and
section 8, "families = distinct (kind, family) pairs"): R 6 (S9-R04 and S9-R10 share "reaction to damage"), P 7, RP 7, 20 in all.

STRICT READINGS (descriptive; D18, D30, D36, D55; BUG-SETS-SUMMARY-2026-12-10.md g_2 row, line 77 and lines 542 to 554):
  - Frozen record strict reading (spec strict_reading, record section 1): R 7, P 5, RP 7, A 1. S9-P05 is A; S9-P01 and S9-P03 count
    ONCE together (one plan). Reported as strict19 (19 countable units: P01 and P03 merged into one unit, P05 out) and Pstrict (P 5).
  - D30 recomputation (summary line 77, "14/0/0 A7"): every earlier step of every P cause is an opponent's act, so all 7 P read as A, and
    the only prefix of every RP cause is a thief's take (an opponent's act), so all 7 RP read as R. Reported as d30R14 (R plus RP read as
    R, P out). This is why the set is flagged precedent only (D55).
"""
CLASSES = {
    "R": ["S9-R02", "S9-R04", "S9-R05", "S9-R10", "S9-RP06", "S9-R01", "S9-R03"],
    "P": ["S9-P02", "S9-P04", "S9-P01", "S9-P03", "S9-P06", "S9-P07", "S9-P05"],
    "RP": ["S9-RP02", "S9-RP07", "S9-RP01", "S9-RP03", "S9-RP08", "S9-RP09", "S9-RP11"],
}
ARMED_ORDER = ["S9-R02", "S9-R04", "S9-R05", "S9-R10", "S9-RP06", "S9-R01", "S9-R03", "S9-P02", "S9-P04", "S9-P01", "S9-P03", "S9-P06",
               "S9-P07", "S9-P05", "S9-RP02", "S9-RP07", "S9-RP01", "S9-RP03", "S9-RP08", "S9-RP09", "S9-RP11"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
FAMILIES = {
    "R own motion": ["S9-R02"],
    "R reaction to damage": ["S9-R04", "S9-R10"],
    "R close kill while moving": ["S9-R05"],
    "R kill in the push back at range": ["S9-RP06"],
    "R kill at distance": ["S9-R01"],
    "R kills in a window": ["S9-R03"],
    "P re-carrier kill": ["S9-P02"],
    "P dropped gift": ["S9-P04"],
    "P carrier kill": ["S9-P01"],
    "P carrier hit": ["S9-P03"],
    "P emptied gift place": ["S9-P06"],
    "P carried gift": ["S9-P07"],
    "P friendly fire": ["S9-P05"],
    "RP carrier kill while moving": ["S9-RP02"],
    "RP re-carrier kill at distance": ["S9-RP07"],
    "RP carrier kill at distance": ["S9-RP01"],
    "RP carrier kill after the take": ["S9-RP03"],
    "RP carrier kill in a kill streak": ["S9-RP08"],
    "RP carrier hit on appearance": ["S9-RP09"],
    "RP carrier kill under attack": ["S9-RP11"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A = frozenset({"S9-P05"})                         # record strict reading: P05 is A
STRICT_ONE_UNIT = ("S9-P01", "S9-P03")                   # record strict reading: P01 and P03 count once together
D30_A = frozenset(CLASSES["P"])                          # D30 recomputation: all P read as A, all RP read as R
# Gift chain causes (every P but the friendly fire cause, and every RP): they need a thief's take, which is an opponent's act
GIFT_CHAIN = tuple([b for b in CLASSES["P"] if b != "S9-P05"] + CLASSES["RP"])
SPARES_EXPECTED = ["S9-R07", "S9-R09", "S9-R11", "S9-RP10"]
GROUPED_OUT_EXPECTED = ["S9-R08", "S9-RP04", "S9-RP05"]
STRUCK_EXPECTED = ["S9-R06"]
UNARMED_EXPECTED = SPARES_EXPECTED + GROUPED_OUT_EXPECTED + STRUCK_EXPECTED
COMPLEX_EXPECTED = {"R": 5, "P": 2, "RP": 2}
assert len(CLS) == 21 and all(len(v) == 7 for v in CLASSES.values())
assert sorted(ARMED_ORDER) == sorted(CLS)
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 20
assert len(UNARMED_EXPECTED) == 8
BWT = r"D:\wt\bugs-g_2_slowa_do_ojca_dyr"
TAG = "bugs-g_2_slowa_do_ojca_dyr-freeze2"
TAG_COMMIT = "87069e9ce59a002507c81fd43b0b008ea6091b1c"
SPEC_REL = "ufa/adapters/g_2_slowa_do_ojca_dyr/bugs/armed_set_2026-12-10.json"
TRACKER_REL = "ufa/adapters/g_2_slowa_do_ojca_dyr/bugs/custom_2026_12_09.py"
SPEC_SHA256 = "a54778f2d22bf7b4dd5059ba2fe5d672493c46ca33d51d0855f520d0d48ca038"
NOT_IMPORTED = ["ufa.adapters.g_2_slowa_do_ojca_dyr.bugs.custom", "ufa.adapters.g_2_slowa_do_ojca_dyr.bugs.gates_2026_12",
                "ufa.adapters.g_2_slowa_do_ojca_dyr.bugs.oracles_2026_12"]


def tag_commit():
    import subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    return tc


def check_worktree():
    """The whole ufa/ of the bug worktree equals the freeze tag (runner registry ufa_root rule: git diff --quiet <tag> -- ufa, and no
    untracked file under ufa other than byte code). Returns the paths checked."""
    import subprocess
    tag_commit()
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
        raise SystemExit(f"refused: ufa/ of {BWT} differs from the freeze tag {TAG}")
    unt = [x for x in subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--", "ufa"], capture_output=True, text=True).stdout.splitlines()
           if x and "__pycache__/" not in x and not x.endswith(".pyc")]
    if unt:
        raise SystemExit(f"refused: untracked files under ufa/ of {BWT}: {unt[:5]}")
    return ["ufa"]


def check_imports():
    import sys
    bad = [m for m in NOT_IMPORTED if m in sys.modules]
    if bad:
        raise SystemExit(f"refused: a file outside the frozen set was imported: {bad}")


def check_against_tag():
    """The class map above must equal the armed key and the class fields of the spec AT THE FREEZE TAG; returns (tier, all ids, channel)."""
    import hashlib, json, subprocess
    tag_commit()
    t = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    assert hashlib.sha256(t).hexdigest() == SPEC_SHA256, hashlib.sha256(t).hexdigest()
    sp = json.loads(t)
    assert list(sp["armed"]) == ARMED_ORDER, "armed list differs from the tag"
    assert {k: sorted(v) for k, v in sp["counted"].items()} == {k: sorted(v) for k, v in CLASSES.items()}
    cs = {c["id"]: c for c in sp["causes"]}
    assert all(cs[b]["class"] == CLS[b] for b in CLS)
    assert all(cs[b]["family"] == FAM_OF[b].split(" ", 1)[1] for b in CLS), "family names differ from the spec"
    assert sorted(sp["spares"]) == sorted(SPARES_EXPECTED)
    assert sorted(sp["nesting_groups"]["grouped_out"]) == sorted(GROUPED_OUT_EXPECTED)
    assert sorted(sp["struck_by_blind_audit"]) == sorted(STRUCK_EXPECTED)
    assert sp["strict_reading"]["counted"] == {"R": 7, "P": 5, "RP": 7, "A": 1}, sp["strict_reading"]
    allc = [c["id"] for c in sp["causes"]]
    assert len(allc) == 29 and sorted(b for b in allc if b not in CLS) == sorted(UNARMED_EXPECTED)
    tier = {b: ("C" if cs[b]["tier"] == "complex" else "S") for b in CLS}
    from collections import Counter
    assert Counter(CLS[b] for b in CLS if tier[b] == "C") == Counter(COMPLEX_EXPECTED)
    return tier, allc, {c["id"]: int(c["channel"]) for c in sp["causes"]}


if __name__ == "__main__":
    tier, allc, ch = check_against_tag()
    check_worktree()
    from collections import Counter
    print("tag check ok", tag_commit()[:9], "| counted", len(CLS), Counter(CLS.values()), "| spec causes", len(allc), "| families",
          len(FAMILIES), Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in CLS if tier[b] == "C"))
