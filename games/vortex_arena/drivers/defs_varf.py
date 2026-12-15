r"""defs_varf.py (REFILL, vortex_arena, 2026-12-15): class map of the refill set = the frozen defs_va8.py (imported read only from the
original drivers folder, its own checks run) plus the 36 new causes with their DESIGNED classes (spec key "class"). check_against_tag reads
the refill spec at the refill build commit 4e073d9d85fd0f29c885505e24f93bd563fc5b7d: armed = the frozen 36 then the 36 new ids, 72 causes, the first 36 equal to the frozen
spec's causes, every new oracle VARF_BIT of its own id and bit 36 + index; tier of the new ids "N"."""
import json, subprocess, sys
sys.path.insert(0, r"D:\wt\core-reflex-mix-vortex_arena-8arms\drivers")
import defs_va8 as F  # noqa: E402
sys.path.pop(0)
BWT = r"D:\wt\bugs-vortex_arena-refill"
TAG = "4e073d9d85fd0f29c885505e24f93bd563fc5b7d"
SPEC_REL = "ufa/adapters/vortex_arena/bugs/armed_set-refill-2026-12-14.json"
NEW = {"R": ['VA8-RF-R01', 'VA8-RF-R02', 'VA8-RF-R03', 'VA8-RF-R04', 'VA8-RF-R05', 'VA8-RF-R06', 'VA8-RF-R07', 'VA8-RF-R08', 'VA8-RF-R09', 'VA8-RF-R10', 'VA8-RF-R11', 'VA8-RF-R12', 'VA8-RF-R13', 'VA8-RF-R14', 'VA8-RF-R15', 'VA8-RF-R16', 'VA8-RF-R17', 'VA8-RF-R18'], "RP": ['VA8-RF-RP01', 'VA8-RF-RP02', 'VA8-RF-RP03', 'VA8-RF-RP04', 'VA8-RF-RP05', 'VA8-RF-RP06', 'VA8-RF-RP07', 'VA8-RF-RP08', 'VA8-RF-RP09', 'VA8-RF-RP10', 'VA8-RF-RP11', 'VA8-RF-RP12', 'VA8-RF-RP13', 'VA8-RF-RP14', 'VA8-RF-RP15', 'VA8-RF-RP16', 'VA8-RF-RP17', 'VA8-RF-RP18']}
NEW_IDS = NEW["R"] + NEW["RP"]
CLASSES = {k: list(F.CLASSES[k]) + NEW.get(k, []) for k in ("R", "P", "RP")}
ARMED = list(F.ARMED) + NEW_IDS
CLS = {b: c for c, bs in CLASSES.items() for b in bs}
SPARES = []


def check_against_tag():
    ftier, fids, fbits = F.check_against_tag()
    spec = json.loads(subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
    fz = json.loads(subprocess.run(["git", "-C", F.BWT, "show", f"{F.TAG}:{F.SPEC_REL}"], capture_output=True, check=True).stdout)
    assert list(spec["armed"]) == ARMED and len(ARMED) == 72
    assert spec["causes"][:36] == fz["causes"]
    ids = [c["id"] for c in spec["causes"]]
    assert ids[:36] == fids and ids[36:] == NEW_IDS and len(ids) == 72
    assert all(c["class"] == CLS[c["id"]] for c in spec["causes"])
    for i, c in enumerate(spec["causes"][36:]):
        assert c["oracle"] == {"type": "VARF_BIT", "id": c["id"]} and int(c["bit"]) == 36 + i, c["id"]
    bits = {c["id"]: int(c["bit"]) for c in spec["causes"]}
    assert {b: bits[b] for b in fids} == fbits
    tier = dict(ftier); tier.update({b: "N" for b in NEW_IDS})
    return tier, ids, bits
