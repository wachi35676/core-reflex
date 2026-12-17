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

GAMES["xonotic"] = {
    # Xonotic lane (2026-11-26): the adapter keeps USERDIR, PORT_BLOCK, GAME_UDP_PORT and XVFB_DISPLAY as module constants (the Open Quartz shape), so the lane sets all four.
    # TCP 45040..45057 for the hook (find_free_port takes [lo, hi)), UDP 45059, Xvfb display 401, scratch home /tmp/core-xonotic-home. Verified free 2026-11-26 with netstat (Windows),
    # ss -ltnu (WSL) and /tmp/.X11-unix (only X0): no other worktree games.py, ledger or isolation block uses 45040 and up (the restart proof holds 45000..45039, Red Eclipse 44980..44999).
    # Deathmatch: bots respawn, and the agent respawns on a fresh fire press (arms press fire on alternate dead steps), so it is not one life and restart is OFF.
    "dev": tuple(range(470800, 470820)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\xonotic"),
    "lane": {"USERDIR": "/tmp/core-xonotic-home", "PORT_BLOCK": (45040, 45058), "GAME_UDP_PORT": 45059, "XVFB_DISPLAY": 401},
    "watch_lane": None, "blind": False, "test_block": tuple(range(470820, 470826)),
    # wording in the style of oq_trial.trialwait.DUST_NOTE, printed beside every Xonotic run. Measured in development: 9 to 13 of 400 to 700 own hit events (1.4 to 2.9 percent) had a null target id
    "disclosure": "Visible hits on Xonotic use the H446 item 3 fallback for the 1 to 3 percent of own hit events that carry no target id (counted visible when an enemy was perceivable before the step).",
}

GAMES["cube"] = {
    # Original Cube (2005, slug cube, NOT Cube 2 Sauerbraten) lane, 2026-11-26. The adapter keeps PORT_BLOCK and XVFB_DISPLAY as module constants (UID R61859, TCP 40300..40319 and display 315 by default),
    # so the lane sets the two. TCP 45060..45079 (find_free_port takes [lo, hi), the hook listens inside WSL and is reached through WSL localhost forwarding), Xvfb display 402. Verified free
    # 2026-11-26 with netstat (Windows), ss -ltnu (WSL) and /tmp/.X11-unix (WSL, only X0): no other worktree games.py, ledger or isolation block uses 45060 and up (Xonotic holds 45040..45059).
    # Opponents are the single player monsters of DMSP. A death restarts the map and the agent comes back on a fresh fire press (arms press fire on alternate dead steps), so restart is OFF (not one life in GAME-ORDER).
    "dev": tuple(range(470900, 470920)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\cube"),
    "lane": {"PORT_BLOCK": (45060, 45080), "XVFB_DISPLAY": 402},
    "watch_lane": None, "blind": False, "test_block": tuple(range(470920, 470926)), "disclosure": None,
}

GAMES["inexor"] = {
    # Inexor (R01045, Cube 2 fork, two programs: inexor-core-server and inexor-core-client) adapter lane (2026-11-26). The shipped adapter keeps PORT_BLOCK and XVFB_DISPLAY as module constants
    # (default TCP 40600..40619 and display 330), so the lane sets the two: TCP 46060..46079 (find_free_port takes [lo, hi), the ENet port is searched in [srv+1, hi-3), the hook listens inside WSL),
    # Xvfb display 453. Ledger lane of ADAPTER-STATUS.md. Opponents are the game's own bots (3 at skill 60). Free for all: the agent respawns through the game's own respawn() (autorespawn 1), so it is not one life and restart is OFF.
    "dev": tuple(range(475300, 475320)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\inexor"),
    "lane": {"PORT_BLOCK": (46060, 46080), "XVFB_DISPLAY": 453},
    "watch_lane": None, "blind": False, "test_block": tuple(range(475320, 475326)), "disclosure": None,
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
    # Xonotic 0.8.6 (DarkPlaces) on the contract 1.4 code of the adapter (c14.py, move_state only), the SHIPPED progs (no progs_dir, no engine, no item_list, no guard list), the clean hooked binary
    # xonotic-ufa-glx hash pinned here and in FREEZE-XONOTIC.json. Same shape as the plan's Open Quartz entry. adapter_fixes stays the bare contract_1_4 (hp_max reads 200 under it, see the config).
    "xonotic": {
        "family": "Quake engine", "block": 470800, "wsl": True,
        "adapter_module": "ufa.adapters.xonotic.adapter",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0},
        "own_log_wsl": None,
        "clean_files": {"wsl": {"/root/ufa-N0317/game/xonotic-ufa-glx": "31a6f708fe89f124ca5a82752e157d2b007ec385c70d6023712ce09ab07539e3"}},
        "refuse_hashes": {
            "e6f5c70b8e0e5f329531ce53ac982eb698a12660a1b45622a900a7bc3bb87a62": "hook only progs.dat (adapter rollout)",
            "e0f8de0b290bbbddde68a3f0d225390849a2e3b8babc0db4bed57626007fa94f": "patched progs.dat (armed set)",
            "9bc6860f3bf6bb312c4f9a1cd3ab67938bc2b8b4ecf2abaf078fb7259cbadf4c": "patched progs.dat (armed set h20)"},
        "refuse_config_keys": ("progs_dir", "engine", "item_list", "ufa_bugs", "bug_obs", "src_root", "layer_inputs"), "progs_sha256_must_be_none": True,
        "source": "ufa/adapters/xonotic (shipped progs, clean hooked binary 31a6f708 in /root/ufa-N0317/game, no bug build)"},
    # Original Cube 2005 (R61859) on the contract 1.4 code of its adapter (c14.py, move_state, objective and outcome), the clean hooked client cube_client_ufa pinned here and in FREEZE-CUBE1.json, nothing armed
    # (no ufa_bugs, no binary choice, no claim_items, no layer_inputs). The three rollout builds on the refusal list are named by hash (connector check R-1g batch 2, section 2).
    "cube": {
        "family": "Cube", "block": 470900, "wsl": True,
        "adapter_module": "ufa.adapters.cube.adapter",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0},
        "own_log_wsl": None,
        "clean_files": {"windows": {r"D:\fps-slr\adapters\work\R61859\cube\bin_unix\cube_client_ufa":
                                    "127734175100028f5657231ba9d95680052dea1b685a99f38830966fcbc41ffe"}},
        "refuse_hashes": {
            "8e31d71d2bb9b42296719c9bd5f56a0df43ad5db761182d5dfcfdf759642e99c": "rollout hook build, guards, nothing armed (R61859 bugs/rollout-2026-11-08/hook)",
            "ec371be5bfcece62e97181139b13edd29a0f24403ee0441054f73713852148f1": "patched build (R61859 bugs/rollout-2026-11-08/patched)",
            "e607553e8ff6c131a087c5efa10566c63f4ee861434cfcac16616c095e6df674": "sabotage build (R61859 bugs/rollout-2026-11-08/sab)"},
        "refuse_config_keys": ("binary", "ufa_bugs", "claim_items", "bug_obs", "src_root", "layer_inputs", "rt", "progs_dir", "engine", "item_list"),
        "source": "ufa/adapters/cube (clean hooked client 12773417 in D:/fps-slr/adapters/work/R61859/cube/bin_unix, no bug build, no items claim)"},
    # Inexor (R01045) on the contract 1.4 code of adapters14.inexor (move_state only, built beside the shipped adapter, which has no c14.py). BOTH programs the launch runs are hash pinned: the clean hooked
    # inexor-core-client and inexor-core-server in the WSL run folder (bin_dir "." resolves to /root/ufa_build/R01045/run; the same bytes sit in D:/fps-slr/adapters/work/R01045/bin). bin_dir is a BUILD SELECTOR
    # (the adapter starts {bin_dir}/inexor-core-server and {bin_dir}/inexor-core-client) and is refused as a config key, with every other selector the shipped adapter reads. The three rollout builds
    # (hook, patched, sab, both programs each, D:/fps-slr/adapters/work/R01045/bugs/rollout-2026-11-08) are refused by hash.
    "inexor": {
        "family": "Cube", "block": 475300, "wsl": True,
        "adapter_module": "adapters14.inexor",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0},
        "own_log_wsl": None,
        "clean_files": {"wsl": {"/root/ufa_build/R01045/run/inexor-core-client":
                                "295c55398259fc7e4c3a2dde2010d14914efea043b4dbe40ae89d680800a28fe",
                                "/root/ufa_build/R01045/run/inexor-core-server":
                                "76215d61957a2104632ffbfbf74882bc474ec4acbfea96585b150e3a87563306"}},
        "refuse_hashes": {
            "3f4caea351dddbb45433f1a5a8f80e65ea752630a739fb867a9ec482cf9ab112": "rollout hook build, client (R01045 bugs/rollout-2026-11-08/hook)",
            "fa1774c0b1da650e0352777fae7fdcfab0c6671777141544266b1b6f197ae5bc": "rollout hook build, server (R01045 bugs/rollout-2026-11-08/hook)",
            "dfee4b1e20655096ab676661a8b4e8c5f83e130d802e742b6259c36c4a11203e": "patched build, client (R01045 bugs/rollout-2026-11-08/patched)",
            "708e68e223d56723d010c0865cfbd831f71df4da2138a2cba7cdd7a637aa5ea9": "patched build, server (R01045 bugs/rollout-2026-11-08/patched)",
            "c9f7749656b635c2cb7beda40a89e93cfba85a645f24d9b903e81bb05654254b": "sabotage build, client (R01045 bugs/rollout-2026-11-08/sab)",
            "523c99e005cfadd573ffcbd258b7d11d7b0ddb4d09d9b25560bfead0352ee372": "sabotage build, server (R01045 bugs/rollout-2026-11-08/sab)"},
        "refuse_config_keys": ("bin_dir", "ufa_bugs", "claim_items", "bug_obs", "src_root", "layer_inputs", "rt", "engine", "binary", "progs_dir", "data_dir",
                               "work_src", "extra_env", "bugs_bits", "item_list"),
        "source": "adapters14.inexor over ufa/adapters/inexor (clean hooked client 295c5539 and server 76215d61 in /root/ufa_build/R01045/run, no bug build, no items claim)"},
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
