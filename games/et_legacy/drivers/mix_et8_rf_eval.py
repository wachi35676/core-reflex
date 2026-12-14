r"""REFILL COPY (et_legacy, 2026-12-15) of mix_et8_eval.py (sha256 90004398dd626514025ff972d32f47359ecfb725a8bd3957ac30ed9e670d9712). Changes, nothing else:
  (1) the bug set is the refill spec armed_set-refill-2026-12-14.json of the refill worktree D:\wt\bugs-et_legacy-refill at the
      refill run commit b91003165258b61826c8322798040407cbdb33b7 (its ufa folder must equal that commit, no untracked file under it); 52 causes: the 39 frozen ones
      (asserted equal to the freeze tag bugs-et_legacy-freeze3 of D:\wt\bugs-et_legacy, read by git show) and the 13 ETM-RF ones
      (gate ETRF_GATE, oracle ETRF_BIT, plugin custom_refill_20261214); the class and tier counts are asserted on the 39;
  (2) BIT also takes the ETRF_BIT rows (design_refill_20261214.BY_ID_RF); the 52 (channel, bit) pairs must be distinct. The refill
      build compiles exactly these 52 causes (not the eleven never armed 2026-12-07 candidates), so UNATTRIBUTED must still be 0;
  (3) output files eval-rows-refill.json and decode-refill.json (same row format); the cache read is eval-rows-refill.json.
Original docstring follows.

EIGHT ARM check on et_legacy freeze3 (2026-12-11 task): port of mix_et_eval.py (five arm check, freeze2) with
(a) the freeze3 tag and spec (bugs-et_legacy-freeze3 at bc14d4c70, armed_set_2026-12-08-freeze3.json, the 39 ids of its "armed" key; the
    bug worktree's ufa folder must equal the tag with no untracked file under it), read from the tag;
(b) the catalogue check ON with no fallback (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only);
(c) an --out folder, so recorded roots of the five arm check are only read (rows and decode are written to --out, default <root>);
(d) "fires_all" per cause (firing steps of any body) beside the frozen rule's fields;
(e) the EVERY STEP DECODE, written to <out>/decode.json, in two layers:
    ORACLE LAYER per armed cause (the classes of the bug worker's refreeze3_eval.py, which is how freeze3 was proven):
      acts = oracle firing steps of the cause (any body). Each act at t is ON_PASS (a gate pass of the cause at t), NEXT (no pass at t, a
      pass at t-1: one control step late, listed per bug and NOT in UNEXPLAINED, because it follows its own gate pass and never
      precedes it; the Red Eclipse finding of 2026-12-10 is why it has its own column), OFF_DEATH (neither, and the agent dead at t or
      t-1, a death, respawn or round start event at t or t-1, or the last step: the ET oracle skips untrusted steps and a bump made on a
      death frame decodes at the respawn step), or OFF_ELSE. Each gate pass at t is ANSWERED (act at t), LATE (no act at t, act at
      t+1) or SILENT (no act at t or t+1). Firings by a body other than the agent are counted.
      UNEXPLAINED = OFF_DEATH + OFF_ELSE + SILENT + other body firings. It must be 0 on the armed build.
    RAW BIT LAYER at every step: the effect channels are the agent's scoreboard death counter (extra.deaths, channel D) and kill
      counter (extra.kills, channel K); each cause adds 2^bit. The build compiles all 50 candidate causes and the spec holds 39, so the
      39 oracles cannot see the other 11. With the oracle's own decoder (custom_20261207.decode: the per step change modulo 2^32 with
      the clean low bits removed, skipping untrusted and falling steps), every set bit of both channels at every step is read:
      bits of an armed cause (the 39 (channel, bit) pairs of design_20261207 and custom_luger_20261207) and UNATTRIBUTED bits (any other
      bit). UNATTRIBUTED must be 0 on every build; on clean and disarmed every bit must be 0.
    On clean and disarmed builds: 0 oracle firings of the 39 and 0 raw bits.

Five arm header (mix_et_eval.py) follows.
Score arm folders of a mix_et batch with the FROZEN et_legacy bug set. A discovery is the frozen attribution rule
(ufa.bugs.attribution.gate_and_fire): the bug's oracle fired for body self at or after the agent's first pass of the bug's own gate in
the same episode. Per cause and episode the row keeps: gate pass steps, agent firing steps, discovery steps, firings by other bodies,
placement violations; plus per step owner and rule (core rows), the held weapon, ammo_mag and ammo_reserve per stream record, lives,
kills and deaths (copied from episodes.jsonl; the bug effects write extra.kills and extra.deaths, so they are never read from extra).

  mix_et8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json, prints a short table
"""
import glob, gzip, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

