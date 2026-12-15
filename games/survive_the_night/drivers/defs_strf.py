r"""defs_strf.py (REFILL, survive_the_night, 2026-12-15): class map of the refill set = the frozen defs_st8.py (imported read only from
the original drivers folder, its own checks run) plus the 28 new causes with their DESIGNED classes (spec key "class"). check_against_tag
reads the refill spec at the refill build commit 0705017e47efab21e08de82c3c068adc74a4e985: classes equal the spec's armed lists, spares unchanged, 74 causes, every oracle
STN_MARK9 of its own id; tier of the frozen ids as defs_st8 (new ids tier "N", none in labels-more.json)."""
import json, subprocess, sys
sys.path.insert(0, r"D:\wt\core-reflex-mix-survive_the_night-8arms\drivers")
import defs_st8 as F  # noqa: E402
sys.path.pop(0)
BWT = r"D:\wt\bugs-survive_the_night-refill"
TAG = "0705017e47efab21e08de82c3c068adc74a4e985"
SPEC_REL = "ufa/adapters/survive_the_night/bugs/armed_set-refill-2026-12-14.json"
NEW = {"P": ['STN-RF-P01', 'STN-RF-P02', 'STN-RF-P03', 'STN-RF-P04', 'STN-RF-P05', 'STN-RF-P06', 'STN-RF-P07', 'STN-RF-P08', 'STN-RF-P09', 'STN-RF-P10', 'STN-RF-P11', 'STN-RF-P12', 'STN-RF-P13', 'STN-RF-P14', 'STN-RF-P15', 'STN-RF-P16'], "RP": ['STN-RF-RP01', 'STN-RF-RP02', 'STN-RF-RP03', 'STN-RF-RP04', 'STN-RF-RP05', 'STN-RF-RP06', 'STN-RF-RP07', 'STN-RF-RP08', 'STN-RF-RP09', 'STN-RF-RP10', 'STN-RF-RP11', 'STN-RF-RP12']}
CLASSES = {k: list(F.CLASSES[k]) + NEW.get(k, []) for k in ("R", "P", "RP")}
ARMED = [b for k in ("R", "P", "RP") for b in F.CLASSES[k]] + NEW["P"] + NEW["RP"]
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
SPARES = list(F.SPARES)


def check_against_tag():
    spec = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
    assert {k: list(v) for k, v in spec["armed"].items()} == CLASSES, "classes differ from the refill spec"
    assert list(spec["spare_ids_off"]) == SPARES
    ids = [c["id"] for c in spec["causes"]]
    assert len(ids) == 74 and set(ARMED) | set(SPARES) == set(ids) and len(ARMED) == 70
    assert all(c["oracle"] == {"type": "STN_MARK9", "id": c["id"]} for c in spec["causes"])
    assert all(c["class"] == CLS[c["id"]] for c in spec["causes"] if c["id"] in NEW["P"] + NEW["RP"])
    ftier, fids, _ = F.check_against_tag()
    assert ids[:46] == fids
    tier = dict(ftier); tier.update({b: "N" for b in NEW["P"] + NEW["RP"]})
    return tier, ids, spec
