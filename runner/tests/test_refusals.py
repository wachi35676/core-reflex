r"""Refusal tests of runner F4. No game starts: every case uses --check-only, or a registry loaded from a temporary copy of the whole runner.
Each case says what is wrong and the words the refusal must contain. Prints one line per case; exit 0 only when every case behaves."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "runner_f4"))
import common_f4 as C
G = "assaultcube"; DEV = json.loads(C.DEV_SEEDS.read_text())[G]; g0, l0 = DEV["armed"]; B = json.loads(C.REGISTRY.read_text())["games"][G]["base"]
top = C.OUT / "dev" / G / "refusal-test"; full = C.OUT / "full" / G / "refusal-test"
T = Path(tempfile.mkdtemp(prefix="f4test_"))
res = []


def run(name, want, rdir=R, rc_ok=False, **o):
    a = {"game": G, "mode": "armed", "arms": "split_v3,noisesplit_v3", "groups": str(g0), "k": "3", "launch-seed": str(l0), "root": str(top), **{k.replace("_", "-"): str(v) for k, v in o.items()}}
    r = subprocess.run([C.PY, "-B", str(rdir / "runner_f4/run_f4.py"), "--check-only", *[x for k, v in a.items() for x in ("--" + k, v)]], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    ok = (r.returncode == 0 and "PASS" in out) if rc_ok else (r.returncode != 0 and want in out and "Traceback" not in out)
    res.append(ok); print("OK  " if ok else "BAD ", name, "|", out.splitlines()[-1][:190] if not rc_ok and out else f"rc {r.returncode}" + ("" if ok else out[-400:]))


def copy(fn):
    d = T / f"c{len(res)}"
    shutil.copytree(R, d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    fn(d); return d


def jedit(rel, fn, repin=False):
    def f(d):
        p = d / rel; x = json.loads(p.read_text()); fn(x); p.write_text(json.dumps(x, indent=1))
        if repin:
            subprocess.run([C.PY, "-B", str(d / "tools/pin_registry.py"), "--reason", "test"], check=True, capture_output=True)
    return copy(f)


run("control: a listed run on registered development seeds passes", "", rc_ok=True)
# hashes
run("registry changed by one character, pin not updated", "its pin is", rdir=copy(lambda d: (d / "REGISTRY-F4.json").write_text((d / "REGISTRY-F4.json").read_text() + "\n")))
def rowpin(d):
    p = d / "REGISTRY-F4.pins.json"; x = json.loads(p.read_text()); x["rows"][G] = "0" * 64; p.write_text(json.dumps(x))
run("one row pin wrong", "rows differ from their pins", rdir=copy(rowpin))
for role, words in (("driver", "differs from its pin"), ("batch", "differs from its pin"), ("evaluator", "differs from its pin"), ("arming", "differs from its pin"), ("freeze", "differs from its pin")):
    def e(x, role=role):
        next(f for f in x["games"][G]["files"] if f["role"] == role)["sha256"] = "1" * 64
    run(f"{role} file hash mismatch (row repinned)", words, rdir=jedit("REGISTRY-F4.json", e, True))
run("build tag points at another commit", "does not point at", rdir=jedit("REGISTRY-F4.json", lambda x: x["games"][G]["build"].update(commit=x["games"]["rind"]["build"]["commit"]), True))
run("armed set file hash mismatch", "armed set file", rdir=jedit("REGISTRY-F4.json", lambda x: x["games"][G]["build"].update(spec_sha256_lf="2" * 64), True))
run("kept cause removed from the row", "not those of its freeze file", rdir=jedit("REGISTRY-F4.json", lambda x: x["games"][G]["kept"]["R"].pop(), True))
run("armed list lost a kept cause", "not a duplicate free part", rdir=jedit("REGISTRY-F4.json", lambda x: x["games"][G]["armed"].remove(x["games"][G]["kept"]["P"][0]), True))
run("an arm file changed", "differs from its pin", rdir=copy(lambda d: (d / "runner_f4/vendor/mixlab/variants_split.py").open("a").write("\n# x\n")))
run("an extra arm file", "arm folder holds", rdir=copy(lambda d: (d / "runner_f4/vendor/mixlab/zz.py").write_text("")))
run("development seed file changed, pin not updated", "DEV-SEEDS-F4.json differs", rdir=jedit("DEV-SEEDS-F4.json", lambda x: x[G]["groups"].append([1, 2])))
# moving one game to a new freeze: only its row and its pin change
def v4(d):
    p = d / "REGISTRY-F4.json"; x = json.loads(p.read_text()); e = next(f for f in x["games"][G]["files"] if f["role"] == "freeze")
    fr = json.loads(Path(e["path"]).read_text()); fr["version"] = "dummy-v4"; c = "R"; drop = x["games"][G]["kept"][c][-1]
    fr["kept"][c] = [b for b in fr["kept"][c] if b != drop]; n = d / "dummy-v4.json"; n.write_text(json.dumps(fr))
    x["games"][G]["kept"][c] = [b for b in x["games"][G]["kept"][c] if b != drop]; e.update(path=str(n), sha256=C.sha(n)); p.write_text(json.dumps(x, indent=1))
run("a row moved to a new freeze without a new pin", "its pin is", rdir=copy(v4))
def v4p(d):
    v4(d); subprocess.run([C.PY, "-B", str(d / "tools/pin_registry.py"), "--reason", "test"], check=True, capture_output=True)
run("a row moved to a new freeze and repinned passes with no code change", "", rdir=copy(v4p), rc_ok=True)
run("the published list changed, pin not updated", "LISTED-F4.json differs", rdir=jedit("LISTED-F4.json", lambda x: x["games"].pop("last_line")))
D = "dead_signal_exclusion_zone"; dd = json.loads(C.DEV_SEEDS.read_text())[D]["armed"]
DS = dict(game=D, groups=dd[0], launch_seed=dd[1], root=C.OUT / "dev" / D / "t")
run("dead_signal_exclusion_zone as it stands passes", "", rc_ok=True, **DS)
run("DS8-R10 put into the armed list, repinned", "may never be armed", rdir=jedit("REGISTRY-F4.json", lambda x: x["games"][D]["armed"].append("DS8-R10"), True), **DS)
run("the never arm table emptied, repinned", "never be armed differs", rdir=jedit("REGISTRY-F4.json", lambda x: x["never_arm"].clear(), True), **DS)
# arms and games
for a in ("coach", "handover10_v3", "handover9s_v3", "split", "reflex_v3,reflex_v3", ""):
    run(f"arm list {a!r}", "refused", arms=a)
run("coach7_v3 on a game where it equals coach5l_v3", "not carried on rind", game="rind", arms="coach7_v3", groups=563830, launch_seed=5638309, root=C.OUT / "dev/rind/t")
run("unknown game", "not a registered game", game="red_planet_rampage")
# seeds, without a registration
for lo, n in ((B + 70, "B+70"), (B + 99, "B+99"), (B + 30070, "B+30070"), (B + 30099, "B+30099"), (B + 60070, "B+60070"), (B + 60093, "B+60093")):
    run(f"reserved group {n} without a registration", "RESERVED", groups=lo, launch_seed=lo * 10 + 9)
run("one reserved group hidden among development groups", "RESERVED", groups=f"{g0},{B + 60071}")
run("development group with a launch seed of a reserved group", "RESERVED", launch_seed=(B + 60070) * 10 + 9)
run("group that no seed file names", "not registered", groups=B + 90050, launch_seed=(B + 90050) * 10 + 9)
run("output folder outside the runner's", "is not a folder below", root=r"D:\fps-slr\x")
# registration file (dummies, check only)
g1 = B + 60070; l1 = g1 * 10 + 9
pins = json.loads(C.PINS.read_text())
base = {"registration": "DUMMY FOR THE REFUSAL TEST", "status": "FROZEN", "game": G, "mode": "armed", "arms": ["split_v3", "noisesplit_v3"], "groups": [g1, g1 + 1], "k": 3, "steps": 1000,
        "launch_seed": l1, "row_sha256": pins["rows"][G], "arm_files_sha256": pins["arm_files"], "listed_sha256": pins["listed_sha256"], "runner_sha256": C.code_sha(), "ledger": "none, dummy"}
def reg(name, want, change, rc_ok=False, **o):
    x = json.loads(json.dumps(base)); change(x); p = T / f"reg{len(res)}.json"; p.write_text(json.dumps(x))
    run(name, want, rc_ok=rc_ok, **{"registration": p, "groups": g1, "launch_seed": l1, "root": full, **o})
reg("complete dummy registration is accepted at check only", "", lambda x: None, rc_ok=True)
run("registration file missing", "does not exist", registration=T / "none.json", groups=g1, launch_seed=l1, root=full)
reg("registration not frozen", "not FROZEN", lambda x: x.update(status="DRAFT"))
reg("registration with another arm file table", "arm_files_sha256", lambda x: x.update(arm_files_sha256="0" * 64))
reg("registration with another published list", "listed_sha256", lambda x: x.update(listed_sha256="0" * 64))
reg("registration stays valid when another game's row changes", "", lambda x: None, rc_ok=True, rdir=jedit("REGISTRY-F4.json", lambda x: x["games"]["rind"]["standing"].update(why="test"), True))
reg("registration falls when its own game's row changes", "row_sha256", lambda x: None, rdir=jedit("REGISTRY-F4.json", lambda x: x["games"][G]["standing"].update(why="test"), True))
reg("registration with the old key registry_sha256", "missing or unknown", lambda x: x.update(registry_sha256="0" * 64))
reg("registration for another row", "row_sha256", lambda x: x.update(row_sha256="0" * 64))
reg("registration for other runner code", "runner_sha256", lambda x: x["runner_sha256"].update({"run_f4.py": "0" * 64}))
reg("registration for another game", "registration game", lambda x: x.update(game="rind"))
reg("registration with another k", "registration k", lambda x: x.update(k=6))
reg("group the registration does not name", "does not name", lambda x: None, groups=g1 + 5)
reg("arm the registration does not name", "does not name", lambda x: None, arms="reflex_v3")
reg("registration with a missing key", "missing or unknown", lambda x: x.pop("ledger"))
reg("registered run on a development group", "reserved groups only", lambda x: x.update(groups=[g0, g1]), groups=g0)
reg("registered run into the development folder", "is not a folder below", lambda x: None, root=top)
shutil.rmtree(T, ignore_errors=True)
assert not top.exists() and not full.exists()
print(f"{sum(res)} of {len(res)} cases behave"); sys.exit(0 if all(res) else 1)
