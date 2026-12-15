r"""REFILL COPY (irr_chung, 2026-12-14 brief, written 2026-12-15) of mix_icm8_rl_run.py (sha256 8113c8d92062f18f344909e5376d1bf3ed1442fe44db6be87be4756232b6c27b). Changes, nothing else:
  (1) BUGS_WT = the refill worktree D:\wt\bugs-irr_chung-refill, SPEC_REL = armed_set-refill-2026-12-14.json, pinned at the refill build
      commit 44024d758626ffefa5aa621c1b8d9821cd09cd53 (TAG names that commit; live_ic10.py, heights_ic10.py and the adapter files are read at it and equal the
      freeze tag's blobs, their LF pins unchanged);
  (2) the patched build is the refill build D:\fps-slr\bugs-2026-12\irr_chung\refill-2026-12-14\patched\A\game (tree ba87b512..., DLL 122b6584...: the frozen patched A tree
      8da3199e with only my_irr_wrapper.dll replaced by the refill proxy), read from the spec's builds.refill; the clean pin unchanged;
  (3) check_armed: defs_icm8 still checks the FROZEN worktree and tag; the armed list is the refill spec's 29 ids = the 12 frozen armed
      ids of tag bugs-irr_chung-freeze1 (asserted equal, the 27 frozen causes asserted unchanged and first) followed by the 17 IC-RF ids;
  (4) MIX_WT points at the ORIGINAL driver worktree (absolute), since this copy lives elsewhere;
  (5) DRIVER_VERSION; ALLOWED narrowed to RL2 565406..565411 and RLP 565412..565417;
  (6) check_armed imports defs_icm8 from the ORIGINAL driver folder (absolute).
Original docstring follows.

EIGHT ARM check on irr_chung freeze1 (2026-12-13, D25, D27, D82, D83, D86 and D87 of DECISIONS-LOG-2026-12-08.md): a port of
mix_rpm8_run.py (red_planet_rampage, also a core-verify-arch archive game) to IRR CHUNG (FreeBASIC plus Irrlicht, native Windows, hidden
800x600 window, every episode a fresh game process), on the game path the runner F3 registry plays (D:\wt\core-reflex-runner, branch
runner-f3 at 5032610, runner_f3/registry_f3.py entry "irr_chung", F3.4): the frozen archive CORE runner core_reflex.run.main of
D:\wt\core-verify-arch\irr_chung (the runner's default archive for this game; every core_reflex/*.py of it hashed before import and after
the run, asserted unchanged), r1c-prep's ufa (its irr_chung adapter.py, __init__.py, hook/hook.c and hook/apply.py asserted equal, after
line endings, to their blobs at the freeze tag), the plan adapter adapters14.irr_chung (contract 1.4), restart off (archive games.py), and
the registry's lane A (PORTS (46080, 46090), half of the archive lane 46080..46099; set in memory on the archive's games entry exactly as
run_f3 does for a lane, ports only). Then:
  - armed: plan launch_config gains game_dir (D:\fps-slr\bugs-2026-12\irr_chung\ic10\patched\A\game, build b2, the registry's lane A
    launch value) and ufa_bugs (the 12 armed ids in spec order);
  - disarmed: plan launch_config gains game_dir (patched A) and ufa_bugs [] (registry_f3 "disarmed": "empty_list"). By D82 and D83 THIS IS
    THE CLEAN SIDE of every comparison of this game ("irr_chung clean side runs as b2 with --bugs none"), never the archive clean run;
  - clean: archive launch_config unchanged (no game_dir, no ufa_bugs; the adapter applies and uses the CORE work copy
    D:\fps-slr\adapters\work\R61954\game, whose four pins run.py itself checks at launch through the plan's clean_files). Used ONLY for the
    descriptive proof-pin leg (the archive pin carries the shipped hook's fixed height offset, D82);
  - check_launch_config narrowed (armed/disarmed) to remove ONLY game_dir and ufa_bugs after asserting their exact values and asserting no
    bug_obs, bugs_obs, claim_items, layer_inputs, rt, src_root, tree, binary.

THE CHANNEL (registry hook "channel_install", as runner F3): the pinned bugs-work/ic10/live_ic10.py of the bug job (LF sha256 b3d1190a,
equal to its blob at the tag) is loaded by path and its install_channel() run: it copies the hook reply key "bc" (cause numbers of armed
causes whose gate passed at this step) into obs extra.ufa_chan ([] when absent) and keeps the raw "ba" (the armed list the hook read from
UFA_BUGS) on the adapter. Recorder only; no arm, mix module, runner or contract code reads extra.ufa_chan. The plan adapter class must be a
subclass of the patched ufa.adapters.irr_chung.adapter.IrrChungAdapter carrying the _ic10_chan flag.

Changes against a plain archive run, nothing else in play:
  1. THE ARM MODULES (D25): the eight mixlab files of D:\wt\core-reflex-mix-improve at 193ff01, VENDORED in this branch (vendor_d25/mixlab,
     LF normalized hashes checked against ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2 before import, after import and after run).
  2. ARMING PROOF PER LAUNCH AND PER RESET (every reset starts a fresh game process).
     - before every launch the served folder is hashed (patched A tree 8da3199e, the spec's builds.patched.sha256, armed and disarmed; the
       work copy's four pinned files for clean) and the adapter module's PORTS must equal the lane; a "launch" row records the adapter
       config (game_dir, ufa_bugs) against the asked values;
     - ufa.base.ProcessGroup.start is wrapped (record only, as live10.py and live_ic10.py did): the executable path and the UFA_BUGS value
       the game process is really given; after EVERY reset() the row requires exactly one new start in this reset, the exe
       irr_chung.exe under the asked folder, UFA_BUGS equal to the 12 ids joined by commas (armed), "" (disarmed) or unset (clean), and the
       hook's own read back "ba" of the reset reply equal to the 12 channel numbers sorted (armed) or absent (disarmed, clean); the "ba"
       changes counted by install_channel over the episode just ended must be 0 (checked at the next reset and after the run);
       one "launch" row per launch and one "reset" row per reset in <arm>/arming.jsonl; any failure closes the adapter and refuses.
  3. THE D82 HEIGHTS GUARD after the run (a port of runner F3 hooks_f3.post_run_check, fail closed): the pinned heights_ic10.py (LF sha256
     c06b7cc7, equal to its blob at the tag) classifies the step 0 monster heights of every stream of the arm folder (on a temporary copy of
     this arm's streams), and the NEW segment of the served folder's hook.log (<game_dir>\..\hook.log, its size taken before the run) is
     read. Armed and disarmed pass only if every stream is "canon", the new segment holds at least as many "IC10 myy candidates=" lines as
     streams written by this process, and no "candidates=0" line; any error fails it. The shipped clean hook logs no IC10 line, so for the
     clean pin only the canonical heights are required (the log lines are recorded). On the clean pin (a descriptive leg, D82) a failed guard is
     only recorded (HEIGHTS-NOTE.json). Armed or disarmed, a failed guard writes VOIDED-heights.json in the arm folder and the run exits rc 6 (the batch then stops; a voided arm is renamed .void-<time>, never deleted, before any rerun).
  4. --mode armed|disarmed|clean, this check's groups and output root, the shared launch gate in place of the archive memory floor.
bug_obs, bugs_obs, claim_items are never set. hook apply is never reverted.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

GAME = "irr_chung"
for _k in [k for k in os.environ if k.startswith("UFA_BUG") or k in ("UFA_ADAPTER_FIXES", "CORE_TEST_RUN", "CORE_GATE_SMOKE", "CORE_GATE_EXCLUSIVE")]:
    os.environ.pop(_k)                                       # as live_ic10.py: the game process inherits os.environ under the adapter's env
ARCH = Path(r"D:\wt\core-verify-arch\irr_chung")
BUGS_WT = Path(r"D:\wt\bugs-irr_chung-refill")   # REFILL
SPEC_REL = "ufa/adapters/irr_chung/bugs/armed_set-refill-2026-12-14.json"   # REFILL
TAG = "44024d758626ffefa5aa621c1b8d9821cd09cd53"   # REFILL: the refill build commit
TAG_COMMIT = "44024d758626ffefa5aa621c1b8d9821cd09cd53"
FROZEN_WT = Path(r"D:\wt\bugs-irr_chung")
FROZEN_TAG = "bugs-irr_chung-freeze1"
FROZEN_SPEC_REL = "ufa/adapters/irr_chung/bugs/armed_set_2026-12-10.json"
_TAGSPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
PATCHED_TREE_SHA = _TAGSPEC["builds"]["refill"]["sha256"]   # REFILL build
assert PATCHED_TREE_SHA == "ba87b5123eab3945bcae89cb0366e1db4bc3190808f0c823f451c90ef720a8a9", PATCHED_TREE_SHA
assert _TAGSPEC["builds"]["refill"]["game_dir"] == r"D:\fps-slr\bugs-2026-12\irr_chung\refill-2026-12-14\patched\A\game"
PATCHED_DLL_SHA = _TAGSPEC["builds"]["refill"]["my_irr_wrapper.dll"]
assert PATCHED_DLL_SHA == "122b6584f386713517e0a10c108ed27198805beeda58bcb88599939bef9a3e36", PATCHED_DLL_SHA
PATCHED_GAME = Path(r"D:\fps-slr\bugs-2026-12\irr_chung\refill-2026-12-14\patched\A\game")          # REFILL build (the frozen patched A tree with the refill proxy)
CLEAN_GAME = Path(r"D:\fps-slr\adapters\work\R61954\game")
CLEAN_PINS = {"irr_chung.exe": "7c07d657dbd50a374f70324bd8501c60aa12da7d96e4df90c811136bd90757ce",
              "my_irr_wrapper.dll": "ef28a2bf9c80cac5dc030fd17f1677e40f200175f5361487f819237f8d707e68",
              "my_irr_wrapper_orig.dll": "de01188f932b63a0c801a06ce142e73acc7665e1e8beab6d018202374d3173ff",
              "Irrlicht.dll": "1b575a6408e6357695116ede8b45478a021f01bc22cac82a6c5ecdeb74455b10"}
EXE = "irr_chung.exe"
GATE = Path(r"D:\wt\core-reflex\core_reflex\launch_gate.py")
OUT_BASE = Path(r"D:\fps-slr\core-mix-2026-12-06\irr_chung\8arms-2026-12-10")
LANE = {"PORTS": (46080, 46090)}
ARCHIVE_LANE = {"PORTS": (46080, 46100)}
LIVE = {"path": BUGS_WT / "bugs-work/ic10/live_ic10.py", "rel": "bugs-work/ic10/live_ic10.py",
        "lf_sha256": "b3d1190a54f12ea7708739a91df20088924ac0463de36a22859c600900c1e78a"}
HEIGHTS = {"path": BUGS_WT / "bugs-work/ic10/heights_ic10.py", "rel": "bugs-work/ic10/heights_ic10.py",
           "lf_sha256": "c06b7cc7199bd4c369c184b08c272f8b3d6f4d274c74c95ad10f3a113a771696"}
PY = r"C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
NOWIN = 0x08000000 if os.name == "nt" else 0
# named in SEED-LEDGER-CORE.md before any run: NEW DEV block ICM8 = 535456, 535457, 535458, 535459, 535465, 535466 (launch 5354569) in
# the free development tier B+60000..B+60069 (B = 475400), all six listed unused by the bug job's closing record; proofs replay the
# SPENT unit 535450 e0..e2 only (launch 5354509, the bug job's L10b first group)
ALLOWED = [range(565406, 565418)]   # REFILL: RL2 565406..565411 and RLP 565412..565417 only;   # BUGFIX COPY (D153): relabel tier RL1, RL2, RLP only; original line: [range(535456, 535460), range(535465, 535467), range(535450, 535451)]
DRIVER_VERSION = "REFILL COPY of mix_icm8_rl_run (2026-12-15, irr_chung IC10 + ICRF refill build ba87b512)"
MIX_WT = Path(r"D:\wt\core-reflex-mix-irr_chung-8arms\vendor_d25")   # REFILL: absolute (original worktree)
ADAPTER_FILES = ["ufa/adapters/irr_chung/adapter.py", "ufa/adapters/irr_chung/__init__.py", "ufa/adapters/irr_chung/hook/hook.c",
                 "ufa/adapters/irr_chung/hook/apply.py"]
# ARM-IMPROVE-RESULTS-2026-12-08.md section 7.2, column "sha256 LF normalized"
ARM_PINS = {
    "variants_improve8.py": "c02e551744daac509f61409c1b86b0561749356aa4c2a3f55ca18f50d647b35e",
    "variants_improve7.py": "81f233d1408d6e372f12248829061662efb3a3a16db07653c9e8a603516832d3",
    "variants_improve6.py": "13875f4eefa27db299b84ad1695bd547891a392b3fb93de5f0a04a7e022283d9",
    "variants_improve5.py": "dc924de9f1df4cc03d51dd29766a377b1607c5a8b491cfb95c13d6e53d0e140a",
    "coach_v5.py": "7556baeeb1b06405a6b1c400910321c01b1dc62432635c5d36eb23c999c9be87",
    "coach_v4.py": "244ad8d48102cd115225c3d34dabb530b5b547b61b02f41a7007df0c9b011e63",
    "arms_ext.py": "4e992f291a9ae43d1d03590981078c81183fdb76ae426ebbd54ea9203f03f419",
    "__init__.py": "46bc0c8051ece4fe0ca2d4b4cc4f696e0813b17cd6e130a23cc76094a8de65df",
}


def arm_pins() -> dict:
    got = {f: hashlib.sha256((MIX_WT / "mixlab" / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in ARM_PINS}
    bad = {f: got[f] for f in ARM_PINS if got[f] != ARM_PINS[f]}
    extra = sorted(p.name for p in (MIX_WT / "mixlab").glob("*.py") if p.name not in ARM_PINS)
    if bad or extra:
        raise SystemExit(f"refused: arm module hash mismatch against ARM-IMPROVE-RESULTS section 7.2: {bad} extra {extra}")
    return got


def archive_hashes() -> dict:
    """LF sha256 of every core_reflex/*.py of the archive (recorded; asserted unchanged after the run)."""
    return {p.name: hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in sorted((ARCH / "core_reflex").glob("*.py"))}


def tree_sha(root: Path) -> str:
    """core_reflex.run._tree_sha form (the form of the spec's builds.patched.sha256)."""
    h = hashlib.sha256()
    for f in sorted(x for x in Path(root).rglob("*") if x.is_file()):
        h.update(f.relative_to(root).as_posix().encode("utf-8") + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


def fsha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def verify_served(mode: str) -> dict:
    if mode in ("armed", "disarmed"):
        got = {"patched_tree": tree_sha(PATCHED_GAME), "patched_dll": fsha(PATCHED_GAME / "my_irr_wrapper.dll")}
        want = {"patched_tree": PATCHED_TREE_SHA, "patched_dll": PATCHED_DLL_SHA}
    else:
        got = {f"clean_{k}": fsha(CLEAN_GAME / k) for k in CLEAN_PINS}
        want = {f"clean_{k}": v for k, v in CLEAN_PINS.items()}
    bad = {k: got[k][:12] for k in want if got[k] != want[k]}
    if bad:
        raise SystemExit(f"refused: served files differ from their pins: {bad}")
    return got


def pinned_tool(t: dict) -> str:
    """A bug job tool used by this driver: its LF sha256 equals the registry pin AND its blob at the freeze tag."""
    got = hashlib.sha256(Path(t["path"]).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    blob = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{t['rel']}"], capture_output=True, check=True, creationflags=NOWIN).stdout
    at = hashlib.sha256(blob.replace(b"\r\n", b"\n")).hexdigest()
    if got != t["lf_sha256"] or at != t["lf_sha256"]:
        raise SystemExit(f"refused: {t['rel']} is not the pinned file (now {got[:12]}, at tag {at[:12]}, pin {t['lf_sha256'][:12]})")
    return got


def check_armed() -> dict:
    sys.path.insert(0, r"D:\wt\core-reflex-mix-irr_chung-8arms\drivers")   # REFILL: defs_icm8 from the original folder
    try:
        import defs_icm8
        defs_icm8.check_worktree()
        defs_icm8.check_against_tag()
    finally:
        sys.path.remove(r"D:\wt\core-reflex-mix-irr_chung-8arms\drivers")   # REFILL
    tc = subprocess.run(["git", "-C", str(BUGS_WT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip()
    assert tc == TAG_COMMIT, tc
    spec_bytes = (BUGS_WT / SPEC_REL).read_bytes()
    tag_bytes = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
    if spec_bytes.replace(b"\r\n", b"\n") != tag_bytes.replace(b"\r\n", b"\n"):
        raise SystemExit("refused: the armed set file differs from its copy at the freeze tag")
    spec = json.loads(tag_bytes)
    kept = list(spec["armed"])
    by_id = {c["id"]: c for c in spec["causes"]}
    # REFILL: 12 frozen armed ids (equal to the frozen tag's armed key) followed by the 17 new IC-RF ids; frozen causes unchanged
    fz = json.loads(subprocess.run(["git", "-C", str(FROZEN_WT), "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
    assert kept[:12] == list(fz["armed"]), kept
    assert kept[12:] == ['IC-RF-R01', 'IC-RF-R02', 'IC-RF-R03', 'IC-RF-R04', 'IC-RF-R05', 'IC-RF-P01', 'IC-RF-P02', 'IC-RF-P03', 'IC-RF-P04', 'IC-RF-P05', 'IC-RF-RP01', 'IC-RF-RP02', 'IC-RF-RP03', 'IC-RF-RP04', 'IC-RF-RP05', 'IC-RF-RP06', 'IC-RF-RP07'] and len(set(kept)) == 29, kept
    assert [c["id"] for c in spec["causes"]][:27] == [c["id"] for c in fz["causes"]] and all(by_id[c["id"]] == c for c in fz["causes"]), "frozen causes changed"
    assert len(spec["causes"]) == 44 and all(sum(by_id[b]["class"] == k for b in kept) == n for k, n in (("R", 9), ("P", 9), ("RP", 11))), kept
    assert all(int(spec["channel"]["numbers"][c["id"]]) == int(fz["channel"]["numbers"][c["id"]]) for c in fz["causes"]), "frozen numbers changed"
    nums = spec["channel"]["numbers"]
    return {"kept": kept, "ba": sorted(int(nums[b]) for b in kept), "set_sha256": hashlib.sha256(tag_bytes).hexdigest(), "tag": TAG}


def check_adapter_source() -> dict:
    out = {}
    for rel in ADAPTER_FILES:
        mine = (Path(r"D:\wt\r1c-prep") / rel).read_bytes().replace(b"\r\n", b"\n")
        tagb = subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{rel}"], capture_output=True, check=True).stdout.replace(b"\r\n", b"\n")
        if mine != tagb:
            raise SystemExit(f"refused: r1c-prep's {rel} differs from its blob at the freeze tag")
        out[rel] = hashlib.sha256(mine).hexdigest()
    return out


def heights_prepare(log: Path, arm_dir: Path) -> dict:
    pinned_tool(HEIGHTS)
    before = sorted(p.name for p in (arm_dir / "streams").glob("*.jsonl.gz")) if (arm_dir / "streams").is_dir() else []
    return {"log": str(log), "offset": log.stat().st_size if log.exists() else 0, "at": time.strftime("%F %T"), "streams_before": before}


def heights_check(tok: dict, arm_dir: Path, mode: str, starts: int) -> dict:
    """Port of runner F3 hooks_f3.post_run_check (D82), fail closed; for the clean pin the log line counts are recorded, not required."""
    rec = {"name": "heights_guard", "ok": False, "mode": mode, "log": tok["log"], "log_offset_before": tok["offset"],
           "prepared_at": tok["at"], "checked_at": time.strftime("%F %T"), "process_starts": starts}
    try:
        pinned_tool(HEIGHTS)
        streams = sorted(str(p.resolve()) for p in (arm_dir / "streams").glob("*.jsonl.gz"))
        rec["streams"] = len(streams)
        new = [k for k in streams if Path(k).name not in set(tok.get("streams_before", []))]
        rec["streams_new"] = len(new)
        outj = arm_dir / "heights-guard.json"
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
        tmp = Path(tempfile.mkdtemp(prefix="icm8-heights-"))
        try:
            (tmp / arm_dir.name / "streams").mkdir(parents=True)
            for k in streams:
                shutil.copyfile(k, tmp / arm_dir.name / "streams" / Path(k).name)
            r = subprocess.run([PY, "-B", str(HEIGHTS["path"]), str(outj), str(tmp)], capture_output=True, text=True, env=env, timeout=900,
                               creationflags=NOWIN)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        rec["tool_rc"] = r.returncode
        if r.returncode != 0:
            rec["error"] = (r.stdout + r.stderr)[-400:]
            return rec
        files = {Path(k).name.lower(): v for k, v in json.loads(outj.read_text(encoding="utf-8"))["files"].items()}
        mine = {Path(k).name.lower(): files.get(Path(k).name.lower()) for k in streams}
        rec["classes"] = {c: sum(1 for v in mine.values() if v == c) for c in sorted({str(v) for v in mine.values()})}
        rec["not_canon"] = sorted(k for k, v in mine.items() if v != "canon")
        log = Path(tok["log"])
        if not log.exists():
            rec["error"] = f"hook log {log} does not exist after the run"
            return rec
        with open(log, "rb") as f:
            f.seek(tok["offset"])
            seg = f.read().decode("utf-8", "replace").splitlines()
        myy = [x for x in seg if "IC10 myy candidates=" in x]
        rec["log_new_lines"] = len(seg)
        rec["myy_lines"] = len(myy)
        rec["myy_same0"] = sum(1 for x in myy if "same=0" in x)
        rec["myy_same1"] = sum(1 for x in myy if "same=1" in x)
        rec["candidates_0_lines"] = [x[:120] for x in seg if "candidates=0" in x]
        rec["windowed_lines"] = sum(1 for x in seg if "using 800x600 windowed" in x)
        rec["irrstart_lines"] = sorted({x.strip()[:80] for x in seg if "IrrStart" in x})
        ok = len(streams) > 0 and len(new) > 0 and not rec["not_canon"]
        if mode in ("armed", "disarmed"):
            ok = ok and len(myy) >= len(new) and not rec["candidates_0_lines"]
        rec["ok"] = bool(ok)
    except Exception as e:                                     # noqa: BLE001  fail closed
        rec["error"] = repr(e)[:400]
    return rec


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    mode = argv[argv.index("--mode") + 1]
    del argv[argv.index("--mode"):argv.index("--mode") + 2]
    assert mode in ("armed", "disarmed", "clean"), mode
    gs = [int(x) for x in argv[argv.index("--groups") + 1].split(",")] if "--groups" in argv else []
    if not gs or not all(any(g in r for r in ALLOWED) for g in gs):
        raise SystemExit("refused: give --groups, only groups named for this work in the seed ledger")
    root = Path(argv[argv.index("--root") + 1])
    if OUT_BASE.resolve() not in root.resolve().parents:
        raise SystemExit(f"refused: --root must be under {OUT_BASE}")
    arm = argv[argv.index("--arm") + 1]
    if any(a.startswith("--bug") or a in ("--patched-build", "--build-key", "--freeze-tag", "--tcp-lo", "--tcp-hi") for a in argv):
        raise SystemExit("refused: run.py's own bug and port options are not used by this driver")
    info = check_armed()
    adapter_lf = check_adapter_source()
    live_lf = pinned_tool(LIVE)
    heights_lf = pinned_tool(HEIGHTS)
    arch0 = archive_hashes()
    import core_reflex
    assert Path(core_reflex.__file__).resolve().parent.parent == ARCH.resolve(), core_reflex.__file__
    import ufa
    assert Path(ufa.__file__).resolve().parent.parent == Path(r"D:\wt\r1c-prep").resolve(), ufa.__file__
    pins = arm_pins()
    import mixlab
    assert Path(mixlab.__file__).resolve().parent.parent == MIX_WT.resolve(), mixlab.__file__
    from mixlab import arms_ext
    arms_ext.install()
    from mixlab import variants_improve5  # noqa: F401
    from mixlab import variants_improve6  # noqa: F401
    from mixlab import variants_improve7  # noqa: F401
    from mixlab import variants_improve8  # noqa: F401
    assert arm_pins() == pins
    from core_reflex import games as G
    from core_reflex import run as R
    from ufa.r1f import launch_f as L
    from ufa.r1f import plan_f as P
    from ufa.registry import load_adapter_class
    from ufa.adapters.irr_chung import adapter as IA
    import ufa.base as UB
    # ---- the channel hook (registry "channel_install"): the pinned live_ic10.py loaded by path, install_channel() called
    sp_ = importlib.util.spec_from_file_location("runner_f3_ic10_live", str(LIVE["path"]))
    live = importlib.util.module_from_spec(sp_)
    sp_.loader.exec_module(live)
    live.install_channel()
    assert getattr(IA.IrrChungAdapter, "_ic10_chan", False), "install_channel did not mark the adapter"
    G.register_plan(GAME)
    assert dict(G.GAMES[GAME]["lane"]) == ARCHIVE_LANE, G.GAMES[GAME]["lane"]
    G.GAMES[GAME] = {**G.GAMES[GAME], "lane": dict(LANE)}          # registry lane A replaces the archive lane (ports only), as run_f3
    assert not G.GAMES[GAME]["blind"]
    assert not G.GAMES[GAME].get("restart"), G.GAMES[GAME].get("restart")
    cls = load_adapter_class(P.GAMES[GAME]["adapter_module"])
    if not issubclass(cls, IA.IrrChungAdapter) or not getattr(cls, "_ic10_chan", False):
        raise SystemExit(f"refused: the plan's adapter {cls} is not the patched IrrChungAdapter")
    assert {Path(k).name: v for k, v in P.GAMES[GAME]["clean_files"]["windows"].items()} == CLEAN_PINS
    out_arm = root / arm
    out_arm.mkdir(parents=True, exist_ok=True)
    rec = {"arm": arm, "mode": mode, "argv": argv, "at": time.strftime("%F %T"), "core_reflex": core_reflex.__file__, "ufa": ufa.__file__,
           "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "driver_version": DRIVER_VERSION,
           "archive": str(ARCH), "archive_lf_sha256": arch0, "mixlab": mixlab.__file__, "arm_module_sha256_lf": pins,
           "arm_module_files": {f: str(MIX_WT / "mixlab" / f) for f in ARM_PINS}, "adapter_lf_sha256": adapter_lf,
           "live_ic10_lf_sha256": live_lf, "heights_ic10_lf_sha256": heights_lf,
           "adapter_class": f"{cls.__module__}.{cls.__name__}", "lane": {k: list(v) for k, v in LANE.items()}}

    # ---- shared launch gate in place of the archive's memory floor (scheduling only)
    spec_ = importlib.util.spec_from_file_location("core_shared_launch_gate", GATE)
    gate = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(gate)

    def wait_gate(log, limit_s=1800, game=GAME):
        g = gate.acquire(log, game=GAME, tag=f"{os.environ.get('CORE_GATE_TAG', 'mix-irr_chung-8arms')} pid {os.getpid()}", limit_s=8 * 3600)
        return {"free_virtual_gib": g.get("free_virtual_gib"), "free_physical_gib": g.get("free_physical_gib"),
                "gate_version": gate.GATE_VERSION, "peak_gib": g.get("peak_gib"), "cpu_load": g.get("cpu_load")}
    R.wait_memory_floor = wait_gate
    R.mem_floor_gib = lambda: "shared launch gate (mix driver)"
    rec["gate"] = gate.GATE_VERSION

    # ---- build choice (exact runner F3 / live_ic10.py rule)
    rec.update(bug_set_sha256=info["set_sha256"], freeze_tag=TAG)
    base = P.GAMES[GAME]
    for k in ("game_dir", "ufa_bugs"):
        assert k not in base["launch_config"], (k, base["launch_config"])
        assert k in base["refuse_config_keys"], k
    FORBID = ("bug_obs", "bugs_obs", "claim_items", "layer_inputs", "rt", "src_root", "tree", "binary")
    if mode in ("armed", "disarmed"):
        want_bugs = list(info["kept"]) if mode == "armed" else []      # registry_f3 "disarmed": "empty_list" (the IC10 twins)
        want_ba = list(info["ba"]) if mode == "armed" else None
        added = {"game_dir": str(PATCHED_GAME), "ufa_bugs": list(want_bugs)}
        lc = {**base["launch_config"], **added}
        for forbid in FORBID:
            assert forbid not in lc, forbid
        P.GAMES[GAME] = {**base, "launch_config": lc}
        orig_check = L.check_launch_config

        def narrow(game, config, plan_config, *a, **k):
            for kk, v in added.items():
                assert config.get(kk) == v and plan_config.get(kk) == v, (kk, config.get(kk), v)
            for forbid in FORBID:
                assert not config.get(forbid), forbid
            return orig_check(game, {k_: v for k_, v in config.items() if k_ not in added},
                              {k_: v for k_, v in plan_config.items() if k_ not in added}, *a, **k)
        L.check_launch_config = narrow
        want_dir = PATCHED_GAME
        want_env = ",".join(want_bugs)
        rec.update(bugs=want_bugs, want_ba=want_ba, served=str(PATCHED_GAME), want_tree_sha256=PATCHED_TREE_SHA,
                   lock_lifted="game_dir, ufa_bugs taken out of check_launch_config after exact assertion (plan files not edited)")
    else:
        want_bugs, want_ba = [], None
        assert not base["launch_config"].get("ufa_bugs") and not base["launch_config"].get("game_dir")
        want_dir = CLEAN_GAME
        want_env = "<unset>"
        rec.update(bugs=[], served=str(CLEAN_GAME), want_pins=CLEAN_PINS, lock_lifted="none (clean launch_config unchanged)")
    want_exe = os.path.normcase(os.path.abspath(str(want_dir / EXE)))
    rec["served_before"] = verify_served(mode)
    hook_log = want_dir.parent / "hook.log"
    htok = heights_prepare(hook_log, out_arm)

    # ---- per launch and per reset proof that the game process runs the asked folder with the asked armed list
    state = {"launch": 0, "reset": 0, "starts": [], "prev_changes": None}
    orig_start = UB.ProcessGroup.start
    orig_launch, orig_reset = IA.IrrChungAdapter.launch, IA.IrrChungAdapter.reset

    def _start(self, argv_, *x, **y):                       # record only: what the game process is really given
        av = [str(v) for v in argv_]
        env_ = y.get("env") or {}
        state["starts"].append({"exe": av[0], "ufa_bugs_env": env_.get("UFA_BUGS", "<unset>"), "cwd": str(y.get("cwd")),
                                "hook_log_env": env_.get("UFA_HOOK_LOG"),
                                "inherited_ufa_bug_vars": sorted(k for k in list(env_) + list(os.environ) if k.startswith("UFA_BUG") and k != "UFA_BUGS")})
        return orig_start(self, argv_, *x, **y)
    UB.ProcessGroup.start = _start

    def write(row):
        with open(out_arm / "arming.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def fail(adapter, row):
        try:
            adapter.close()
        finally:
            raise SystemExit(f"refused: the game process does not run what was asked: {row}")

    def launch_checked(self, seed, config=None):
        served = verify_served(mode)
        mod = sys.modules[type(self).__module__]
        ports_ok = tuple(IA.PORTS) == tuple(LANE["PORTS"])
        orig_launch(self, seed, config)
        state["launch"] += 1
        cfg_dir, cfg_bugs = self.config.get("game_dir"), self.config.get("ufa_bugs")
        if mode == "clean":
            cfg_ok = cfg_dir is None and not cfg_bugs and os.path.normcase(os.path.abspath(str(self._game))) == os.path.normcase(str(CLEAN_GAME))
        else:
            cfg_ok = cfg_dir == str(PATCHED_GAME) and cfg_bugs is not None and list(cfg_bugs) == want_bugs and list(self._bugs) == want_bugs
        row = {"kind": "launch", "launch": state["launch"], "seed": int(seed), "at": time.strftime("%F %T"), "mode": mode,
               "cfg_game_dir": cfg_dir, "cfg_bugs_n": None if cfg_bugs is None else len(cfg_bugs), "want_bugs_n": len(want_bugs),
               "game": str(self._game), "served": {k: v[:12] for k, v in served.items()}, "ports": list(IA.PORTS),
               "adapter_module": mod.__name__, "ports_ok": ports_ok, "cfg_ok": cfg_ok, "ok": bool(ports_ok and cfg_ok)}
        write(row)
        if not row["ok"]:
            fail(self, row)

    def reset_checked(self, seed):
        prev_changes = getattr(self, "_ic10_ba_changes", None)
        n0 = len(state["starts"])
        obs = orig_reset(self, seed)
        state["reset"] += 1
        new = state["starts"][n0:]
        st = new[-1] if new else {}
        raw_ba = (getattr(self, "_prev", None) or {}).get("ba")
        ba_reset = getattr(self, "_ic10_ba_reset", "missing")
        exe_ok = bool(st) and os.path.normcase(os.path.abspath(st.get("exe", ""))) == want_exe
        env_ok = bool(st) and st.get("ufa_bugs_env") == want_env and not st.get("inherited_ufa_bug_vars")
        ba_ok = (raw_ba is not None and sorted(int(x) for x in raw_ba) == want_ba and ba_reset == want_ba) if want_ba is not None \
            else (raw_ba is None and ba_reset is None)
        prev_ok = prev_changes in (None, 0) if state["reset"] > 1 else True
        row = {"kind": "reset", "reset": state["reset"], "launch": state["launch"], "seed": int(seed), "at": time.strftime("%F %T"),
               "mode": mode, "starts": new, "raw_ba": raw_ba, "ba_reset": ba_reset, "prev_episode_ba_changes": prev_changes,
               "exe_ok": exe_ok, "env_ok": env_ok, "ba_ok": ba_ok, "prev_ok": prev_ok,
               "ok": bool(exe_ok and env_ok and ba_ok and prev_ok and len(new) == 1)}
        write(row)
        state["adapter"] = self
        if not row["ok"]:
            fail(self, row)
        return obs

    IA.IrrChungAdapter.launch = launch_checked
    IA.IrrChungAdapter.reset = reset_checked

    (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    rc = "exception"
    try:
        rc = R.main(["--game", GAME] + argv)
    finally:
        ad = state.get("adapter")
        last_changes = getattr(ad, "_ic10_ba_changes", None) if ad is not None else None
        write({"kind": "end", "at": time.strftime("%F %T"), "mode": mode, "last_episode_ba_changes": last_changes,
               "ok": last_changes in (None, 0), "process_starts": len(state["starts"]), "resets": state["reset"]})
        after = arm_pins()
        rec["arm_module_sha256_lf_after_run"] = after
        rec["rc"] = rc
        rec["launches_checked"] = state["launch"]
        rec["resets_checked"] = state["reset"]
        rec["process_starts"] = len(state["starts"])
        rec["served_after"] = verify_served(mode)
        rec["archive_lf_sha256_after_run"] = archive_hashes()
        hg = heights_check(htok, out_arm, mode, len(state["starts"]))
        rec["heights_guard"] = hg
        (out_arm / "mix_run.json").write_text(json.dumps(rec, indent=1, default=str), encoding="utf-8")
        assert after == pins
        assert rec["archive_lf_sha256_after_run"] == arch0
    if not hg["ok"] and mode == "clean":                      # the clean pin leg is descriptive only (D82): recorded, never voided
        (out_arm / "HEIGHTS-NOTE.json").write_text(json.dumps(hg, indent=1), encoding="utf-8")
        print(f"heights guard not passed on the clean pin (descriptive leg, recorded): {json.dumps(hg)[:600]}", flush=True)
    elif not hg["ok"]:
        (out_arm / "VOIDED-heights.json").write_text(json.dumps(hg, indent=1), encoding="utf-8")
        print(f"VOIDED by the D82 heights guard: {json.dumps(hg)[:600]}", flush=True)
        return 6
    if last_changes not in (None, 0):
        return 7
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
