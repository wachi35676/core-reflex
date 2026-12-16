# VIEW FIX COPY (2026-12-16) made by make_vf_drivers.py; every change is in drivers.diff
r"""Definitions for the nquake refill round 2 drivers (2026-12-16), the counterpart of defs_nqm8.py: the armed 49 (frozen 30, confirmed spare
NQ9-R02, 18 new) read from the refill spec at the build commit, and the worktree, import and spec checks."""
import json
import subprocess
import sys

BWT = r"D:\wt\bugs-nquake-viewfix"
TAG = "85f9c829fe0ee92a7995340fa47146216f743744"
BASE = "bugs-nquake-freeze2"
B = "ufa/adapters/nquake/bugs/"
SPEC_REL = B + "armed_set-viewfix-2026-12-16.json"
KEY_FILES = ["ufa/__init__.py", "ufa/adapters/__init__.py", "ufa/adapters/nquake/__init__.py", B + "__init__.py", B + "custom_2026_12_09.py",
             B + "custom_refill2_2026_12_15.py", B + "armed_set_2026-12-09.json", SPEC_REL, "bugs-work/more9/nq9_harness.py"]
KEY_DIRS = ["ufa/bugs"]
NOT_IMPORTED = ["ufa.adapters.nquake.bugs.custom_2026_12_03", "ufa.adapters.nquake.bugs.custom"]


def show(rev, rel):
    return json.loads(subprocess.run(["git", "-C", BWT, "show", f"{rev}:{rel}"], capture_output=True, check=True).stdout)


_S, _F = show(TAG, SPEC_REL), show(BASE, B + "armed_set_2026-12-09.json")
NEW = [c["id"] for c in _S["causes"][64:]]
_C = {c["id"]: c["class"] for c in _S["causes"]}
CLS = {b: _C[b] for b in _S["armed"]}
assert _S["causes"][:64] == _F["causes"] and len(NEW) == 18 and list(CLS) == _F["armed"] + ["NQ9-R02"] + NEW and len(CLS) == 49


def check_worktree():
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--"] + KEY_FILES + KEY_DIRS).returncode != 0:
        raise SystemExit("refused: a key file of the refill worktree differs from the build commit")
    same = [p for p in KEY_FILES if p not in (SPEC_REL, B + "custom_refill2_2026_12_15.py")] + KEY_DIRS
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", BASE, TAG, "--"] + same).returncode != 0:
        raise SystemExit("refused: a frozen key file differs between the freeze tag and the build commit")
    unt = subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--"] + KEY_DIRS, capture_output=True, text=True).stdout.strip()
    if unt:
        raise SystemExit(f"refused: untracked files under {KEY_DIRS}: {unt}")


def check_imports():
    bad = [m for m in NOT_IMPORTED if m in sys.modules]
    if bad:
        raise SystemExit(f"refused: a file outside the set was imported: {bad}")


def check_against_tag():
    return {c["id"]: ("C" if c["tier"] == "complex" else "S") for c in _S["causes"] if c["id"] in CLS}, [c["id"] for c in _S["causes"]]