BWT = r"D:\wt\bugs-et_legacy-refill"   # REFILL
TAG = "b91003165258b61826c8322798040407cbdb33b7"   # REFILL: the refill run commit
TAG_COMMIT = "b91003165258b61826c8322798040407cbdb33b7"
SPEC_REL = "ufa/adapters/et_legacy/bugs/armed_set-refill-2026-12-14.json"   # REFILL
_FZ = json.loads(subprocess.run(["git", "-C", r"D:\wt\bugs-et_legacy", "show", "bugs-et_legacy-freeze3:ufa/adapters/et_legacy/bugs/armed_set_2026-12-08-freeze3.json"], capture_output=True, check=True).stdout)   # REFILL
assert subprocess.run(["git", "-C", BWT, "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True, check=True).stdout.strip() == TAG_COMMIT
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the bug worktree's ufa folder differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
from ufa.bugs.spec import load_armed_set                                 # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
import ufa                                                               # noqa: E402
assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__

SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"
_TB = subprocess.run(["git", "-C", BWT, "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout
assert Path(SPEC).read_bytes().replace(b"\r\n", b"\n") == _TB.replace(b"\r\n", b"\n")
SP = json.loads(_TB)
ARMED = list(SP["armed"])
CLS = {c["id"]: c["class"] for c in SP["causes"]}
TIER = {c["id"]: c["tier"] for c in SP["causes"]}
RF_IDS = ['ETM-RF-P01', 'ETM-RF-P02', 'ETM-RF-P03', 'ETM-RF-P04', 'ETM-RF-P05', 'ETM-RF-RP01', 'ETM-RF-RP02', 'ETM-RF-RP03', 'ETM-RF-RP04', 'ETM-RF-RP05', 'ETM-RF-RP06', 'ETM-RF-RP07', 'ETM-RF-RP08']   # REFILL
assert SP["causes"][:39] == _FZ["causes"] and ARMED[:39] == list(_FZ["armed"]) and ARMED[39:] == RF_IDS   # REFILL
assert ARMED == list(CLS) and len(CLS) == 52 and Counter(CLS[b] for b in ARMED[:39]) == Counter({"R": 13, "P": 13, "RP": 13})   # REFILL: 52, counts on the 39
assert Counter((CLS[b], TIER[b]) for b in ARMED[:39]) == Counter({("R", "complex"): 7, ("R", "simple"): 6, ("P", "complex"): 11,
                                                           ("P", "simple"): 2, ("RP", "complex"): 13})
KINDS = ("R", "P", "RP")
_ASET = load_armed_set(SPEC, catalogue=CAT, check_catalogue=True)      # loads the plugins (gates, oracles) with the catalogue check ON
assert [c.id for c in _ASET.causes] == ARMED
from ufa.adapters.et_legacy.bugs import custom_20261207 as C7           # noqa: E402
from ufa.adapters.et_legacy.bugs.design_20261207 import BY_ID           # noqa: E402
from ufa.adapters.et_legacy.bugs.custom_luger_20261207 import BY_ID_L   # noqa: E402
from ufa.adapters.et_legacy.bugs.design_refill_20261214 import BY_ID_RF   # noqa: E402  REFILL
BIT = {}
for c in _ASET.causes:
    row = {"ETM_BIT": BY_ID, "ETL_BIT": BY_ID_L, "ETRF_BIT": BY_ID_RF}[c.oracle["type"]].get(c.oracle["id"])   # REFILL: + ETRF_BIT
    assert c.oracle["type"] in ("ETM_BIT", "ETL_BIT", "ETRF_BIT") and c.oracle["id"] == c.id and row is not None, c.id
    BIT[c.id] = (row["ch"], row["bit"])
assert len(set(BIT.values())) == 52, "two armed causes share a channel bit"   # REFILL
BYBIT = {v: k for k, v in BIT.items()}


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"   # REFILL
    return json.loads(p.read_text()) if p.exists() else {}


def per_step(arm_dir, g, e, s):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt")] if core.exists() else []
    owner = [r.get("ow") for r in crow]                      # owner[t-1] = owner of control step t
    rule = [r.get("rule") for r in crow]
    weapon, mag, res = [], [], []
    for t in range(len(s)):                                  # weapon[t] at stream record t (record 0 = the reset)
        try:
            me = s.obs(t).get("self") or {}
        except Exception:                                    # noqa: BLE001
            me = {}
        weapon.append(me.get("weapon"))
        mag.append(me.get("ammo_mag"))
        res.append(me.get("ammo_reserve"))
    return owner, rule, weapon, mag, res


def deathish(s, t):
    """refreeze3_eval.deathish, verbatim logic: agent dead at t or t-1, a death, respawn or round start event at t or t-1, or the last step."""
    for u in (t, t - 1):
        if u < 0:
            continue
        try:
            if not s.alive(u):
                return True
        except Exception:                                           # noqa: BLE001
            pass
        ev = s.events(u, ["death", "respawn", "round_start", "spawn", "kill_self"])
        if ev and any(e.get("type") in ("respawn", "round_start", "spawn") or e.get("actor") in (0, "agent", None) for e in ev):
            return True
    return t >= len(s) - 1


def raw_bits(s):
    """every step: {t: [(ch, bit), ...]} of the set bits of both channels, with the oracle's own decoder."""
    out = {}
    for t in range(1, len(s)):
        for ch in ("D", "K"):
            v = C7.decode(s, t, ch)
            if v:
                for bit in range(32):
                    if (v >> bit) & 1:
                        out.setdefault(t, []).append((ch, bit))
    return out


def score(root, out, arms_sel=None):
    root, out = Path(root), Path(out)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)
    aset = _ASET
    causes = list(aset.causes)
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
            for c in causes:
                try:
                    r = gate_and_fire(c, s, aset)
                except Exception as ex:                      # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                row["passes"][c.id] = list(r["passes"])
                row["agent"][c.id] = [fi.step for fi in r["fires"] if fi.body == AGENT]
                row["disc"][c.id] = [fi.step for fi in r["discoveries"]]
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = sorted({fi.step for fi in r["fires"]})
                row["viol"][c.id] = len(r["placement_violations"])
            # decode helpers kept per row: deathish flags at the steps that need them, and the raw bits of every step
            need = set()
            for b in CLS:
                ps, fa = set(row["passes"].get(b) or ()), set(row["fires_all"].get(b) or ())
                need |= {t for t in fa if t not in ps and (t - 1) not in ps}
                need |= {t for t in ps if t not in fa and (t + 1) not in fa}
            row["deathish"] = {str(t): deathish(s, t) for t in sorted(need)}
            rb = raw_bits(s)
            row["raw_bits"] = {str(t): [f"{ch}{bit}" for ch, bit in v] for t, v in rb.items()}
            row["raw_unattributed"] = {str(t): [f"{ch}{bit}" for ch, bit in v if (ch, bit) not in BYBIT] for t, v in rb.items()
                                       if any((ch, bit) not in BYBIT for ch, bit in v)}
            owner, rule, weapon, mag, res = per_step(ad, g, e, s)
            ep = eps[(g, e)]
            row.update(arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], owner=owner, rule=rule, weapon=weapon,
                       mag=mag, reserve=res,
                       kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), shots=ep.get("shots"), steps=ep.get("steps"),
                       owner_steps=ep.get("owner_steps"), harness=ep.get("harness"), stream=os.path.basename(f),
                       stream_sha256=ep.get("stream_sha256"))
            cache[key] = row
    out.mkdir(parents=True, exist_ok=True)
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str))   # REFILL
    return cache


