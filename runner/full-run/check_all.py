r"""check_all.py: proves every registration file would be accepted by the runner, without playing anything.

For every file in registrations\ (66 files: 33 games x armed, disarmed):
  1. its values equal the values computed now from the registry, the pins and code_sha() (a stale file is reported, not checked further);
  2. DRAFT files: a scratch copy with status FROZEN is written to a temporary folder (never to registrations\), and
     `run_f4.py ... --registration <scratch> --check-only` must PASS; FROZEN files are checked as they are (--real, or automatically);
  3. negative control: a DRAFT file itself must be REFUSED by the runner (status not FROZEN), which proves the gate bites;
  4. the analysis guards of analyse_full_runs.py (final mode) on the unit the file names: groups, launch seed, k, steps, mode, path;
  5. an existing OUT\full\<game>\<leg> folder, a stop file or a placeholder still in a FROZEN file is reported as a blocker.
run_f4 --check-only returns before any wsl.exe or powershell probe and starts no game.

  check_all.py [--only game,game] [--jobs 6]          writes CHECK-ONLY.json"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import full_common as F
C = F.C


def run_check(r: dict, regfile: Path) -> tuple[int, str]:
    cmd = F.run_f4_args(r, regfile) + ["--check-only"]
    p = subprocess.run(cmd, capture_output=True, text=True, env=F.child_env(), stdin=subprocess.DEVNULL, creationflags=C.NOWIN, timeout=900)
    return p.returncode, (p.stdout + p.stderr).strip()


def one(item, reg, pins, tmp: Path) -> dict:
    g, m = item
    p = F.reg_path(g, m)
    out = {"file": str(p), "game": g, "leg": m, "result": "REFUSED", "why": [], "blockers": []}
    if not p.is_file():
        out["why"].append("file missing")
        return out
    out["file_sha256"] = F.sha_file(p)
    r = json.loads(p.read_text(encoding="utf-8"))
    out["status"] = r.get("status")
    if set(r) != C.REG_KEYS:
        out["why"].append(f"keys {sorted(set(r) ^ C.REG_KEYS)}")
        return out
    want = F.technical(reg, pins, g, m)
    diff = sorted(k for k in want if r[k] != want[k])
    if diff:
        out["why"].append(f"stale: {diff} differ from the registry, pins or runner code now (rerun make_registrations.py)")
        return out
    out["technical_canon"] = C.canon(F.tech_of(r))
    if r["status"] == "DRAFT":
        sc = tmp / f"{g}-{m}.json"
        sc.write_text(json.dumps({**r, "status": "FROZEN"}, indent=1), encoding="utf-8")
        rc, txt = run_check(r, sc)
        out["checked"] = "scratch copy with status FROZEN"
        nrc, ntxt = run_check(r, p)                                          # negative control on the DRAFT itself
        out["negative_control"] = {"rc": nrc, "refused_as_not_frozen": nrc != 0 and "not FROZEN" in ntxt, "text": ntxt[-300:]}
        if not out["negative_control"]["refused_as_not_frozen"]:
            out["why"].append("negative control: the runner did not refuse the DRAFT file for its status")
    elif r["status"] == "FROZEN":
        rc, txt = run_check(r, p)
        out["checked"] = "the FROZEN file itself"
        for k in ("registration", "ledger"):
            if F.FILL in str(r[k]):
                out["blockers"].append(f"FROZEN file still holds the placeholder in {k}")
    else:
        out["why"].append(f"status {r['status']!r}")
        return out
    out["run_f4_rc"] = rc
    if rc == 0:
        try:
            j = json.loads(txt[txt.index("{"):])
            out["run_f4"] = {"check": j["check"], "seeds": j["seeds"], "build": j["build"], "armed": j["armed"], "kept": j["kept"]}
            ok = j["check"] == "PASS" and j["seeds"]["kind"] == "registered"
        except (ValueError, KeyError) as e:
            ok = False
            out["why"].append(f"check-only output not readable: {e}")
        if not ok:
            out["why"].append("check-only did not report PASS for a registered run")
    else:
        out["why"].append(f"run_f4 --check-only rc {rc}: {txt[-400:]}")
    out["analysis_guards"] = F.analysis_guards(r, reg["games"][g]["base"], reg["games"][g]) or "PASS"
    if out["analysis_guards"] != "PASS":
        out["why"].append(f"analysis guards: {out['analysis_guards']}")
    rt = F.root(g, m)
    if rt.exists():
        out["blockers"].append(f"{rt} exists already")
    if F.stop_file(g).exists():
        out["blockers"].append(f"stop file {F.stop_file(g)}")
    if not out["why"]:
        out["result"] = "PASS"
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    t0 = time.time()
    reg, pins, f33 = F.load()
    games = a.only.split(",") if a.only else F.ORDER
    items = [(g, m) for g in games for m in F.LEGS]
    tmp = Path(tempfile.mkdtemp(prefix="full-run-check-"))
    try:
        with ThreadPoolExecutor(a.jobs) as ex:
            res = list(ex.map(lambda it: one(it, reg, pins, tmp), items))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    rec = {"what": "run_f4 --check-only and the analysis guards on every registration file (helper H11); nothing played",
           "at": time.strftime("%F %T"), "seconds": round(time.time() - t0, 1), "runner_tree": str(F.TREE), "runner_version": C.VERSION,
           "runner_sha256": C.code_sha(), "registry_sha256": pins["registry_sha256"], "pins_sha256": F.sha_file(C.PINS),
           "analysis_sha256": F.sha_file(F.ANALYSIS), "registration_document_sha256": F.sha_file(F.REGDOC),
           "partial": bool(a.only), "pass": sum(r["result"] == "PASS" for r in res), "refused": sum(r["result"] != "PASS" for r in res),
           "blockers": sum(bool(r["blockers"]) for r in res), "files": res}
    F.CHECK_JSON.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(f"check_all: {rec['pass']} PASS, {rec['refused']} REFUSED, {rec['blockers']} with blockers, {rec['seconds']} s -> {F.CHECK_JSON}")
    for r in res:
        if r["result"] != "PASS" or r["blockers"]:
            print(f"  {r['game']} {r['leg']}: {r['result']} {r['why']} {r['blockers']}")
    return 0 if rec["refused"] == 0 else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except F.Stop as e:
        print(e)
        sys.exit(1)
