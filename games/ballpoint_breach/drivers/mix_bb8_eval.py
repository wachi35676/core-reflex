r"""EIGHT ARM check on ballpoint_breach freeze5 (2026-12-10): copy of drivers/mix_bbf5_eval.py (the freeze5 baseline evaluator, cross proof
6480/6480 cells on the bug worker's D5; not edited) with three changes, nothing else:
  1. the catalogue check is ON with no fallback (C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv, read
     only; present since the 2026-12-08 afternoon note; check_catalogue=True, loads 70 causes);
  2. per step arrays added to each row for the play and diagnosis readers: weapon (self.weapon after control step t), hp, alive, kills_t
     (self kill events in step t), died_t (alive before step t and not alive after it), and lives (start step, end step, kills, owner
     steps, died);
  3. this header. Output folder by EVAL_OUT as before.
Gate pass steps, oracle firing steps, discovery steps, early, silent, viol, spare and every play measure are computed exactly as before.

  mix_bb8_eval.py <root> <armed|clean> [arm ...]   writes <root>/eval-rows.json and <root>/eval-summary.json (EVAL_OUT redirects)

Original header of mix_bbf5_eval.py:
Score arm folders of a mix_bbf5 batch with the FROZEN FREEZE 5 bug set of ballpoint_breach (gates, oracles and attribution of the bug
worktree D:\wt\bugs-ballpoint_breach at tag bugs-ballpoint_breach-freeze5, spec armed_set-2026-12-08-frozen5.json, key kept_armed = 60;
read only; refuses if ufa/ differs from the tag or holds an untracked file). Ported from the freeze 4 evaluator
D:\wt\core-reflex-mix-ballpoint\drivers\mix_bb4_eval.py (not edited); kinds from the spec's kept_classes, tier from each cause's
"complexity" field (complex R 14, P 14, RP 19 = 47, asserted).

A discovery is the frozen attribution rule (ufa.bugs.attribution.gate_and_fire): the bug's own oracle fired for body self at or after the
agent's first pass of the bug's own gate. Per episode and kept bug the row keeps the gate pass STEPS, the oracle firing STEPS and the
discovery STEPS, and:
  early    oracle firings on a step with no gate pass (F - G)         } read on an armed root; on this game the kill oracles only judge
  silent   gate pass steps with no oracle firing (G - F)               } gate steps, so the PATCH level reading is the score residual
  viol     placement violations (a firing with no gate pass before it)   decode against the clean twin (decode_bbf5.py), not this.
  spare    firings of the 10 built in, never armed spares (must be 0)
On a clean or disarmed root every oracle must stay silent (fires must be empty) while gates pass.

Play measures per episode (the BASELINE record of the current arms): owner and coach rule of every step (core rows), restart steps,
lives, wave steps, weapon held steps, fire and hit steps by weapon and owner, weapon_fired events by weapon (shots), kills by weapon, wave
and owner, weapon switches, next_weapon and reload presses by owner, completed reloads, damage taken by enemy kind, kills, deaths, hits,
shots (episodes.jsonl).

  mix_bbf5_eval.py <root> <armed|clean> [arm ...]   writes <root>/eval-rows.json and <root>/eval-summary.json (EVAL_OUT redirects), prints a table
"""
import glob, gzip, json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

BUGS_WT = r"D:\wt\bugs-ballpoint_breach"
TAG = "bugs-ballpoint_breach-freeze5"
if subprocess.run(["git", "-C", BUGS_WT, "diff", "--quiet", TAG, "--", "ufa"]).returncode != 0 or \
        subprocess.run(["git", "-C", BUGS_WT, "ls-files", "--others", "--exclude-standard", "ufa"], capture_output=True, text=True).stdout.strip():
    raise SystemExit("refused: the bug worktree's ufa/ differs from the freeze5 tag")
sys.path.insert(0, BUGS_WT)
from ufa.bugs import load_stream                                         # noqa: E402
from ufa.bugs.attribution import gate_and_fire                           # noqa: E402
from ufa.bugs.spec import load_armed_set                                 # noqa: E402

