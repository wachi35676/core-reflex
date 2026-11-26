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

GAMES["vortex_arena"] = {
    # Vortex Arena lane (2026-11-26). The adapter keeps PORT_BLOCK as a module constant (default TCP 41380..41399, a Windows game, no Xvfb), so the lane sets it: 46240..46259 (find_free_port takes [lo, hi):
    # one hook port and one ENet game port are taken inside the block). Ledger lane of ADAPTER-STATUS.md. Opponents are the 4 shipped HavocBots of the game's own deathmatch on stormkeep. The agent respawns
    # through the game's own deathmatch rule, so it is not one life and restart is OFF. Replay is known not deterministic (replay.json).
    "dev": tuple(range(476200, 476220)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\vortex_arena"),
    "lane": {"PORT_BLOCK": (46240, 46260)},
    "watch_lane": None, "blind": False, "test_block": tuple(range(476220, 476226)), "disclosure": None,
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
    # Vortex Arena 0.1.1-alpha (R15601, Godot 4.6 .NET, Windows host) on the contract 1.4 code of adapters14.vortex_arena (move_state.on_ground only, built beside the shipped adapter, which has no c14.py).
    # The clean working copy D:\fps-slr\adapters\work\R15601\game is pinned: the exe and the six rebuilt VortexArena*.dll the adapter loads at launch (hook plus two insertions, no bug build). hook/apply.py
    # (the only writer of those DLLs) runs from launch() only when the exe or build/VortexArena.csproj is missing; the smoke re-hashed them after a launch (ADAPTER-NOTES-VORTEX_ARENA.md). The four
    # rollout builds (hook, hook_ref, patched, sabotage) are refused by the hash of each of their six DLLs. Every bug or build selector the shipped adapter reads is refused as a config key.
    "vortex_arena": {
        "family": "Godot", "block": 476200, "wsl": False,
        "adapter_module": "adapters14.vortex_arena",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0},
        "own_log_wsl": None,
        "clean_files": {"windows": {
            r"D:\fps-slr\adapters\work\R15601\game\VortexArena.exe": "cb9b034091be3594e8ebc33cf67ceaefecb7111f59deec88e185c4a36ac03c2b",
            r"D:\fps-slr\adapters\work\R15601\game\data_VortexArena_windows_x86_64\VortexArena.dll": "f3dba407a7d700594f05d18f82991d5d05625a0c27bdf006643ba190456bdbda",
            r"D:\fps-slr\adapters\work\R15601\game\data_VortexArena_windows_x86_64\VortexArena.Common.dll": "63323f34ada06a002792dd1ee59f4e1441a7d98c6dadfaecb2c1845488a2f91f",
            r"D:\fps-slr\adapters\work\R15601\game\data_VortexArena_windows_x86_64\VortexArena.Engine.dll": "db55e6b8e1c47b3037fe3059a0491dfdda62b3be2506ba38bcf7b2b73948fcea",
            r"D:\fps-slr\adapters\work\R15601\game\data_VortexArena_windows_x86_64\VortexArena.Formats.dll": "f560882c0076011566589de12137b0990fa09c201a2527c5442c9fde0b0316ad",
            r"D:\fps-slr\adapters\work\R15601\game\data_VortexArena_windows_x86_64\VortexArena.Net.dll": "746f5a2be766da1e7f7d583fdbc52d5a0b98b0c8dd7e81fa2bc44d429b784023",
            r"D:\fps-slr\adapters\work\R15601\game\data_VortexArena_windows_x86_64\VortexArena.Server.dll": "00cac7220391285585278d025d0c36dbce96d7730a0d97e0ab96f333a3549288"}},
        "refuse_hashes": {
            "254becccde2a4a38bfa8bf0f3dbd923647d891ffe8ca8d2757a3c4e79f6f56e8": "rollout hook build VortexArena.dll (R15601 bugs/rollout-2026-11-08)",
            "687ceec632dc4827f50e643ac2577720336b193586174b42808ae2f1b75c1fbd": "rollout hook build VortexArena.Common.dll (R15601 bugs/rollout-2026-11-08)",
            "80fdbe9b29b985e304c1437fc7993d2af7facbc0117e69a740cc22092f31ecdc": "rollout hook build VortexArena.Engine.dll (R15601 bugs/rollout-2026-11-08)",
            "fb63ef93ae770ec4acc65ac9a8254486918a5f25a87aa22521e3f576c8512ab9": "rollout hook build VortexArena.Formats.dll (R15601 bugs/rollout-2026-11-08)",
            "9f90211757a03241a1d77c05a0634f22ea982ea611f32ab16a972f84703e5eb5": "rollout hook build VortexArena.Net.dll (R15601 bugs/rollout-2026-11-08)",
            "12427129180eb80a426b697819ae72c75f1d3ec20bc56154ddc39831c113e929": "rollout hook build VortexArena.Server.dll (R15601 bugs/rollout-2026-11-08)",
            "7e415d636e2d7905eda7d0c9681d5f01ae9beca5d2797765cba458e6d40366d9": "rollout hook_ref build VortexArena.dll (R15601 bugs/rollout-2026-11-08)",
            "c45d022b134aa683d91870ecbcb6bd7ecdceb7f56dca59a1021e2aa3c52ea7e0": "rollout hook_ref build VortexArena.Common.dll (R15601 bugs/rollout-2026-11-08)",
            "8d84025ab85dcf871e7fe4f3790b41cdbe7e35dee68da28247eca5278670379b": "rollout hook_ref build VortexArena.Engine.dll (R15601 bugs/rollout-2026-11-08)",
            "e64c6521d29d1e30d8c84056b4e7e2721b2e80d5894486f10f931b12c4b03659": "rollout hook_ref build VortexArena.Formats.dll (R15601 bugs/rollout-2026-11-08)",
            "dc9e8a137921c7d895bc04533e40cc79dbaf5703e90ebdb3cb43f9fd8529ebfc": "rollout hook_ref build VortexArena.Net.dll (R15601 bugs/rollout-2026-11-08)",
            "0ae9187d23e8cafa5b82650551fe282010685c50175dc08cce104bfa03a0385c": "rollout hook_ref build VortexArena.Server.dll (R15601 bugs/rollout-2026-11-08)",
            "1c2d910c6ba2fd929482e57b7a930b09970fbea9ec6896655b6ea65b3271029d": "rollout patched build VortexArena.dll (R15601 bugs/rollout-2026-11-08)",
            "09d4d8bd388d95fb21afa8063475c09d5b515fce3e09ec01f94cbe378607e5b5": "rollout patched build VortexArena.Common.dll (R15601 bugs/rollout-2026-11-08)",
            "fc43e40424a909eb78f31125b4ea3b27dbf2c3e6068c5e385de691806c5878a0": "rollout patched build VortexArena.Engine.dll (R15601 bugs/rollout-2026-11-08)",
            "a5d40f4a2b5540e384d3bb67ee767ba57ea7287a340791f0f8fbdee57b8630b0": "rollout patched build VortexArena.Formats.dll (R15601 bugs/rollout-2026-11-08)",
            "149d33e84afdb902e483907ba1266e890f2faed21da2c244ac38bfec411c6e43": "rollout patched build VortexArena.Net.dll (R15601 bugs/rollout-2026-11-08)",
            "027fcc40bccd779d444e6b82b4c2bc38be3328f47a27448b95a3b0a0fd6368a8": "rollout patched build VortexArena.Server.dll (R15601 bugs/rollout-2026-11-08)",
            "87cc80fe049838dda7375a803df682e9c7288fc68dd57c5c82df73d9471f3056": "rollout sabotage build VortexArena.dll (R15601 bugs/rollout-2026-11-08)",
            "eeb06917a65dc9ebcb43d1a37ba1524dff3624819c39eb3a825af037e1e0f908": "rollout sabotage build VortexArena.Common.dll (R15601 bugs/rollout-2026-11-08)",
            "fe182fbceecdf97680eb4fef5616361b8a19a1248c5bd9088dd0f72558b7a7e6": "rollout sabotage build VortexArena.Engine.dll (R15601 bugs/rollout-2026-11-08)",
            "9529bcc55a916500de68036e6e6bf9c1db80eb2861729e06226c9fda7f94171d": "rollout sabotage build VortexArena.Formats.dll (R15601 bugs/rollout-2026-11-08)",
            "e72ab402f9af43cb46cc4e564af15e382334fb730be399c1a884dd24a06bf7f8": "rollout sabotage build VortexArena.Net.dll (R15601 bugs/rollout-2026-11-08)",
            "79b1638a77212ebd196569e4287e49a9aea7b7549dd8ca913413ad54112cc4a3": "rollout sabotage build VortexArena.Server.dll (R15601 bugs/rollout-2026-11-08)",
        },
        "refuse_config_keys": ("game_dir", "ufa_bugs", "bugs_obs", "extra_args", "zero_view_at_mark", "bug_obs", "claim_items", "src_root", "layer_inputs", "rt", "binary", "progs_dir", "engine", "item_list"),
        "source": "adapters14.vortex_arena over ufa/adapters/vortex_arena (clean working copy exe cb9b0340 and six DLLs in D:/fps-slr/adapters/work/R15601/game, no bug build, no items claim)"},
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
