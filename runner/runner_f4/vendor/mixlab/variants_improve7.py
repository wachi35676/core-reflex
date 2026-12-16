"""handover v7 (arm handover7_v3), arm improvement round 3 of 2026-12-08, the last iteration of the day. New file, registered by name;
variants_improve5.py, variants_improve6.py, coach_v4.py, coach_v5.py and everything frozen stay as they are (their hashes are stamped in
finished runs). Design and evidence: arm-improve-2026-12-08/DESIGN-ARM-IMPROVE-2026-12-08.md, section 10.

handover7 = handover6 (rules W, S, P1, R) with two changes, each read from the round 2 runs:
  R unconditional  the reflex never walks FORWARD on its own in a handover: on a reflex owned step without S legs, a forward move of the
                   reflex while the coach's own move of that step is not forward is replaced by the coach's move (the view, the trigger,
                   crouch, jump and the reflex's strafes stay the reflex's). In round 2 R needed the body to be under fire; the clean runs
                   showed the reflex walking forward on about half its steps when not under fire, into the range where nobody hits.
  coach v5 with skill L only  skill B (break contact at low health) is dropped: after a hand back at low health the body died within
                   40 steps in 27 of 36 cases with B against 35 of 46 without, and on B steps it took more damage and landed fewer hits.

Arms:
  handover7_v3       coach v5 (L) + reflex_v3, rules W, S, P1, R unconditional
  noisehandover7_v3  CONTROL: the same arbitration and the same ownership filters, the uniform random actor in the reflex seat
  coach5l_v3         coach v5 with skill L only, alone (equals the frozen coach step for step on games where L never fires)
"""
from __future__ import annotations

from . import coach_v5
from .arms_ext import REGISTRY
from .variants_improve6 import Handover6, _mk, _mk_coach

COACH_SKILLS_V7: tuple[str, ...] = ("L",)


class Handover7(Handover6):
    name = "handover7"
    r_needs_fire = False
    coach_skills = COACH_SKILLS_V7


REGISTRY["handover7_v3"] = _mk(Handover7)
REGISTRY["noisehandover7_v3"] = _mk(Handover7, noise=True)
REGISTRY["coach5l_v3"] = _mk_coach("coach5l_v3", COACH_SKILLS_V7)
assert coach_v5.SKILLS_V5[0] == "L"
