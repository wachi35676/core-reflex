r"""Bug readings for the EIGHT ARM mix check on enemy_lines_3 FREEZE3 (2026-12-11, D25, D86, D87). Fixed BEFORE any run of this check.

Source: tag bugs-enemy_lines_3-freeze3 (commit 8fb342370) of D:\wt\bugs-enemy_lines_3 (a worktree of the thesis-env-eval repository):
ufa/adapters/enemy_lines_3/bugs/armed_set-2026-12-08-final.json (27 causes in "causes", 2 in "spares", key "armed" with the 27 ids in
order, key "builds" with patched (tree 6480da49, binary 51515f40) and hook_only (tree 2a470a35, binary 8ac5c947); gate type EL8 (RP gates
a strict chain of an EL8 prefix state and the EL8 predicate), oracle EL8_BIT, plugin custom_2026_12_08). This is the latest and only
registered enemy_lines_3 freeze (runner F3.4 registry entry; no repair in D77 to D95).
ARMED and COUNTED: the 27 of the key "armed" (R 9, P 9, RP 9), all armed, all counted. The 2 spares (EL8-R10, EL8-RP13) are built into
build8 patched but never armed; they are evaluated only to show that they stay silent.
CHANNEL: at the end of every control step the patched hook (ufa_hook.cc, block EL8-EVAL) runs a line by line C++ port of the gate
evaluator on the reply it has just built; every ARMED cause whose predicate holds adds its bit 2^(20+n) to the reply's "score" (n = index
of the cause in custom_2026_12_08.CAUSES, 29 ids, spares included); the game's own score (the low 20 bits) is never written; the adapter
passes it through as obs.extra.score. No arm reads extra.score.

TIERS (complex), from the spec at the tag ("tier"; bug record section 1): R04, R05, R11, R14; P01, P05, P08, P10, P13; RP01, RP03, RP04,
RP07: complex R 4, P 5, RP 4, as the cross game summary ("4/5/4").

FAMILIES (descriptive, fixed BEFORE any run from the bug record's own family column, section 1 of
BUGS-ENEMY_LINES_3-2026-12-08-more.md; never from data): 18 families, R 6, P 6, RP 6.

STRICT READINGS (descriptive, both printed; precedent only flag D30 and D55):
  * D55, the recomputed cross game reading (BUG-SETS-SUMMARY-2026-12-10.md section 3 "18/0/0 A9" and its rows 469 to 492): every P is A
    (P01, P02, P03, P05, P08, P10, P13, P15, P16) and every RP reads R. "strict18" counts the 18 non A bugs (the R and RP ids), "Pstrict"
    and "RPstrict" are 0 by construction and printed so that a reader sees it.
  * the bug record's own strict reading (section 2, "14/4/4 A5"): A = P01, P02, P03, P15, P16; RP14, RP15, RP17, RP18, RP19 read R.
    "rec22" counts the 22 non A bugs, "Prec" the 4 P (P05, P08, P10, P13), "RPrec" the 4 RP (RP01, RP03, RP04, RP07).
"""
CLASSES = {
    "R": ["EL8-R01", "EL8-R03", "EL8-R04", "EL8-R05", "EL8-R06", "EL8-R07", "EL8-R11", "EL8-R12", "EL8-R14"],
    "P": ["EL8-P01", "EL8-P02", "EL8-P03", "EL8-P05", "EL8-P08", "EL8-P10", "EL8-P13", "EL8-P15", "EL8-P16"],
    "RP": ["EL8-RP01", "EL8-RP03", "EL8-RP04", "EL8-RP07", "EL8-RP14", "EL8-RP15", "EL8-RP17", "EL8-RP18", "EL8-RP19"],
}
ARMED = CLASSES["R"] + CLASSES["P"] + CLASSES["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
COMPLEX = ("EL8-R04", "EL8-R05", "EL8-R11", "EL8-R14", "EL8-P01", "EL8-P05", "EL8-P08", "EL8-P10", "EL8-P13",
           "EL8-RP01", "EL8-RP03", "EL8-RP04", "EL8-RP07")
FAMILIES = {
    "R burst": ["EL8-R01", "EL8-R14"],
    "R distance": ["EL8-R03", "EL8-R04"],
    "R target motion": ["EL8-R05"],
    "R sight": ["EL8-R06", "EL8-R11"],
    "R retaliation": ["EL8-R07"],
    "R pitch": ["EL8-R12"],
    "P level goal": ["EL8-P01", "EL8-P16"],
    "P refill": ["EL8-P02", "EL8-P03"],
    "P supercharge": ["EL8-P05", "EL8-P13"],
    "P overcharge": ["EL8-P08"],
    "P keys": ["EL8-P10"],
    "P poison": ["EL8-P15"],
    "RP supercharge": ["EL8-RP01", "EL8-RP03"],
    "RP keys": ["EL8-RP04"],
    "RP refill": ["EL8-RP07"],
    "RP level goal": ["EL8-RP14", "EL8-RP15"],
    "RP laser reserve": ["EL8-RP17", "EL8-RP18"],
    "RP life reserve": ["EL8-RP19"],
}
FAM_OF = {b: f for f, bs in FAMILIES.items() for b in bs}
STRICT_A_D55 = tuple(CLASSES["P"])                     # every P is A under the recomputed reading; every RP reads R
STRICT_A_REC = ("EL8-P01", "EL8-P02", "EL8-P03", "EL8-P15", "EL8-P16")
STRICT_R_FROM_RP_REC = ("EL8-RP14", "EL8-RP15", "EL8-RP17", "EL8-RP18", "EL8-RP19")
assert len(CLS) == 27 and all(len(v) == 9 for v in CLASSES.values())
assert sorted(FAM_OF) == sorted(CLS), "every counted bug in exactly one family"
assert all(f.split(" ")[0] == CLS[b] for f, bs in FAMILIES.items() for b in bs)
assert len(FAMILIES) == 18
assert [sum(CLS[b] == k for b in COMPLEX) for k in ("R", "P", "RP")] == [4, 5, 4]
assert all(CLS[b] == "P" for b in STRICT_A_REC) and all(CLS[b] == "RP" for b in STRICT_R_FROM_RP_REC)

BWT = r"D:\wt\bugs-enemy_lines_3"
TAG = "bugs-enemy_lines_3-freeze3"
TAG_COMMIT = "8fb342370"
SPEC_REL = "ufa/adapters/enemy_lines_3/bugs/armed_set-2026-12-08-final.json"
PLUGIN_REL = "ufa/adapters/enemy_lines_3/bugs/custom_2026_12_08.py"
PATCHED_SHA = "6480da49a93d5b1f21eb91639d5f16a31d4fa4e82455000976593f335eb98673"
HOOK_SHA = "2a470a35188bbf7a7118349e0aac872594ae33ed49679bc93488251db3effd60"
SHIFT = 20
#: the plugin's bit order (custom_2026_12_08.CAUSES): bit 20 + n
IDS = ["EL8-R01", "EL8-R03", "EL8-R04", "EL8-R05", "EL8-R06", "EL8-R07", "EL8-R10", "EL8-R11", "EL8-R12", "EL8-R14",
       "EL8-P01", "EL8-P02", "EL8-P03", "EL8-P05", "EL8-P08", "EL8-P10", "EL8-P13", "EL8-P15", "EL8-P16",
       "EL8-RP01", "EL8-RP03", "EL8-RP04", "EL8-RP07", "EL8-RP13", "EL8-RP14", "EL8-RP15", "EL8-RP17", "EL8-RP18", "EL8-RP19"]
UNARMED_EXPECTED = ["EL8-R10", "EL8-RP13"]


def check_against_tag():
    """The class map above must equal the spec AT THE FREEZE TAG ("armed" in order, every class and tier); the plugin's bit order must
    equal IDS. Returns (tier, all built ids in bit order, code map {bit index n: cause id} over all 29)."""
    import json, re, subprocess
    tc = subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc.startswith(TAG_COMMIT), tc
    sp = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
    assert list(sp["armed"]) == ARMED, "armed order differs from the tag"
    cs = {c["id"]: c for c in sp["causes"]}
    assert sorted(cs) == sorted(ARMED) and all(cs[b]["class"] == CLS[b] for b in ARMED)
    assert all((cs[b]["tier"] == "complex") == (b in COMPLEX) for b in ARMED)
    assert sorted(c["id"] for c in sp["spares"]) == UNARMED_EXPECTED
    assert sp["builds"]["patched"]["sha256"] == PATCHED_SHA and sp["builds"]["hook_only"]["sha256"] == HOOK_SHA, sp["builds"]
    plug = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{PLUGIN_REL}"], capture_output=True, check=True, text=True).stdout
    order = re.findall(r'^    \("(EL8-[A-Z]+\d+)", "(R|P|RP)", ', plug, flags=re.M)
    assert [o[0] for o in order] == IDS, order
    assert "SHIFT = 20" in plug
    for c in sp["causes"] + sp["spares"]:
        assert c["oracle"] == {"type": "EL8_BIT", "cid": c["id"]}, c["id"]
    code = {n: cid for n, cid in enumerate(IDS)}
    assert set(code.values()) == set(cs) | set(UNARMED_EXPECTED)
    return {b: ("complex" if b in COMPLEX else "simple") for b in ARMED}, list(IDS), code


if __name__ == "__main__":
    tier, allc, code = check_against_tag()
    from collections import Counter
    print("tag check ok | counted", len(CLS), "| built ids", len(allc), "| code bits", len(code), "| families", len(FAMILIES),
          Counter(f.split(" ")[0] for f in FAMILIES), "| complex", Counter(CLS[b] for b in ARMED if tier[b] == "complex"))
