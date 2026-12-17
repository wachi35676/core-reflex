r"""Bug readings for the EIGHT ARM mix check on unvanquished FREEZE1 (2026-12-11, D25, D86, D87). Fixed BEFORE any run of this check.

Source: tag bugs-unvanquished-freeze1 (commit 1c8d261ed71d0294903a983d2ff919de45b14be8) of D:\wt\bugs-unvanquished:
ufa/adapters/unvanquished/bugs/frozen_set-2026-12-08.json (37 causes in the build, 33 armed and counted: R 11, P 11, RP 11; spares UN8-R06,
UN8-R12, UN8-P13 and the dropped UN8-RP12 are compiled into the build but never armed). Gate types UN8, chain (UN8_PREFIX + UN8), oracle
UN8_BIT (plugin ufa.adapters.unvanquished.bugs.custom_2026_12_08), loaded with the catalogue check ON.
CHANNEL (spec "channel"): extra.score = true score + code * 2^20; bit k of the code = the cause whose oracle "bit" is k (the order of
bugs-work/more8/gates8.py CAUSES, spares included); decode (score + 2^19) >> 20. The game's own score is not written; nothing that plays
reads the reported value (the bug record; checked again for this check's arm code before the plan commit).
TIERS (complex): spec "tier": R 6, P 5, RP 5.
FAMILIES (descriptive): (kind, the spec's own "family" field), fixed from the spec at the tag, never from data: 21 (R 11, P 6, RP 4).
STRICT READINGS (descriptive, both printed, neither changes a verdict):
  record strict (spec "labels_strict", 17/8/5 A3): A = P08, P09, P12; RP06, RP07, RP08, RP09, RP10, RP11 read as R.
  D54 strict (BUG-SETS-SUMMARY-2026-12-10.md section 4, addendum A1, confirmed for every game by D54; 22/2/0 A9): A = P01, P02, P04, P05,
  P06, P07, P08, P09, P12; every RP reads as R; strict P = P10, P11 (the blaster pair); strict RP 0 (the set is noted "strict RP 0", D30,
  not flagged).
OVERLAP (structural, from the gate text): several gates share one event (a rifle hit H, a kill K, a reload state rl); e.g. RP01 = H && rl
&& mid is a P04 pass (H && rl) at mid distance. Discoveries are not independent; the events reading counts a shared first cell once.
"""
CLASSES = {
    "R": ["UN8-R11", "UN8-R01", "UN8-R14", "UN8-R03", "UN8-R08", "UN8-R05", "UN8-R10", "UN8-R04", "UN8-R13", "UN8-R02", "UN8-R09"],
    "P": ["UN8-P01", "UN8-P06", "UN8-P10", "UN8-P08", "UN8-P07", "UN8-P12", "UN8-P04", "UN8-P09", "UN8-P02", "UN8-P05", "UN8-P11"],
    "RP": ["UN8-RP04", "UN8-RP06", "UN8-RP01", "UN8-RP10", "UN8-RP02", "UN8-RP07", "UN8-RP05", "UN8-RP11", "UN8-RP09", "UN8-RP03",
           "UN8-RP08"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
COMPLEX = ("UN8-R11", "UN8-R14", "UN8-R08", "UN8-R10", "UN8-R13", "UN8-R09",
           "UN8-P01", "UN8-P07", "UN8-P04", "UN8-P02", "UN8-P05",
           "UN8-RP04", "UN8-RP01", "UN8-RP02", "UN8-RP05", "UN8-RP03")
FAMILIES = {
    "R reaction window, hit window": ["UN8-R11"], "R distance": ["UN8-R01"], "R airborne, distance": ["UN8-R14"],
    "R airborne": ["UN8-R03"], "R distance, own speed": ["UN8-R08"], "R kill, reaction window": ["UN8-R05"],
    "R distance, target motion": ["UN8-R10"], "R kill, hit window": ["UN8-R04"], "R kill, distance, target motion": ["UN8-R13"],
    "R own speed": ["UN8-R02"], "R hit window, own speed": ["UN8-R09"],
    "P reload": ["UN8-P01", "UN8-P02"], "P armoury refill": ["UN8-P06", "UN8-P07"], "P blaster": ["UN8-P10", "UN8-P11"],
    "P evolved opponent": ["UN8-P08", "UN8-P09"], "P magazine counter": ["UN8-P12"], "P reloaded rifle": ["UN8-P04", "UN8-P05"],
    "RP reload": ["UN8-RP04"], "RP evolved opponent": ["UN8-RP06", "UN8-RP07", "UN8-RP09", "UN8-RP08"],
    "RP reloaded rifle": ["UN8-RP01", "UN8-RP02", "UN8-RP05", "UN8-RP03"], "RP magazine counter": ["UN8-RP10", "UN8-RP11"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
REC_A = ("UN8-P08", "UN8-P09", "UN8-P12")                                     # record strict A
REC_R_FROM_RP = ("UN8-RP06", "UN8-RP07", "UN8-RP08", "UN8-RP09", "UN8-RP10", "UN8-RP11")
D54_A = ("UN8-P01", "UN8-P02", "UN8-P04", "UN8-P05", "UN8-P06", "UN8-P07", "UN8-P08", "UN8-P09", "UN8-P12")
assert len(CLS) == 33 and all(len(v) == 11 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 21

BWT = r"D:\wt\bugs-unvanquished"
TAG = "bugs-unvanquished-freeze1"
TAG_COMMIT = "1c8d261ed71d0294903a983d2ff919de45b14be8"
SPEC_REL = "ufa/adapters/unvanquished/bugs/frozen_set-2026-12-08.json"
GATES_REL = "bugs-work/more8/gates8.py"
PATCHED_SHA = "a3211ac365b68ee681a8a9417046776bb5811df309eb6f827395c0c3a1768905"
HOOK_SHA = "9ad3bbe35460e5eabf1f2f44c3418bea782f1b483499bccc6986437778ccff9f"
SHIFT = 20
#: gates8.py CAUSES order = oracle bit order (37 compiled causes, spares and the dropped RP12 included)
IDS = ["UN8-R01", "UN8-R02", "UN8-R03", "UN8-R04", "UN8-R05", "UN8-R06", "UN8-R08", "UN8-R09", "UN8-R10", "UN8-R11", "UN8-R12",
       "UN8-R13", "UN8-R14", "UN8-P01", "UN8-P02", "UN8-P04", "UN8-P05", "UN8-P06", "UN8-P07", "UN8-P08", "UN8-P09", "UN8-P10",
       "UN8-P11", "UN8-P12", "UN8-P13", "UN8-RP01", "UN8-RP02", "UN8-RP03", "UN8-RP04", "UN8-RP05", "UN8-RP06", "UN8-RP07", "UN8-RP08",
       "UN8-RP09", "UN8-RP10", "UN8-RP11", "UN8-RP12"]
BIT = {b: k for k, b in enumerate(IDS)}


def check_against_tag():
    """The class map above must equal the spec AT THE FREEZE TAG ("armed" by kind in order, classes, tiers, families, oracle bits, record
    strict labels, builds, channel) and gates8.py at the tag; returns (tier, ids in bit order, code map {bit: id})."""
    import json, subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    sp = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
    assert sp["armed"] == CLASSES, "armed lists differ from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert set(ARMED) <= set(cs) and len(cs) == 37
    for b in ARMED:
        c = cs[b]
        assert c["class"] == CLS[b], b
        assert c["oracle"] == {"type": "UN8_BIT", "id": b, "bit": BIT[b]}, (b, c["oracle"])
        assert (c["tier"] == "complex") == (b in COMPLEX), b
        assert FAM_OF[b] == f"{CLS[b]} {c['family']}", (b, c["family"])
    rel = sp["labels_strict"]["relabels"]
    assert {b for b, v in rel.items() if v == "A"} == set(REC_A) and {b for b, v in rel.items() if v == "R"} == set(REC_R_FROM_RP), rel
    assert sp["builds"]["patched"]["sha256"] == PATCHED_SHA and sp["builds"]["hook_only"]["sha256"] == HOOK_SHA, sp["builds"]
    assert sp["builds"]["patched"]["rt"] == "/root/bugs-unv/un8/rt"
    assert "decode (score + 2^19) >> 20" in sp["channel"], sp["channel"]
    g8 = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{GATES_REL}"], capture_output=True, check=True, text=True).stdout
    order = [ln.split('"')[1] for ln in g8.splitlines() if ln.strip().startswith('("UN8-')]
    assert order == IDS, order
    return {b: ("complex" if b in COMPLEX else "simple") for b in ARMED}, list(IDS), {k: b for k, b in enumerate(IDS)}


if __name__ == "__main__":
    tier, allc, code = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| ids", len(allc), "| code bits", len(code), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "complex"))
