r"""launch_full.py: the chain driver of the full runs (helper H11, 2026-12-16; modelled on tests\r2\chain_r2.py and live_units_r2.py).
NOT RUN ON REAL SEEDS BY ITS AUTHOR (tested only against a stub runner in a scratch folder). Launched by the runner lead after the freeze.

Plays, for every game in the order of play of registration 2.1, one runner unit per leg through runner_f4\run_f4.py with --registration and
--evaluate: the armed leg (groups B+60070..79), then the disarmed leg (B+60070..72, C2), launch seed 10 x (B+60070) + 9, roots
OUT\full\<game>\armed and OUT\full\<game>\disarmed.

One driver at a time: state\driver.lock (O_EXCL, holds pid and process creation time; a lock whose process is gone is set aside as stale).
Each leg is claimed with state\claims\<game>-<leg>.claim (O_EXCL) before run_f4 starts, so a leg can never be started twice.

Gate before anything starts (refusal, exit 1, nothing played):
  - every one of the 66 registration files exists, has status FROZEN, holds no "FILL AT FREEZE" placeholder, and its values equal the values
    computed now from REGISTRY-F4.json, its pins and code_sha() (so it matches the current pins and runner code);
  - its ledger heading is present in SEED-LEDGER-CORE.md (registration 5.5: the use record is appended before the first group);
  - CHECK-ONLY.json is a full check_all run (not --only) on the current registry, pins and runner code, and holds a PASS for every file whose
    technical values equal the file's (status, registration and ledger are filled at the freeze and are not part of that comparison);
  - no OUT\full\<game>\<leg> exists that the manifest does not know.
A game with a stop file is not a refusal of the chain: its queued legs are marked FAILED (fact: stop file present, leg not started).
Then, before each leg: `run_f4.py ... --check-only` again on the real FROZEN file (must PASS), a free lane (at most --lanes lane folders on
the PC), free commit above 8 GB and free physical memory above 4 GB (a guard that cannot measure does not pass), the game's one instance
engine not running anywhere on the PC, and ballpoint_breach never beside phantom_overload. Starts are serialized: one leg starts, then the
driver waits --settle seconds (default 90) before the next memory reading, so eight games do not all pass the guard at once.

Manifest state\manifest.json, resumable: per game and leg QUEUED, RUNNING, DONE, FAILED, SKIPPED or INTERRUPTED, with rc, times and the
runner's arms-f4.json reading. A leg is DONE only when run_f4 returned 0 or 3 AND arms-f4.json says complete_confirmatory true and
done_file true (exit 3: a descriptive arm was removed, which is reported). Anything else is FAILED, recorded with rc and whether its root
exists (rc 6 with no root: the runner never started it). A game is DONE when both legs are DONE, FAILED when its armed leg failed (its
disarmed leg is then SKIPPED), and "DONE, clean leg FAILED" otherwise (the clean leg is a check, 9.4 item 7). Restarting the driver skips
DONE, FAILED and SKIPPED legs. Whether a game leaves is decided under registration 2.2 by the runner lead, never by this driver.

Nothing is ever replayed automatically (registration 5.4: only named technical causes, never an outcome). A leg left RUNNING by a dead driver
is marked INTERRUPTED and left alone. To replay a leg after a permitted technical cause, the runner lead names it:
  launch_full.py --relaunch GAME:LEG --cause "<the 5.4 cause>"
(refused while a driver runs) which moves OUT\full\GAME\LEG to LEG.cut-<n> (kept, never counted; for ballpoint_breach this also moves the
partly played arm out), sets the claim aside, writes state\relaunches.jsonl and sets the leg QUEUED. The next driver run plays it whole.

  launch_full.py [--lanes 8] [--clean-last] [--only g,g] [--settle 90] [--dry-run]
  launch_full.py --relaunch GAME:LEG --cause TEXT
--dry-run runs the gate and prints the schedule; it starts no game, no wsl.exe, takes no lane and no lock."""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import full_common as F
C = F.C

