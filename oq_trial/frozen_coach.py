"""Load the frozen coach (GeneralFighterFourthCheck, freeze b8b5258) from the round2-open worktree against the
identical r1c-prep copies of its relative imports. Verifies every hash first. Exploration trial 2026-11-25."""
from __future__ import annotations

import hashlib
import importlib
import importlib.util
import sys
from pathlib import Path

R2 = Path(r"C:\Users\wasif\Documents\GitHub\thesis-env-eval-round2open\ufa\coach")
PREP = Path(r"D:\wt\r1c-prep\ufa")
RAW = {"coach_fighter.py": "49843e0cfd5e353de36e16c2ffa0165aca4269c8dd3ea37386e39d03921407fe",
       "coach_v3_counting.py": "c8d72ce9120abdfd2c81e855f54e9b9c79abd7a5f2d427a07b7b74aa9c5c9450"}
LF8 = {"contract.py": "5c5b9c55", "coach/coach_v2.py": "2bb9c4fc", "coach/coach_v3.py": "15440512",
       "coach/coach.py": "559f4cbd"}
_loaded: dict = {}


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def hashes() -> dict:
    out = {"raw_round2open": {}, "lf_prep": {}}
    for f in RAW:
        out["raw_round2open"][f] = _sha((R2 / f).read_bytes())
    for f in LF8:
        out["lf_prep"][f] = _sha((PREP / f).read_bytes().replace(b"\r", b""))[:8]
    return out


def verify() -> dict:
    h = hashes()
    for f, want in RAW.items():
        if h["raw_round2open"][f] != want:
            raise RuntimeError(f"{f}: raw sha256 {h['raw_round2open'][f]} != frozen {want}")
    for f, want in LF8.items():
        if h["lf_prep"][f] != want:
            raise RuntimeError(f"{f}: LF sha256 prefix {h['lf_prep'][f]} != {want}")
    return h


def load():
    if "cls" in _loaded:
        return _loaded["cls"]
    verify()
    import ufa.coach  # noqa: F401  r1c-prep package (PYTHONPATH)
    importlib.import_module("ufa.contract")
    importlib.import_module("ufa.coach.coach_v2")
    importlib.import_module("ufa.coach.coach_v3")
    for fname, mname in (("coach_v3_counting.py", "ufa.coach.coach_v3_counting"),
                         ("coach_fighter.py", "ufa.coach.coach_fighter")):
        spec = importlib.util.spec_from_file_location(mname, R2 / fname)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[mname] = mod
        spec.loader.exec_module(mod)
    mod = sys.modules["ufa.coach.coach_fighter"]
    _loaded["mod"] = mod
    _loaded["cls"] = mod.GeneralFighterFourthCheck
    return _loaded["cls"]


def make_coach(caps, seed):
    cls = load()
    return cls(caps, seed=int(seed), keep_trace=True, nav_hint=None)


def fingerprint() -> str:
    load()
    return _loaded["mod"].coach_fingerprint()
