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

GAMES["nquake"] = {
    # nQuake (R63090, QuakeWorld deathmatch: mvdsv and KTX built from upstream source, shipped aerowalk map and frogbot waypoints, 3 skill 5 frogbots, free for all). Lockstep inside the server (10 frames of 1/75 s per step), Linux processes in WSL, no display.
    # The shipped adapter keeps its hook port in self.port (PORT_BASE 40800) and writes one shared server.cfg, so adapters14.nquake takes the first port of the lane's PORT_BLOCK (the hook, mvdsv UDP on port + 1) and a private checked copy of the clean data
    # directory per port. Lane TCP 45720..45739 (PORTS-LEDGER-CORE.md). Deathmatch with respawns: the agent respawns on a fresh fire or jump press, so it is not one life and restart is OFF.
    "dev": tuple(range(474400, 474420)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\nquake"),
    "lane": {"PORT_BLOCK": (45720, 45740)}, "watch_lane": None, "blind": False,
    "test_block": tuple(range(474420, 474426)), "disclosure": None,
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
    # nQuake (R63090) on the contract 1.4 code of its adapter (c14.py: move_state only) through adapters14.nquake (lane port and a private checked data copy, no observation change), the clean hooked game module
    # qw/qwprogs.so and server mvdsv of the working copy /root/ufa-R63090/data, hash pinned here. The six bug builds of the 2026-11-08 rollout and the 2026-11-10 H20 round (hook only, patched, sabotage) are refused by their game module hash.
    "nquake": {
        "family": "Quake engine", "block": 474400, "wsl": True,
        "adapter_module": "adapters14.nquake",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0},
        "own_log_wsl": None,
        "clean_files": {"wsl": {
            "/root/ufa-R63090/data/qw/qwprogs.so": "2509572111909e890cdc57d03bea5d41ff08e4dd70b1e19e91f7129e8151b16a",
            "/root/ufa-R63090/data/mvdsv": "8e77bcecf9a8ffc49afc5ed998ba39191d882c2c3f4bed8b8265afb6558dcb5f",
        }},
        "refuse_hashes": {
            "9bf1a51bf6bdba23be56a037181e7c2f8cac3c290fd91872ee07765aa12a05fc": "H20 patched module (R63090 bugs h20-1110-h20patched)",
            "9a31181cccc59517460078ad4b431c00072b650460b0051754d7495b608c29c0": "H20 hook module with item list (R63090 bugs h20-1110-h20hook)",
            "bca802e02838b16a10f8d8a19acf8025144dc16113a322a7a3b760a9af7d1341": "rollout patched module (R63090 bugs rollout1108-patched)",
            "898c2ba5c72db00f47348aa911804e5e03c09a7fc41b64fad9d178a9253ea40d": "rollout hook only module (R63090 bugs rollout1108-hook)",
            "14297a79d6a71ddad4953f6e25de9d233b7c35b301a297f8ad5e0b1427f9d39a": "rollout sabotage module (R63090 bugs rollout1108-sabotage)",
            "0004333af0ec9644e38643ad36e1b51a3002d482a64d958635c66f80a0298412": "H20 sabotage module (R63090 bugs h20-1110-h20sabotage)"},
        "refuse_config_keys": ("data_root", "ufa_bugs", "bug_obs", "src_root", "layer_inputs", "rt", "progs_dir", "engine", "item_list", "binary", "claim_items"),
        "source": "ufa/adapters/nquake (clean hooked KTX module 25095721 and mvdsv 8e77bcec in /root/ufa-R63090/data, no bug build, no item list)"},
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
