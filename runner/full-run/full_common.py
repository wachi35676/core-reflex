r"""Shared parts of the full run tools (helper H11, 2026-12-16). Reads the runner tree, never writes to it.

Every value of a registration file is computed here from REGISTRY-F4.json, REGISTRY-F4.pins.json and common_f4.code_sha() of the runner
tree this folder sits in (or RUNNER_TREE). The order of play and the seed columns are cross-checked against the table of section 2.1 of the
registration document, and the game set against checks/FINAL-33-2026-12-16.json."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE = Path(os.environ.get("RUNNER_TREE", str(HERE.parent))).resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(TREE / "runner_f4"))
import common_f4 as C                                                     # noqa: E402

RUN_F4 = TREE / "runner_f4" / "run_f4.py"
FINAL33 = Path(os.environ.get("FULL_RUN_FINAL33", str(TREE / "checks" / "FINAL-33-2026-12-16.json")))   # a renewed manifest is named here, never edited in place
REGDOC = Path(r"D:\wt\core-reflex\REGISTRATION-FULL-RUNS-2026-12-17.md")
LEDGER = Path(r"D:\wt\core-reflex\SEED-LEDGER-CORE.md")
ANALYSIS = Path(r"D:\wt\core-reflex\analysis\full-runs-2026-12-17\analyse_full_runs.py")
POOL = Path(r"D:\wt\core-reflex\pool-status")
REGS = HERE / "registrations"
CHECK_JSON = HERE / "CHECK-ONLY.json"
STATE = HERE / "state"

FILL = "FILL AT FREEZE"                                                   # a DRAFT field that freeze_registrations.py fills
K, STEPS = 3, 1000
LEGS = {"armed": 10, "disarmed": 3}                                       # mode -> number of groups (registration 4.2, 4.3, C2)

# order of play (registration 2.1, D245o; coordinator message to H11, 2026-12-16): block A, then B, then C
BLOCK_A = ["nazi_zombies_portable", "world_of_padman", "last_line", "survive_the_night", "dungeon_of_quake", "openfire", "xo_beta",
           "librequake", "chaosesque_anthology", "cube_2_sauerbraten", "nquake", "audioquake", "ashworth_station", "warsow", "astra_floor",
           "dead_signal_exclusion_zone", "inexor", "ballpoint_breach", "sandstorm_cla_go", "nexuiz"]
BLOCK_B = ["cube", "alien_arena", "xonotic", "openarena", "rexuiz_nexuiz_classic", "assaultcube", "red_eclipse", "blue_nebula"]
BLOCK_C = ["vortex_arena", "et_legacy", "unvanquished", "theasis", "irr_chung"]
ORDER = BLOCK_A + BLOCK_B + BLOCK_C
BLOCK = {**{g: "A" for g in BLOCK_A}, **{g: "B" for g in BLOCK_B}, **{g: "C" for g in BLOCK_C}}

# one instance engines (coordinator 2026-12-16 18:15): never two jobs of one of them at once on the PC
ENGINE = {"librequake": "ironwail", "nquake": "mvdsv", "audioquake": "zquake", "et_legacy": "etlded"}
NEVER_WITH = {"ballpoint_breach": "phantom_overload"}                    # phantom_overload is not a study game and is never scheduled


class Stop(SystemExit):
    pass


def stop(why: str):
    raise Stop(f"refused, full-run: {why}")


def sha_file(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def regdoc_table() -> dict:
    """Section 2.1 of the registration document: game -> no, block, B, armed groups, clean groups, launch seed, coach7 column."""
    if not REGDOC.is_file():
        stop(f"registration document {REGDOC} missing")
    pat = re.compile(r"^\|\s*(\d+)\s*\|\s*([ABC])\s*\|\s*([a-z0-9_]+)\s*\|[^|]*\|\s*(\d+)\s*\|\s*(\d+) to (\d+)\s*\|\s*(\d+) to (\d+)\s*\|\s*(\d+)\s*\|\s*(yes|no)\s*\|\s*$")
    out = {}
    for ln in REGDOC.read_text(encoding="utf-8").splitlines():
        m = pat.match(ln)
        if m:
            out[m[3]] = {"no": int(m[1]), "block": m[2], "base": int(m[4]), "armed": (int(m[5]), int(m[6])), "clean": (int(m[7]), int(m[8])),
                         "launch": int(m[9]), "coach7": m[10] == "yes"}
    return out


def load() -> tuple[dict, dict, dict]:
    """Registry and pins through the runner's own check, plus FINAL-33, all cross-checked. Refuses on any difference."""
    reg, pins = C.load_registry()
    f33 = json.loads(FINAL33.read_text(encoding="utf-8"))
    if C.sha(C.REGISTRY) != f33["registry_sha256"] or sha_file(C.PINS) != f33["pins_sha256"]:
        stop(f"registry {C.sha(C.REGISTRY)[:12]} or pins {sha_file(C.PINS)[:12]} differ from FINAL-33 "
             f"({f33['registry_sha256'][:12]}, {f33['pins_sha256'][:12]}); FINAL-33 must be renewed before the registrations")
    games = set(f33["games"])
    if games != set(ORDER) or len(ORDER) != 33:
        stop(f"FINAL-33 games and the order of play differ: {sorted(games ^ set(ORDER))}")
    for g in ORDER:
        if f33["games"][g]["row_sha256"] != pins["rows"][g]:
            stop(f"{g}: FINAL-33 row hash differs from the pin")
    tab = regdoc_table()
    if sorted(tab, key=lambda g: tab[g]["no"]) != ORDER:
        stop("the table of registration section 2.1 does not list the 33 games in the order of play")
    for g in ORDER:
        t, b = tab[g], reg["games"][g]["base"]
        want = {"block": BLOCK[g], "base": b, "armed": (b + 60070, b + 60079), "clean": (b + 60070, b + 60072), "launch": 10 * (b + 60070) + 9,
                "coach7": bool(reg["games"][g]["coach7"]["carry"])}
        bad = {k: (t[k], v) for k, v in want.items() if t[k] != v}
        if bad:
            stop(f"{g}: registration table 2.1 and registry disagree: {bad}")
    return reg, pins, f33