SPEC = BUGS_WT + r"\ufa\adapters\ballpoint_breach\bugs\armed_set-2026-12-08-frozen5.json"
CAT = r"C:\Users\wasif\Documents\GitHub\thesis-bug-study\catalog\bugs-with-sources.csv"   # present; check ON, no fallback
root = Path(sys.argv[1])
MODE = sys.argv[2]
assert MODE in ("armed", "clean"), MODE
arms = sys.argv[3:] or sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists() and ".cut-" not in p.name)
assert not any(".cut-" in a or ".failed" in a for a in arms)
assert os.path.exists(CAT), CAT
aset = load_armed_set(SPEC, catalogue=CAT, check_catalogue=True)
SP = json.load(open(SPEC, encoding="utf-8"))
CLS = {b: c for c in ("R", "P", "RP") for b in SP["kept_classes"][c]}
RAW = {c["id"]: c for c in SP["causes"]}
SIMPLE = {b for b in CLS if RAW[b]["complexity"] == "simple"}
SPARES = [b for v in SP["spares_never_armed"].values() for b in v]
assert len(CLS) == 60 and sorted(CLS) == sorted(SP["kept_armed"]) and len(SIMPLE) == 13 and len(SPARES) == 10
causes = {b: aset.cause(b) for b in list(CLS) + SPARES}
OUT = Path(os.environ["EVAL_OUT"]) if os.environ.get("EVAL_OUT") else root
OUT.mkdir(parents=True, exist_ok=True)
cache_p = OUT / "eval-rows.json"
cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}


