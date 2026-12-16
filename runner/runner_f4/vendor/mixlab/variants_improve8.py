"""handover v8 (arm handover8_v3), arm improvement 2026-12-08, written after round 3. New file, registered by name; every earlier file stays as
it is. Design and evidence: arm-improve-2026-12-08/DESIGN-ARM-IMPROVE-2026-12-08.md, section 11.

handover8 = handover5's rules (W, S0, S1, S2, P1; P2 off as since round 2) on coach v5 with skill L only (the L fix and E, no B), and NO rule R.
It is the round 1 mix that met the kills bar on claude_of_duty, with the defect of coach v4 that switched the bare hands rule off for the
rest of an episode (xo_beta, 11 of 18 episodes) repaired. On a game where neither P2 nor L ever acts it plays exactly as handover5_v3.

Arms:
  handover8_v3       coach v5 (L) + reflex_v3, rules W, S, P1
  noisehandover8_v3  CONTROL: the same arbitration and the same ownership filters, the uniform random actor in the reflex seat
The lone coach of the same version is coach5l_v3 (variants_improve7.py).
"""
from __future__ import annotations

from .arms_ext import REGISTRY
from .variants_improve6 import Handover6, _mk


class Handover8(Handover6):
    name = "handover8"
    rule_r = False
    coach_skills = ("L",)


REGISTRY["handover8_v3"] = _mk(Handover8)
REGISTRY["noisehandover8_v3"] = _mk(Handover8, noise=True)
