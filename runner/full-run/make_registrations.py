r"""make_registrations.py: writes one DRAFT registration file per game and leg, registrations\<game>-<armed|disarmed>.json.

Every value comes from the registry, its pins and common_f4.code_sha() (full_common.draft). Re-runnable: a DRAFT file is rewritten when a
value moved (for example after the runner or the pins change at the freeze); a FROZEN file is never overwritten (refusal, exit 1).
Writes nothing else. Plays nothing.

  make_registrations.py [--only game,game]"""
import argparse
import json
import sys

import full_common as F


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    a = ap.parse_args()
    reg, pins, _ = F.load()
    games = a.only.split(",") if a.only else F.ORDER
    F.REGS.mkdir(parents=True, exist_ok=True)
    frozen = [str(F.reg_path(g, m)) for g in games for m in F.LEGS if F.reg_path(g, m).is_file()
              and json.loads(F.reg_path(g, m).read_text(encoding="utf-8")).get("status") != "DRAFT"]
    if frozen:
        F.stop(f"{len(frozen)} registration files are not DRAFT and are never overwritten: {frozen[:3]}")
    n = {"written": 0, "unchanged": 0}
    for g in games:
        for m in F.LEGS:
            d, p = F.draft(reg, pins, g, m), F.reg_path(g, m)
            txt = json.dumps(d, indent=1) + "\n"
            if p.is_file() and p.read_text(encoding="utf-8") == txt:
                n["unchanged"] += 1
                continue
            p.write_text(txt, encoding="utf-8")
            n["written"] += 1
    print(json.dumps({"files": 2 * len(games), **n, "registry_sha256": pins["registry_sha256"], "runner_sha256": F.C.code_sha(),
                      "folder": str(F.REGS)}, indent=1))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except F.Stop as e:
        print(e)
        sys.exit(1)
