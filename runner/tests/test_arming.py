r"""Offline test of every row's arming proof in all three modes, no game starts. The small records of a recorded arm folder (clean, disarmed, armed
of the game's refill round) are copied, the arm file table in them is replaced by the runner's thirteen, as the runner records it, and the row's
proof must accept it. Then, for nazi_zombies_portable, a wrong, a missing and an extra arm file hash must each be refused, for old and later arms.
  test_arming.py [game ...]      writes tests/arming-result.json"""
import glob, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "runner_f4")); import common_f4 as C
REG = json.loads(C.REGISTRY.read_text()); W = REG["arm_files_lf"]; T = Path(tempfile.mkdtemp(prefix="f4arm_")); out = {}


def swap(x, n):
    if isinstance(x, dict):
        for k, v in x.items():
            if k.startswith("arm_module_sha256_lf") and isinstance(v, dict) and v: x[k] = dict(n)
            else: swap(v, n)
    elif isinstance(x, list): [swap(v, n) for v in x]


def prove(g, mode, src, table, tag, whole=False):
    row = REG["games"][g]; p = C.role(row, "arming", mode)
    d = T / f"{g}-{mode}-{tag}" / src.name; d.mkdir(parents=True)
    for f in src.rglob("*"):
        if f.is_file() and (whole or f.suffix in (".json", ".jsonl", ".txt", ".log") and f.stat().st_size < 3e7 and "actions" not in f.parts and "streams" not in f.parts) and not f.name.startswith("arming.json") or f.name == "arming.jsonl":
            q = d / f.relative_to(src); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, q)
            if f.suffix == ".json":
                j = json.loads(f.read_text(encoding="utf-8")); swap(j, table); q.write_text(json.dumps(j), encoding="utf-8")
    r = subprocess.run([C.PY, "-B", p, str(d)], capture_output=True, text=True, errors="replace", creationflags=C.NOWIN, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    return r.returncode, (r.stdout + r.stderr).strip()[-300:]


for g in sys.argv[1:] or REG["games"]:
    row = REG["games"][g]
    if not C.role(row, "arming"): out[g] = {"proof": "in the driver, no separate file"}; print("--  ", g, "no separate proof"); continue
    leg = Path(json.loads(Path(C.role(row, "freeze")).read_text())["sources"][-1]["armed"]).parent; o = {}
    cands = {"armed": [leg], "clean": [], "disarmed": []}
    top = C.OUT.parent / g                                             # rows without a disarmed leg in the refill round: the eight arm round's proofs
    for d in sorted([x for x in top.glob("*/proof-*") if x.is_dir()]) + sorted(x for x in leg.parent.iterdir() if x.is_dir()) + [x for x in leg.parent.glob("proof-RN/*") if x.is_dir()]:
        for m in ("clean", "disarmed"):
            b = d / "batch.json"; bm = json.loads(b.read_text()).get("mode") if b.exists() else None
            if (bm == m or bm is None and m in d.name.lower()) and not any(x in d.name.lower() for x in ("cut", "fail", "old", "bad", "frozen")) and (d / "coach5l_v3").is_dir(): cands[m].append(d)
    for m, ds in cands.items():
        best = None
        for d in reversed(ds):
            if list((d / "coach5l_v3").glob("arming*.json")) or m == "armed":
                best = prove(g, m, d / "coach5l_v3", W, d.name)
                if best[0]: best = prove(g, m, d / "coach5l_v3", W, d.name + "-whole", True)      # proofs that read the streams
                o[m] = [best[0], d.name, best[1] if best[0] else ""]
                if best[0] == 0: break
        else:
            if best is None: o[m] = [None, "no recorded leg with a proof", ""]
    out[g] = o; print("OK  " if all(v[0] == 0 for v in o.values()) else "LOOK", g, {m: v[:2] for m, v in o.items()}, next((v[2] for v in o.values() if v[0]), "")[-260:], flush=True)
if not sys.argv[1:] or "nazi_zombies_portable" in sys.argv[1:]:
    g = "nazi_zombies_portable"; neg = []
    base = {"clean": Path(r"D:\fps-slr\core-mix-2026-12-06\arm-final-2026-12-16\nazi_zombies_portable\proof-clean"), "disarmed": Path(r"D:\fps-slr\core-mix-2026-12-06\arm-final-2026-12-16\nazi_zombies_portable\proof-disarmed"), "armed": Path(r"D:\fps-slr\core-mix-2026-12-06\arm-final-2026-12-16\nazi_zombies_portable\dev-armed")}
    for m, d in base.items():
        for a in ("coach5l_v3", "coach7_v3", "split_v3", "handover_v3", "reflex_v3"):
            if not (d / a).is_dir(): continue
            f = "variants_split.py"; cases = {"right": (W, 0), "later file wrong": ({**W, f: "0" * 64}, 1), "old file wrong": ({**W, "coach_v5.py": "0" * 64}, 1),
                                              "file missing": ({k: v for k, v in W.items() if k != f}, 1), "only the old eight": ({k: v for k, v in W.items() if k in ("__init__.py", "arms_ext.py", "coach_v4.py", "coach_v5.py") or k in [f"variants_improve{i}.py" for i in (5, 6, 7, 8)]}, 1), "extra file": ({**W, "zz.py": "1" * 64}, 1)}
            for n, (t, want) in cases.items():
                rc, tail = prove(g, m, d / a, t, f"neg-{a}-{n.replace(' ', '')}"); neg.append([m, a, n, rc, want == (rc != 0)])
                if want != (rc != 0): print("BAD", m, a, n, rc, tail)
    print(f"nazi_zombies_portable proof: {sum(x[4] for x in neg)} of {len(neg)} cases behave"); out["nazi_negative"] = neg
shutil.rmtree(T, ignore_errors=True); (R / "tests/arming-result.json").write_text(json.dumps(out, indent=0))
