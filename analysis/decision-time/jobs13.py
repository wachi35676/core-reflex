"""Addendum of 2026-12-16 evening: the same job rule as jobs.py, for 13 more games.   python jobs13.py
Leg rule unchanged: the final check or reading leg when the game has one (assaultcube, red_eclipse: arm-final; et_legacy, blue_nebula: arm-reading3),
else the clean leg of the eight agent check. et_legacy's clean leg has a cut copy (clean-E8.cut-215217); it is not used because the reading leg is.
Seeds are checked by jobs.check_seed, which refuses offsets 70..99, 30070..30099, 60070..60099 and below 30000 (so B+60070..B+60093 are never read).
"""
import jobs as J
from jobs import ROOT, make, check_seed, pythonpath   # noqa: F401
ARMS = ["coach5l_v3", "reflex_v3", "split_v3"]
GAMES = ["cube", "alien_arena", "xonotic", "openarena", "rexuiz_nexuiz_classic", "assaultcube", "red_eclipse", "blue_nebula",
         "vortex_arena", "et_legacy", "unvanquished", "theasis", "irr_chung"]
J.LEG.update({"assaultcube": "arm-final-2026-12-16/assaultcube/dev-armed", "red_eclipse": "arm-final-2026-12-16/red_eclipse/dev-armed",
              "et_legacy": "arm-reading3-2026-12-16/et_legacy/dev-armed", "blue_nebula": "arm-reading3-2026-12-16/blue_nebula/dev-armed"})
CONTROL = ["nazi_zombies_portable", "warsow"]          # two of the earlier 20, rerun under the addendum's conditions

if __name__ == "__main__":
    for g in GAMES + CONTROL:
        print(g, J.leg(g).relative_to(ROOT), {a: bool(make(g, a)) for a in ARMS})
