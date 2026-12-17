"""Per game run settings of the CORE reflex v3 beyond Open Quartz: seed blocks, lanes, blind wall, disclosures.

Open Quartz keeps exactly the settings run.py had before (default game). Cube 2 and Dust Corridor lanes are our own: no
overlap with the oq-trial lanes (44600..44779) or the core Open Quartz lanes (44800..44859, 44840..44859 watch).
Verified free 2026-11-26 with netstat (Windows), ss -ltnu and /tmp/.X11-unix (WSL, read only: only X0 exists).
"""
from __future__ import annotations

from pathlib import Path

OQ_DEFAULT_LANE = {"USERDIR": "/tmp/core-reflex-home", "PORT_BLOCK": (44800, 44818), "GAME_UDP_PORT": 44819,
                   "XVFB_DISPLAY": 395}

# PORT_BLOCK is [lo, hi), as ufa.base.find_free_port takes it: a block 44880..44899 is the pair (44880, 44900).
GAMES: dict[str, dict] = {
    "open_quartz": {
        "dev": tuple(range(388130, 388136)), "launch_seed": 3881309, "root": Path(r"D:\fps-slr\core-reflex-2026-11-25"),
        "lane": OQ_DEFAULT_LANE, "watch_lane": None, "blind": False, "test_block": (), "disclosure": None,
    },
    "dust_corridor": {
        "dev": tuple(range(470400, 470420)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\dust_corridor"),
        "lane": {"PORT_BLOCK": (44880, 44900)}, "watch_lane": None, "blind": False,
        "test_block": tuple(range(470420, 470426)),
        # wording of oq_trial.trialwait.DUST_NOTE, printed beside every Dust Corridor summary and run
        "disclosure": "Visible hits on Dust Corridor use the H446 item 3 fallback, because its hits carry no target id.",
    },
    "cube_2_sauerbraten": {
        "dev": tuple(range(470300, 470320)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-cube2-BLIND\run"),
        "lane": {"PORT_BLOCK": (44900, 44920), "XVFB_DISPLAY": 397},
        "watch_lane": {"PORT_BLOCK": (44920, 44940), "XVFB_DISPLAY": 0}, "blind": True,
        "test_block": tuple(range(470320, 470326)), "disclosure": None,
    },
}
GAMES["world_of_padman"] = {
    # WoP lane (2026-11-26): the adapter keeps its ports in PORT_LO/PORT_HI (TCP control port, then a UDP game port inside the block), not PORT_BLOCK.
    # 44940..44959 verified free with netstat 2026-11-26 (no other worktree's games.py uses it). The Xvfb display of the adapter is only for its screenshot.
    "dev": tuple(range(470600, 470620)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\world_of_padman"),
    "lane": {"PORT_LO": 44940, "PORT_HI": 44960}, "watch_lane": {"PORT_LO": 44960, "PORT_HI": 44980}, "blind": False,
    "test_block": tuple(range(470620, 470626)), "disclosure": None,
}

GAMES["red_eclipse"] = {
    # Red Eclipse lane (2026-11-26): the adapter takes PORT_BLOCK and XVFB_DISPLAY from its module constants (isolation.apply sets them), so the lane is
    # one block (44980, 45000) and its own Xvfb display 399. 44980..44999 verified free with netstat 2026-11-26 (no other worktree games.py or ledger uses it;
    # the restart proof holds 45000..45039). Deathmatch: bots respawn and so does the agent after about 37 dead steps, so it is not one life and restart is OFF.
    "dev": tuple(range(470700, 470720)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\red_eclipse"),
    "lane": {"PORT_BLOCK": (44980, 45000), "XVFB_DISPLAY": 399}, "watch_lane": None, "blind": False,
    "test_block": tuple(range(470720, 470726)), "disclosure": None,
}

# Plan entries (ufa.r1f.plan_f.GAMES shape) for games the R-1f plan never listed. plan_f is outside this repo and is never edited:
# run.py registers the entry at run time. layer_inputs stays absent from the launch config (World of Padman is held out of that fix).
PLAN_ENTRIES: dict[str, dict] = {
    "world_of_padman": {
        "family": "ioquake3", "block": 470600, "wsl": True,
        "adapter_module": "ufa.adapters.world_of_padman.adapter",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0},
        "own_log_wsl": None, "clean_files": {}, "refuse_hashes": {},
        "refuse_config_keys": ("bug_obs", "ufa_bugs", "src_root", "layer_inputs", "rt", "home"),
        "source": "ufa/adapters/world_of_padman (shipped hook runtime /root/ufa-R61940/rt, no bug build)"},
    # Red Eclipse 2.0.0 on the contract 1.4 (c14) build tree, never the shared work tree (c14.check_launch refuses that). Every launch gets a fresh home_dir
    # under the arm folder (per_launch_home). The c14 binary is hash pinned here and in FREEZE-RED_ECLIPSE.json. No bug guard list, no layer_inputs.
    "red_eclipse": {
        "family": "Cube", "block": 470700, "wsl": True,
        "adapter_module": "ufa.adapters.red_eclipse.adapter",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0, "game_dir": "/mnt/d/wt/c14-build/red_eclipse/c14/game"},
        "own_log_wsl": None, "per_launch_home": True,
        "clean_files": {"wsl": {"/mnt/d/wt/c14-build/red_eclipse/c14/game/bin/redeclipse_ufa":
                                "f96375cafad1432c2814826f62b14830978204a7109f7592b8e46d42d086155d"}},
        "refuse_hashes": {
            "af6bab43c7d2def06b232261f246b24468f7c73d6bd0728bf014f0393b643b5b": "control build (runs no c14 hook)",
            "99a57f3e5030780f11a1099cb1072ef50ebdbf6b392466bc57d63d02c0bce2c3": "shared default build (older hook)"},
        "refuse_config_keys": ("bug_obs", "ufa_bugs", "src_root", "layer_inputs", "rt"),
        "source": "ufa/adapters/red_eclipse (c14 build /mnt/d/wt/c14-build/red_eclipse/c14/game, no bug build)"},
}


def register_plan(game: str) -> None:
    """Make plan_f.GAMES know ``game`` (a no op for the games it already lists)."""
    if game in PLAN_ENTRIES:
        from ufa.r1f import plan_f as P
        P.GAMES.setdefault(game, PLAN_ENTRIES[game])


BLIND_ROOTS = (Path(r"D:\fps-slr\core-cube2-BLIND"), Path(r"D:\wt\core-reflex\blind"), Path(r"D:\wt\core-reflex-cube\blind"))
SEED_BASE = {"cube_2_sauerbraten": 470300, "dust_corridor": 470400}


def is_blind_root(root: str | Path) -> bool:
    r = Path(root).resolve()
    return any(b.resolve() == r or b.resolve() in r.parents for b in BLIND_ROOTS)


def default_launch_seed(game: str, groups) -> int:
    g = GAMES[game]
    return g["launch_seed"] if g["launch_seed"] is not None else 10 * int(groups[0]) + 9
