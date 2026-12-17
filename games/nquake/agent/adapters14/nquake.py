"""nQuake lane wrapper, built BESIDE the shipped adapter (ufa.adapters.nquake.adapter, which stays unedited and already carries its contract 1.4 code in c14.py).

Why this exists. The shipped adapter fixes its hook port at construction time (self.port = PORT_BASE, 40800) and writes its settings to ONE shared file
{data}/qw/server.cfg on every launch. CORE needs two things the shipped code does not offer:
  1. a lane of its own (TCP 45720..45739) that run.py can move per unit (--tcp-lo and --tcp-hi), so several units can play side by side;
  2. no two servers writing the same server.cfg (a truncating write while a second server reads it would give that server a partial config).

What it does. ``NQuake14Adapter`` is the shipped adapter plus two launch time steps and nothing else:
  * ``self.port`` is the first port of this module's PORT_BLOCK (core_reflex isolation sets PORT_BLOCK, as for every other game). The hook listens on that
    port and the mvdsv UDP server on port + 1, so a unit needs two ports of its block.
  * the data directory is a private copy of the clean build data (/root/ufa-R63090/data, 101 MB) at /root/ufa-R63090-lane<port>/data, made once per port.
    The copy is checked against the clean build: mvdsv and qw/qwprogs.so must have the same sha256 as the source, else the launch refuses. The shipped adapter's own
    ``data_root`` config key carries it. The settings text, the maps, the waypoint files and the game module are the shipped ones.
No observation, action or game rule is touched.
"""
from __future__ import annotations

from typing import Any, Mapping

from ufa.adapters.nquake import adapter as _base
from ufa.base import run_wsl

PORT_BLOCK = (40800, 40820)          # replaced by the lane (core_reflex isolation.apply sets this module's constant)
SRC = f"{_base.BUILD}/data"
_CHECKED: set[int] = set()


def lane_data(port: int) -> str:
    """The private data directory of the unit whose hook port is ``port``, made and checked on first use in this process."""
    dst = f"{_base.BUILD}-lane{port}/data"
    if port in _CHECKED:
        return dst
    files = ("mvdsv", "qw/qwprogs.so")
    sums = "sha256sum " + " ".join(f"{{d}}/{f}" for f in files)
    r = run_wsl(f"set -e; if [ ! -x {dst}/mvdsv ]; then rm -rf {dst}; mkdir -p {dst}; cp -a {SRC}/. {dst}/; fi; "
                + sums.format(d=SRC) + "; " + sums.format(d=dst), timeout=240, check=True)
    rows = [ln.split()[0] for ln in r.stdout.splitlines() if ln.strip()]
    if len(rows) != 4 or rows[:2] != rows[2:]:
        raise RuntimeError(f"nquake lane copy {dst} is not the clean build: {rows}")
    _CHECKED.add(port)
    return dst


class NQuake14Adapter(_base.NQuakeAdapter):
    """The shipped adapter on a CORE lane port with a private, checked copy of the clean data directory."""

    def launch(self, seed: int, config: Mapping[str, Any] | None = None) -> None:
        self.port = int(PORT_BLOCK[0])
        cfg = dict(config or {})
        cfg["data_root"] = lane_data(self.port)
        super().launch(seed, cfg)


ADAPTER_CLASS = NQuake14Adapter