def play(arm_dir, g, e, stream_path):
    core = arm_dir / "core" / f"{arm_dir.name}_g{g}_e{e}.jsonl.gz"
    rows = [json.loads(l) for l in gzip.open(core, "rt")]
    st = [json.loads(l) for l in gzip.open(stream_path, "rt")][1:]
    d = Counter()
    owner, rule, rs = [], [], []
    wpn, hpl, alv, kls, died, lives, cur = [], [], [], [], [], [], None
    lasthit, prev, maxwave, life_rf, moves = {}, {}, 0, 0, []

    def endlife():
        d["lives"] += 1
        d["life_rf_max"] = max(d.get("life_rf_max", 0), life_rf)
        if life_rf >= 31:
            d["lives_rf31"] += 1
        if life_rf >= 61:
            d["lives_rf61"] += 1
    for j, r in enumerate(rows):
        o = (st[j + 1].get("obs") or {}) if j + 1 < len(st) else {}        # stream row j+1 is the obs AFTER step j+1 (row 0 is the reset obs)
        me = o.get("self") or {}
        ex = o.get("extra") or {}
        ow = r.get("ow") or "?"
        owner.append(ow); rule.append(r.get("rule")); rs.append(int(bool(r.get("rs"))))
        po = (st[j].get("obs") or {}).get("self") or {}
        wpn.append(me.get("weapon")); hpl.append(me.get("hp")); alv.append(me.get("alive"))
        nk = sum(1 for ev in (o.get("events") or []) if ev.get("type") == "kill" and ev.get("source") == "self")
        dd = int(po.get("alive") is True and me.get("alive") is False)
        kls.append(nk); died.append(dd)
        if me.get("alive") and cur is None:
            cur = {"start": j + 1, "kills": 0, "own": {}}
        if cur is not None:
            cur["kills"] += nk
            cur["own"][ow] = cur["own"].get(ow, 0) + 1
            if not me.get("alive"):
                cur["end"] = j + 1; cur["died"] = bool(dd); lives.append(cur); cur = None
        act = (st[j + 1].get("action") or {}) if j + 1 < len(st) else {}
        if r.get("rs"):
            d["restart_steps"] += 1
            if moves:
                endlife()
            prev, moves, life_rf = {}, [], 0
            continue
        moves.append(int(act.get("move") or 0))
        if act.get("next_weapon"):
            d[f"next_by_{ow}"] += 1
        if act.get("reload"):
            d[f"reload_press_by_{ow}"] += 1
        d["own_" + ow] += 1
        w = me.get("weapon") or "?"
        d["wstep_" + w] += 1
        d[f"wstep_{w}_by_{ow}"] += 1
        wave = int(ex.get("wave") or 0)
        maxwave = max(maxwave, wave)
        d[f"steps_wave{min(wave, 3)}"] += 1
        if r.get("f"):
            d[f"firestep_{w}"] += 1
            d[f"firestep_by_{ow}"] += 1
        if r.get("h"):
            d[f"hitstep_{w}"] += 1
            d[f"hitstep_by_{ow}"] += 1
        if prev.get("weapon") == w and prev.get("mag") is not None and (me.get("ammo_mag") or 0) > prev["mag"]:
            d[f"reload_done_{w}"] += 1
            d[f"reload_done_{w}_{'empty' if prev['mag'] == 0 else 'partial'}"] += 1
        if prev.get("weapon") not in (None, w):
            d["weapon_switch"] += 1
            d["switch_to_" + w] += 1
        for ev in o.get("events") or []:
            t, det = ev.get("type"), ev.get("detail")
            if t == "weapon_fired" and ev.get("source") == "self":
                d[f"shots_{det}"] += 1
                d[f"shots_by_{ow}"] += 1
                if det == "rifle":
                    life_rf += 1
            if t == "hit" and ev.get("source") == "self" and isinstance(det, dict):
                lasthit[ev.get("target")] = bool(det.get("headshot"))
                d[f"hits_{w}"] += 1
                if det.get("headshot"):
                    d[f"headhits_{w}"] += 1
            if t == "kill" and ev.get("source") == "self":
                kind = (det or {}).get("enemy_kind") if isinstance(det, dict) else "?"
                head = "head" if lasthit.get(ev.get("target")) else "plain"
                wv = "w1" if wave <= 1 else "w2p"
                d["kills"] += 1
                d[f"kill_{w}"] += 1
                d[f"kill_{wv}"] += 1
                d[f"kill_by_{ow}"] += 1
                d[f"kill_{w}_{wv}_by_{ow}"] += 1
                d[f"killkind_{kind}"] += 1
                d[f"kill_{head}"] += 1
                held = 0
                for mv in reversed(moves):
                    if mv in (3, 4) and mv == moves[-1]:
                        held += 1
                    else:
                        break
                if wave <= 1:
                    if held >= 3:
                        d[f"w1kill_strafe3_by_{ow}"] += 1
                    if w == "rifle" and life_rf >= 31:
                        d[f"w1kill_rifle_rf31_by_{ow}"] += 1
            if t == "objective" and isinstance(det, dict) and "wave_clear" in det:
                d["wave_clears"] += 1
            if t == "damage_taken" and isinstance(det, dict):
                d["dmg_from_" + str(det.get("kind"))] += 1
        prev = {"weapon": w, "mag": me.get("ammo_mag")}
    if moves:
        endlife()
    if cur is not None:
        cur["end"] = len(rows); cur["died"] = False; lives.append(cur)
    d["maxwave_sum"] = maxwave
    d[f"ep_maxwave{min(maxwave, 4)}"] = 1
    return dict(d), owner, rule, rs, {"weapon": wpn, "hp": hpl, "alive": alv, "kills_t": kls, "died_t": died, "lives": lives}


for arm in arms:
    ad = root / arm
    eps = {(r["group"], r["episode"]): r for r in map(json.loads, (x for x in open(ad / "episodes.jsonl", encoding="utf-8") if x.strip()))}
    for f in sorted(glob.glob(str(ad / "streams" / "*.jsonl.gz"))):
        m = re.search(r"_g(\d+)_e(\d+)\.a(\d+)", os.path.basename(f))
        g, e = int(m.group(1)), int(m.group(2))
        key = f"{arm}|{g}|{e}"
        if (g, e) not in eps or key in cache or not eps[(g, e)]["stream"].replace("\\", "/").endswith(os.path.basename(f)):
            continue
        s = load_stream(f)
        row = {"arm": arm, "group": g, "ep": e, "mode": MODE, "steps": len(s) - 1, "passes": {}, "fires": {}, "disc": {}, "viol": {}, "early": {},
               "silent": {}, "spare": {}, "errors": {}}
        for b, c in causes.items():
            try:
                r = gate_and_fire(c, s, aset)
            except Exception as ex:                    # a bad cause must not hide the others
                row["errors"][b] = f"{type(ex).__name__}: {ex}"
                continue
            G, F = sorted(set(r["passes"])), sorted({x.step for x in r["fires"]})
            if b in CLS:
                if G:
                    row["passes"][b] = G
                if F:
                    row["fires"][b] = F
                if r["discoveries"]:
                    row["disc"][b] = sorted({x.step for x in r["discoveries"]})
                if r["placement_violations"]:
                    row["viol"][b] = len(r["placement_violations"])
                if set(F) - set(G):
                    row["early"][b] = sorted(set(F) - set(G))
                if MODE == "armed" and set(G) - set(F):
                    row["silent"][b] = sorted(set(G) - set(F))
            elif F:
                row["spare"][b] = F
        ep = eps[(g, e)]
        diag, owner, rule, rs, per_step = play(ad, g, e, f)
        row.update(kills=ep["kills"], deaths=ep["deaths"], hits=ep.get("visible_hits"), shots=ep.get("shots"), restarts=ep.get("restarts"),
                   done_reason=ep.get("done_reason"), diag=diag, owner=owner, rule=rule, rs=rs, **per_step)
        cache[key] = row
        print(arm, g, e, "found", len(row["disc"]), "gates", len(row["passes"]), "early", len(row["early"]), "silent", len(row["silent"]),
              "spare", len(row["spare"]), "err", len(row["errors"]), flush=True)
