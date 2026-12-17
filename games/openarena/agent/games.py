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

GAMES["openarena"] = {
    # OpenArena 0.8.8 (N0026, ioquake3 engine, native qagame hook) lane (2026-11-26). The adapter keeps its ports in PORT_LO/PORT_HI (TCP control port, then a UDP game port inside the block, find_free_port takes [lo, hi))
    # and XVFB_DISPLAY (screenshot only) as module constants, so the lane sets those three: 46120..46139 (the last port is the UDP game port) and display 456. Ledger lane of ADAPTER-STATUS.md.
    # Deathmatch: bots respawn and so does the agent (a dead agent presses attack, about 1.7 s after death), so it is not one life and restart is OFF.
    "dev": tuple(range(475600, 475620)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\openarena"),
    "lane": {"PORT_LO": 46120, "PORT_HI": 46140, "XVFB_DISPLAY": 456},
    "watch_lane": None, "blind": False, "test_block": tuple(range(475620, 475626)), "disclosure": None,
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
    # OpenArena 0.8.8 (N0026) on the contract 1.4 code of adapters14.openarena (move_state only, built beside the shipped adapter, which has no c14.py). The clean hooked runtime /root/ufa-N0026/rt (WSL) is hash pinned:
    # the server engine oa_ded.x86_64, the contract 1.3 hook module baseoa/qagamex86_64.so (no bug guard code in it, rebuilt 2026-11-06 19:00) and the nine pk3 data files the engine loads. Every build selector the shipped
    # adapter reads (rt, home, ufa_bugs) and the other bug and build keys are refused as config keys, and the bug work's builds and the superseded pre 1.3 hook module are refused by hash.
    "openarena": {
        "family": "ioquake3", "block": 475600, "wsl": True,
        "adapter_module": "adapters14.openarena",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0},
        "own_log_wsl": None,
        "clean_files": {"wsl": {
            "/root/ufa-N0026/rt/oa_ded.x86_64": "a2c573fb51e8ed88046a75d63b43ff25d6854474955c62d1722e0018251510b7",
            "/root/ufa-N0026/rt/baseoa/qagamex86_64.so": "3adddff5b36a8370c5081ea7244e317eb20288bab5de7cd5a6cbbee48442ccb5",
            "/root/ufa-N0026/rt/baseoa/pak0.pk3": "5bf50ed038fe8098f32e2e9bec7184a763ae2030c8feccef1e8448f6bd7d027f",
            "/root/ufa-N0026/rt/baseoa/pak1-maps.pk3": "f8723e7629ac33f94ba025dc11de820c9ec8671c9d4d92ba2b6ba63c7fe74237",
            "/root/ufa-N0026/rt/baseoa/pak2-players-mature.pk3": "b54e8e6cefdad8b7d3ceb4d10669e6393f205e007116538bd45c19bfdcb80bd8",
            "/root/ufa-N0026/rt/baseoa/pak2-players.pk3": "5021d10cc90ff29158c1750120b8fe0f036c1f20f030a86803313367ca6e3757",
            "/root/ufa-N0026/rt/baseoa/pak4-textures.pk3": "aa0a8f59fbb0847e9160f05f2e357bcb1acb66b2b95eb5b68f6302ce9ed78e3c",
            "/root/ufa-N0026/rt/baseoa/pak5-TA.pk3": "17f6657d9e59e1afc2333474483786e9b2f9f530855d3bb36428780781fe54aa",
            "/root/ufa-N0026/rt/baseoa/pak6-misc.pk3": "71ea57f8bfba366086ca8ee21d7d5e82d90ab0c16fbe66dc5a8f7636f8762687",
            "/root/ufa-N0026/rt/baseoa/pak6-patch085.pk3": "d310556375fab08af683e7ea17db319e08d2d11d0ef72972a48e62021aabf239",
            "/root/ufa-N0026/rt/baseoa/pak6-patch088.pk3": "c1e1c98f088eb9cb6236f5ca5c0303fa6c9f378e6a235491c3cff3b7d52dc5ed"}},
        "refuse_hashes": {
            "bced844271237e890d6144ff6a03c8b8bac70793472f69640bf67ae776212a22": "pre 1.3 hook module (pass 3 build, default12 and rt_hook12_backup), superseded",
            "14e3a1d9b5215bf9c930c84b1e5a0bf35a08b477f19ae0a6a6e51596d0714ec0": "pre pass 3 hook module (qagame.prepass3.so)",
            "b53355d54c5b1983950a50a6f90bd02a926a9334c7e45f0c812e6f76ba914c1b": "bug work hook build (bugs/hook)",
            "23beba307f921bf64fd5f2f57a25ce431b273592df9555fbedbf54c5dc243720": "bug work hook prefix build (bugs/hook_prefix)",
            "0dd3771e4e2d81667626121ddf7e24a49ae5fe0be68fec63ce16460b351a017f": "bug work patched build (bugs/patched)",
            "e94b232e9d852f69508d64a7355f9ebe61365cd68492180987a1148442a3d310": "bug work patched prefix build (bugs/patched_prefix)",
            "533a40642e8986c3918ed556aa934ce9443b4f512889c8800885367e40659f72": "bug work sabotage build (bugs/sabotage)",
            "dea29d48f0b42fcf114ab304f23f802d7d7786daab1e8852219a522e65f86349": "bug work sabotage prefix build (bugs/sabotage_prefix)",
            "dcd0faf550a4c5f87901846895af65c92b1f26fefd81d622a5e4da45c4a53749": "gates 2026-11-07 hook build (bugs/gates1107-hook)",
            "b062e3efc177eec361529d22b38c71898f6d6a8976f94571ce13528bbe0f56fc": "gates 2026-11-07 patched build (bugs/gates1107-patched)",
            "b5b5c176dd2288e92416da435ffe966f1dd49f53e4f0492a4d346066c27305a5": "gates 2026-11-07 sabotage build (bugs/gates1107-sabotage)",
            "401302c49293527b5b64fc8ff3f3fe04fd3845b806730d4d156fa9e8c08ed468": "gates 2026-11-07b hook build (bugs/gates1107b-hook)",
            "67bc5496825e19c41a034ce159c656d9c9077e2993b3e3622d48a690055c1b0e": "gates 2026-11-07b measurement build (bugs/gates1107b-meas)",
            "54eb51bca17cd496a6ee248692864d3c8083ec6674145c42dd837d5c1e7c18be": "gates 2026-11-07b patched build (bugs/gates1107b-patched)",
            "2c80d3cf09bc0ec51d89076a4b36dd4afddaed7c26651027ea48d2631f4eca2b": "gates 2026-11-07b sabotage build (bugs/gates1107b-sabotage)"},
        "refuse_config_keys": ("rt", "home", "ufa_bugs", "argv_prefix", "cfg_extra", "client_argv_prefix", "bug_obs", "claim_items", "item_list", "src_root", "layer_inputs", "engine", "binary", "bin_dir", "progs_dir", "data_dir", "work_src", "extra_env", "bugs_bits"),
        "source": "adapters14.openarena over ufa/adapters/openarena (clean 1.3 hook module 3adddff5 and engine a2c573fb in /root/ufa-N0026/rt, nine pk3 files, no bug build)"},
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
