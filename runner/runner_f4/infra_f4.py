r"""Runner F4: the one narrow infrastructure retry, and the probe before each arm (coordinator, 2026-12-16).

Why: on this PC Windows' window manager (dwm.exe, module DispBroker.Desktop.dll) hangs for minutes and then crashes, cause unknown. While it hangs,
starting wsl.exe or powershell.exe hangs too, and a run driver that asks them something dies of its own timeout. Nothing is wrong with the game.

What may retry, and nothing else. The arm's process must have ended by an exception, recorded by inner_f4.py itself, that is
  1. subprocess.TimeoutExpired of a wsl.exe or powershell.exe call, or
  2. the launch gate's "no slot" refusal, or
  3. the driver's launch refusal "... does not run what was asked: {row}" in which NOTHING contradicts the request: the game's process could not
     be found, and every hash in the row is absent or equal to the one of an accepted launch of the same unit.
A return code, a validity failure, an act off gate, a silent pass, a refused pin, an arming proof or a score never retries. If the runner's own pin
check after play refuses, the exception is not recorded and nothing retries.

A retry moves the arm's WHOLE folder and its output file to <unit folder>.infra/ and plays the arm again from its first episode on the same seeds."""
from __future__ import annotations

import ast
import json
import re
import subprocess
import time
from pathlib import Path

NOWIN = 0x08000000
HELPERS = ("wsl", "powershell")
PROBES = (["wsl.exe", "-d", "Ubuntu", "--exec", "true"], ["powershell.exe", "-NoProfile", "-Command", "exit 0"])
ANSWER_S, IN_A_ROW, MAX_RETRIES = 5.0, 3, 3
PROCESS = re.compile(r"^(linux_pid|linux_identity|linux_pid_identity|pid|host_pids|node_pid|srv_pid|cli_pid|dq_ufa_pids|starts|started)$")
HASH = re.compile(r"^[0-9a-f]{40,64}$")


class InfraStop(BaseException):
    """Leaves the game's batch file at once. Not an Exception, so no batch can swallow it."""
    def __init__(self, arm, cause):
        super().__init__(arm, cause)
        self.arm, self.cause = arm, cause


def helper(cmd) -> str | None:
    first = str(cmd[0]) if isinstance(cmd, (list, tuple)) and cmd else str(cmd).strip().strip("'\"").split(" ")[0]
    name = re.split(r"[\\/]", first.strip("'\""))[-1].lower().removesuffix(".exe")
    return name if name in HELPERS else None


def hashes(x, key="") -> list:
    if isinstance(x, dict):
        return [h for k, v in x.items() if not str(k).startswith("want") for h in hashes(v, f"{key}/{k}")]
    if isinstance(x, (list, tuple)):
        return [h for v in x for h in hashes(v, key)]
    return [(key, x)] if isinstance(x, str) and HASH.match(x) else []


def accepted(unit_root: Path) -> set:
    """Hashes of the launches of this unit that its drivers accepted."""
    out = set()
    for f in unit_root.glob("*/arming.jsonl"):
        if "." in f.parent.name:
            continue
        for x in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(x) if x.strip() else {}
            if r.get("ok") is True:
                out |= set(hashes(r))
    return out


def cause_of(e: BaseException, unit_root: Path) -> dict | None:
    """The infrastructure cause of the exception that ended an arm's process, or None: no retry."""
    if isinstance(e, subprocess.TimeoutExpired):
        h = helper(e.cmd)
        return {"kind": f"{h} call timed out", "timeout_s": e.timeout, "call": str(e.cmd)[:300]} if h else None
    if type(e) is not SystemExit or not isinstance(e.code, str):      # a refusal of the runner itself (common_f4.Refused) is another type
        return None
    if re.match(r"gate: no slot for \S+ in \d+ minutes ", e.code):
        return {"kind": "launch gate gave no slot", "text": e.code[:300]}
    m = re.match(r"refused: the [\w ]+? does not (?:run|match) what was asked[\w ]*: (\{.*\})\s*$", e.code, re.S)
    if not m:
        return None
    try:
        row = ast.literal_eval(m.group(1))
    except (ValueError, SyntaxError):
        return None
    proc = [k for k in row if PROCESS.match(k)]
    if not proc or any(row[k] for k in proc) or any(v for k, v in row.items() if k.startswith("own_env")):
        return None                                                    # a process was found, so its answer stands
    if [h for h in hashes(row) if h not in accepted(unit_root)]:
        return None                                                    # a hash nobody accepted yet: this may be a real mismatch
    return {"kind": "launch refused, the game's process could not be read", "text": e.code[:300]}


def answer(cmd) -> float | None:
    """Seconds until the helper answered, or None."""
    t = time.monotonic()
    try:
        r = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL, timeout=ANSWER_S, creationflags=NOWIN)
    except (subprocess.TimeoutExpired, OSError):
        return None
    s = time.monotonic() - t
    return s if r.returncode == 0 and s <= ANSWER_S else None


def wait_ready(log=print, ask=answer, sleep=time.sleep) -> dict:
    """Waits until both helpers answer within 5 s three times in a row. No limit: while they do not answer, nothing can be played."""
    t, row, bad = time.monotonic(), 0, 0
    while row < IN_A_ROW:
        if all(ask(p) is not None for p in PROBES):
            row += 1
            if row < IN_A_ROW:
                sleep(1)
        else:
            row, bad = 0, bad + 1
            if bad in (1, 10) or bad % 60 == 0:
                log(f"probe: wsl.exe or powershell.exe did not answer within {ANSWER_S:.0f} s ({bad} times), waiting {time.strftime('%F %T')}")
            sleep(5)
    return {"waited_s": round(time.monotonic() - t, 1), "failed_probes": bad}


def records(root: Path) -> list:
    p = root / "infra-retries.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def set_aside(root: Path, arm: str, cause: dict) -> dict:
    """Moves the whole folder of the failed arm out of the unit and writes the retry down. The move must work: no episode may stay behind."""
    old = records(root)
    n = sum(r["arm"] == arm for r in old) + 1
    ev = root.with_name(root.name + ".infra") / f"{arm}-{n}-{time.strftime('%m%d%H%M%S')}"
    ev.mkdir(parents=True)
    for src in (root / arm, root / f"{arm}.out"):
        for i in range(60):
            if not src.exists():
                break
            try:
                src.rename(ev / src.name)
                break
            except OSError:
                if i == 59:
                    raise
                time.sleep(2)
    r = {"arm": arm, "failure": n, "cause": cause, "at": time.strftime("%F %T"), "evidence": str(ev), "replayed": n <= MAX_RETRIES}
    (root / "infra-retries.json").write_text(json.dumps([*old, r], indent=1), encoding="utf-8")
    return r


def wrote_back(root: Path, r: dict, **k) -> None:
    rs = records(root)
    rs[-1].update(k)
    (root / "infra-retries.json").write_text(json.dumps(rs, indent=1), encoding="utf-8")
