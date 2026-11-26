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

GAMES["et_legacy"] = {
    # ET: Legacy (R48712, id Tech 3 dedicated server with the qagame hook, WSL) lane (2026-11-26, adapter engineer lane 2 of ADAPTER-STATUS.md). The adapter keeps PORT_LO, PORT_HI and XVFB_DISPLAY as module constants
    # (defaults TCP 40460..40479 and display 323), so the lane sets the three. TCP 46020..46039 (find_free_port takes [lo, hi): the hook control port and the server UDP port are both taken inside the block), Xvfb display 451
    # (only the screenshot starts it). Opponents are 6 Omni-bots in the shipped objective game (oasis, gametype 2). The agent is put back by the game (a dead body needs its own jump press to reach limbo, g_forcerespawn -1),
    # so a death does not end the episode and restart is OFF. Replay is NOT deterministic between two episodes in one process (Omni-bot keeps state over map_restart): risk, not a verdict.
    "dev": tuple(range(475100, 475120)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-games-2026-11-26\et_legacy"),
    "lane": {"PORT_LO": 46020, "PORT_HI": 46040, "XVFB_DISPLAY": 451},
    "watch_lane": None, "blind": False, "test_block": tuple(range(475120, 475126)), "disclosure": None,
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
    # ET: Legacy (R48712) on the contract 1.4 code of adapters14.et_legacy (move_state only, built beside the shipped adapter, which has no c14.py). The clean runtime is the adapter's default rt (/root/ufa-R48712/rt): the server
    # etlded, the rebuilt qagame with the clean hook (the pass 3 rebuild named in ADAPTER.md) and the det_shim preload, all hash pinned. The rollout and measurement bug builds under /root/ufa-R48712/bugs (qagame hashes read from
    # the files, read only) and the pre pass 3 qagame are refused by hash. Every selector the shipped adapter reads (rt, home, ufa_bugs, wrap, client_wrap, class_choice, layer_inputs ...) is refused as a config key.
    "et_legacy": {
        "family": "id Tech 3", "block": 475100, "wsl": True,
        "adapter_module": "adapters14.et_legacy",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0},
        "own_log_wsl": None,
        "clean_files": {"wsl": {"/root/ufa-R48712/rt/etlded.x86_64": "366cde107926d1297e59c21b9bfa655ae594b78b3a85fa09b5858026eb53dc7a",
                                "/root/ufa-R48712/rt/legacy/qagame.mp.x86_64.so": "057e08676d26cb58eb0da12e3c02f739f053e5a4eac5c7b782b59a9dc9fe64ca",
                                "/root/ufa-R48712/rt/det_shim.so": "13eb7876c6a1c3499ee70ca03891ee32344093df74634706d289c6de15970e53"}},
        "refuse_hashes": {
            "95affa188c54354627f7b1aa079412f352280df5e8e9400decf2dbefb6676086": "qagame before the pass 3 rebuild (/root/ufa-R48712/qagame.prepass3.so)",
            "47533eff429b56cf60d7da82504666e36fba83c1448218c71e4510efca20b77a": "rollout hook build (bugs/rollout1108-hook)",
            "ca5c0e3138c62f28007bdb6e3260d4ec36afd56a28cb865e6f514fe6f5938991": "rollout hook build (bugs/rollout1108-hook2)",
            "3b999af3040ed491f87a4d15e3fe7144b8ae363fb15f2eaf6354f4b7071d2069": "rollout hook build (bugs/rollout1108-hook2b)",
            "ea944fbd14acaadaf8cdd4dfd9a0831e3506c3e341d074baabf4ea2b5aa9be82": "rollout hook build (bugs/rollout1108-hook2c)",
            "467777da49d872e50ec3c5bd52e3a9c08e507a0a9d39d705747334a02f6be389": "rollout hook build with ASAN (bugs/rollout1108-hookasan)",
            "f2ef005c7352fe5a1d13872f1662db8b5dcbdd63964d2ae88bb2415371b4b96f": "rollout hook build (bugs/rollout1108-hookmm)",
            "550921d5fd87eb4dd06131e9c02e1d349c24eee92b8c0c66b9d077c09f56204b": "rollout hook build (bugs/rollout1108-hookpad)",
            "fa8537d53d4286afe004d7939a239d08b0305a18ee1093e2d322d7f3480ab821": "rollout hook build (bugs/rollout1108-hookz)",
            "a152a97bbec07c560f4fb6c4dba375ac65fc3ceb1ed5785dcd02689b844b0e86": "rollout hook build (bugs/rollout1108-hookz2)",
            "618161b28a57486e2ce1dd5ec5d150c5c720cd12efc23d9052107b0350391f82": "measurement build (bugs/rollout1108-meas)",
            "e523f7b671d1a4477716f258f46ccc6f160c4be814bc81ab25ded108f89a869d": "patched build (bugs/rollout1108-patched)",
            "09602839960d717b4c4420334b0a680e286cdca5b64f0e8cf95e033d2412921b": "sabotage build (bugs/rollout1108-sabotage)"},
        "refuse_config_keys": ("rt", "home", "ufa_bugs", "wrap", "client_wrap", "class_choice", "agent_class", "layer_inputs", "layer_live_fov", "respawn_jump", "claim_items", "bug_obs", "src_root",
                               "engine", "binary", "bin_dir", "progs_dir", "data_dir", "work_src", "extra_env", "bugs_bits", "item_list"),
        "source": "adapters14.et_legacy over ufa/adapters/et_legacy (clean runtime /root/ufa-R48712/rt: etlded 366cde10, qagame 057e0867, det_shim 13eb7876; no bug build, no armed runtime)"},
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
