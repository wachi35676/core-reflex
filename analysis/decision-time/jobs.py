"""Which recording each agent is replayed on. Rule, fixed before any timing:
  one leg per game: the development leg that holds most of the six agents with at least 6 episodes (final check or reading leg when there is one,
  else the clean leg of the eight agent check); an agent the leg does not hold is taken from its own development leg (coach7_v3, four games).
  The first 6 episodes in the order they were played, all steps. Legs named heldout are never touched; groups are checked against the reserved blocks.
"""
import csv, json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = Path(r"D:\fps-slr\core-mix-2026-12-06")
ARMS = ["coach5l_v3", "coach7_v3", "reflex_v3", "split_v3", "handover_v3", "handover8_v3"]
GAMES = [r["game"] for r in csv.DictReader(open(HERE.parents[1] / "GAME-RANKING-THESIS-2026-12-16.csv"))][:20]
REG = json.load(open(r"D:\wt\core-reflex-runner-f4\REGISTRY-F4.json"))["games"]
LEG = {"nazi_zombies_portable": "arm-final-2026-12-16/nazi_zombies_portable/dev-armed", "last_line": "arm-final-2026-12-16/last_line/dev-armed",
       "xo_beta": "arm-final-2026-12-16/xo_beta/dev-armed", "warsow": "arm-reading3-2026-12-16/warsow/dev-armed"}
C7 = {g: f"{g}/planbugs-2026-12-16/design-c7-RL2" for g in ("librequake", "dead_signal_exclusion_zone", "inexor", "ballpoint_breach")}
DEPS = [r"D:\wt\core-reflex-mix-improve", r"D:\wt\core-reflex\_deps", r"D:\wt\oq-trial"]
PREP = r"D:\wt\r1c-prep"
HEAD = {"nazi_zombies_portable": r"D:\wt\bugs-nazi_zombies_portable-refill", "xo_beta": r"D:\wt\bugs-xo_beta-refill",
        "dungeon_of_quake": r"D:\wt\bugs-dungeon_of_quake"}           # these drivers put the game's bug worktree first (its adapter and ufa)


def pythonpath(g):
    arch = r"D:\wt\core-reflex" if g == "cube_2_sauerbraten" else rf"D:\wt\core-verify-arch\{g}"
    return ";".join(([HEAD[g]] if g in HEAD else []) + [arch] + DEPS + [PREP])


def leg(g):
    if g in LEG:
        return ROOT / LEG[g]
    c = [p for p in ROOT.glob(f"{g}/*8arms*/clean-*") if p.is_dir()]
    assert len(c) == 1, (g, c)
    return c[0]


def check_seed(g, group):
    o = group - REG[g]["base"]
    bad = 70 <= o <= 99 or 30070 <= o <= 30099 or 60070 <= o <= 60099 or o < 30000
    if bad:
        raise SystemExit(f"refused: {g} group {group} (offset {o}) is not a development group")
    return o


def episodes(d, arm, n=6):
    out = []
    for ln in open(Path(d) / "episodes.jsonl", encoding="utf-8"):
        r = json.loads(ln)                          # order of play; only these fields are read
        m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)\.", r["stream"])
        out.append((int(m[1]), int(m[2]), int(m[3])))
    return out[:n]


def make(g, arm, n=6):
    """The job of one agent on one game, or None when no recording of at least 6 episodes exists."""
    d = leg(g) / arm
    if not d.is_dir() and arm == "coach7_v3" and g in C7:
        d = ROOT / C7[g] / arm
    if not d.is_dir():
        return None
    assert "heldout" not in str(d).lower()
    aj = json.loads((d / "arm.json").read_text(encoding="utf-8"))
    e = episodes(d, arm, n)
    assert len(e) == n and len(aj["launches"]) == 1 and not aj.get("relaunches") and all(x[2] == 0 for x in e), (g, arm, e)
    for x in e:
        check_seed(g, x[0])
    return {"game": g, "arm": arm, "dir": str(d), "eps": e, "launch_seed": aj["launch_seed"], "own": True}


if __name__ == "__main__":
    for g in GAMES:
        print(g, leg(g).relative_to(ROOT), {a: bool(make(g, a)) for a in ARMS})
