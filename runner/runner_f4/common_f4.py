r"""Runner F4 shared parts: refusals, hashes, the pinned registry, the seed rule and the arm list.

Nothing about a game is written here. Every game fact (build tag, build worktree, armed list, kept causes, evaluator, drivers, base group)
is one row of REGISTRY-F4.json. The file and each row are pinned in REGISTRY-F4.pins.json. Changing a game means changing its row and its
pins with tools/pin_registry.py, never this code."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REGISTRY = ROOT / "REGISTRY-F4.json"
PINS = ROOT / "REGISTRY-F4.pins.json"
DEV_SEEDS = ROOT / "DEV-SEEDS-F4.json"
LISTED = ROOT / "LISTED-F4.json"
VENDOR = HERE / "vendor"
OUT = Path(r"D:\fps-slr\core-mix-2026-12-06\runner-f4-2026-12-16")
PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
NOWIN = 0x08000000 if os.name == "nt" else 0
VERSION = "runner-f4.5b 2026-12-16"
CODE = ("run_f4.py", "inner_f4.py", "common_f4.py", "evaluate_f4.py", "spare_eval_f4.py", "standing_f4.py", "listed_f4.py", "infra_f4.py", "arming_nz_f4.py")

# arm -> role. The arm list of the full runs; `coach` and every other registered name are refused.
ARMS = {"coach5l_v3": "coach alone", "coach7_v3": "coach alone, only on games whose row says it differs from coach5l_v3",
        "reflex_v3": "reflex alone", "random": "random body", "split_v3": "THE CHOSEN MIX (D184o)", "noisesplit_v3": "noise control of split_v3",
        "handover_v3": "mix, NOT CHOSEN", "noisehandover_v3": "noise control of handover_v3 (arms_ext, eight arm checks)",
        "handover8_v3": "mix, NOT CHOSEN", "noisehandover8_v3": "noise control of handover8_v3 (variants_improve8, eight arm checks)"}
# a bug that may never be in an armed list of that game, whatever build its row names (evidence in the registry)
NEVER_ARM = {"dead_signal_exclusion_zone": ["DS8-R10"]}
EXTRA_IMPORTS = ("variants_improve9", "variants_improve10", "variants_split")     # after the drivers' own arms_ext, 5, 6, 7, 8


class Refused(SystemExit):
    pass


def refuse(why: str):
    raise Refused(f"refused, runner F4: {why}")


def sha(p) -> str:
    p = Path(p)
    if not p.is_file():
        refuse(f"pinned file missing: {p}")
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lf_sha(p) -> str:
    p = Path(p)
    if not p.is_file():
        refuse(f"pinned file missing: {p}")
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def canon(x) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


def code_sha() -> dict:
    return {f: sha(HERE / f) for f in CODE}


def load_registry() -> tuple[dict, dict]:
    """The registry and its pins; refuses on any difference between them."""
    pins = json.loads(PINS.read_text(encoding="utf-8")) if PINS.is_file() else refuse(f"no pin file {PINS}")
    got = sha(REGISTRY)
    if got != pins["registry_sha256"]:
        refuse(f"REGISTRY-F4.json hashes {got[:16]}, its pin is {pins['registry_sha256'][:16]}")
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    rows = {g: canon(r) for g, r in reg["games"].items()}
    if rows != pins["rows"]:
        bad = sorted(g for g in set(rows) | set(pins["rows"]) if rows.get(g) != pins["rows"].get(g))
        refuse(f"registry rows differ from their pins: {bad}")
    if canon(reg["arm_files_lf"]) != pins["arm_files"]:
        refuse("the arm file table differs from its pin")
    if sha(LISTED) != pins["listed_sha256"]:
        refuse("LISTED-F4.json differs from its pin")
    if reg["never_arm"] != NEVER_ARM or canon(reg["never_arm"]) != pins["never_arm"]:
        refuse("the table of bugs that may never be armed differs from its pin")
    return reg, pins


def verify_arms(reg: dict) -> dict:
    want = reg["arm_files_lf"]
    have = sorted(p.name for p in (VENDOR / "mixlab").glob("*.py"))
    if have != sorted(want):
        refuse(f"arm folder holds {have}, pinned are {sorted(want)}")
    for f, h in want.items():
        if lf_sha(VENDOR / "mixlab" / f) != h:
            refuse(f"arm file {f} differs from its pin")
    return dict(want)


def git(wt, *a) -> str:
    r = subprocess.run(["git", "-C", str(wt), *a], capture_output=True, text=True, creationflags=NOWIN)
    if r.returncode:
        refuse(f"git {' '.join(a)} in {wt}: {r.stderr.strip()[:200]}")
    return r.stdout.strip()


def verify_row(game: str, row: dict) -> None:
    """Every file the row names hashes to its pin, the build tag points at the pinned commit, and the lists are consistent."""
    no = sorted(set(NEVER_ARM.get(game, ())) & {*row["armed"], *(x for v in row["kept"].values() for x in v)})
    if no:
        refuse(f"{game}: {no} may never be armed or counted")
    for f in row["files"]:
        if sha(f["path"]) != f["sha256"]:
            refuse(f"{game}: {f['role']} {f['path']} differs from its pin")
    b = row["build"]
    if git(b["worktree"], "rev-parse", f"{b['tag']}^{{commit}}") != b["commit"]:
        refuse(f"{game}: tag {b['tag']} does not point at {b['commit'][:12]}")
    got = hashlib.sha256(subprocess.run(["git", "-C", b["worktree"], "show", f"{b['commit']}:{b['spec']}"], capture_output=True, creationflags=NOWIN).stdout.replace(b"\r\n", b"\n")).hexdigest()
    if got != b["spec_sha256_lf"]:
        refuse(f"{game}: armed set file {b['spec']} at {b['tag']} differs from its pin")
    frz = json.loads(Path(role(row, "freeze")).read_text(encoding="utf-8"))
    if frz["game"] != game or frz["kept"] != row["kept"]:
        refuse(f"{game}: the kept causes of the row are not those of its freeze file")
    kept = [x for k in ("R", "P", "RP") for x in row["kept"][k]]
    if len(set(kept)) != len(kept) or len(set(row["armed"])) != len(row["armed"]) or not set(kept) <= set(row["armed"]):
        refuse(f"{game}: kept causes are not a duplicate free part of the armed list")


def role(row: dict, name: str, mode: str | None = None):
    """The path the row gives for a role. A row whose armed driver refuses clean legs names the files of its clean legs as <role>_clean."""
    if mode == "clean" and any(f["role"] == "driver_clean" for f in row["files"]) and name in ("batch", "driver", "batch_driver", "arming", "batch_arming"):
        name += "_clean"
    for f in row["files"]:
        if f["role"] == name:
            return f["path"]
    return None


def reserved(base: int) -> list[range]:
    return [range(base + 70, base + 100), range(base + 30070, base + 30100), range(base + 60070, base + 60094)]


def is_reserved(g: int, reg: dict, game: str) -> bool:
    return any(g in r for r in reserved(reg["games"][game]["base"]))


def check_arms(game: str, row: dict, arms: list[str]) -> None:
    if not arms or len(set(arms)) != len(arms):
        refuse("the arm list is empty or repeats a name")
    for a in arms:
        if a not in ARMS:
            refuse(f"{a!r} is not a listed arm ({', '.join(ARMS)})")
        if a == "coach7_v3" and not row["coach7"]["carry"]:
            refuse(f"coach7_v3 is not carried on {game}: {row['coach7']['evidence']}")


REG_KEYS = {"registration", "status", "game", "mode", "arms", "groups", "k", "steps", "launch_seed", "row_sha256", "arm_files_sha256", "listed_sha256", "runner_sha256", "ledger"}


def check_seeds(reg, pins, game, mode, arms, groups, k, steps, launch, regfile) -> dict:
    """Development groups must be named in DEV-SEEDS-F4.json (pinned). A reserved group, or a launch seed built from one, needs a
    registration file that names exactly this run, this game's registry row, the arm files, the published list and this runner code. The hash of the
    whole registry is not in it, so a later change of another game's row does not touch it."""
    if not groups or len(set(groups)) != len(groups):
        refuse("the group list is empty or repeats a group")
    res = sorted({g for g in [*groups, launch // 10] if is_reserved(g, reg, game)})
    if regfile is None:
        if res:
            refuse(f"groups {res} are RESERVED for the full runs of {game}; they need a registration file (--registration)")
        if sha(DEV_SEEDS) != pins["dev_seeds_sha256"]:
            refuse("DEV-SEEDS-F4.json differs from its pin")
        dev = json.loads(DEV_SEEDS.read_text(encoding="utf-8")).get(game)
        if not dev:
            refuse(f"no development seeds are registered for {game}")
        ok = [range(a, b + 1) for a, b in dev["groups"]]
        bad = [g for g in groups if not any(g in r for r in ok)]
        if bad:
            refuse(f"groups {bad} are not registered for runner F4 on {game} ({dev['groups']})")
        if launch // 10 not in groups and not any(launch // 10 in r for r in ok):
            refuse(f"launch seed {launch} does not come from a registered group")
        return {"kind": "development", "ledger": dev["ledger"]}
    p = Path(regfile)
    if not p.is_file():
        refuse(f"registration file {p} does not exist")
    r = json.loads(p.read_text(encoding="utf-8"))
    if set(r) != REG_KEYS:
        refuse(f"registration file keys {sorted(set(r) ^ REG_KEYS)} are missing or unknown")
    if r["status"] != "FROZEN":
        refuse(f"registration status is {r['status']!r}, not FROZEN")
    now = {"game": game, "mode": mode, "k": k, "steps": steps, "launch_seed": launch, "row_sha256": pins["rows"][game],
           "arm_files_sha256": pins["arm_files"], "listed_sha256": pins["listed_sha256"], "runner_sha256": code_sha()}
    for key, v in now.items():
        if r[key] != v:
            refuse(f"registration {key} is {str(r[key])[:80]}, this run has {str(v)[:80]}")
    if not set(groups) <= set(r["groups"]) or not set(arms) <= set(r["arms"]):
        refuse("this run names a group or an arm the registration does not name")
    if not all(is_reserved(g, reg, game) for g in groups):
        refuse("a registered run plays reserved groups only")
    return {"kind": "registered", "file": str(p.resolve()), "sha256": sha(p), "registration": r["registration"], "ledger": r["ledger"]}


def full_check(a) -> dict:
    """Everything that can be decided without a game. Used by the outer runner and again, independently, by every inner process."""
    reg, pins = load_registry()
    if a["game"] not in reg["games"]:
        refuse(f"{a['game']!r} is not a registered game")
    row = reg["games"][a["game"]]
    check_arms(a["game"], row, a["arms"])
    seeds = check_seeds(reg, pins, a["game"], a["mode"], a["arms"], a["groups"], a["k"], a["steps"], a["launch"], a["registration"])
    verify_arms(reg)
    verify_row(a["game"], row)
    check_stop(a["game"])
    top = OUT / ("full" if seeds["kind"] == "registered" else "dev") / a["game"]
    root = Path(a["root"]).resolve()
    if not root.is_relative_to(top.resolve()) or root == top.resolve():
        refuse(f"output root {root} is not a folder below {top}")
    return {"reg": reg, "pins": pins, "row": row, "seeds": seeds, "top": top, "root": root}


def stop_file(game: str) -> Path:
    return OUT / "standing-stop" / f"{game}.json"


def check_stop(game: str) -> None:
    p = stop_file(game)
    if p.exists():
        rs = json.loads(p.read_text(encoding="utf-8")).get("infra")
        why = f"the infrastructure rule ({rs[-1]['stop']})" if rs else "the standing check (an act off gate or a silent pass in a scored leg)"
        refuse(f"{game} is stopped by {why}, see {p}; nothing of it is played or scored")


def free_gb() -> float:
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory"],
                       capture_output=True, text=True, creationflags=NOWIN, stdin=subprocess.DEVNULL)
    if not r.stdout.strip().isdigit():
        refuse("free commit could not be measured; a check that cannot measure does not pass")
    return int(r.stdout.strip()) / 2 ** 20


CRASH_LINE = re.compile(r"\bg(\d+) e(\d+) attempt (\d+) crashed: (.*)$")
GAVE_UP_LINE = re.compile(r"\bg(\d+) e(\d+): gave up after 3 attempts\s*$")


def episode_retries(arm_dir: Path) -> dict:
    """Registration 5.4, fifth cause (review F5): the drivers' own crash retries of one episode on the same seed, read from <arm>/run.log, where the
    driver writes "g<G> e<K> attempt <n> crashed: <cause>" for each crash (n counts from 0) and "g<G> e<K>: gave up after 3 attempts".
    retries: one row per crash line plus one row per give up (attempt None, cause "gave up after 3 attempts"); count: the crash lines.
    The count must equal arm.json "relaunches" (the driver adds 1 per crash). check: "agrees", "no arm.json" (nothing to compare, recorded as such),
    "no relaunches field in arm.json" (no crash line either), or "disagrees: ..." (the caller marks the arm incomplete). A cause is the rest of its line only (a cause that spans lines keeps its first)."""
    arm_dir = Path(arm_dir)
    rows, crashes, log = [], 0, arm_dir / "run.log"
    if log.is_file():
        for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
            if m := CRASH_LINE.search(ln):
                rows.append({"group": int(m[1]), "episode": int(m[2]), "attempt": int(m[3]), "cause": m[4][:300]})
                crashes += 1
            elif m := GAVE_UP_LINE.search(ln):
                rows.append({"group": int(m[1]), "episode": int(m[2]), "attempt": None, "cause": "gave up after 3 attempts"})
    aj = arm_dir / "arm.json"
    rel = None
    if aj.is_file():
        try:
            rel = json.loads(aj.read_text(encoding="utf-8")).get("relaunches")
        except ValueError:
            rel = "unreadable"
    if not aj.is_file():
        check = "no arm.json" if not crashes else f"disagrees: {crashes} crash lines in run.log, no arm.json"
    elif rel is None and not crashes:
        check = "no relaunches field in arm.json"
    elif not isinstance(rel, int) or isinstance(rel, bool):
        check = f"disagrees: arm.json relaunches is {rel!r}, run.log has {crashes} crash lines"
    else:
        check = "agrees" if rel == crashes else f"disagrees: arm.json relaunches {rel}, run.log has {crashes} crash lines"
    return {"retries": rows, "count": crashes, "relaunches": rel, "check": check}
