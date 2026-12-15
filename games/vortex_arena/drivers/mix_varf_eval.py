r"""REFILL COPY (vortex_arena, 2026-12-15) of mix_va8_eval.py. Changes, nothing else: (1) the set is the REFILL spec
armed_set-refill-2026-12-14.json in the refill worktree D:\wt\bugs-vortex_arena-refill at the refill build commit 4e073d9d8 (the ufa folder must equal
that commit, no untracked file under it); 72 causes (36 frozen + 36 VA8-RF), class map defs_varf.py; (2) KNOWN_MASK covers bits
0..71 (it is built from the 72 bits as before); (3) the tracker check compares the frozen ids with custom_2026_12_08.gate_steps_ids
and the new ids with custom_refill_2026_12_14.gate_steps_ids (the same check, two ports); (4) it writes eval-rows-refill.json and
decode-refill.json (never the frozen eval-rows.json / decode.json). Gate, oracle, attribution and decode code unchanged. Original
docstring follows.

EIGHT ARM check on vortex_arena freeze1 (2026-12-11): the evaluator. Written BEFORE any run.

Score arm folders with the FROZEN vortex_arena freeze1 bug set (tag bugs-vortex_arena-freeze1, b1424e15a, spec
armed_set_2026-12-08.json; gate VA8, oracle VA8_BIT and plugin custom_2026_12_08 read only from D:\wt\bugs-vortex_arena, whose ufa
folder must equal the tag with no untracked file under it). All 36 causes of the spec are armed and counted (drivers/defs_va8.py;
0 spares). Catalogue check is ON (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read only).
A discovery is the frozen attribution rule (ufa.bugs.attribution.gate_and_fire).

THE BUG CHANNEL DECODED AT EVERY STEP: extra.map published as "stormkeep#<decimal bits>" (bit n of cause n in custom_2026_12_08.BIT).
Per armed cause: gate steps (frozen gate), raw act steps (bits >> bit & 1), acts off gate (bit without gate; NEXT = step right after a
gate pass), silent gate passes (gate without bit), oracle off gate, other body, violations, plus tracker_gate_mismatch against
custom_2026_12_08.gate_steps_ids(obs), malformed tags, unknown bits, and reset-row bits.
UNEXPLAINED = acts_off_gate + silent_gate + oracle_off_gate + other_body + malformed_steps + unknown_bit_steps + reset_bit_steps + tracker_gate_mismatch.
It must be 0 on the armed build. On clean and disarmed builds: 0 raw acts, 0 oracle firings of all 36 causes, 0 suffixed map steps.

  mix_va8_eval.py <root> [--out <dir>] [arm ...]     writes <out>/eval-rows.json and <out>/decode.json
"""
import glob
import gzip
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

