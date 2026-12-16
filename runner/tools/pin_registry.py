r"""Writes REGISTRY-F4.pins.json from REGISTRY-F4.json and DEV-SEEDS-F4.json. Run only on purpose, after a row was changed and reviewed:
  pin_registry.py --reason "cube v4 freeze"     the old pin file is kept beside it with its time."""
import argparse, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "runner_f4"))
import common_f4 as C
ap = argparse.ArgumentParser(); ap.add_argument("--reason", required=True); a = ap.parse_args()
reg = json.loads(C.REGISTRY.read_text(encoding="utf-8"))
new = {"registry_sha256": C.sha(C.REGISTRY), "rows": {g: C.canon(r) for g, r in reg["games"].items()}, "arm_files": C.canon(reg["arm_files_lf"]),
       "listed_sha256": C.sha(C.LISTED), "never_arm": C.canon(reg["never_arm"]), "dev_seeds_sha256": C.sha(C.DEV_SEEDS), "at": time.strftime("%F %T"), "reason": a.reason}
if C.PINS.exists():
    old = json.loads(C.PINS.read_text(encoding="utf-8"))
    print("rows changed:", sorted(g for g in set(old["rows"]) | set(new["rows"]) if old["rows"].get(g) != new["rows"].get(g)))
    h = C.ROOT / "pin-history"; h.mkdir(exist_ok=True)
    (h / f"pins-{time.strftime('%Y%m%d-%H%M%S')}.json").write_text(json.dumps(old, indent=1), encoding="utf-8")
C.PINS.write_text(json.dumps(new, indent=1), encoding="utf-8")
print("registry", new["registry_sha256"])
