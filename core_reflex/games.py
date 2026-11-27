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

GAMES["openfire"] = {
    # OpenFire (Godot 4.6, the Stage 3 arcade game) lane (2026-11-26). The shipped adapter keeps PORT_BLOCK as a module constant (isolation.apply sets it), headless so no display.
    # TCP 46140..46159 for the bridge (the adapter takes the first port whose TCP port AND UDP port 30000 + port % 10000 are free, so the game's ENet host binds UDP 36140..36159,
    # a LANE EXTENSION the adapter cannot move; free on 2026-11-26, recorded in ADAPTER-NOTES-OPENFIRE.md). Runs a local copy of the runtime tree under the lane root, never the
    # frozen thesis-env-eval tree. Bots respawn in team deathmatch, so restart is OFF.
    "dev": tuple(range(475700, 475720)), "launch_seed": None, "root": Path(r"D:\fps-slr\core-openfire-BLIND\run"),
    "lane": {"PORT_BLOCK": (46140, 46160)},
    "watch_lane": None, "blind": True, "test_block": tuple(range(475720, 475726)), "disclosure": None,
}

# Plan entries (ufa.r1f.plan_f.GAMES shape) for games the R-1f plan never listed. plan_f is outside this repo and is never edited:
# run.py registers the entry at run time. layer_inputs stays absent from the launch config (World of Padman is held out of that fix).
_OFR = r"D:\fps-slr\core-games-2026-11-26\openfire\runtime"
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
    # OpenFire on the contract 1.4 code of adapters14.openfire (move_state only, built beside the shipped adapter, which has no c14.py). The game runs from a LOCAL COPY of
    # thesis-env-eval/runtime/openfire (tree minus .git hash-checked equal to the source) under the lane root; its bridge and the patched game scripts
    # (guards disarmed, bugs ()) are hash pinned here. Every bug or build selector the shipped adapter reads is refused as a config key, and the other OpenFire
    # runtime builds (arcade, ahl2, brhl, humanlike) are refused by hash.
    "openfire": {
        "family": "Godot", "block": 475700, "wsl": False,
        "adapter_module": "adapters14.openfire",
        "launch_config": {"adapter_fixes": ["contract_1_4"], "max_steps": 0},
        "own_log_wsl": None,
        "clean_files": {"windows": {
            _OFR + r"\bridge\of_bridge.gd": "5164b0f1ce205d73445b85781700487421cf4c49de54fb1c7485e2217e08672d",
            _OFR + r"\bridge\of_bugs.gd": "bed045eaa4043dec164036594072b5dbb75eb90b8ff190909455dd1f15a1591f",
            _OFR + r"\project.godot": "19a9b17dd4a138c9c0deb7e08fa16a41bb4f42d34ab5418c0afb91fda04648ff",
            _OFR + r"\scripts\ai\bot.gd": "1681b876c621ffb4e7b2bdd7143294db20ea8490cdae6214d2e10e45cff824c8",
            _OFR + r"\scripts\player\player.gd": "aa23f8032b5500b3908faa0795f646e3c4712475d90014e9b308cf578ab74f70",
            _OFR + r"\scripts\player\weapon_manager.gd": "1f0f0e35990b18accc6cc3d86cd42c8fecfa6fd07f6b9ad57d8e897addfd1ea5",
            _OFR + r"\scripts\world\pickup.gd": "2e94319e519b3106cbfa8b4ad4e6e63cfe417e19a4660fffd4b04b269ee3f9d5",
            _OFR + r"\scripts\world\world.gd": "486b0b3735d676a24b84cd1a2fa44d7684fb48b5a3686fcc45af4d3d7d885606",
        }},
        "refuse_hashes": {
            "1c8af55f4f65ac5ec8fd50de2997fb21d1cd3fc0edf75be9adfe92fb56d73ded": "other OpenFire runtime build (openfire-ahl2-f3/bridge/of_bridge.gd)",
            "4f06b61850dd09b7c758720d9e5e34f0cfa1ee25615788f7029e16bb70652cbe": "other OpenFire runtime build (openfire-ahl2-f3/scripts/ai/bot.gd)",
            "020f36c7196babfd1bdacf43546303ddcf94e7412aafd40bc8d0cbf3e34f300a": "other OpenFire runtime build (openfire-ahl2-f3/scripts/player/player.gd)",
            "a677269375da17693cfaa4c3f6a464c438bfcc53cb864d62c6cf14751c4d6fc5": "other OpenFire runtime build (openfire-ahl2-f3/scripts/player/weapon_manager.gd)",
            "167e1fa94cd7f94586bedf5fb9d1909989f6896cf828ad5e2ec53322258ec627": "other OpenFire runtime build (openfire-ahl2-f3/scripts/world/pickup.gd)",
            "15528d2679ad89398bc928c3be5777b968859a97e89669882323b293f2052588": "other OpenFire runtime build (openfire-ahl2-f3/scripts/world/world.gd)",
            "3097c79643651ec295ae7c50ff72826d68b845182c823d50d0386962baa98493": "other OpenFire runtime build (openfire-ahl2-f3-ref/bridge/of_bridge.gd)",
            "9741225e9e71af08da5eddbaa41dd4887ad84a6acb4f3f6bbb5abb5cf22ec8b8": "other OpenFire runtime build (openfire-ahl2-f3-v1ref/bridge/of_bridge.gd)",
            "3e99342655ae6e7811944d0bd24b55c31fda8002e07457123445bceda6746aa1": "other OpenFire runtime build (openfire-ahl2-f4/scripts/player/player.gd)",
            "c291537a977b3c8199e023071c6adaed71994e777cabb970516654f70ca584be": "other OpenFire runtime build (openfire-ahl2-f4/scripts/player/weapon_manager.gd)",
            "537d8dcc8ce667d3b922f6d4aa6a6d4e67a4014e06a1484a934e187280ba4003": "other OpenFire runtime build (openfire-ahl2-f4/scripts/world/pickup.gd)",
            "04335c1b5d3f4a5787d56136d3542a2a1b939e428a4159df008466eddd2f2bde": "other OpenFire runtime build (openfire-ahl2-f4-sab/scripts/ai/bot.gd)",
            "8683b333ed9001733af93d076c64cf621e4f36a991cfada7b7869da593504621": "other OpenFire runtime build (openfire-ahl2-f4-sab/scripts/player/player.gd)",
            "4ad5e72ee831b67f8a42390e10529074e725e3781b4265bc2e830e0ac7d0278f": "other OpenFire runtime build (openfire-ahl2-f4-sab/scripts/player/weapon_manager.gd)",
            "d09c87dcf7d3ebfacd9e4594dbb49f95a31a0337f79c843fe30e0b3b30b90bc9": "other OpenFire runtime build (openfire-ahl2-f4-sab/scripts/world/pickup.gd)",
            "f63e4dbb87f423d8a60a274269f5ffaf52c83dbdbce13fd364ef037239ffe214": "other OpenFire runtime build (openfire-ahl2-f4-sab/scripts/world/world.gd)",
            "efd2a44239bf65b1263c70db462d4707bf817413a336b4d9a8880b34f9fdc1b5": "other OpenFire runtime build (openfire-arcade-f3/scripts/player/player.gd)",
            "8a860435698f7ef3cf8671b9863d1a4643613b7ee4e6c8d0ec0f758362146491": "other OpenFire runtime build (openfire-arcade-f3/scripts/player/weapon_manager.gd)",
            "e5d952615d16e0904784469c8f1a140b9ab8432d53707bad1c78dbb75ed66c8a": "other OpenFire runtime build (openfire-arcade-f3/scripts/world/pickup.gd)",
            "031d66571c42f981a79f647dbbd97bbb680dee60e03e11221f203a6e188795f7": "other OpenFire runtime build (openfire-arcade-f3/scripts/world/world.gd)",
            "f7e76d65bc9084fed1216fc77e125a6ba05ba99fe295795653f1624977708696": "other OpenFire runtime build (openfire-arcade-sab/scripts/player/player.gd)",
            "f77da7206d612d2465eed02305ec5027eda0a28641782d7438a630ba45ddfeaf": "other OpenFire runtime build (openfire-arcade-sab/scripts/player/weapon_manager.gd)",
            "1cb858458ccb9b3545edbb03998d6960a8729a141e1cb4f578226faa60297fec": "other OpenFire runtime build (openfire-arcade-sab/scripts/world/pickup.gd)",
            "d89cdf1a5a34b0a490c1f16d40e4f76e2d210e5db32aec727cf0cfd507e5958d": "other OpenFire runtime build (openfire-br-hl-f4/bridge/of_bridge.gd)",
            "4b53e5b22531c358abc21e9280b79e55adc98ca3f99d8be0e19dfd88d4ee8dac": "other OpenFire runtime build (openfire-br-humanlike/scripts/world/world.gd)",
            "5c3f0b7d2cf94fbb5694e7b8ccc7ee2ac85734e8510b38d12a4bb27b745f4027": "other OpenFire runtime build (openfire-brhl-f4/scripts/ai/bot.gd)",
            "02ecd57e1df1c57f4837a7ca9afecd12608c9a6d39073eb25298a3b743814767": "other OpenFire runtime build (openfire-brhl-f4/scripts/player/player.gd)",
            "e885aeb405d26efab226418c25f0ffbbb429be21d8a935fb9f24c98d16101d8d": "other OpenFire runtime build (openfire-brhl-f4/scripts/player/weapon_manager.gd)",
            "486622bdadde8ff53596921c5f2bed0f80b787353320b2680f6105c34b27f99a": "other OpenFire runtime build (openfire-brhl-f4/scripts/world/pickup.gd)",
            "d0f488fae91a06d62dc92f92047a0d1de449e02555d43f4597aec4466b021fbf": "other OpenFire runtime build (openfire-brhl-f4/scripts/world/world.gd)",
            "153753515fd59a12bcd111f0c7c6fe5f6524bd06e18b854acdaab512541a3f6b": "other OpenFire runtime build (openfire-brhl-f4-sab/scripts/ai/bot.gd)",
            "088b741d20a089ec7d2c4cdf0734c7142cc8b35569780f34ffc91d89177ce594": "other OpenFire runtime build (openfire-brhl-f4-sab/scripts/player/player.gd)",
            "70e6688a503f861f6cf01c2e49f24408b993224962f09580dde2808ea5c2f0f0": "other OpenFire runtime build (openfire-brhl-f4-sab/scripts/player/weapon_manager.gd)",
            "44b9b3d1c53ea64fc8f490198f142233ac6102f5c2b314d83fe73b069d93a99a": "other OpenFire runtime build (openfire-brhl-f4-sab/scripts/world/pickup.gd)",
            "809e95970f25412da019fc4bc3702409a269a08f568b86526293e1377f283aaa": "other OpenFire runtime build (openfire-brhl-f4-sab/scripts/world/world.gd)",
            "7fee175cc71c5684f7658d2eb241579be95a98edbe2a933eb8eda875c8b55d96": "other OpenFire runtime build (openfire-brhl-j2probe/bridge/of_bridge.gd)",
        },
        "refuse_config_keys": ("runtime", "ufa_bugs", "bug_numbers", "s3_raw", "smooth_look", "bug_obs", "claim_items", "src_root", "layer_inputs", "rt", "mode", "map", "bots", "skill",
                               "port_block", "verb_policy", "engine", "binary", "item_list", "bugs_bits"),
        "source": "adapters14.openfire over ufa/adapters/openfire (local runtime copy of thesis-env-eval/runtime/openfire, bridge 5164b0f1, no bug armed, no item claim)"},
}


def register_plan(game: str) -> None:
    """Make plan_f.GAMES know ``game`` (a no op for the games it already lists)."""
    if game in PLAN_ENTRIES:
        from ufa.r1f import plan_f as P
        P.GAMES.setdefault(game, PLAN_ENTRIES[game])


BLIND_ROOTS = (
    Path(r"D:\fps-slr\core-cube2-BLIND"),
    Path(r"D:\wt\core-reflex\blind"),
    Path(r"D:\wt\core-reflex-cube\blind"),
    Path(r"D:\fps-slr\core-openfire-BLIND"),
    Path(r"D:\wt\core-reflex-openfire\blind"),
)
SEED_BASE = {"cube_2_sauerbraten": 470300, "dust_corridor": 470400}


def is_blind_root(root: str | Path) -> bool:
    r = Path(root).resolve()
    return any(b.resolve() == r or b.resolve() in r.parents for b in BLIND_ROOTS)


def default_launch_seed(game: str, groups) -> int:
    g = GAMES[game]
    return g["launch_seed"] if g["launch_seed"] is not None else 10 * int(groups[0]) + 9