LOCK = threading.RLock()                                                 # every manifest change and save holds it
START_LOCK = threading.Lock()                                            # one leg starts at a time
WAIT_S = 30                                                              # poll interval while waiting for a lane, engine or memory
LANE_NAMES = [f"lane{n}" for n in range(6, 30)]                          # the live chain used lane6..11; lane folders are counted PC wide


def manifest_path() -> Path:
    return F.STATE / "manifest.json"


def say(x: str) -> None:
    line = f"{time.strftime('%F %T')} runnerF4-full {x}"
    with LOCK:
        F.STATE.mkdir(parents=True, exist_ok=True)
        with open(F.STATE / "launch_full.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")
        with open(F.POOL / "arm-final.txt", "a", encoding="utf-8") as f:
            f.write(line + "\n")
    print(line, flush=True)


# ------------------------------------------------------------------------------------------------------------------------------ lock
def proc_created(pid: int) -> int | None:
    """Creation time of a live process (Windows FILETIME), None if no such live process."""
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, int(pid))                         # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    try:
        code = ctypes.c_ulong()
        if not k.GetExitCodeProcess(h, ctypes.byref(code)) or code.value != 259:  # 259 STILL_ACTIVE
            return None
        t = [ctypes.c_ulonglong() for _ in range(4)]
        if not k.GetProcessTimes(h, *(ctypes.byref(x) for x in t)):
            return None
        return t[0].value
    finally:
        k.CloseHandle(h)


def take_driver_lock() -> Path:
    F.STATE.mkdir(parents=True, exist_ok=True)
    p = F.STATE / "driver.lock"
    for _ in range(2):
        try:
            fd = os.open(str(p), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                F.stop(f"{p} exists and is unreadable; check by hand whether a driver runs")
            if d.get("created") is not None and proc_created(d["pid"]) == d["created"]:
                F.stop(f"a driver runs already (pid {d['pid']}, since {d.get('at')}); {p}")
            p.rename(p.with_name(f"driver.lock.stale-{time.strftime('%m%d%H%M%S')}"))
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"pid": os.getpid(), "created": proc_created(os.getpid()), "at": time.strftime("%F %T")}, f)
        return p
    F.stop(f"could not take {p}")


