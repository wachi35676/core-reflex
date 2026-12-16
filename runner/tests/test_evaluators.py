r"""Offline test of every registry row's evaluator path (no game starts). For each game: the first seed group of coach5l_v3 is taken from the
game's recorded confirmation leg (the armed leg of its freeze's last source) into a temporary unit folder, once under its own name and once
renamed to split_v3 (to prove that no evaluator drops an arm it does not know). evaluate_f4.py then runs exactly as after a real run. PASS
needs, for both arms and all 3 episodes: gate passes and discoveries of every armed bug equal to the recorded evaluation, no evaluator
error, and the kept file complete. Recorded folders are only read. Writes tests/evaluators-result.json.

  test_evaluators.py [game ...]"""
import gzip, json, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "runner_f4"))
import common_f4 as C
REG = json.loads(C.REGISTRY.read_text())["games"]; TOP = C.OUT / "eval-test"; OUTF = Path(__file__).with_name("evaluators-result.json")


def text(b, new, g, leg, root):
    out = []
    for ln in b.decode("utf-8").splitlines(keepends=True):
        if g is not None:
            try:
                o = json.loads(ln)
                if isinstance(o, dict) and "group" in o and int(o["group"]) != g:
                    continue
            except ValueError:
                pass
        for a, z in ((str(leg), str(root)), (leg.as_posix(), root.as_posix())):          # recorded absolute paths follow the copy
            ln = ln.replace(json.dumps(a)[1:-1], json.dumps(z)[1:-1])
        out.append(ln.replace("coach5l_v3", new))
    return "".join(out).encode("utf-8")


def one(game):
    f = json.loads(Path(C.role(REG[game], "freeze")).read_text()); srcf = Path(f["sources"][-1]["armed"]); leg = srcf.parent
    g = min(int(json.loads(x)["group"]) for x in (leg / "coach5l_v3/episodes.jsonl").read_text(encoding="utf-8").splitlines() if x.strip())
    root = TOP / game
    if root.exists(): shutil.rmtree(root)
    root.mkdir(parents=True)
    for x in leg.iterdir():
        if x.is_file() and x.name in ("batch.json", "DONE"): shutil.copy2(x, root / x.name)
    for new in ("coach5l_v3", "split_v3"):
        for p in (leg / "coach5l_v3").rglob("*"):
            if not p.is_file() or "__pycache__" in p.parts: continue
            m = re.search(r"_g(\d+)", p.name)
            if (m and int(m.group(1)) != g) or p.stat().st_size > 400e6: continue
            q = root / new / str(p.relative_to(leg / "coach5l_v3")).replace("coach5l_v3", new); q.parent.mkdir(parents=True, exist_ok=True)
            if p.name.endswith(".jsonl.gz"): q.write_bytes(gzip.compress(text(gzip.decompress(p.read_bytes()), new, None, leg, root), 1))
            elif p.suffix in (".json", ".jsonl"): q.write_bytes(text(p.read_bytes(), new, g if p.suffix == ".jsonl" else None, leg, root))
            else: shutil.copy2(p, q)
    (root / "unit-f4.json").write_text(json.dumps({"unit": {"game": game, "mode": "armed"}}))
    r = subprocess.run([C.PY, "-B", str(R / "runner_f4/evaluate_f4.py"), "--game", game, "--root", str(root)], capture_output=True, text=True, creationflags=C.NOWIN)
    res = {"rc": r.returncode, "out": (r.stdout + r.stderr).strip()[-300:]}
    rec = json.loads(srcf.read_text()); rec = {f"{x['arm']}|{x['group']}|{x['episode']}": x for x in rec["rows"]} if "rows" in rec else rec
    if (root / "kept-f4.json").exists():
        got = json.loads((root / REG[game]["eval_output"]).read_text()); bad = []; n = 0
        for e in range(3):
            w = rec[f"coach5l_v3|{g}|{e}"]
            for new in ("coach5l_v3", "split_v3"):
                h = got.get(f"{new}|{g}|{e}")
                if h is None: bad.append([new, e, "missing"]); continue
                for k in ("passes", "disc"):
                    for b in REG[game]["armed"]:
                        n += 1
                        if (h.get(k) or {}).get(b) != (w.get(k) or {}).get(b): bad.append([new, e, k, b])
        res.update(compared=n, different=len(bad), examples=bad[:3])
    res["pass"] = r.returncode == 0 and res.get("different") == 0 and res.get("compared", 0) > 0
    if not res["pass"]: res["evaluator_tail"] = (root / "evaluator.out").read_text(errors="replace")[-700:] if (root / "evaluator.out").exists() else None
    else: shutil.rmtree(root, ignore_errors=True)
    print("PASS" if res["pass"] else "FAIL", game, {k: v for k, v in res.items() if k != "pass"} if not res["pass"] else res["compared"], flush=True)
    return game, res


todo = sys.argv[1:] or list(REG)
old = json.loads(OUTF.read_text()) if OUTF.exists() else {}
with ThreadPoolExecutor(2) as ex: old.update(dict(ex.map(one, todo)))
OUTF.write_text(json.dumps(old, indent=1)); print(sum(v["pass"] for v in old.values()), "of", len(old), "pass")
