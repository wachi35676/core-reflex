"""WATCH TOOL for the CORE arms on Open Quartz (scratch, measures nothing).

Plays one CORE arm in a VISIBLE WSLg window (display :0). Own resources: TCP 44840..44858, UDP 44859,
WSL folder /tmp/core-reflex-watch-home. Builds the arm with core_reflex.arms.make_arm and plays through PassHarness.
Usage: watch_core.cmd --arm NAME [--minutes 4] [--speed 1.0]
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "watch"
for k in list(os.environ):
    if k.startswith("UFA_BUG") or k == "UFA_ADAPTER_FIXES":
        del os.environ[k]

from ufa.base import JsonLineChannel, ProcessGroup, find_free_port, run_wsl, win_to_wsl_path   # noqa: E402
from ufa.r1f import launch_f as L                                                                  # noqa: E402
from ufa.r1f.episode_f import classify_hits                                                        # noqa: E402
from ufa.r1f.reward_f import visible_ids                                                           # noqa: E402
from ufa.reflex.machine import memory                                                              # noqa: E402
from oq_trial.arms_base import PassHarness                                                         # noqa: E402
from core_reflex import arms as core_arms                                                         # noqa: E402

STEP_S = 16 / 120.0
LAUNCH_SEED = 3990201
GIB = 1 << 30
ARMS = list(core_arms.ARMS) + ["reflex_v1"] + list(core_arms.ARMS_V2) + list(core_arms.ARMS_V3)


def describe(name: str) -> str:
    if name.endswith(("_v1", "_v2", "_v3")):
        ver, name = name[-2:], name[:-3]
        return f"({ver}) " + describe(name)
    if name == "reflex":
        return "programmed human limited reflex alone\n(no training, perceived list only)"
    if name == "coach":
        return "frozen coach alone"
    if name == "handover":
        return "coach decides; reflex takes full control\nfrom R3_ENGAGE until 6 quiet steps"
    whole = name.startswith("fixall")
    w = int(name[6 if whole else 3:]) / 100.0
    what = "the whole action" if whole else "view and trigger"
    return (f"each step a coin gives the coach {what}\nwith chance {w:.2f}, else the reflex"
            + ("" if whole else "\ncoach always moves"))


def oq_adapter():
    from ufa.adapters.open_quartz import adapter as OQ

    class _Display:
        def env(self):
            return {"DISPLAY": ":0"}

    class WatchOQ(OQ.OpenQuartzAdapter):
        PORTS, UDP, HOME = (44840, 44858), 44859, "/tmp/core-reflex-watch-home"

        def launch(self, seed, config=None):
            self.config = {"map": "void1", "bots": 3, "skill": 1, "maxplayers": 4, "warm_frames": 8, "max_steps": 0,
                           "mode": "deathmatch 1; coop 0; teamplay 0; fraglimit 0; timelimit 0; noexit 0",
                           "connect_timeout": 60.0, **(config or {})}
            self._fix = OQ.enabled_groups(config)
            port = find_free_port(*self.PORTS)
            run_wsl(f"rm -rf {self.HOME}; mkdir -p {self.HOME}", timeout=30)
            self.progs_sha256 = None
            self._procs = ProcessGroup(label="open_quartz_corewatch")
            self._xvfb = _Display()
            env = {"DISPLAY": ":0", "UFA_PORT": str(port), "LIBGL_ALWAYS_SOFTWARE": "1"}
            base, binary = win_to_wsl_path(OQ.BASEDIR), win_to_wsl_path(OQ.BINARY)
            if run_wsl(f"test -x {OQ.MIRROR}/openquartz-ufa-glx", timeout=60).returncode == 0:
                base, binary = OQ.MIRROR, f"{OQ.MIRROR}/openquartz-ufa-glx"
            proc = self._procs.start(
                [binary, "-openquartz", "-basedir", base, "-userdir", self.HOME, "-nosound", "-nocdaudio",
                 "-window", "-width", "960", "-height", "720", "+set", "vid_fullscreen", "0", "+set", "v_hwgamma", "0",
                 "+set", "vid_mouse", "0", "+set", "port", str(self.UDP), "+maxplayers", str(int(self.config["maxplayers"]))],
                wsl=True, env=env, cwd=base, log_path=self.config.get("log_path"))
            self.proc = proc
            self._ch = JsonLineChannel.connect("127.0.0.1", port, timeout=float(self.config["connect_timeout"]),
                                               io_timeout=120.0, alive=lambda: proc.poll() is None)
            self._apply_mode()
            self._raw(f"R {int(seed) & 0x7fffffff} {self.config['map']} 0 0", timeout=120.0)

    return WatchOQ()


class Panel:
    def __init__(self, title: str) -> None:
        try:
            import tkinter as tk
            self.root = tk.Tk()
            self.root.title(title)
            self.root.attributes("-topmost", True)
            self.root.geometry("+1010+60")
            self.var = tk.StringVar(value="starting ...")
            tk.Label(self.root, textvariable=self.var, justify="left", font=("Consolas", 12), bg="#111", fg="#eee",
                     padx=12, pady=10).pack()
            self.root.update()
        except Exception:                                                # noqa: BLE001
            self.root = None

    def show(self, text: str) -> None:
        if self.root is not None:
            try:
                self.var.set(text)
                self.root.update()
            except Exception:                                            # noqa: BLE001
                self.root = None

    def close(self) -> None:
        if self.root is not None:
            try:
                self.root.destroy()
            except Exception:                                            # noqa: BLE001
                pass


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices=ARMS)
    ap.add_argument("--minutes", type=float, default=4.0)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--episode-steps", type=int, default=1000)
    args = ap.parse_args()
    v, p = memory()
    if v is None or p is None or p < 10 * GIB or v < 15 * GIB:
        print(f"memory too low (virtual {v}, physical {p}); not launching", flush=True)
        return 3
    run_dir = HERE / "runs" / f"{args.arm}-{time.strftime('%Y%m%d-%H%M%S')}"
    run_dir.mkdir(parents=True, exist_ok=True)
    arm = core_arms.make_arm(args.arm, LAUNCH_SEED)
    arm.launch_seed = LAUNCH_SEED
    adapter = oq_adapter()
    print(f"launching open_quartz (visible), arm {args.arm}", flush=True)
    env, rec = L.make_env("open_quartz", arm.aim_version, LAUNCH_SEED, run_dir, adapter=adapter)
    arm.bind(env, env.capabilities())
    harness = PassHarness(arm)
    panel = Panel(f"CORE exploration, {args.arm}")
    tot = {"steps": 0, "enemy_steps": 0, "fired": 0, "hits": 0, "kills": 0, "deaths": 0, "reflex_steps": 0}
    t_end = time.time() + args.minutes * 60.0
    ep = 0
    try:
        while time.time() < t_end:
            seed = LAUNCH_SEED + ep
            arm.reset(seed)
            harness.reset(seed)
            obs = env.reset(seed)
            for t in range(1, args.episode_steps + 1):
                t0 = time.time()
                alive = (obs.get("self") or {}).get("alive")
                vis = visible_ids(obs)
                if alive is False:
                    arm.dead_step()
                a = harness.act(obs, arm)
                nobs, events = env.step(a)
                ap_ = env.last_applied
                fire = bool(ap_ is not None and getattr(ap_, "fire", 0)) and alive is not False
                hits = classify_hits(events, obs)["hits"]
                kills = sum(1 for e in events or [] if isinstance(e, dict) and e.get("type") == "kill"
                            and e.get("source") == "self")
                died = alive is True and (nobs.get("self") or {}).get("alive") is False
                owner = (arm.info or {}).get("owner", "?")
                tot["steps"] += 1
                tot["fired"] += fire
                tot["enemy_steps"] += bool(vis)
                tot["hits"] += hits
                tot["kills"] += kills
                tot["deaths"] += died
                tot["reflex_steps"] += owner == "reflex"
                state = "DEAD" if alive is False else ("ENEMY IN VIEW" if vis else "no enemy in view")
                line = (f"ep {ep} step {t:4d}  {state:16s}  {'FIRE' if fire else '    '}"
                        f"{'  HIT x%d' % hits if hits else ''}{'  KILL' if kills else ''}{'  DIED' if died else ''}")
                left = max(0, int(t_end - time.time()))
                text = (f"CORE EXPLORATION, NOT A RESULT\narm: {args.arm}\n{describe(args.arm)}\n\n"
                        f"{line}\nstep owner: {owner}\n\n"
                        f"enemy in view  {tot['enemy_steps']:5d} steps\nfired          {tot['fired']:5d}\n"
                        f"hits           {tot['hits']:5d}\nkills          {tot['kills']:5d}\n"
                        f"deaths         {tot['deaths']:5d}\nreflex owned   {tot['reflex_steps']:5d} steps\n\n"
                        f"ends in {left // 60}:{left % 60:02d}")
                try:
                    adapter._raw("D", timeout=30.0)
                except Exception:                                        # noqa: BLE001
                    pass
                panel.show(text)
                if hits or kills or died or t % 15 == 0:
                    print(f"{line}  owner={owner}  ({(time.time() - t0) * 1000:.0f} ms/step)", flush=True)
                obs = nobs
                if (obs.get("episode") or {}).get("done") or time.time() >= t_end:
                    break
                dt = STEP_S / max(args.speed, 0.01) - (time.time() - t0)
                if dt > 0:
                    time.sleep(dt)
            ep += 1
    except KeyboardInterrupt:
        print("stopped by Ctrl+C", flush=True)
    except Exception as e:                                               # noqa: BLE001
        print(f"run ended: {type(e).__name__}: {str(e)[:200]}", flush=True)
    finally:
        print(f"TOTAL {tot}", flush=True)
        panel.close()
        try:
            L.close_launch(env, rec)
        except Exception:                                                # noqa: BLE001
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
