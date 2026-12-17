"""The folders of the 33 game reading and the registry row of openarena on the repaired server (Addendum 3). Shared by analyse_33.py and pairs_33.py."""
import json
from pathlib import Path
G = "openarena"; KIT = Path(r"D:\wt\core-reflex-runner-f4\follow-up-handover\openarena-fixed")
PLAN33 = Path(r"D:\wt\core-reflex\analysis\full-runs-33-2026-12-17\ANALYSIS-PLAN-33.json")
def use_fixed_row(A):
    """Only the batch, driver and arming files of the row may differ from the pinned row."""
    old = json.loads(Path(json.loads(PLAN33.read_text(encoding="utf-8"))["registry"]).read_text(encoding="utf-8"))["games"][G]
    new = json.loads((KIT / "tree" / "REGISTRY-F4.json").read_text(encoding="utf-8"))["games"][G]
    other = [k for k in set(old) | set(new) if old.get(k) != new.get(k)]
    chg = sorted(f["role"] for f, g in zip(new["files"], old["files"]) if f != g)
    assert other == ["files"] and chg == ["arming", "batch", "driver"], (other, chg)
    read = A.read_leg
    A.read_leg = lambda inp, game, row, *a, **k: read(inp, game, new if game == G else row, *a, **k)
def roots(P, A):
    m = json.loads(Path(P.STATE).read_text(encoding="utf-8"))["games"]
    r = {g: Path(m[g]["final_root"]) for g in A.GAMES if m[g]["status"] == "DONE"}
    assert G not in r and len(r) == 32
    return {g: r.get(g, Path(m[G]["root"] + "-fixed")) for g in A.GAMES}
