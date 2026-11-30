"""Renderer choice for the browser games (student, 2026-11-26 about 12:05: "Use the graphics card", H487).

The browser game adapters in D:/wt/r1c-prep (never edited) start headless Edge with software rendering, --use-angle=swiftshader and
--enable-unsafe-swiftshader. One such game alone takes about 80 percent of the 12 CPUs, so the CPU rule of the shared gate lets nothing
else start beside it. This module rewrites the Edge command line at the one place every adapter starts it, ufa.base.ProcessGroup.start,
and only when the game's games.py entry (or CORE_RENDER for a development proof) asks for "gpu":

  swiftshader (default)  nothing is changed, the command line stays exactly the adapter's own
  gpu                    the two SwiftShader flags (and any --use-gl=swiftshader) are removed and --use-angle=d3d11 is added, so Edge
                         renders on the graphics card through ANGLE on Direct3D 11

It changes only how the page is drawn, never what the game computes. Whether that holds for a game is PROVEN per game on development
groups before a test run uses it (observations and actions identical, H487). A game that fails keeps swiftshader.
"""
from __future__ import annotations

import os
from typing import Any, Sequence

MODES = ("swiftshader", "gpu")
SOFT = ("--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--use-gl=swiftshader", "--use-angle=swiftshader-webgl")
_installed: str | None = None


def is_browser(argv: Sequence[str]) -> bool:
    return bool(argv) and str(argv[0]).lower().replace("\\", "/").rsplit("/", 1)[-1] in ("msedge.exe", "chrome.exe", "msedge", "chrome")


def rewrite(argv: Sequence[str], mode: str) -> list[str]:
    """The Edge command line for the mode. Non browser commands and the default mode are returned unchanged."""
    a = list(argv)
    if mode != "gpu" or not is_browser(a):
        return a
    out = [x for x in a if x not in SOFT and not str(x).startswith("--use-angle=")]
    return [out[0], "--use-angle=d3d11"] + out[1:]          # right after the executable, so the url stays the last argument


def mode_for(spec: dict[str, Any] | None) -> str:
    m = os.environ.get("CORE_RENDER") or (spec or {}).get("render") or "swiftshader"
    if m not in MODES:
        raise SystemExit(f"render mode {m!r} is not one of {MODES}")
    return m


def install(mode: str) -> str:
    """Wrap ufa.base.ProcessGroup.start once in this process. Returns the mode in force."""
    global _installed
    if mode == "swiftshader" or _installed == mode:
        _installed = _installed or mode
        return mode
    from ufa import base
    orig = base.ProcessGroup.start

    def start(self, argv, *a, **kw):
        return orig(self, rewrite(argv, mode), *a, **kw)

    start.__wrapped__ = orig
    base.ProcessGroup.start = start
    _installed = mode
    return mode