def claim(g: str, leg: str) -> bool:
    d = F.STATE / "claims"
    d.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(str(d / f"{g}-{leg}.claim"), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(f"pid {os.getpid()} {time.strftime('%F %T')}\n")
    return True


# ------------------------------------------------------------------------------------------------------------------------------ manifest
def load_manifest() -> dict:
    if manifest_path().is_file():
        return json.loads(manifest_path().read_text(encoding="utf-8"))
    return {"what": "full runs manifest (launch_full.py)", "created": time.strftime("%F %T"), "games": {}}


def save_manifest(m: dict) -> None:
    with LOCK:
        F.STATE.mkdir(parents=True, exist_ok=True)
        m["updated"] = time.strftime("%F %T")
        tmp = manifest_path().with_suffix(".tmp")
        tmp.write_text(json.dumps(m, indent=1), encoding="utf-8")
        os.replace(tmp, manifest_path())


def leg_rec(m: dict, g: str, leg: str) -> dict:
    return m["games"].setdefault(g, {"status": "QUEUED", "legs": {}})["legs"].setdefault(leg, {"status": "QUEUED"})


def game_status(m: dict, g: str) -> str:
    L = m["games"][g]["legs"]
    a, d = L.get("armed", {}).get("status"), L.get("disarmed", {}).get("status")
    if a == "FAILED":
        return "FAILED"
    if a == "DONE" and d == "DONE":
        return "DONE"
    if a == "DONE" and d == "FAILED":
        return "DONE, clean leg FAILED"
    if "RUNNING" in (a, d):
        return "RUNNING"
    if "INTERRUPTED" in (a, d):
        return "INTERRUPTED"
    return "QUEUED"


def set_leg(m: dict, g: str, leg: str, **kw) -> dict:
    """Changes a leg record and saves the manifest, under the lock (several game threads share the manifest)."""
    with LOCK:
        rec = leg_rec(m, g, leg)
        rec.update(**kw)
        m["games"][g]["status"] = game_status(m, g)
        save_manifest(m)
        return dict(rec)


def status(m: dict, g: str, leg: str) -> str:
    with LOCK:
        return leg_rec(m, g, leg)["status"]


# ------------------------------------------------------------------------------------------------------------------------------ gate
def gate(reg: dict, pins: dict, games: list[str], m: dict) -> dict:
    errs, files = [], {}
    ledger_txt = F.LEDGER.read_text(encoding="utf-8", errors="replace") if F.LEDGER.is_file() else ""
    ck = json.loads(F.CHECK_JSON.read_text(encoding="utf-8")) if F.CHECK_JSON.is_file() else None
    if ck is None:
        errs.append("CHECK-ONLY.json missing: run check_all.py")
    else:
        if ck.get("partial"):
            errs.append("CHECK-ONLY.json comes from a partial check_all run (--only)")
        if ck.get("runner_sha256") != C.code_sha() or ck.get("registry_sha256") != pins["registry_sha256"] or ck.get("pins_sha256") != F.sha_file(C.PINS):
            errs.append("CHECK-ONLY.json was made on another runner code, registry or pins: rerun check_all.py")
    passed = {(x["game"], x["leg"]): x.get("technical_canon") for x in (ck or {}).get("files", []) if x["result"] == "PASS"}
    for g in F.ORDER:                                                       # all 66 files, whatever --only says
        for leg in F.LEGS:
            p = F.reg_path(g, leg)
            if not p.is_file():
                errs.append(f"{g} {leg}: registration file missing")
                continue
            r = json.loads(p.read_text(encoding="utf-8"))
            if set(r) != C.REG_KEYS:
                errs.append(f"{g} {leg}: keys differ from REG_KEYS")
                continue
            if r["status"] != "FROZEN":
                errs.append(f"{g} {leg}: status {r['status']!r}, not FROZEN")
            if any(F.FILL in str(r[k]) for k in ("registration", "ledger")):
                errs.append(f"{g} {leg}: placeholder still in registration or ledger")
            want = F.technical(reg, pins, g, leg)
            diff = sorted(k for k in want if r[k] != want[k])
            if diff:
                errs.append(f"{g} {leg}: {diff} differ from the current registry, pins or runner code")
            head = str(r["ledger"]).split(", ", 1)[-1]
            if not head or head not in ledger_txt:
                errs.append(f"{g} {leg}: ledger use record {head[:60]!r} not found in {F.LEDGER.name}")
            if passed.get((g, leg)) != C.canon(F.tech_of(r)):
                errs.append(f"{g} {leg}: no PASS in CHECK-ONLY.json for these values")
            files[(g, leg)] = (p, r)
    for g in games:
        for leg in F.LEGS:
            rt, st = F.root(g, leg), m["games"].get(g, {}).get("legs", {}).get(leg, {}).get("status")
            if rt.exists() and st in (None, "QUEUED"):
                errs.append(f"{g} {leg}: {rt} exists but the manifest does not know it")
    if "phantom_overload" in games:
        errs.append("phantom_overload is not a study game and is never scheduled")
    if errs:
        F.stop(f"{len(errs)} gate failures; first: " + " | ".join(errs[:8]))
    return files


# ------------------------------------------------------------------------------------------------------------------------------ guards
def phys_free_gb() -> float:
    r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", "(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory"],
                       capture_output=True, text=True, timeout=60, creationflags=C.NOWIN, stdin=subprocess.DEVNULL)
    return int(r.stdout.strip()) / 2 ** 20


def memory_ok() -> tuple[bool, str]:
    try:
        c, p = C.free_gb(), phys_free_gb()
    except (Exception, SystemExit) as e:                                   # C.free_gb refuses by SystemExit; a guard that cannot measure does not pass
        return False, f"memory not measured: {type(e).__name__} {str(e)[:80]}"
    return c > 8 and p > 4, f"free commit {c:.1f} GB, free physical {p:.1f} GB"


def engine_busy(g: str) -> bool:
    """True while any process on the PC runs the game's one instance engine (as live_units_r2.engine_busy; a failed probe counts busy)."""
    if g not in F.ENGINE:
        return False
    e = F.ENGINE[g]
    try:
        r = subprocess.run(["wsl.exe", "-d", "Ubuntu", "--exec", "sh", "-c", f"pgrep -f '[{e[0]}]{e[1:]}' | head -1"], capture_output=True,
                           text=True, timeout=60, creationflags=C.NOWIN, stdin=subprocess.DEVNULL)
    except Exception:
        return True
    return bool(r.stdout.strip())


def lanes_dir() -> Path:
    return F.POOL / "lanes"


def partner_running(g: str) -> bool:
    other = F.NEVER_WITH.get(g)
    if not other:
        return False
    for d in lanes_dir().iterdir():
        o = d / "owner.txt"
        if d.is_dir() and o.is_file() and other in o.read_text(encoding="utf-8", errors="replace"):
            return True
    return False


def take_lane(g: str, n_lanes: int) -> Path:
    told = ""
    while True:
        why = ""
        if sum(x.is_dir() for x in lanes_dir().iterdir()) >= n_lanes:
            why = "waiting for a lane"
        elif engine_busy(g):
            why = f"waiting: engine {F.ENGINE[g]} runs elsewhere"
        elif partner_running(g):
            why = f"waiting: {F.NEVER_WITH[g]} runs"
        else:
            for name in LANE_NAMES:
                d = lanes_dir() / name
                try:
                    d.mkdir()
                except FileExistsError:
                    continue
                if sum(x.is_dir() for x in lanes_dir().iterdir()) > n_lanes:       # a lost race steps back
                    d.rmdir()
                    time.sleep(5 + os.getpid() % 7)
                    break
                (d / "owner.txt").write_text(f"runnerF4-full {g} (launch_full.py pid {os.getpid()}, {time.strftime('%F %T')})\n", encoding="utf-8")
                say(f"{g}: {name} taken")
                return d
            why = "waiting for a lane"
        if why != told:
            say(f"{g}: {why}")
            told = why
        time.sleep(WAIT_S)


# ------------------------------------------------------------------------------------------------------------------------------ play
def play_leg(g: str, leg: str, regfile: Path, r: dict, m: dict, settle: float) -> str:
    rt = F.root(g, leg)
    if not claim(g, leg):
        set_leg(m, g, leg, status="FAILED", why=f"claim {g}-{leg} exists: started before; not started again", at=time.strftime("%F %T"))
        say(f"{g} {leg}: FAILED, its claim exists (never started twice)")
        return "FAILED"
    chk = subprocess.run(F.run_f4_args(r, regfile) + ["--check-only"], capture_output=True, text=True, env=F.child_env(),
                         stdin=subprocess.DEVNULL, creationflags=C.NOWIN, timeout=900)
    if chk.returncode:
        set_leg(m, g, leg, status="FAILED", rc=chk.returncode, root_exists=rt.exists(),
                why=f"check-only refused before start: {(chk.stdout + chk.stderr).strip()[-300:]}", at=time.strftime("%F %T"))
        say(f"{g} {leg}: FAILED, check-only refused before start")
        return "FAILED"
    rt.parent.mkdir(parents=True, exist_ok=True)
    with START_LOCK:                                                       # serialized starts, then a settle time before the next reading
        told = False
        ok, mem = memory_ok()
        while not ok:
            if not told:
                say(f"{g} {leg}: waiting for memory ({mem})")
                told = True
            time.sleep(2 * WAIT_S)
            ok, mem = memory_ok()
        set_leg(m, g, leg, status="RUNNING", started=time.strftime("%F %T"), registration=str(regfile), registration_sha256=F.sha_file(regfile),
                root=str(rt), memory_at_start=mem, driver_pid=os.getpid())
        say(f"{g} {leg}: START groups {r['groups'][0]}..{r['groups'][-1]} launch {r['launch_seed']}, {len(r['arms'])} arms, {mem}")
        t = time.time()
        fo = open(rt.parent / f"{leg}.out", "ab")
        proc = subprocess.Popen(F.run_f4_args(r, regfile) + ["--evaluate"], stdout=fo, stderr=subprocess.STDOUT, env=F.child_env(),
                                stdin=subprocess.DEVNULL, creationflags=C.NOWIN)
        time.sleep(settle)
    try:
        rc = proc.wait()
    finally:
        fo.close()
    af = rt / "arms-f4.json"
    try:
        a = json.loads(af.read_text(encoding="utf-8")) if af.is_file() else {}
    except ValueError:
        a = {"unreadable": True}
    done = rc in (0, 3) and a.get("complete_confirmatory") is True and a.get("done_file") is True
    removed = [x for x, v in a.get("arms", {}).items() if isinstance(v, dict) and v.get("dropped")]
    rec = set_leg(m, g, leg, status="DONE" if done else "FAILED", rc=rc, minutes=round((time.time() - t) / 60, 1), ended=time.strftime("%F %T"),
                  root_exists=rt.exists(), arms_f4=af.is_file(), stop_file=F.stop_file(g).exists(),
                  complete_confirmatory=a.get("complete_confirmatory"), done_file=a.get("done_file"), evaluate_rc=a.get("evaluate_rc"),
                  descriptive_removed=removed, refused=a.get("refused"))
    say(f"{g} {leg}: {rec['status']}, rc {rc}, {rec['minutes']} min" + (f", descriptive arms removed {removed}" if removed else ""))
    return rec["status"]


def run_task(task, files, m, n_lanes, settle) -> None:
    g, legs = task
    todo = [leg for leg in legs if status(m, g, leg) == "QUEUED"]
    if not todo:
        return
    lane = take_lane(g, n_lanes)
    try:
        for leg in todo:
            if leg == "disarmed" and status(m, g, "armed") != "DONE":
                a = leg_rec(m, g, "armed")
                if a["status"] == "FAILED":
                    set_leg(m, g, leg, status="SKIPPED", why=f"armed leg FAILED (rc {a.get('rc')}), disarmed leg not started")
                    say(f"{g} disarmed: SKIPPED, armed leg FAILED")
                continue
            p, r = files[(g, leg)]
            play_leg(g, leg, p, r, m, settle)
    finally:
        shutil.rmtree(lane, ignore_errors=True)
        say(f"{g}: {lane.name} released")
        with LOCK:
            m["games"][g]["status"] = game_status(m, g)
            save_manifest(m)


def relaunch(spec: str, cause: str) -> int:
    g, _, leg = spec.partition(":")
    if g not in F.ORDER or leg not in F.LEGS or not cause.strip():
        F.stop("--relaunch GAME:LEG needs a study game, a leg (armed, disarmed) and --cause")
    lock = take_driver_lock()                                              # refused while a driver runs
    try:
        m = load_manifest()
        rec = dict(leg_rec(m, g, leg))
        if rec["status"] == "RUNNING":
            F.stop(f"{g} {leg} is RUNNING in the manifest but no driver runs: run the driver once (it marks it INTERRUPTED), then relaunch")
        if rec["status"] == "DONE":
            F.stop(f"{g} {leg} is DONE; a run is never replayed because of its result (5.4)")
        rt, moved = F.root(g, leg), None
        if rt.exists():
            n = 1
            while rt.with_name(f"{leg}.cut-{n}").exists():
                n += 1
            moved = rt.with_name(f"{leg}.cut-{n}")
            rt.rename(moved)
        cl = F.STATE / "claims" / f"{g}-{leg}.claim"
        if cl.exists():
            cl.rename(cl.with_name(f"{cl.name}.relaunched-{time.strftime('%m%d%H%M%S')}"))
        with open(F.STATE / "relaunches.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"at": time.strftime("%F %T"), "game": g, "leg": leg, "cause": cause, "previous": rec, "moved_to": str(moved) if moved else None}) + "\n")
        hist = rec.get("history", []) + [{k: v for k, v in rec.items() if k != "history"}]
        m["games"][g]["legs"][leg] = {"status": "QUEUED", "history": hist, "relaunch_cause": cause}
        if leg == "armed" and m["games"][g]["legs"].get("disarmed", {}).get("status") == "SKIPPED":
            m["games"][g]["legs"]["disarmed"] = {"status": "QUEUED"}
        m["games"][g]["status"] = game_status(m, g)
        save_manifest(m)
        say(f"{g} {leg}: RELAUNCH queued, cause {cause!r}, old folder {moved}")
    finally:
        lock.unlink()
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lanes", type=int, default=8)
    ap.add_argument("--clean-last", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--settle", type=float, default=90)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--relaunch")
    ap.add_argument("--cause", default="")
    a = ap.parse_args()
    if a.relaunch:
        return relaunch(a.relaunch, a.cause)
    reg, pins, _ = F.load()
    if a.only and set(a.only.split(",")) - set(F.ORDER):
        F.stop(f"not study games: {sorted(set(a.only.split(',')) - set(F.ORDER))}")
    games = [g for g in F.ORDER if not a.only or g in a.only.split(",")]
    lock = None if a.dry_run else take_driver_lock()
    try:
        m = load_manifest()
        files = gate(reg, pins, games, m)
        if a.dry_run:
            tasks = [(g, ["armed", "disarmed"]) for g in games if any(m["games"].get(g, {}).get("legs", {}).get(l, {}).get("status", "QUEUED") == "QUEUED" for l in F.LEGS)]
            print(json.dumps({"gate": "PASS", "lanes": a.lanes, "clean_last": a.clean_last, "tasks": tasks}, indent=1))
            return 0
        for g in games:
            for leg in F.LEGS:
                rec = leg_rec(m, g, leg)
                if rec["status"] == "RUNNING":                             # left RUNNING by a dead driver: INTERRUPTED, left alone
                    rec.update(status="INTERRUPTED", found=time.strftime("%F %T"))
                    say(f"{g} {leg}: INTERRUPTED (left RUNNING by a driver that ended); replay only by --relaunch with a 5.4 cause")
                elif rec["status"] == "QUEUED" and F.stop_file(g).exists():
                    rec.update(status="FAILED", why=f"stop file {F.stop_file(g)} present, leg not started", root_exists=F.root(g, leg).exists())
                    say(f"{g} {leg}: FAILED, stop file present, not started")
            m["games"][g]["status"] = game_status(m, g)
        save_manifest(m)
        tasks = ([(g, ["armed"]) for g in games] + [(g, ["disarmed"]) for g in games]) if a.clean_last else [(g, ["armed", "disarmed"]) for g in games]
        tasks = [t for t in tasks if any(status(m, t[0], leg) == "QUEUED" for leg in t[1])]
        say(f"chain start pid {os.getpid()}, {len(tasks)} tasks, {a.lanes} lanes, clean_last {a.clean_last}, runner {C.VERSION}")

        def wait_all(futs):
            for f in futs:
                try:
                    f.result()
                except BaseException as e:                                 # one game's error never stops the others; it is logged
                    say(f"task error {type(e).__name__}: {str(e)[:200]}")

        with ThreadPoolExecutor(max(1, a.lanes)) as ex:
            first = [t for t in tasks if t[1] != ["disarmed"]]
            wait_all([ex.submit(run_task, t, files, m, a.lanes, a.settle) for t in first])
            rest = [t for t in tasks if t[1] == ["disarmed"]]              # --clean-last: only after every armed leg has ended
            wait_all([ex.submit(run_task, t, files, m, a.lanes, a.settle) for t in rest])
        summary = {g: m["games"][g]["status"] for g in games}
        say(f"CHAIN END {json.dumps(summary)}")
        return 0 if all(v == "DONE" for v in summary.values()) else 2
    finally:
        if lock is not None:
            lock.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except F.Stop as e:
        print(e)
        sys.exit(1)