def decode(cache):
    """Every step decode per arm and cause (see the header). Returns {arm: {cause: {...}}, arm + '|total': {...}}."""
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
        dth = r.get("deathish") or {}
        rawb = r.get("raw_bits") or {}
        for b in CLS:
            d = A.setdefault(b, {"kind": CLS[b], "episodes": 0, "gate_steps": 0, "acts": 0, "on_pass": 0, "next": 0, "off_death": 0,
                                 "off_else": 0, "answered": 0, "late": 0, "silent": 0, "silent_death": 0, "other_body": 0,
                                 "violations": 0, "raw_bit_steps": 0, "raw_eq_oracle": 0, "unexplained": 0, "errors": 0,
                                 "examples": [], "next_examples": []})
            d["episodes"] += 1
            if b in r["errors"]:
                d["errors"] += 1
                continue
            ps = set(r["passes"].get(b) or ())
            fa = set(r["fires_all"].get(b) or ())
            ch, bit = BIT[b]
            rb = {int(t) for t, v in rawb.items() if f"{ch}{bit}" in v}
            d["raw_bit_steps"] += len(rb)
            d["raw_eq_oracle"] += int(rb == fa)
            d["gate_steps"] += len(ps)
            d["acts"] += len(fa)
            offs, sil, nxt = [], [], []
            for t in sorted(fa):
                if t in ps:
                    d["on_pass"] += 1
                elif (t - 1) in ps:
                    d["next"] += 1
                    nxt.append(t)
                elif dth.get(str(t)):
                    d["off_death"] += 1
                    offs.append(t)
                else:
                    d["off_else"] += 1
                    offs.append(t)
            for t in sorted(ps):
                if t in fa:
                    d["answered"] += 1
                elif (t + 1) in fa:
                    d["late"] += 1
                else:
                    d["silent"] += 1
                    d["silent_death"] += int(bool(dth.get(str(t))))
                    sil.append(t)
            ob = int(r["other_body"].get(b, 0) or 0)
            d["other_body"] += ob
            d["violations"] += r["viol"].get(b, 0)
            d["unexplained"] += len(offs) + len(sil) + ob
            if (offs or sil or ob) and len(d["examples"]) < 5:
                d["examples"].append({"group": r["group"], "ep": r["ep"], "off": offs[:5], "silent": sil[:5], "other_body": ob})
            if nxt and len(d["next_examples"]) < 5:
                d["next_examples"].append({"group": r["group"], "ep": r["ep"], "next": nxt[:5]})
        ua = A.setdefault("|unattributed", {"steps": 0, "bits": Counter(), "examples": []})
        for t, v in (r.get("raw_unattributed") or {}).items():
            ua["steps"] += 1
            ua["bits"].update(v)
            if len(ua["examples"]) < 5:
                ua["examples"].append({"group": r["group"], "ep": r["ep"], "t": int(t), "bits": v})
    for arm, A in list(out.items()):
        if arm.endswith("|total"):
            continue
        keys = ("gate_steps", "acts", "on_pass", "next", "off_death", "off_else", "answered", "late", "silent", "silent_death",
                "other_body", "violations", "raw_bit_steps", "unexplained", "errors")
        tot = {k: sum(v.get(k, 0) for b, v in A.items() if b in CLS) for k in keys}
        ua = A.get("|unattributed") or {"steps": 0, "bits": Counter()}
        tot["unattributed_steps"] = ua["steps"]
        tot["unattributed_bits"] = dict(ua["bits"])
        tot["raw_eq_oracle_episode_bug"] = sum(v.get("raw_eq_oracle", 0) for b, v in A.items() if b in CLS)
        tot["episode_bug_cells"] = sum(v.get("episodes", 0) for b, v in A.items() if b in CLS)
        tot["episodes"] = sum(1 for r in cache.values() if r["arm"] == arm)
        tot["next_by_bug"] = {b: v["next"] for b, v in A.items() if b in CLS and v["next"]}
        tot["unexplained_all"] = tot["unexplained"] + tot["unattributed_steps"]
        out[arm + "|total"] = tot
        if "|unattributed" in A:
            A["|unattributed"]["bits"] = dict(A["|unattributed"]["bits"])
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    root = args[0]
    out = root
    if "--out" in args:
        i = args.index("--out"); out = args[i + 1]; del args[i:i + 2]
    sel = args[1:] or None
    c = score(root, out, sel)
    dec = decode(c)
    (Path(out) / "decode-refill.json").write_text(json.dumps(dec, indent=1, default=str))   # REFILL
    for k, v in dec.items():
        if k.endswith("|total"):
            print("DECODE", k, {kk: vv for kk, vv in v.items()})
    arms = sorted({r["arm"] for r in c.values()})
    for arm in arms:
        rows = [r for r in c.values() if r["arm"] == arm]
        fires = sum(1 for r in rows for b in CLS if r["fires_all"].get(b))
        disc = sum(1 for r in rows for b in CLS if r["disc"].get(b))
        print(f"{arm:22s} eps {len(rows):3d} episode-bug discoveries {disc:4d} episode-bug firings (any body) {fires:4d} "
              f"errors {sum(len(r['errors']) for r in rows)} violations {sum(sum(r['viol'].values()) for r in rows)}")
