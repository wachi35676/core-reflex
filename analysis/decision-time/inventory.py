"""List every recorded arm folder of the 20 games: which code it was played with, seeds, episodes. Reads no outcome fields."""
import csv, json, os, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = Path(r"D:\fps-slr\core-mix-2026-12-06")
ARMS = ["coach5l_v3", "coach7_v3", "reflex_v3", "split_v3", "handover_v3", "handover8_v3"]
games = [r["game"] for r in csv.DictReader(open(HERE.parents[1] / "GAME-RANKING-THESIS-2026-12-16.csv"))][:20]
bases = {g: [ROOT / g] + [ROOT / s / g for s in ("mix-improve", "arm-v4-2026-12-10", "arm-final-2026-12-16", "arm-reading3-2026-12-16")] for g in games}
out = []
for g in games:
    for b in bases[g]:
        if not b.is_dir():
            continue
        for d, sub, files in os.walk(b):
            sub[:] = [x for x in sub if "heldout" not in x.lower()]      # held out legs are never walked
            if Path(d).name in ARMS and "streams" in sub:
                sub.remove("streams")
                st = sorted(p.name for p in (Path(d) / "streams").glob("*.jsonl.gz"))
                mr = Path(d) / "mix_run.json"
                m = json.loads(mr.read_text(encoding="utf-8")) if mr.exists() else {}
                gs = sorted({int(re.search(r"_g(\d+)_e", s).group(1)) for s in st})
                out.append(dict(game=g, arm=Path(d).name, dir=d, n=len(st), groups=gs, mode=m.get("mode"), rc=m.get("rc"),
                                core_reflex=m.get("core_reflex"), ufa=m.get("ufa"), mixlab=m.get("mixlab"), at=m.get("at"),
                                keys=sorted(m)))
json.dump(out, open(sys.argv[1], "w"), indent=0)
print(len(out))
