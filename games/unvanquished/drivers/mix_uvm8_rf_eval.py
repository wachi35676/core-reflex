r"""REFILL COPY (unvanquished UN8-RF, 2026-12-14, brief BRIEF-NEWCAUSES-2026-12-14.md) of mix_uvm8_eval.py. Changes, and nothing else:
  1. The spec is the REFILL spec armed_set-refill-2026-12-14.json of the refill worktree D:\wt\bugs-unvanquished-refill at RF_COMMIT
     (pinned sha256): the 37 frozen causes unchanged plus 6 refill causes (gate UN8RF, chain UN8RF_PREFIX + UN8RF, oracle UN8RF_BIT,
     plugin custom_2026_12_14_refill). Scored: the frozen 33 armed ids plus the 6 refill ids (39). ufa and the trackers come from the refill
     worktree (its ufa = the tag's ufa plus the refill plugin and spec). The frozen worktree checks of the original stay (unchanged tag).
  2. Bits 37..42 = the refill causes (gates_rf.BIT); the tracker check uses gates_rf.RFTracker (frozen Tracker + refill features) with
     gates8 for the frozen causes and gates_rf for the refill ones.
  3. Output files eval-rows-refill.json and decode-refill.json (the frozen evaluator's eval-rows.json is never written). When the root holds
     the frozen evaluator's own eval-rows.json, the frozen causes' passes must equal it on every episode (frozen_equal in decode-refill.json;
     --assert-frozen makes a difference fatal).
Original header follows.
EIGHT ARM check on unvanquished freeze1 (2026-12-11): score arm folders with the FROZEN unvanquished bug set, and decode the bug
channel at EVERY step. Port of mix_et8_eval.py (et_legacy eight arm check, 9dc74cf) with:
(a) the freeze1 tag and spec (bugs-unvanquished-freeze1 at 1c8d261ed, frozen_set-2026-12-08.json, the 33 ids of its "armed" key; the bug
    worktree's ufa folder and bugs-work/more8 must equal the tag with no untracked file under ufa), read from the tag;
(b) the catalogue check ON with no fallback (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only),
    which loads the spec's plugin ufa.adapters.unvanquished.bugs.custom_2026_12_08 (gate types UN8, chain with UN8_PREFIX, oracle UN8_BIT);
(c) an --out folder, so recorded roots (the bug worker's L8) are only read;
(d) the frozen rule: ufa.bugs.attribution.gate_and_fire: a discovery is the bug's oracle firing for body self at or after the agent's first
    pass of the bug's own gate in the episode;
(e) the EVERY STEP DECODE of this game's channel (spec "channel"): code = (extra.score + 2^19) >> 20 at every stream record; bit k = the
    cause whose oracle bit is k (gates8.py order, 37 compiled causes). Per step: the RAW ACTS of each armed cause (its bit set); bits of the
    four compiled but unarmed causes (UN8-R06, R12, P13, RP12) or of bit 37 up = UNATTRIBUTED; a non integer score, or a remainder
    score - code * 2^20 outside [-2^19, 2^19) = BADVALUE; the reset record (record 0) must carry code 0 (else RESET_BAD).
    Per armed cause: each raw act at t is ON_PASS (a gate pass of the cause at t, frozen gate), NEXT (no pass at t, a pass at t-1; the
    design acts on the gate step, so NEXT counts as unexplained, as on bserene), or OFF; each gate pass at t is ANSWERED (act at t) or SILENT.
    UNEXPLAINED = OFF + NEXT + SILENT + other body firings + UNATTRIBUTED + BADVALUE + RESET_BAD (armed). On the clean build and the
    disarmed twin every bit must be 0 (UNEXPLAINED = raw acts + UNATTRIBUTED + BADVALUE; gate passes are counted, "silent" by design).
    Also the oracle layer (evaluate_oracle firing steps) must equal the raw act steps per cause (raw_eq_oracle), and the frozen gate must
    equal the bug worker's port un8.Tracker + gates8 on the same stream (tracker_gate_mismatch), both counted.
Per episode row: gate pass steps, agent firing steps, discovery steps, other body firings, placement violations, firing steps of any body,
raw acts; per step owner and coach rule (core rows), the handover flags of the arm's harness record (r1.harness: ho_start, xS, xblk, xend,
xW), and the PLAY record per stream record: weapon, ammo_mag, ammo_reserve, extra.clips, hp, alive, pos, and per step applied presses
(fire, reload, next_weapon, use, jump, crouch, move) and events (kill by self, death of self, hit by self, damage taken); kills, deaths, hits,
shots, owner_steps and the arm counters (harness) copied from episodes.jsonl.

  mix_uvm8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, r"D:\wt\core-reflex-mix-unvanquished-8arms\drivers")   # REFILL: defs_uvm8 of the eight arm tree, read only
from defs_uvm8 import CLS, BIT, IDS, SHIFT, check_against_tag   # noqa: E402
check_against_tag()
BWT = r"D:\wt\bugs-unvanquished"
TAG = "bugs-unvanquished-freeze1"
SPEC_REL = "ufa/adapters/unvanquished/bugs/frozen_set-2026-12-08.json"
for sub in ("ufa", "bugs-work/more8/un8.py", "bugs-work/more8/gates8.py"):
    if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", sub]).returncode != 0:
        raise SystemExit(f"refused: the bug worktree's {sub} differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
RWT = r"D:\wt\bugs-unvanquished-refill"
RF_COMMIT = "3431ffb34644de22211437d2dabe66aa9892de9f"
RF_SPEC_REL = "ufa/adapters/unvanquished/bugs/armed_set-refill-2026-12-14.json"
RF_SPEC_SHA = "a41b504f3d5a79843fa7a13c574ed940f00072ed46b19e8f26c413470bac1ece"
for sub in ("ufa", "bugs-work/more8", "bugs-work/un8rf/gates_rf.py"):
    if subprocess.run(["git", "-C", RWT, "diff", "--quiet", RF_COMMIT, "--", sub]).returncode != 0:
        raise SystemExit(f"refused: the refill worktree's {sub} differs from the refill commit")
if subprocess.run(["git", "-C", RWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the refill worktree's ufa folder")
import hashlib                                                           # noqa: E402
_rt = subprocess.run(["git", "-C", RWT, "show", f"{RF_COMMIT}:{RF_SPEC_REL}"], capture_output=True, check=True).stdout
assert hashlib.sha256(_rt).hexdigest() == RF_SPEC_SHA
sys.path.insert(0, RWT)
sys.path.insert(0, os.path.join(RWT, "bugs-work", "more8"))
sys.path.insert(0, os.path.join(RWT, "bugs-work", "un8rf"))
from ufa.bugs.spec import load_armed_set                                 # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
import ufa                                                               # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(RWT).resolve(), ufa.__file__
import gates8 as G8                                                      # noqa: E402
import gates_rf as RF                                                    # noqa: E402
assert G8.IDS == IDS

SPEC = os.path.join(RWT, RF_SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
_ASET = load_armed_set(SPEC, catalogue=CAT, check_catalogue=True)
FROZEN_CLS = dict(CLS)
ARMED = sum(_ASET.data["armed"].values(), []) + list(_ASET.data["refill_ids"])
CLS = dict(CLS); CLS.update({b: RF.KIND[b] for b in RF.RF_IDS})
BIT = dict(BIT); BIT.update(RF.BIT)
assert sorted(ARMED) == sorted(CLS) and len(ARMED) == 39
assert sorted(sum(_ASET.data["armed_refill"].values(), [])) == sorted(ARMED)
CAUSES = [_ASET.cause(b) for b in ARMED]
UNARMED_BITS = {BIT[b] for b in IDS if b not in CLS}
BYBIT = {BIT[b]: b for b in CLS}


class Tracker(RF.RFTracker):
    pass


def _gates_all(F):
    return list(G8.gates_of(F)) + list(RF.gates_of(F))


PRESS = ("fire", "reload", "next_weapon", "use", "jump", "crouch", "move")


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"
    return json.loads(p.read_text()) if p.exists() else {}


def decode_score(o):
    v = (o.get("extra") or {}).get("score")
    if v is None:
        v = 0
    if not isinstance(v, int) or isinstance(v, bool):
        if isinstance(v, float) and v.is_integer():
            v = int(v)
        else:
            return None, "badvalue"
    code = (v + (1 << (SHIFT - 1))) >> SHIFT
    rem = v - (code << SHIFT)
    if code < 0 or not (-(1 << (SHIFT - 1)) <= rem < (1 << (SHIFT - 1))):
        return None, "badvalue"
    return code, None


def stream_rows(f):
    out = []
    for l in gzip.open(f, "rt", encoding="utf-8"):
        d = json.loads(l)
        if "i" in d:
            out.append(d)
    return out


def score(root, out, arms_sel=None):
    root, out = Path(root), Path(out)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name
                              and ".failed" not in p.name)
    cache = load_cache(out)
    for arm in arms:
        ad = root / arm
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, open(ad / "episodes.jsonl"))}
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
            g, e = int(m.group(1)), int(m.group(2))
            key = f"{arm}|{g}|{e}"
            if (g, e) not in eps or key in cache or not str(eps[(g, e)]["stream"]).replace("\\", "/").endswith(os.path.basename(f)):
                continue
            s = load_stream(f)
            row = {"passes": {}, "agent": {}, "disc": {}, "other_body": {}, "viol": {}, "errors": {}, "fires_all": {}}
            for c in CAUSES:
                try:
                    r = gate_and_fire(c, s, _ASET)
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                row["passes"][c.id] = list(r["passes"])
                row["agent"][c.id] = [fi.step for fi in r["fires"] if fi.body == AGENT]
                row["disc"][c.id] = [fi.step for fi in r["discoveries"]]
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = sorted({fi.step for fi in r["fires"]})
                row["viol"][c.id] = len(r["placement_violations"])
            st = stream_rows(f)
            raw, unat, bad = {}, {}, []
            reset_bad = 0
            trk = Tracker()
            tmis = Counter()
            play = {k: [] for k in ("weapon", "mag", "reserve", "clips", "hp", "alive", "pos")}
            press = {k: [] for k in PRESS}
            evs = {"kill": [], "death": [], "hit": [], "dmg_taken": [], "respawn": []}
            hflags = []
            psets = {b: set(row["passes"].get(b) or ()) for b in CLS}
            for t, x in enumerate(st):
                o = x["obs"]
                code, why = decode_score(o)
                if why:
                    bad.append(t)
                elif code:
                    if t == 0:
                        reset_bad += 1
                    for k in range(code.bit_length()):
                        if code >> k & 1:
                            if k in BYBIT:
                                raw.setdefault(BYBIT[k], []).append(t)
                            else:
                                unat.setdefault(str(k), []).append(t)
                gs = set(_gates_all(trk.step(o)))
                for b in CLS:
                    if (b in gs) != (t in psets[b]):
                        tmis[b] += 1
                me = o.get("self") or {}
                play["weapon"].append(me.get("weapon"))
                play["mag"].append(me.get("ammo_mag"))
                play["reserve"].append(me.get("ammo_reserve"))
                play["clips"].append((o.get("extra") or {}).get("clips"))
                play["hp"].append(me.get("hp"))
                play["alive"].append(me.get("alive"))
                p = me.get("pos")
                play["pos"].append([round(v, 1) for v in p] if p else None)
                a = x.get("action") or {}
                for k in PRESS:
                    press[k].append(a.get(k))
                for ev in o.get("events") or []:
                    ty = ev.get("type")
                    if ty == "kill" and ev.get("source") == "self":
                        evs["kill"].append(t)
                    elif ty == "death" and ev.get("target") == "self":
                        evs["death"].append(t)
                    elif ty == "hit" and ev.get("source") == "self":
                        evs["hit"].append(t)
                    elif ty == "damage_taken" and ev.get("target") == "self":
                        evs["dmg_taken"].append(t)
                    elif ty == "respawn" and ev.get("target") == "self":
                        evs["respawn"].append(t)
                h = ((x.get("r1") or {}).get("harness") or {})
                hflags.append({k: h[k] for k in ("ho_start", "xS", "xblk", "xend", "xW", "ho_len") if h.get(k)})
            core = ad / "core" / f"{arm}_g{g}_e{e}.jsonl.gz"
            crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()],
                       owner=[r.get("ow") for r in crow], rule=[r.get("rule") for r in crow],
                       raw_acts=raw, raw_unattributed=unat, badvalue=bad, reset_bad=reset_bad, tracker_gate_mismatch=dict(tmis),
                       play=play, press=press, events=evs, hflags=hflags,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), shots=ep.get("shots"), steps=ep.get("steps"),
                       owner_steps=ep.get("owner_steps"), harness=ep.get("harness"), stream=os.path.basename(f),
                       stream_sha256=ep.get("stream_sha256"))
            cache[key] = row
    out.mkdir(parents=True, exist_ok=True)
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))
    return cache


def frozen_equal(cache, root):
    """The frozen causes' passes of this copy against the frozen evaluator's own eval-rows.json in the same root (every episode)."""
    p = Path(root) / "eval-rows.json"
    if not p.exists():
        return {"present": False, "equal": None}
    fr = json.loads(p.read_text())
    diffs, n, miss = [], 0, []
    for k, r in cache.items():
        f = fr.get(k)
        if f is None:
            miss.append(k)
            continue
        for b in FROZEN_CLS:
            n += 1
            if sorted(r["passes"].get(b) or []) != sorted(f["passes"].get(b) or []):
                diffs.append([k, b])
    extra = [k for k in fr if k not in cache]
    return {"present": True, "episodes": len(cache), "cells": n, "missing_in_frozen": miss, "missing_here": extra, "diffs": diffs,
            "equal": not diffs and not miss and not extra}


def decode(cache, armed_build):
    """Every step decode per arm and cause (see the header). armed_build: True for armed roots (UNEXPLAINED as armed), False for clean or
    disarmed roots (every bit unexplained). Returns {arm: {cause: {...}}, arm + '|total': {...}}."""
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
        for b in CLS:
            d = A.setdefault(b, {"kind": CLS[b], "episodes": 0, "gate_steps": 0, "acts": 0, "on_pass": 0, "next": 0, "off": 0,
                                 "answered": 0, "silent": 0, "other_body": 0, "violations": 0, "oracle_steps": 0, "raw_eq_oracle": 0,
                                 "tracker_gate_mismatch": 0, "unexplained": 0, "errors": 0, "examples": []})
            d["episodes"] += 1
            if b in r["errors"]:
                d["errors"] += 1
                continue
            ps = set(r["passes"].get(b) or ())
            fa = set(r["fires_all"].get(b) or ())
            ra = set(r["raw_acts"].get(b) or ())
            d["oracle_steps"] += len(fa)
            d["raw_eq_oracle"] += int(ra == fa)
            d["tracker_gate_mismatch"] += int((r.get("tracker_gate_mismatch") or {}).get(b, 0))
            d["gate_steps"] += len(ps)
            d["acts"] += len(ra)
            offs, sil, nxt = [], [], []
            for t in sorted(ra):
                if t in ps:
                    d["on_pass"] += 1
                elif (t - 1) in ps:
                    d["next"] += 1
                    nxt.append(t)
                else:
                    d["off"] += 1
                    offs.append(t)
            if armed_build:
                for t in sorted(ps):
                    if t in ra:
                        d["answered"] += 1
                    else:
                        d["silent"] += 1
                        sil.append(t)
            ob = int(r["other_body"].get(b, 0) or 0)
            d["other_body"] += ob
            d["violations"] += r["viol"].get(b, 0)
            une = (len(offs) + len(nxt) + len(sil) + ob) if armed_build else len(ra) + ob
            d["unexplained"] += une
            if une and len(d["examples"]) < 5:
                d["examples"].append({"group": r["group"], "ep": r["ep"], "off": offs[:5], "next": nxt[:5], "silent": sil[:5],
                                      "acts": sorted(ra)[:5], "other_body": ob})
        ua = A.setdefault("|channel", {"unattributed_steps": 0, "unattributed_bits": Counter(), "badvalue_steps": 0, "reset_bad": 0,
                                       "examples": []})
        for k, v in (r.get("raw_unattributed") or {}).items():
            ua["unattributed_steps"] += len(v)
            ua["unattributed_bits"][k] += len(v)
            if len(ua["examples"]) < 5:
                ua["examples"].append({"group": r["group"], "ep": r["ep"], "bit": k, "t": v[:5]})
        ua["badvalue_steps"] += len(r.get("badvalue") or [])
        ua["reset_bad"] += int(r.get("reset_bad") or 0)
    for arm, A in list(out.items()):
        if arm.endswith("|total"):
            continue
        keys = ("gate_steps", "acts", "on_pass", "next", "off", "answered", "silent", "other_body", "violations", "oracle_steps",
                "tracker_gate_mismatch", "unexplained", "errors")
        tot = {k: sum(v.get(k, 0) for b, v in A.items() if b in CLS) for k in keys}
        ch = A.get("|channel")
        tot["unattributed_steps"] = ch["unattributed_steps"]
        tot["unattributed_bits"] = dict(ch["unattributed_bits"])
        tot["badvalue_steps"] = ch["badvalue_steps"]
        tot["reset_bad"] = ch["reset_bad"]
        tot["raw_eq_oracle_episode_bug"] = sum(v.get("raw_eq_oracle", 0) for b, v in A.items() if b in CLS)
        tot["episode_bug_cells"] = sum(v.get("episodes", 0) for b, v in A.items() if b in CLS)
        tot["episodes"] = sum(1 for r in cache.values() if r["arm"] == arm)
        tot["next_by_bug"] = {b: v["next"] for b, v in A.items() if b in CLS and v["next"]}
        tot["acts_by_bug"] = {b: v["acts"] for b, v in A.items() if b in CLS and v["acts"]}
        tot["unexplained_all"] = tot["unexplained"] + tot["unattributed_steps"] + tot["badvalue_steps"] + tot["reset_bad"]
        out[arm + "|total"] = tot
        ch["unattributed_bits"] = dict(ch["unattributed_bits"])
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    out = None
    if "--out" in args:
        i = args.index("--out"); out = args[i + 1]; del args[i:i + 2]
    assert_frozen = "--assert-frozen" in args
    if assert_frozen:
        args.remove("--assert-frozen")
    build = "armed"
    if "--build" in args:
        i = args.index("--build"); build = args[i + 1]; del args[i:i + 2]
    assert build in ("armed", "disarmed", "clean"), build
    root = args[0]
    out = out or root
    sel = args[1:] or None
    c = score(root, out, sel)
    dec = decode(c, build == "armed")
    fe = frozen_equal(c, Path(root))
    dec["|frozen_equal"] = fe
    (Path(out) / "decode-refill.json").write_text(json.dumps(dec, indent=1, default=str))
    print("FROZEN_EQUAL", json.dumps({k: v for k, v in fe.items() if k != "diffs"}), "diffs", fe.get("diffs", [])[:5])
    if assert_frozen and not fe.get("equal"):
        raise SystemExit("refused: frozen causes' passes differ from the frozen evaluator's eval-rows.json")
    for k, v in dec.items():
        if k.endswith("|total"):
            print("DECODE", build, k, {kk: vv for kk, vv in v.items() if kk not in ("acts_by_bug",)})
    for arm in sorted({r["arm"] for r in c.values()}):
        rows = [r for r in c.values() if r["arm"] == arm]
        fires = sum(1 for r in rows for b in CLS if r["fires_all"].get(b))
        disc = sum(1 for r in rows for b in CLS if r["disc"].get(b))
        print(f"{arm:22s} eps {len(rows):3d} episode-bug discoveries {disc:4d} episode-bug firings (any body) {fires:4d} "
              f"errors {sum(len(r['errors']) for r in rows)} violations {sum(sum(r['viol'].values()) for r in rows)}")
