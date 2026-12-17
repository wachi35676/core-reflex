r"""splice_episode.py: a crashed episode is taken from a replay of the same seed into a COPY of the unit. The original unit is only read.

Used by AMENDMENT-IRR-CHUNG-2026-12-17.md and PLAN-FOLLOW-UP-HANDOVER-2026-12-17.md. It knows no score: it moves files by name and lines
by (group, episode), and chooses nothing.

  splice(src, dst, items)   items: [(arm, group, episode, replay unit folder)]

dst (must not exist) is a byte copy of src without the evaluation outputs (an evaluator that finds old rows would keep them). For every item
the files of that episode in dst/<arm> (name holds _g<group>_e<episode>) are replaced by those of the replay, and its line of episodes.jsonl
is replaced by the replay's line, at the same place. Refused: the episode in src is complete, the replay's is not, the seeds differ, or the
line counts change. dst/SPLICE-RECORD.json holds the items and the sha256 of every replaced and new file. At the end every file of src must
hash as before the copy."""
from __future__ import annotations

import fnmatch
import hashlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

EVAL_OUT = ("eval*", "decode*", "kept-f4*", "standing*", "SPLICE-RECORD.json", "FAILED*")
GAME_END = ("victory", "defeat")


def sha(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def tree(root: Path) -> dict:
    return {str(p.relative_to(root)): sha(p) for p in sorted(root.rglob("*")) if p.is_file()}


def lines(arm_dir: Path) -> list[str]:
    return [x for x in (arm_dir / "episodes.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


def complete(r: dict, steps: int = 1000) -> bool:
    """Registration 2.2: the full number of steps, or an earlier end on the game's own victory or defeat."""
    return r.get("steps") == steps or (0 < int(r.get("steps") or 0) < steps and r.get("done_reason") in GAME_END)


def incomplete_episodes(root: Path, arms: list[str]) -> list[dict]:
    out = []
    for a in arms:
        if not (root / a / "episodes.jsonl").is_file():
            continue
        for ln in lines(root / a):
            r = json.loads(ln)
            if not complete(r):
                out.append({"arm": a, "group": int(r["group"]), "episode": int(r["episode"]), "steps": r.get("steps"), "done_reason": r.get("done_reason")})
    return out


def find(arm_dir: Path, g: int, e: int) -> tuple[int, str, dict]:
    hit = [(i, ln, json.loads(ln)) for i, ln in enumerate(lines(arm_dir)) if (json.loads(ln)["group"], json.loads(ln)["episode"]) == (g, e)]
    if len(hit) != 1:
        raise SystemExit(f"refused: {arm_dir} holds {len(hit)} lines of g{g} e{e}")
    return hit[0]


def ep_files(arm_dir: Path, g: int, e: int) -> list[Path]:
    pat = re.compile(rf"_g{g}_e{e}(?!\d)")
    return sorted(p for p in arm_dir.rglob("*") if p.is_file() and pat.search(p.name) and ".cut-" not in p.name)


def splice(src, dst, items) -> dict:
    src, dst = Path(src), Path(dst)
    if dst.exists():
        raise SystemExit(f"refused: {dst} exists")
    before = tree(src)

    def ignore(d, names):
        return [n for n in names if Path(d) == src and any(fnmatch.fnmatch(n, p) for p in EVAL_OUT)]
    shutil.copytree(src, dst, ignore=ignore)
    rec = {"what": "copy of src with crashed episodes replaced by their replay", "at": time.strftime("%F %T"), "src": str(src), "dst": str(dst),
           "tool_sha256": sha(__file__), "items": []}
    for arm, g, e, rep in items:
        rep = Path(rep)
        i, old_ln, old = find(src / arm, g, e)
        _, new_ln, new = find(rep / arm, g, e)
        if complete(old) or not complete(new) or old["seed"] != new["seed"]:
            raise SystemExit(f"refused: {arm} g{g} e{e}: old complete {complete(old)}, new complete {complete(new)}, seeds {old['seed']} {new['seed']}")
        n, all_ = len(lines(dst / arm)), lines(dst / arm)
        all_[i] = new_ln
        (dst / arm / "episodes.jsonl").write_text("\n".join(all_) + "\n", encoding="utf-8", newline="\n")
        assert len(lines(dst / arm)) == n
        gone, put = {}, {}
        for p in ep_files(dst / arm, g, e):
            gone[str(p.relative_to(dst))] = sha(p)
            p.unlink()
        for p in ep_files(rep / arm, g, e):
            q = dst / arm / p.relative_to(rep / arm)
            q.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, q)
            put[str(q.relative_to(dst))] = sha(q)
        if not put or {Path(x).parent for x in put} != {Path(x).parent for x in gone}:
            raise SystemExit(f"refused: {arm} g{g} e{e}: replaced files lie in other folders: {sorted(gone)} and {sorted(put)}")
        rec["items"].append({"arm": arm, "group": g, "episode": e, "seed": new["seed"], "replay": str(rep), "old_steps": old["steps"],
                             "old_done_reason": old.get("done_reason"), "new_steps": new["steps"], "new_done_reason": new.get("done_reason"),
                             "files_out": gone, "files_in": put})
    rec["src_unchanged"] = tree(src) == before
    if not rec["src_unchanged"]:
        raise SystemExit("refused: the original unit changed during the copy")
    (dst / "SPLICE-RECORD.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    return rec


if __name__ == "__main__":                                             # splice_episode.py SRC DST arm:group:episode:REPLAY_ROOT ...
    it = [x.split(":", 3) for x in sys.argv[3:]]
    r = splice(sys.argv[1], sys.argv[2], [(a, int(g), int(e), p) for a, g, e, p in it])
    print(json.dumps({k: v for k, v in r.items() if k != "items"}, indent=1))