BWT = r"D:\wt\bugs-vortex_arena-refill"   # REFILL
TAG = "4e073d9d85fd0f29c885505e24f93bd563fc5b7d"
SPEC_REL = "ufa/adapters/vortex_arena/bugs/armed_set-refill-2026-12-14.json"
if subprocess.run(["git", "-C", BWT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0:
    raise SystemExit("refused: the bug worktree's ufa folder differs from the freeze tag")
if subprocess.run(["git", "-C", BWT, "ls-files", "--others", "--exclude-standard", "--", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: untracked files under the bug worktree's ufa folder")
sys.path.insert(0, BWT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ufa.bugs.spec import load_armed_set                                 # noqa: E402
from ufa.bugs.stream import load_stream, AGENT                           # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
from ufa.adapters.vortex_arena.bugs import custom_2026_12_08 as VA       # noqa: E402
from ufa.adapters.vortex_arena.bugs import custom_refill_2026_12_14 as RFP   # noqa: E402  REFILL
import ufa                                                               # noqa: E402
from defs_varf import CLS, check_against_tag, NEW_IDS                    # noqa: E402  REFILL

assert Path(ufa.__file__).resolve().parent.parent == Path(BWT).resolve(), ufa.__file__
TIER, ALL_IDS, BITS = check_against_tag()
assert len(ALL_IDS) == 72
KNOWN_MASK = sum(1 << b for b in BITS.values())
SPEC = os.path.join(BWT, SPEC_REL)
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"


def load_cache(out):
    p = Path(out) / "eval-rows-refill.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def parse_tag(v):
    if not isinstance(v, str):
        return None, "not_str"
    if "#" not in v:
        return 0, None
    base, b = v.split("#", 1)
    if base != "stormkeep" or not b.isdigit():
        return None, f"malformed:{v!r}"
    return int(b), None


def decode_channel(s):
    codes, malformed, unknown_bits, reset_bits, suffixed_steps = [], [], [], [], 0
    for t in range(len(s)):
        o = s.obs(t)
        mv = (o.get("extra") or {}).get("map")
        if isinstance(mv, str) and "#" in mv:
            suffixed_steps += 1
        c, err = parse_tag(mv)
        if err is not None:
            malformed.append(t)
            codes.append(0)
            continue
        if t == 0 and c != 0:
            reset_bits.append(t)
        if c & ~KNOWN_MASK:
            unknown_bits.append(t)
        codes.append(c)
    return codes, malformed, unknown_bits, reset_bits, suffixed_steps


def d3(a, b):
    return math.sqrt((float(a[0]) - float(b[0])) ** 2 + (float(a[1]) - float(b[1])) ** 2 + (float(a[2]) - float(b[2])) ** 2)


def per_step(arm_dir, g, e, s, act_path):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    crow = [json.loads(l) for l in gzip.open(core, "rt", encoding="utf-8")] if core.exists() else []
    owner = [r.get("ow") for r in crow]
    rule = [r.get("rule") for r in crow]
    arows = [json.loads(l) for l in open(act_path, encoding="utf-8") if l.strip()] if act_path and Path(act_path).exists() else []
    use_press = [1 if (r.get("a") or {}).get("use") else 0 for r in arows]
    nw_press = [1 if (r.get("a") or {}).get("next_weapon") else 0 for r in arows]
    rl_press = [1 if (r.get("a") or {}).get("reload") else 0 for r in arows]
    fire_press = [1 if (r.get("a") or {}).get("fire") else 0 for r in arows]

    obs_list = [s.obs(t) for t in range(len(s))]
    port_gates = [a | b for a, b in zip(VA.gate_steps_ids(obs_list), RFP.gate_steps_ids(obs_list))]   # REFILL: both ports

    weapon, alive, perc, hp, armor, pos, mag, res = [], [], [], [], [], [], [], []
    shots, hits, dmgs, armor_up, over_up, tele_st = [], [], [], [], [], []
    kill_dist, wkill_steps, ekill_steps, respawn_steps = [], [], [], []
    prev_alive = False
    prev_pos = None
    prev_hp = 0.0
    prev_arm = 0.0
    prev_weap = ""
    prev_shots_tot = 0
    for t, o in enumerate(obs_list):
        me = o.get("self") or {}
        ex = o.get("extra") or {}
        al = 1 if me.get("alive") else 0
        w = me.get("weapon") or ""
        h = me.get("hp")
        ar = me.get("armor")
        p_ = me.get("pos")
        weapon.append(w)
        alive.append(al)
        perc.append(len(o.get("perceived") or []))
        hp.append(h)
        armor.append(ar)
        pos.append([round(float(v), 2) for v in p_[:3]] if p_ else None)
        mag.append(me.get("ammo_mag"))
        res.append(me.get("ammo_reserve"))
        evs = o.get("events") or []
        resp = any(ev.get("type") == "respawn" for ev in evs)
        if resp:
            respawn_steps.append(t)
        if t > 0 and prev_alive and al and not resp and p_ and prev_pos:
            au = 1 if (ar is not None and float(ar) > prev_arm) else 0
            ou = 1 if (h is not None and float(h) > prev_hp and float(h) > 100.0) else 0
            tl = 1 if d3(p_, prev_pos) > VA.TELE_JUMP else 0
        else:
            au = ou = tl = 0
        armor_up.append(au)
        over_up.append(ou)
        tele_st.append(tl)

        acts = {a.get("id"): a for a in (o.get("actors") or [])}
        nh = ndmg = 0
        st_tot = ex.get("shots")
        if t == 0:
            nf = 0
            prev_shots_tot = int(st_tot) if st_tot is not None else 0
        elif st_tot is not None:
            nf = max(0, int(st_tot) - prev_shots_tot)
            prev_shots_tot = int(st_tot)
        else:
            nf = sum(1 for ev in evs if ev.get("type") == "weapon_fired" and ev.get("source") in ("self", None))
        for ev in evs:
            ty = ev.get("type")
            if ty == "hit" and ev.get("source") == "self":
                det = ev.get("detail") if isinstance(ev.get("detail"), str) else ""
                if det.startswith("weapon/") and det[7:].split("|")[0] == prev_weap:
                    nh += 1
            elif ty == "damage_taken" and isinstance(ev.get("detail"), str) and ev["detail"].startswith("enemy:"):
                ndmg += 1
            elif ty == "kill" and ev.get("source") == "self":
                a = acts.get(ev.get("target"))
                d = d3(p_, a["pos"]) if a and a.get("pos") and p_ else None
                det = ev.get("detail") if isinstance(ev.get("detail"), str) else ""
                is_w = det.startswith("weapon/") and det[7:].split("|")[0] == prev_weap
                if is_w:
                    wkill_steps.append(t)
                else:
                    ekill_steps.append(t)
                kill_dist.append([t, round(d, 2) if d is not None else None, ev.get("target"), "weapon" if is_w else "push", det])
        shots.append(nf)
        hits.append(nh)
        dmgs.append(ndmg)
        prev_alive = bool(al)
        prev_pos = p_
        prev_hp = float(h) if h is not None else 0.0
        prev_arm = float(ar) if ar is not None else 0.0
        prev_weap = w

    kills = [t for t in range(len(s)) for _ in s.events(t, "kill", source=AGENT)]
    deaths = [t for t in range(len(s)) if s.events(t, "death", target=AGENT)]
    return dict(
        owner=owner, rule=rule, weapon=weapon, alive=alive, perc=perc, hp=hp, armor=armor, pos=pos, mag=mag, res=res,
        shots_step=shots, hits_step=hits, dmg_step=dmgs, armor_up_step=armor_up, over_up_step=over_up, tele_step=tele_st,
        kill_dist=kill_dist, wkill_steps=wkill_steps, ekill_steps=ekill_steps, kill_steps=kills, death_steps_ev=deaths,
        respawn_steps=respawn_steps, use_press=use_press, nw_press=nw_press, rl_press=rl_press, fire_press=fire_press,
    ), port_gates


def score(root, out=None, arms_sel=None):
    root = Path(root)
    out = Path(out) if out else root
    out.mkdir(parents=True, exist_ok=True)
    arms = arms_sel or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)
    aset = load_armed_set(SPEC, catalogue=CAT)
    causes = [aset.cause(b) for b in ALL_IDS]
    cache = load_cache(out)
    for arm in arms:
        ad = root / arm
        eps = {(r["group"], r["episode"]): r for r in map(json.loads, open(ad / "episodes.jsonl", encoding="utf-8"))}
        for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
            m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
            if not m or ".cut-" in f:
                continue
            g, e, att = int(m.group(1)), int(m.group(2)), int(m.group(3))
            key = f"{arm}|{g}|{e}"
            if (g, e) not in eps or key in cache:
                continue
            ep = eps[(g, e)]
            sf = str(ep.get("stream", ep.get("stream_file", ""))).replace("\\", "/")
            if sf and not sf.endswith(os.path.basename(f)):
                continue
            s = load_stream(f)
            act_p = ad / "actions" / f"{arm}_g{g}_e{e}.a{att}.jsonl"
            row = {"passes": {}, "agent": {}, "disc": {}, "other_body": {}, "viol": {}, "errors": {}, "fires_all": {}}
            for c in causes:
                try:
                    r = gate_and_fire(c, s, aset)
                except Exception as ex:  # noqa: BLE001
                    row["errors"][c.id] = repr(ex)[:300]
                    continue
                row["passes"][c.id] = list(r["passes"])
                row["agent"][c.id] = [fi.step for fi in r["fires"] if fi.body == AGENT]
                row["disc"][c.id] = [fi.step for fi in r["discoveries"]]
                row["other_body"][c.id] = sum(1 for fi in r["fires"] if fi.body != AGENT)
                row["fires_all"][c.id] = sorted({fi.step for fi in r["fires"]})
                row["viol"][c.id] = len(r["placement_violations"])
            codes, malformed, unknown_bits, reset_bits, suffixed_steps = decode_channel(s)
            raw = {b: [t for t, c in enumerate(codes) if c and ((c >> BITS[b]) & 1)] for b in ALL_IDS}
            ps, port_gates = per_step(ad, g, e, s, act_p)
            tmis = 0
            for b in ALL_IDS:
                port_steps = [t for t in range(len(port_gates)) if b in port_gates[t]]
                if port_steps != row["passes"].get(b, []):
                    tmis += 1
            row.update(
                arm=arm, group=g, ep=e, n=len(s), lives=[list(x) for x in s.lives()], **ps,
                kills=ep.get("kills"), deaths=ep.get("deaths"), hits=ep.get("hits"), visible_hits=ep.get("visible_hits"),
                shots=ep.get("shots"), damage=ep.get("damage"), steps=ep.get("steps"), owner_steps=ep.get("owner_steps"),
                stream=os.path.basename(f), stream_path=str(Path(f).resolve()), harness=ep.get("harness"),
                raw_acts={b: v for b, v in raw.items() if v}, malformed_steps=malformed,
                unknown_bit_steps=unknown_bits, reset_bit_steps=reset_bits, suffixed_steps=suffixed_steps,
                tracker_gate_mismatch=tmis,
            )
            cache[key] = row
    (out / "eval-rows-refill.json").write_text(json.dumps(cache, default=str), encoding="utf-8")
    return cache


COLS = ("episodes", "gate_steps", "raw_acts", "oracle_fires", "acts_off_gate", "next", "silent_gate", "oracle_off_gate",
        "other_body", "violations", "unexplained", "errors")


def decode(cache):
    out = {}
    for r in cache.values():
        A = out.setdefault(r["arm"], {})
        for b in ALL_IDS:
            d = A.setdefault(b, {**{k: 0 for k in COLS}, "kind": CLS[b], "armed": True, "examples": []})
            d["episodes"] += 1
            if b in r["errors"]:
                d["errors"] += 1
                continue
            G = set(r["passes"].get(b) or ())
            Ar = set((r.get("raw_acts") or {}).get(b) or ())
            F = set(r["agent"].get(b) or ())
            nb = int(r["other_body"].get(b, 0) or 0)
            d["gate_steps"] += len(G)
            d["raw_acts"] += len(Ar)
            d["oracle_fires"] += len(F)
            d["other_body"] += nb
            d["violations"] += r["viol"].get(b, 0)
            off = Ar - G
            sil = G - Ar
            foff = F - G
            d["acts_off_gate"] += len(off)
            d["next"] += len({t for t in off if t - 1 in G})
            d["silent_gate"] += len(sil)
            d["oracle_off_gate"] += len(foff)
            d["unexplained"] += len(off) + len(sil) + len(foff) + nb
            if (off or sil or foff or nb) and len(d["examples"]) < 8:
                d["examples"].append({"group": r["group"], "ep": r["ep"], "off": sorted(off)[:5], "silent": sorted(sil)[:5],
                                      "oracle_off": sorted(foff)[:5], "other_body": nb})
    for arm, A in list(out.items()):
        rows = [r for r in cache.values() if r["arm"] == arm]
        tot = {k: sum(v[k] for b, v in A.items() if b in CLS) for k in COLS if k != "episodes"}
        tot["episodes"] = len(rows)
        tot["malformed_steps"] = sum(len(r.get("malformed_steps") or ()) for r in rows)
        tot["unknown_bit_steps"] = sum(len(r.get("unknown_bit_steps") or ()) for r in rows)
        tot["reset_bit_steps"] = sum(len(r.get("reset_bit_steps") or ()) for r in rows)
        tot["suffixed_steps"] = sum(int(r.get("suffixed_steps") or 0) for r in rows)
        tot["tracker_gate_mismatch"] = sum(int(r.get("tracker_gate_mismatch") or 0) for r in rows)
        tot["unexplained_total"] = (tot["unexplained"] + tot["malformed_steps"] + tot["unknown_bit_steps"]
                                    + tot["reset_bit_steps"] + tot["tracker_gate_mismatch"])
        out[arm + "|total"] = tot
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    out = None
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    root, sel = args[0], (args[1:] or None)
    cache = score(root, out, sel)
    dec = decode(cache)
    od = Path(out or root)
    (od / "decode-refill.json").write_text(json.dumps(dec, indent=1), encoding="utf-8")
    for k, v in sorted(dec.items()):
        if k.endswith("|total"):
            print(k[:-6], v)
    for arm in sorted({r["arm"] for r in cache.values()}):
        R = [r for r in cache.values() if r["arm"] == arm]
        print(f"reach {arm:18s} eps {len(R):2d} ep-bug gate {sum(bool(v) for r in R for b, v in r['passes'].items() if b in CLS):3d} "
              f"disc {sum(bool(v) for r in R for b, v in r['disc'].items() if b in CLS):3d} "
              f"viol {sum(r['viol'].get(b, 0) for r in R for b in CLS)} err {sum(len(r['errors']) for r in R)}")
