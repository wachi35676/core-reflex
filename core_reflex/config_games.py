"""CORE reflex v3 game configs for Dust Corridor and Cube 2 (config only, no per game code).

The frozen v3 block (config_v3.py: PARAMS_V3 and CONFIGS_V3 with Open Quartz alone) is untouched, so param_hash_v3()
keeps its frozen value. These two entries live in their own dict and have their own hash, param_hash_v3_games().
Every value comes from SURVEY-CUBE2-DUST.md (adapter source) and a human plausibility reason, never from hits.
The reflex parameters (gains, noise, bursts, latch) are the frozen PARAMS_V3 for every game.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json

from dataclasses import dataclass

from .config_v3 import CONFIGS_V3, GameConfigV3, ReflexParamsV3, PARAMS_V3


@dataclass(frozen=True)
class GameConfigV3G(GameConfigV3):
    """GameConfigV3 plus the generic features of the games-dev branch. They live in a subclass so that GameConfigV3, the Open
    Quartz config and param_hash_v3() (hashes asdict of the frozen v3 classes) stay exactly as frozen. reflex_v3.py reads each
    field with getattr(cfg, name, neutral), so a plain GameConfigV3 (Open Quartz, Cube 2) takes the unchanged code path."""
    fire_tol_min_deg: float = 0.0          # floor of the fire window: tol = clamp(fire_tol_k * atan(halfwidth / dist), fire_tol_min_deg, fire_tol_deg). 0 = no floor
    recoil_comp_gain: float = 0.0          # share of the learned view kick that is pulled down on firing steps. 0 = off. A perfect cancel (1.0) is never allowed (hard limit 0.8)
    recoil_comp_alpha: float = 0.3         # EMA weight of the newest kick sample (per firing step)
    recoil_comp_yaw_min_deg: float = 0.2   # the yaw kick is compensated only while its EMA magnitude is over this
    recoil_outlier_deg: float = 8.0        # a kick sample over this is a respawn or teleport, not recoil, and is dropped
    far_stop_p: float = 0.0                # beyond band_m[1], with the crosshair outside the fire window and no latch, a move key is released with this chance per step (0 = off)
    stuck_fast_steps: int = 0              # steps holding a move key without moving that make the body stuck (0 = the frozen PARAMS_V3 stuck_steps, 6)
    stuck_turn_min_deg: float = 0.0        # a stuck body picks a new heading this many degrees (to 180) off its current one and drops a blocked walk to the last seen point. 0 = off


@dataclass(frozen=True)
class GameConfigV3C(GameConfigV3G):
    """GameConfigV3G plus the cube-dev features. A further subclass, so asdict(DUST_CORRIDOR) (and param_hash_dust()) is unchanged."""
    weapon_slots: tuple = ()               # weapon names in the order of the game's per gun ammo list (obs extra[weapon_ammo_key]); () = weapon preference off
    weapon_pref: tuple = ()                # weapon names a person likes to hold, best first. In a lull the body presses next_weapon until it holds the best one it has ammo for
    weapon_ammo_key: str = "ammo_all"      # obs extra key of the per gun ammo list


@dataclass(frozen=True)
class GameConfigV3X(GameConfigV3C):
    """GameConfigV3C plus the Xonotic feature. A further subclass, so asdict() of every earlier game config (and every frozen game hash) is unchanged."""
    hit_drop_min: float = 0.0              # a health drop of at most this much in one step is not a hit (no turn toward it). 0 = any drop is a hit (the frozen rule)


@dataclass(frozen=True)
class GameConfigV3V(GameConfigV3C):
    """GameConfigV3C plus the original Cube feature. A further subclass, so asdict() of every earlier game config (and every frozen game hash) is unchanged."""
    vel_scale: float = 1.0                 # factor from the observation's self.vel to game units per second. 1.0 = obs vel already is units per second (every earlier game). Cube 2005 reports the engine's
                                           # dimensionless vel (1.0 = full maxspeed), so its scale is the player maxspeed of 22 units per second
    own_ff_gain_yaw: float = 1.0           # scale on the own motion yaw term: the measured slope of the REALISED own motion bearing change on the predicted one
    own_ff_gain_pitch: float = 1.0         # (1.0 = the v2 term unchanged). A person's efference copy is calibrated to how the body really moves, not to the nominal speed


@dataclass(frozen=True)
class GameConfigV3W(GameConfigV3V):
    """GameConfigV3V plus the hit reaction options (2026-11-26, from the arena diagnosis: after a blow from an unseen attacker the frozen rule
    stands still for the whole turn, 62 to 72 percent of the next steps). A further subclass, so every V3V game hash is unchanged."""
    hit_evade: bool = False                # True: during the turn toward a hit, hold one strafe key (side drawn at the hit) instead of standing still
    hit_dir_cue_sd_deg: float = 0.0        # > 0 ONLY when the game tells a player where a blow came from (HUD damage indicator, or the shot is heard):
                                           # turn toward the attacker's bearing plus a Gaussian error of this sd, instead of a random way. 0 = off
    hit_drop_min: float = 0.0              # as on GameConfigV3X (Xonotic): a health drop of at most this much in one step is not a hit (health rot). 0 = any drop


@dataclass(frozen=True)
class GameConfigV3S(GameConfigV3W):
    """GameConfigV3W plus generic semi-auto trigger release pulsing (2026-11-26, from sandstorm_cla_go / semi-auto pistol diagnosis).
    A further subclass, so asdict() of every earlier game config (and every frozen game hash) is unchanged."""
    fire_release_pulse: bool = False       # True: when obs extra.fire_needs_release is truthy and the reflex fired on the previous step, release fire for one step so the next step is a rising edge


@dataclass(frozen=True)
class GameConfigV3M(GameConfigV3S):
    """GameConfigV3S plus generic melee closing (2026-11-27, from xo_beta / melee-start diagnosis: holding a melee weapon while band_m keeps
    the body beyond melee_range_m prevents any swing). A further subclass, so every earlier config hash is unchanged."""
    melee_close: bool = False              # True: when holding a melee weapon outside melee_range_m, close in (MOVE_FORWARD) and do not back off out of reach


@dataclass(frozen=True)
class GameConfigV3R(GameConfigV3M):
    """GameConfigV3M plus generic dead-step jump press for games that require jump to tap out / respawn (2026-11-27, from et_legacy diagnosis:
    g_forcerespawn -1 leaves downed bodies dead until jump is pressed). A further subclass, so every earlier config hash is unchanged."""
    respawn_jump: bool = False             # True: ReflexArm alternates jump=1 alongside fire=1 on dead steps so downed bodies tap out cleanly


DUST_CORRIDOR = GameConfigV3G(
    name="dust_corridor",
    units_per_m=1.0,                    # adapter: metres
    eye_height_default=1.62,            # standing; the obs sends eye_height_now every step (it moves with the stance spring)
    aim_height=1.30,                    # measured chest joint above the actor position (ADAPTER.md sec 9)
    band_m=(5.0, 20.0),                 # one carbine whose damage falls off from 34 m, short corridors: a person closes up
                                        # beyond 20 m (spread and recoil make long shots poor) and only ever backs off inside 3 m
    fire_tol_deg=3.0,                   # cap, the same as Open Quartz
    move_speed_u_s=5.7,                 # the walk speed, the forward key is the walk key (Player.js SPEED table)
    fire_tol_k=1.5,                     # it1: a person fires when the crosshair is roughly over the target, within about a crosshair's
                                        # width, not only on the exact chest centreline: tol = clamp(1.5 * atan(halfwidth / dist), min, 3.0)
    fire_tol_min_deg=0.8,               # it1: floor of the fire window (it0: none). 0.86 deg at 20 m, 0.8 beyond 21.5 m
    target_halfwidth_m=0.20,            # chest capsule radius 0.20 m (Character.js). 1.15 deg at 10 m, 0.57 at 20 m (before k)
    far_stop_p=0.5,                     # it3: beyond 20 m 76 to 78 percent of the long shots were fired at 1 m/s or faster and hit half as often as standing ones;
                                        # a person stops to take a long shot (same chance as the close range release, close_stop_p 0.5)
    stuck_fast_steps=3,                 # it2: a person notices within about half a second that the body is not moving (the frozen rule needs 7 steps, 0.9 s)
    stuck_turn_min_deg=90.0,            # it2: and turns away from the wall or corner (90 to 180 degrees) instead of 30 to 150 or back toward the last seen enemy
    recoil_comp_gain=0.7,               # it1: view recoil is real (about 0.95 deg of pitch per firing step). A person learns the pattern
                                        # and pulls down most but not all of it: 0.7 of the learned kick, never a perfect cancel
    ticks_per_step=16.0,                # 16 ticks of 120 Hz per 7.5 Hz step: the unseen last tick is 1/16 of the last look
    next_weapon_on_empty=False,         # next_weapon is the grenade key here (B): there is no second gun to change to
    mag_size=30.0, reload_frac=0.4,     # a person tops up in a lull when the magazine is under 40 percent (12 rounds)
    reload_gap=4,
    skip_weapons=("grenade",),          # never fired by the reflex; it is never taken because next_weapon is off
    melee_weapons=(),
    reload_key="reload_active", reload_key_fallback="reloading",
)

CUBE2 = GameConfigV3C(
    name="cube_2_sauerbraten",
    units_per_m=8.33,                   # adapter units per metre (a 15 unit body taken as 1.8 m, approximate)
    eye_height_default=14.0,            # player eyeheight, constant (no crouch)
    aim_height=7.5,                     # middle of the collision box (adapter TARGET_HEIGHT)
    band_m=(3.0, 12.0),                 # tight map, pistol at spawn: close to 12 m, back off only inside 3 m (same lower edge as v3)
    fire_tol_deg=3.0,
    move_speed_u_s=110.0,               # nominal maxspeed 100; observed 2D speed in the smoke: p75 107, p90 126 units/s (includes jumps)
    fire_tol_k=1.5,                     # it2 (change 1 of 2, the fire window): a person fires when the crosshair is roughly over the target, within about a
                                        # crosshair's width, not only inside the hitbox edge. it0/it1 window = the hitbox half width exactly (1.1 deg at 25 m): only 14.6 percent of the
                                        # alive steps with a perceived enemy were inside it, the median start error was 3.5 deg beyond 12 m (2.9 standing, 3.5 on the run)
    fire_tol_min_deg=0.8,               # it2: floor of the window a hand can hold (0.5 deg tremor), 0.8 deg (the same value as Dust Corridor)
    far_stop_p=0.5,                     # it2 (change 2 of 2, stop and shoot): beyond 12 m 79 percent of the fight steps were at over 6 m/s, and the start error on the run was
                                        # 3.5 deg (12 to 25 m) and 2.7 deg (25 m and more) against 2.9 and 1.7 standing: a person stops to take a long shot (same chance as the close
                                        # range release, close_stop_p 0.5). After: 63 percent of those steps at over 6 m/s
    target_halfwidth_m=0.49,            # body radius 4.1 units = 0.49 m. 4.7 deg at 6 m, 2.8 deg at 10 m
    ticks_per_step=8.0,                 # 8 engine frames per step
    next_weapon_on_empty=True,          # nextweapon skips empty guns, so the reflex can leave an empty gun
    mag_size=0.0, reload_frac=0.0,      # no magazines, no reload action
    skip_weapons=("rocketlauncher", "grenadelauncher"),   # it3: projectile guns with splash that need a lead the reflex does not compute and hurt the shooter inside 3 m:
                                        # never fired, and passed over when the weapon cycle lands on them (the grenade launcher always has 1 round)
    weapon_slots=("fist", "shotgun", "chaingun", "rocketlauncher", "rifle", "grenadelauncher", "pistol"),   # order of extra.ammo_all (adapter, game.h GUN_*)
    weapon_pref=("chaingun", "rifle", "pistol"),   # it3: the body never left the pistol although it carried a rifle, shotgun, chaingun or rocket launcher on 10 percent
                                        # of the alive steps (15 of 36 episodes; pick-ups do not select the gun). A person equips the gun they picked up: sustained fire
                                        # (chaingun, 2.8 deg spread) first, the exact rifle next, the spawn pistol last. The shotgun (up to 11 deg spread) is left out: the fights
                                        # are at a median of 18 m, where its pellets miss a body, and a single preference list has no range rule
    melee_weapons=("fist",),            # the fist reports ammo 1 forever, so it is named, and fired only inside melee_range_m
    melee_range_m=1.5,                  # fist reach is 14 units = 1.7 m
    stuck_fast_steps=3,                 # it1: 14.0 percent of the alive steps (it0) were a move key held without moving, 367 runs, the longest 74 steps (10 s),
                                        # in wander and memory mode (the coach: 1.1 percent). A person notices within about half a second that the body is not moving
    stuck_turn_min_deg=90.0,            # it1: and turns away from the wall or corner (90 to 180 degrees) instead of 30 to 150, and gives up a blocked walk to the last seen point
)

WORLD_OF_PADMAN = GameConfigV3C(
    name="world_of_padman",
    units_per_m=32.0,                   # adapter UNITS_PER_M: the 56 unit tall body (bbox -24..32) read as about 1.75 m
    eye_height_default=26.0,            # DEFAULT_VIEWHEIGHT standing (the obs sends eye_height_now every step: 12 crouched)
    aim_height=4.0,                     # centre of the standing player box above the origin (adapter TARGET_HEIGHT), a chest-high aim point
    band_m=(3.0, 15.0),                 # spawn gun is a projectile (Nipper, 100 m/s): a person closes to a mid range they can lead, and backs off only
                                        # inside 3 m (same lower edge as every other game)
    fire_tol_deg=3.0,                   # cap, the same as the other games
    move_speed_u_s=280.0,               # g_speed 280 (bg_public.h DEFAULT_GSPEED_STR), forward and strafe keys are +-127 of it
    fire_tol_k=1.5,                     # a person fires when the crosshair is roughly over the target, within about a crosshair's width
    fire_tol_min_deg=0.8,               # floor of the window a hand can hold (0.5 deg tremor), the same value as Dust and Cube 2
    target_halfwidth_m=0.47,            # player box half width 15 units (g_client.c playerMins/playerMaxs) = 0.47 m
    ticks_per_step=1e9,                 # no unseen tick: the hook spreads each look over the 7 frames and the obs is read after the last one. Measured on it0 (31,732 step pairs): realised dy = 1.0000 x look this step + 0.0000 x look last step. 1e9 turns the 1/ticks lag term off
    next_weapon_on_empty=True,          # next_weapon cycles the carried weapons that still have ammo, so the reflex can leave an empty or skipped gun
    mag_size=0.0, reload_frac=0.0,      # no magazines and no reload action in this game
    skip_weapons=("balloony", "betty", "imperius", "grappling_hook", "spraypistol"),
                                        # balloony and betty are splash projectiles (6 m and 3.75 m radius) that need a lead and a lob the reflex does not
                                        # compute and that hurt the shooter at close range, imperius is charge and release (explodes on its holder at 3 s,
                                        # unusable with held fire), the hook and the spray pistol do no damage: never fired, passed over by the weapon cycle
    melee_weapons=("punchy",),          # the fist weapon: fired only inside its reach
    melee_range_m=1.4,                  # punchy traces 32 units from the muzzle (g_weapon.c CheckGauntletAttack) plus the 15 unit body half width = 1.47 m
    stuck_fast_steps=3,                 # it1 (change 1 of 2, the stuck rule): it0 had 7.3 percent of the alive steps in move-key-held-without-moving runs of 6 or more (the coach: 2.9),
                                        # 1,054 steps in runs of 20 or more (about 2.7 s against a wall, the coach none). A person notices within about half a second that the body
                                        # is not moving (the frozen rule needs 7 steps, 0.9 s)
    stuck_turn_min_deg=90.0,            # it1: and turns away from the wall or corner (90 to 180 degrees) instead of 30 to 150 or back toward the last seen enemy
    reload_key="reload_active", reload_key_fallback="reloading",
)

RED_ECLIPSE = GameConfigV3C(
    name="red_eclipse",
    units_per_m=1.875,                  # obs positions are the game's own metres (engine units / 8, the HUD scale). The body is 27 units = 3.375 of them tall, so a 1.8 m person
                                        # is taken as 3.375 obs units: 1.875 obs units per human metre (the Cube 2 way, a body height read as 1.8 m). Every distance, speed and
                                        # band below is in these human metres. Angles do not depend on the scale.
    eye_height_default=3.375,           # standing eye 27 units above the feet (game.h actors[] height); the obs sends eye_height_now every step (2.6 to 2.9 crouched)
    aim_height=1.856,                   # torso centre: gameent::torsotag() = eye minus 0.45 of the body height = 0.55 x 27 units above the feet (adapter TARGET_HEIGHT_M)
    band_m=(3.0, 18.0),                 # a person closes up beyond 18 m and backs off only inside 3 m: the same band as the Open Quartz v3 block (human metres)
    fire_tol_deg=3.0,                   # cap, the same as the other games
    move_speed_u_s=11.9,                # player speed 95 units/s (player.h APFVAR speed, 95 for the player and the bot) = 11.9 obs units/s = 6.3 human m/s, a sprint
    fire_tol_k=1.5,                     # a person fires when the crosshair is roughly over the target, within about a crosshair's width (as Dust, Cube 2, World of Padman)
    fire_tol_min_deg=0.8,               # floor of the window a hand can hold (0.5 deg tremor), the same value as the other games
    target_halfwidth_m=0.367,           # body radius 5.5 units (player.h actors[] radius) = 0.6875 obs units = 0.367 human m. 11.6 deg at 3 m, 3.5 deg at 10 m
    ticks_per_step=1e9,                 # the hook adds one eighth of the look before each of the 8 frames and the obs is read after the last, so there is no unseen tick
                                        # (the World of Padman fact, to be checked on the dev steps: realised dy = 1.0 x look this step + 0.0 x look last step). 1e9 turns the lag term off
    next_weapon_on_empty=True,          # next_weapon is the game's own `weapon -1 1`: it cycles the carried weapons, so the reflex can leave an empty or skipped gun
    mag_size=30.0, reload_frac=0.4,     # the loadout smg has a clip of 30 (weapons.h ammoclip) and a store: a person tops up in a lull when the clip is under 40 percent
    reload_gap=4,
    skip_weapons=("grenade", "mine", "rocket"),
                                        # thrown and trap explosives and the rocket are splash weapons that need a lob or a lead the reflex does not compute and hurt the
                                        # shooter at close range: never fired, passed over by the weapon cycle
    melee_weapons=("claw", "sword", "melee"),
                                        # melee tools: fired only inside melee_range_m
    melee_range_m=2.0,                  # a sword swing reaches about two body widths (not measured, the body only holds one when it picks one up)
    stuck_fast_steps=3,                 # a person notices within about half a second that the body is not moving (the frozen rule needs 7 steps, 0.9 s): the value of Dust, Cube 2, WoP
    stuck_turn_min_deg=90.0,            # and turns away from the wall or corner (90 to 180 degrees) instead of 30 to 150 or back toward the last seen enemy
    recoil_comp_gain=0.7,               # it1 (change 1 of 1, the view kick): the smg kicks the view up by 3.4 deg of pitch on every firing step (it0 reflex_v3, n 1,922, the coach 2.7,
                                        # random 0.0), the crosshair stood 4.4 deg off the nearest enemy after a shot and only 38 percent of the steps with a target were inside the fire window.
                                        # A person learns the pattern and pulls down most but not all of it: 0.7 of the learned kick, never a perfect cancel (the Dust Corridor value)
    reload_key="reload_active", reload_key_fallback="reloading",
)

XONOTIC = GameConfigV3X(
    name="xonotic",
    units_per_m=38.333,                 # the shipped player box is -24..45 = 69 units tall (xonotic-server.cfg sv_player_mins/maxs). The adapter's 32 units per metre would make the body 2.16 m,
                                        # so, as for Cube 2 and Red Eclipse, the body is read as 1.8 m: 69 / 1.8 = 38.333 units per human metre. Every metre figure below is a body scaled human metre
    eye_height_default=35.0,            # adapter eye_height (view_ofs z standing: 35 above the origin; the obs sends eye_height_now every step, lower when crouched)
    aim_height=10.5,                    # torso centre above the edict origin (adapter TARGET_HEIGHT): the box runs -24..45 and the torso is the middle third of it
    band_m=(3.0, 18.0),                 # a person closes up beyond 18 m and backs off only inside 3 m: the same band as the Open Quartz v3 block (human metres)
    fire_tol_deg=3.0,                   # cap, the same as the other games
    move_speed_u_s=360.0,               # sv_maxspeed 360 (physicsX.cfg), forward and strafe keys are full speed: 9.4 human m/s, Xonotic is a fast game
    fire_tol_k=1.5,                     # a person fires when the crosshair is roughly over the target, within about a crosshair's width (as Dust, Cube 2, World of Padman, Red Eclipse)
    fire_tol_min_deg=0.8,               # floor of the window a hand can hold (0.5 deg tremor), the same value as the other games
    target_halfwidth_m=0.417,           # player box half width 16 units (sv_player_mins/maxs) = 0.417 human m. 13.6 deg at 3 m, 4.0 deg at 10 m
    ticks_per_step=8.0,                 # the hook adds one eighth of the look before each of the 8 frames and the server v_angle the obs reads trails the client view by one frame, so one eighth of the
                                        # last look is unseen (the Open Quartz fact, the frozen default). Measured on the connection smoke (1,851 step pairs): realised dy = 0.8750 x look this step
                                        # + 0.1250 x look last step, which is exactly 8 ticks (the coach, 164 pairs: 0.8750 and 0.1250)
    next_weapon_on_empty=True,          # next_weapon is the game's own impulse 10 (weapon_next_byid): it cycles the carried weapons, so the reflex can leave an empty or skipped gun
    mag_size=0.0, reload_frac=0.0,      # the start weapons have no clip (ammo_mag is null), Xonotic has no reload action on them
    skip_weapons=("mortar", "minelayer", "devastator", "fireball", "porto", "hook", "tuba", "seeker"),
                                        # netnames of the weapon entities (common/weapons/weapon/*.qh). The mortar (bouncing grenades), the minelayer, the devastator and the fireball are lobbed or slow
                                        # splash weapons that need a lead and an arc the reflex does not compute and that hurt the shooter at close range, the seeker needs a lock, and the
                                        # port-o-launch, the hook and the tuba do no damage: never fired, passed over by the weapon cycle. The shotgun, machinegun, vortex, rifle, hagar, crylink,
                                        # electro, arc and blaster are fired
    melee_weapons=(),                   # Xonotic has no melee weapon in the loadout (the shotgun's secondary is not mapped)
    stuck_fast_steps=3,                 # a person notices within about half a second that the body is not moving (the frozen rule needs 7 steps, 0.9 s): the value of Dust, Cube 2, WoP, Red Eclipse
    stuck_turn_min_deg=90.0,            # and turns away from the wall or corner (90 to 180 degrees) instead of 30 to 150 or back toward the last seen enemy
    hit_drop_min=1.0,                   # it1 (change 1 of 1, health rot): health above 100 rots by 1 point a second (0.13 a step, never over 0.37 in it0), and the frozen rule read every drop as a hit. In it0 reflex_v3
                                        # the rot made 10,935 step drops against 469 real damage events, started the 180 degree turn toward a hit again and again, and 31.7 percent of the alive steps
                                        # were turn_hit (344 runs, mean 32 steps, longest 264). A person feels a blow, not the slow rot: only a drop of more than 1 health point in a step is a hit (469 real damage drops, 467 of them over 2, the smallest 1.2)
)

CUBE1 = GameConfigV3V(
    name="cube",
    units_per_m=2.1667,                 # the shipped player box is eyeheight 3.2 plus aboveeye 0.7 = 3.9 units tall (clientgame.cpp newdynent), read as a 1.8 m body: 3.9 / 1.8 = 2.1667 units per human metre
                                        # (the adapter says 2.17). Every metre figure below is a body scaled human metre. The adapter's caps declare units_per_m 2.17, the layer reads that one, angles do not depend on the scale
    eye_height_default=3.2,             # player eyeheight, constant (no crouch in Cube 2005); the obs sends eye_height_now every step (0.2 when dead)
    aim_height=1.95,                    # adapter TARGET_HEIGHT: the box centre of a bscale 10 monster above its feet (eyeheight 2.0 + aboveeye 1.9, halved), inside every monster type's box
    band_m=(3.0, 12.0),                 # small maps and a spawn shotgun: a person closes up beyond about 12 m and backs off only inside 3 m (the starting band of the tight map games)
    fire_tol_deg=3.0,                   # cap, the same as the other games
    move_speed_u_s=22.0,                # the player's maxspeed in units per second (clientgame.cpp newdynent maxspeed 22, physics.cpp moveplayer speed = curtime/1000 x maxspeed): about 10 body scaled human m/s
    vel_scale=22.0,                     # the obs self.vel is the engine's own dimensionless vel (physics.cpp moveplayer: vel is blended toward the unit key direction and the frame displacement is vel x
                                        # curtime/1000 x maxspeed), so 1.0 is full speed, not 1 unit per second. Measured on the it0 streams (9,372 alive step pairs): displacement / 0.1333 s / mean vel read
                                        # 21.9 to 22.2 at the 70th to 90th percentile (the lower ratios are a body held against a wall, vel stays up while the position does not). The reflex own motion term and the speed
                                        # readings multiply the obs vel by this to get units per second (config vel_scale, 1.0 for every other game)
    fire_tol_k=1.5,                     # a person fires when the crosshair is roughly over the target, within about a crosshair's width (as the other games)
    fire_tol_min_deg=0.8,               # floor of the window a hand can hold (0.5 deg tremor), the same value as the other games
    target_halfwidth_m=0.508,           # the hit box is a square of half width radius 1.1 units for a bscale 10 monster (clientgame.cpp radius 1.1, monster.cpp radius x bscale/10, weapon.cpp intersect) = 0.508 human m
    ticks_per_step=1e9,                 # no unseen tick: the hook adds one eighth of the look before each of the 8 frames and the obs is read after the last one. Measured on the connection smoke before any
                                        # development number was counted (analysis/ticks_check.py, group 470900): realised dy = 1.0000 x look this step + -0.0000 x look last step over 1,938 step pairs of reflex_v3,
                                        # and 1.0000 and 0.0000 over 448 pairs of the coach. 1e9 turns the 1/ticks lag term off, as for World of Padman
    next_weapon_on_empty=True,          # next_weapon is the game's own selectgun(): the first other gun with ammo, else the fist, so the reflex can leave an empty or skipped gun
    mag_size=0.0, reload_frac=0.0,      # one ammo pool per gun, no magazine and no reload action in Cube
    skip_weapons=("rocketlauncher",),   # the rocket is a projectile with splash (RL_DAMRAD) that needs a lead and a lob the reflex does not compute and that hurts the shooter close up
    melee_weapons=("fist",),            # the fist reports ammo 1 forever (the game keeps ammo[GUN_FIST] = 1), so it is named and fired only inside melee_range_m
    melee_range_m=1.5,                  # the punch reaches 3 units from the eye (weapon.cpp shoot, punch range) plus the 1.1 unit radius of the target: about 1.4 to 1.9 human m
    stuck_fast_steps=3,                 # a person notices within about half a second that the body is not moving (the frozen rule needs 7 steps, 0.9 s): the value of the other games
    stuck_turn_min_deg=90.0,            # and turns away from the wall or corner (90 to 180 degrees) instead of 30 to 150 or back toward the last seen enemy
)

ALIEN_ARENA = GameConfigV3W(
    name="alien_arena",
    units_per_m=31.111,                 # the shipped player box is mins z -24, maxs z 32 = 56 units tall (p_client.c, the adapter says 32 units per metre by the Quake II convention). As for Xonotic,
                                        # Cube 2 and Red Eclipse the body is read as 1.8 m: 56 / 1.8 = 31.111 units per human metre. Every metre figure below is a body scaled human metre
    eye_height_default=22.0,            # stock pmove viewheight above the origin (p_client.c ent->viewheight = 22); the obs sends eye_height_now every step (-2 when crouched)
    aim_height=4.0,                     # adapter TARGET_HEIGHT: the centre of the player box (-24..32 about the origin), where a shot is traced against the hit volume
    band_m=(3.0, 18.0),                 # a person closes up beyond 18 m and backs off only inside 3 m: the band of the Open Quartz v3 block and of Xonotic (human metres)
    fire_tol_deg=3.0,                   # cap, the same as the other games
    move_speed_u_s=300.0,               # pmove pm_maxspeed 300 (qcommon/pmove.c, the client default remoteserver_runspeed 300): the ACE command value 400 is clamped to it, 9.6 body scaled human m/s
    fire_tol_k=1.5,                     # a person fires when the crosshair is roughly over the target, within about a crosshair's width (as the other games)
    fire_tol_min_deg=0.8,               # floor of the window a hand can hold (0.5 deg tremor), the same value as the other games
    target_halfwidth_m=0.514,           # player box half width 16 units (mins/maxs x and y -16..16) = 0.514 human m. 16.1 deg at 3 m, 4.9 deg at 10 m
    ticks_per_step=1e9,                 # the hook divides the step's look over its 13 or 14 ticks and adds one share per tick, and the obs is read after the last tick (ADAPTER.md sec 8: realised 5.07 deg
                                        # for 5.0, only the 16 bit angle rounding), so no tick is unseen. 1e9 turns the 1/ticks lag term off. Measured on it0 (analysis\ticks_check.py, 28,875 reflex_v3 pairs): realised dy = 0.9999 x look this step + 0.0000 x look last step
    next_weapon_on_empty=True,          # next_weapon is the game's own Cmd_WeapNext_f: it cycles the carried weapons, so the reflex can leave an empty or skipped gun
    mag_size=0.0, reload_frac=0.0,      # no magazine and no reload action in Alien Arena (ammo_mag is always null)
    skip_weapons=("weapon_rocketlauncher", "weapon_smartgun", "weapon_flamethrower", "weapon_minderaser"),
                                        # classnames the hook sends (g_items.c). The rocket and the smart grenade are slow projectiles with splash that need a lead and a lob the reflex does not compute and
                                        # that hurt the shooter close up, the flame thrower is a short lobbed napalm stream, the mind eraser a special weapon. Never fired, passed over by the weapon cycle.
                                        # The blaster, alien blaster, chaingun, disruptor, beamgun and vaporizer are fired
    melee_weapons=("weapon_violator",), # the Violator is the spawn weapon: it hits 6.4 units from the eye (g_weapon.c fire_violator) plus the 16 unit target radius, so it is fired only at melee range
    melee_range_m=0.8,                  # 6.4 + 16 units = 22.4 units = 0.72 human m, so inside about 0.8 m a swing can land
    stuck_fast_steps=3,                 # a person notices within about half a second that the body is not moving (the frozen rule needs 7 steps, 0.9 s): the value of the other games
    stuck_turn_min_deg=90.0,            # and turns away from the wall or corner (90 to 180 degrees) instead of 30 to 150 or back toward the last seen enemy
    hit_drop_min=1.0,                   # it1 (change 1 of 2 allowed, health rot): bodies spawn near 125 health and decay to 100 by 1 point, and the frozen rule read every drop as a hit. In it0 reflex_v3 spent 38.5 percent
                                        # of all its steps in turn_hit (13,869 of 36,000). Step to step drops with no damage_taken event: 2,365, every one exactly 1.0; drops with a damage_taken event: 1,453, median 6.0, only 23 of them at 1.0.
                                        # A person feels a blow, not the slow rot: a drop of at most 1.0 is not a hit (loses 23 of 1,476 real blows)
    hit_evade=True,                     # it2 (change 1 of 2 allowed, standing still after a blow): on the it1 diag (471001 to 471003, k 2, 633 fight rows) the body stood still in 60 to 81 percent of the 5 steps after a
                                        # damage_taken event in every attacker band (0 to 8 m 74, 8 to 15 m 60, 15 to 25 m 81 percent), and 16 of 29 deaths came from an attacker not perceived in the death row or the row before.
                                        # A person who is hit from out of sight keeps strafing while turning toward the blow: hold one strafe key during the hit turn
)

GAME_CONFIGS_V3: dict[str, GameConfigV3] = {"dust_corridor": DUST_CORRIDOR, "cube_2_sauerbraten": CUBE2,
                                         "world_of_padman": WORLD_OF_PADMAN, "red_eclipse": RED_ECLIPSE, "xonotic": XONOTIC,
                                         "cube": CUBE1, "alien_arena": ALIEN_ARENA}
ALL_CONFIGS_V3: dict[str, GameConfigV3] = {**CONFIGS_V3, **GAME_CONFIGS_V3}


def param_hash_v3_games(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and every v3 game config including the two added games, canonical JSON."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3),
                       "games": {k: dataclasses.asdict(v) for k, v in sorted(ALL_CONFIGS_V3.items())}},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()


def param_hash_dust(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and the Dust Corridor block alone, canonical JSON. Unlike param_hash_v3_games() it does
    not move when the Cube 2 block is developed, so it is the hash FREEZE-DUST.json pins."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3), "dust_corridor": dataclasses.asdict(DUST_CORRIDOR)},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()


def param_hash_cube(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and the Cube 2 block alone, canonical JSON. Unlike param_hash_v3_games() it does not move when the
    Dust Corridor block changes, so it is the hash FREEZE-CUBE.json pins."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3), "cube_2_sauerbraten": dataclasses.asdict(CUBE2)},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()


def param_hash_wop(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and the World of Padman block alone, canonical JSON. Like param_hash_dust() and param_hash_cube() it does not
    move when another game's block is developed, so it is the hash FREEZE-WOP.json pins."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3), "world_of_padman": dataclasses.asdict(WORLD_OF_PADMAN)},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()


def param_hash_red_eclipse(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and the Red Eclipse block alone, canonical JSON. Like param_hash_wop() it does not move when another game's
    block is developed, so it is the hash FREEZE-RED_ECLIPSE.json pins."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3), "red_eclipse": dataclasses.asdict(RED_ECLIPSE)},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()


def param_hash_xonotic(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and the Xonotic block alone, canonical JSON. Like param_hash_wop() it does not move when another game's
    block is developed, so it is the hash FREEZE-XONOTIC.json pins."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3), "xonotic": dataclasses.asdict(XONOTIC)},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()


def param_hash_cube1(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and the original Cube (slug cube, 2005) block alone, canonical JSON. Named cube1 because param_hash_cube is the Cube 2
    Sauerbraten hash (90213bfb), which stays untouched. Like param_hash_xonotic() it does not move when another game's block is developed, so it is the hash
    FREEZE-CUBE1.json pins."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3), "cube": dataclasses.asdict(CUBE1)},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()


def param_hash_alien_arena(params: ReflexParamsV3 | None = None) -> str:
    """sha256 of the v3 reflex parameters and the Alien Arena block alone, canonical JSON. Like param_hash_xonotic() it does not move when another game's block is developed, so it is the hash
    FREEZE-ALIEN_ARENA.json pins."""
    blob = json.dumps({"params": dataclasses.asdict(params or PARAMS_V3), "alien_arena": dataclasses.asdict(ALIEN_ARENA)},
                      sort_keys=True, default=list)
    return hashlib.sha256(blob.encode()).hexdigest()


def game_param_hash(game: str):
    """(arm.json key, hash) of the game's own frozen block, or None (Open Quartz keeps param_hash_v3 only). One lookup for every added game, so run.py has
    no game named branch. The keys are the ones the earlier runs wrote: param_hash_dust, param_hash_cube, param_hash_wop, param_hash_red_eclipse, param_hash_xonotic, param_hash_cube1 (the original Cube), param_hash_alien_arena."""
    fn = {"dust_corridor": ("param_hash_dust", param_hash_dust), "cube_2_sauerbraten": ("param_hash_cube", param_hash_cube),
          "world_of_padman": ("param_hash_wop", param_hash_wop), "red_eclipse": ("param_hash_red_eclipse", param_hash_red_eclipse),
          "xonotic": ("param_hash_xonotic", param_hash_xonotic), "cube": ("param_hash_cube1", param_hash_cube1),
          "alien_arena": ("param_hash_alien_arena", param_hash_alien_arena)}.get(game)
    return None if fn is None else (fn[0], fn[1]())
