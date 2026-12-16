r"""Standing check of one scored folder in its own process (each game has its own ufa package).  standing_one.py <game> <root>"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "runner_f4"))
import common_f4 as C, standing_f4 as S
g, root = sys.argv[1:3]; row = json.loads(C.REGISTRY.read_text())["games"][g]
print(json.dumps(S.check(g, C.role(row, "evaluator"), row, Path(root))))
