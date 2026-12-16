r"""freeze_registrations.py: turns the 66 DRAFT files into FROZEN files at the freeze, after the registration commit and the ledger use record exist.

  freeze_registrations.py --commit <registration document commit> --ledger-heading "<exact heading text of the use record>"

Refuses (exit 1, nothing written) unless: the commit exists in D:\wt\core-reflex and holds REGISTRATION-FULL-RUNS-2026-12-17.md equal to
the file on disk; the heading text is present in SEED-LEDGER-CORE.md; every file is DRAFT and its values equal those computed now from the
registry, the pins and code_sha() (run make_registrations.py first if the runner or the pins moved). Then it fills the commit into
"registration", sets "ledger" to "SEED-LEDGER-CORE.md, <heading>", sets status FROZEN, and writes registrations\FROZEN-INDEX.json with the
sha256 of every file. Run check_all.py afterwards: it checks the FROZEN files themselves."""
import argparse
import json
import subprocess
import sys
import time

import full_common as F
C = F.C


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", required=True)
    ap.add_argument("--ledger-heading", required=True)
    a = ap.parse_args()
    reg, pins, _ = F.load()
    repo = F.REGDOC.parent
    r = subprocess.run(["git", "-C", str(repo), "show", f"{a.commit}:{F.REGDOC.name}"], capture_output=True, creationflags=C.NOWIN)
    if r.returncode:
        F.stop(f"commit {a.commit} does not hold {F.REGDOC.name} in {repo}")
    if r.stdout.replace(b"\r\n", b"\n") != F.REGDOC.read_bytes().replace(b"\r\n", b"\n"):
        F.stop(f"{F.REGDOC.name} on disk differs from its content at {a.commit}")
    full = subprocess.run(["git", "-C", str(repo), "rev-parse", a.commit], capture_output=True, text=True, creationflags=C.NOWIN).stdout.strip()
    head = a.ledger_heading.strip()
    if not head or head not in F.LEDGER.read_text(encoding="utf-8", errors="replace"):
        F.stop(f"ledger heading {head[:60]!r} is not in {F.LEDGER}")
    out, errs = {}, []
    for g in F.ORDER:
        for leg in F.LEGS:
            p = F.reg_path(g, leg)
            d = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
            if d is None or d.get("status") != "DRAFT":
                errs.append(f"{g} {leg}: missing or not DRAFT")
                continue
            want = F.technical(reg, pins, g, leg)
            if any(d[k] != want[k] for k in want):
                errs.append(f"{g} {leg}: stale, rerun make_registrations.py")
                continue
            d["registration"] = d["registration"].replace(F.FILL, full)
            d["ledger"] = f"{F.LEDGER.name}, {head}"
            d["status"] = "FROZEN"
            out[p] = d
    if errs:
        F.stop(f"{len(errs)} files not frozen, nothing written; first: {errs[:4]}")
    idx = {}
    for p, d in out.items():
        p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
        idx[p.name] = F.sha_file(p)
    (F.REGS / "FROZEN-INDEX.json").write_text(json.dumps({"at": time.strftime("%F %T"), "registration_commit": full, "ledger_heading": head,
                                                         "runner_sha256": C.code_sha(), "registry_sha256": pins["registry_sha256"],
                                                         "files": idx}, indent=1), encoding="utf-8")
    print(f"frozen {len(idx)} files at registration commit {full[:12]}; now run check_all.py")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except F.Stop as e:
        print(e)
        sys.exit(1)
