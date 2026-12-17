"""Amendment 2, 3.5: the spliced unit's evaluator rows against the original unit's. Equal in everything but the one replayed episode.
Prints keys only, no score."""
import json
from pathlib import Path
B = Path(r"D:\fps-slr\core-mix-2026-12-06\runner-f4-2026-12-16\full\irr_chung")
a, b = (json.loads((B / d / "eval-rows-refill.json").read_text(encoding="utf-8")) for d in ("armed", "armed-spliced"))
def norm(x): return json.dumps(x, sort_keys=True).replace("armed-spliced", "armed")
if isinstance(a, dict) and "rows" in a: a, b = a["rows"], b["rows"]
key = (lambda r: (r.get("arm"), r.get("group"), r.get("episode")))
A = a if isinstance(a, dict) else {str(key(r)): r for r in a}
Z = b if isinstance(b, dict) else {str(key(r)): r for r in b}
print("rows", len(A), len(Z), "same keys", set(A) == set(Z)); print("sample key", next(iter(A)))
print("different:", [k for k in sorted(set(A) | set(Z)) if norm(A.get(k)) != norm(Z.get(k))])