def arms(row: dict) -> list[str]:
    return [a for a in C.ARMS if a != "coach7_v3" or row["coach7"]["carry"]]


def groups(base: int, mode: str) -> list[int]:
    return list(range(base + 60070, base + 60070 + LEGS[mode]))


def launch(base: int) -> int:
    return 10 * (base + 60070) + 9


OUT = C.OUT                                                               # the runner's output root (tests point it elsewhere)


def root(game: str, mode: str) -> Path:
    return OUT / "full" / game / mode


def stop_file(game: str) -> Path:
    return OUT / "standing-stop" / f"{game}.json"


def reg_path(game: str, mode: str) -> Path:
    return REGS / f"{game}-{mode}.json"


def technical(reg: dict, pins: dict, game: str, mode: str) -> dict:
    """Every REG_KEYS value except status, registration and ledger, computed now."""
    row = reg["games"][game]
    b = row["base"]
    return {"game": game, "mode": mode, "arms": arms(row), "groups": groups(b, mode), "k": K, "steps": STEPS, "launch_seed": launch(b),
            "row_sha256": pins["rows"][game], "arm_files_sha256": pins["arm_files"], "listed_sha256": pins["listed_sha256"],
            "runner_sha256": C.code_sha()}


def tech_of(r: dict) -> dict:
    return {k: v for k, v in r.items() if k not in ("status", "registration", "ledger")}


def draft(reg: dict, pins: dict, game: str, mode: str) -> dict:
    d = technical(reg, pins, game, mode)
    d["registration"] = (f"{REGDOC} at commit {FILL}, section 5.5; {game}, {mode} leg, groups {d['groups'][0]} to {d['groups'][-1]}, "
                         f"launch seed {d['launch_seed']}")
    d["ledger"] = f"{LEDGER.name}, use record {FILL} (the heading of the FULL RUNS use record appended before the first group)"
    d["status"] = "DRAFT"
    assert set(d) == C.REG_KEYS, sorted(set(d) ^ C.REG_KEYS)
    return d


def run_f4_args(r: dict, regfile) -> list[str]:
    return [C.PY, "-B", str(RUN_F4), "--game", r["game"], "--mode", r["mode"], "--arms", ",".join(r["arms"]),
            "--groups", ",".join(str(g) for g in r["groups"]), "--k", str(r["k"]), "--steps", str(r["steps"]),
            "--launch-seed", str(r["launch_seed"]), "--root", str(root(r["game"], r["mode"])), "--registration", str(regfile)]


def child_env() -> dict:
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    env["RUNNER_TREE"] = str(TREE)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def analysis_guards(r: dict, base: int, row: dict | None = None) -> list[str]:
    """The guards the analysis applies to a final unit (groups, launch seed, k, steps, mode, path), with its own functions."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("analyse_full_runs_guard", ANALYSIS)
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    leg = "armed" if r["mode"] == "armed" else "clean"
    unit = {"game": r["game"], "groups": r["groups"], "launch": r["launch_seed"], "k": r["k"], "steps": r["steps"], "mode": r["mode"]}
    errs = []
    for name, fn in (("guard_unit", lambda: A.guard_unit(unit, r["game"], base, "final", leg)),
                     ("guard_path", lambda: A.guard_path(str(root(r["game"], r["mode"])), base, "final"))):
        try:
            fn()
        except SystemExit as e:
            errs.append(f"{name}: {e}")
    if row is not None and A.canon(row) != r["row_sha256"]:              # the analysis's own row hash against the file's row_sha256
        errs.append(f"analysis canon(row) {A.canon(row)[:12]} differs from row_sha256 {r['row_sha256'][:12]}")
    want_mode = "armed" if leg == "armed" else "disarmed"                # C2: the clean leg is played in mode disarmed
    if r["mode"] != want_mode:
        errs.append(f"mode {r['mode']!r}, the analysis wants {want_mode!r}")
    return errs