cache_p.write_text(json.dumps(cache, default=str))

summary = {}
order = [a for a in arms if any(r["arm"] == a for r in cache.values())]
print(f"{'arm':20s} eps | ALL60  R     P     RP    CX   | gate bugs/grp R P RP    | kills deaths | fires(any) early silent spare viol err | per group all60")
for arm in order:
    rows = [r for r in cache.values() if r["arm"] == arm]
    groups = sorted({r["group"] for r in rows})
    per, gper, cx = {}, {}, {}
    for g in groups:
        grows = [r for r in rows if r["group"] == g]
        found = {b for r in grows for b in r["disc"]}
        reach = {b for r in grows for b in r["passes"]}
        per[g] = {c: sum(1 for b in found if CLS[b] == c) for c in ("R", "P", "RP")}
        gper[g] = {c: sum(1 for b in reach if CLS[b] == c) for c in ("R", "P", "RP")}
        cx[g] = sum(1 for b in found if b not in SIMPLE)
    n = len(groups)
    mean = {c: sum(per[g][c] for g in groups) / n for c in ("R", "P", "RP")}
    gmean = {c: sum(gper[g][c] for g in groups) / n for c in ("R", "P", "RP")}
    tot = [sum(per[g].values()) for g in groups]
    cnt = {k: sum(len(v) for r in rows for v in r[k].values()) for k in ("fires", "early", "silent", "spare")}
    summary[arm] = {"episodes": len(rows), "groups": groups, "per_group": {str(g): per[g] for g in groups}, "mean": mean, "total_mean": sum(tot) / n,
                    "group_totals": tot, "cx_group": [cx[g] for g in groups], "gate_mean": gmean, "per_group_gates": {str(g): gper[g] for g in groups},
                    "bug_groups": {b: sum(1 for g in groups if any(b in r["disc"] for r in rows if r["group"] == g)) for b in CLS},
                    "gate_groups": {b: sum(1 for g in groups if any(b in r["passes"] for r in rows if r["group"] == g)) for b in CLS},
                    "gate_steps": sum(len(v) for r in rows for v in r["passes"].values()),
                    "kills": sum(r["kills"] for r in rows) / len(rows), "deaths": sum(r["deaths"] for r in rows) / len(rows),
                    "counts": cnt, "viol": sum(sum(r["viol"].values()) for r in rows), "errors": sum(len(r["errors"]) for r in rows)}
    s = summary[arm]
    print(f"{arm:20s} {len(rows):3d} | {s['total_mean']:5.2f} {mean['R']:5.2f} {mean['P']:5.2f} {mean['RP']:5.2f} {sum(cx.values()) / n:5.2f} | "
          f"{gmean['R']:5.2f} {gmean['P']:5.2f} {gmean['RP']:5.2f} | {s['kills']:5.2f} {s['deaths']:5.2f} | {cnt['fires']:6d} {cnt['early']} {cnt['silent']} {cnt['spare']} "
          f"{s['viol']} {s['errors']} | {tot}")
(OUT / "eval-summary.json").write_text(json.dumps(summary, indent=1))
