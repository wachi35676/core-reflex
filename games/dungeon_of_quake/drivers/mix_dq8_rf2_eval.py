r"""ROUND 2 EVALUATOR COPY (2026-12-16) of mix_dq8_rf_eval.py (sha256 ec258380f71e46c12099c2a2e07cfd9714b1523d06a9f4ad0ddc5521c67f47b5).
Changes, nothing else: (1) pinned at the round 2 commit 6dc5252c072922cc633c8233c27fc908bb45b139, module custom_refill2_2026_12_15 (its first 26
conditions come from the unchanged round 1 module), spec armed_set-refill2-2026-12-15.json, 40 armed ids (frozen 12, round 1 11, round 2
17); (2) the round 2 marks are decoded from extra.engine_frames bits 32 and up, with the same fault rules. Round 1 docstring follows.

REFILL EVALUATOR COPY (dungeon_of_quake, 2026-12-15, BRIEF-NEWCAUSES-2026-12-14) of mix_dq8_eval.py (sha256 d6d99d7b24ab414e8bc12032528fb231e15612a65126962e77e1f4d131c63945).
Changes, nothing else:
  (1) bug worktree D:\wt\bugs-dungeon_of_quake-refill at the refill commit fda4e391dbe553f056848ee6f4845c83bac7e4f3 (its ufa folder must equal that commit);
      the module is custom_refill_2026_12_14 (the frozen 15 conditions by the frozen code copied unchanged, plus the 11 DQ8-RF causes;
      dq8_passes over all 26, decode_bits with the refill bit map); spec armed_set-refill-2026-12-14.json, 23 armed = the 12 frozen ids
      (asserted equal to the frozen spec at tag bugs-dungeon_of_quake-freeze2 of D:\wt\bugs-dungeon_of_quake, read only) then the 11 new;
  (2) the condition list is M.ALL_CAUSES (26); UNARMED stays the three dropped frozen conditions R05, P05, RP01 (their gate passes are
      still reported under passes_unarmed, never counted; their bits are now those of DQ8-RF-RP02, RP03, RP04 and decode to those);
  (3) each row also carries "viol": per armed cause the bits off gate plus the silent gate passes of the episode;
  (4) output files eval-rows-refill.json and eval-summary-refill.json (same row format).
Original docstring follows.

mix_dq8_eval.py <mode root> (EIGHT ARM check on dungeon_of_quake freeze2, 2026-12-11). Reads the bug channel at EVERY step.

Gates and the decoder are the frozen plugin ufa.adapters.dungeon_of_quake.bugs.custom_2026_12_08 of the bug worktree
D:\wt\bugs-dungeon_of_quake, which must equal tag bugs-dungeon_of_quake-freeze2 (git diff against the tag empty for ufa/, checked at start;
the module's sha256 is recorded): dq8_passes (the line by line Python port of the hook's evaluator) and decode_bits. The rules are the bug
job's analyze_dq8.py, unchanged:
  gate pass at row t   the cause's gate (dq8_passes) holds at stream row t (row 0 is the reset observation and never passes)
  bit at row t         bit 8 + b of extra.dead_enemies is set at row t (the hook ORs it after the last frame of a step whose gate passed,
                       just before the observation is sent; the game's own recount clears it in the next frame; no t+1 lag)
  DISCOVERY            the frozen oracle DQ8_BIT on the agent's own body: a bit at row t at or after the cause's first own gate pass in the
                       episode (every DQ8 gate reads the agent's own events, so every firing is on body self)
  ACT OFF GATE         a bit where the gate is false (must be 0); SILENT GATE PASS: an armed cause's gate passes with no bit (must be 0);
                       bits of unarmed causes, a low byte over 9, bits on a reset row (round_start), non integer values: each must be 0;
                       UNEXPLAINED = the sum of those.
For every episode (armed, disarmed or clean): gate passes of all 15 designed conditions (gate reach on the clean build; the 3 unarmed ones
are reported apart and never counted), bit rows (must be 0 off the armed build). Owner and coach rule at each step from the arm's CoreMeter
rows: core row t-1 belongs to control step t, whose applied action led to stream row t (alignment checked by the fire flag against the
action file). Also per step the play facts the diagnosis readers use (weapon, magazine, health, position, alive, perceived enemy) and the
event steps (own kills by gun and target, own hits by gun, amount and target, deaths with their cause, enemy attack damage, pickups by
gun from the ammo rise, health pickups, respawns, resets, weapon switches, fire presses, next_weapon presses).
Writes <mode root>/eval-rows.json (one row per episode) and eval-summary.json (per arm and per bug)."""
import collections, gzip, hashlib, json, subprocess, sys
from pathlib import Path

BUGS_WT = Path(r"D:\wt\bugs-dungeon_of_quake-refill")   # REFILL (1)
TAG = "6dc5252c072922cc633c8233c27fc908bb45b139"
MOD_REL = "ufa/adapters/dungeon_of_quake/bugs/custom_refill2_2026_12_15.py"
SPEC_REL = "ufa/adapters/dungeon_of_quake/bugs/armed_set-refill2-2026-12-15.json"
FROZEN_WT, FROZEN_TAG = r"D:\wt\bugs-dungeon_of_quake", "bugs-dungeon_of_quake-freeze2"
FROZEN_SPEC_REL = "ufa/adapters/dungeon_of_quake/bugs/armed_set_2026-12-08.json"
dirty = subprocess.run(["git", "-C", str(BUGS_WT), "diff", "--name-only", TAG, "--", "ufa"], capture_output=True, text=True, check=True).stdout.strip()
assert not dirty, f"the bug worktree's ufa differs from {TAG}: {dirty}"
sys.path.insert(0, str(BUGS_WT))
from ufa.bugs import load_stream  # noqa: E402
from ufa.adapters.dungeon_of_quake.bugs import custom_refill2_2026_12_15 as M  # noqa: E402  REFILL (1)
assert Path(M.__file__).resolve() == (BUGS_WT / MOD_REL).resolve(), M.__file__
MOD_SHA = hashlib.sha256((BUGS_WT / MOD_REL).read_bytes()).hexdigest()
SPEC = json.loads(subprocess.run(["git", "-C", str(BUGS_WT), "show", f"{TAG}:{SPEC_REL}"], capture_output=True, check=True).stdout)
ARMED = [b for k in ("R", "P", "RP") for b in SPEC["armed"][k]] if isinstance(SPEC["armed"], dict) else list(SPEC["armed"])
_FZ = json.loads(subprocess.run(["git", "-C", FROZEN_WT, "show", f"{FROZEN_TAG}:{FROZEN_SPEC_REL}"], capture_output=True, check=True).stdout)
assert ARMED[:12] == list(_FZ["armed"]) and SPEC["causes"][:len(_FZ["causes"])] == _FZ["causes"], "frozen causes changed"   # REFILL (1)
assert ARMED[12:23] == list(M.RF_CAUSES) and ARMED[23:] == list(M.RF2_CAUSES) and {c["id"]: c["class"] for c in SPEC["causes"] if c["id"] in M.RF_CAUSES} == {'DQ8-RF-R01': 'R', 'DQ8-RF-R02': 'R', 'DQ8-RF-R03': 'R', 'DQ8-RF-P01': 'P', 'DQ8-RF-P02': 'P', 'DQ8-RF-P03': 'P', 'DQ8-RF-P04': 'P', 'DQ8-RF-RP01': 'RP', 'DQ8-RF-RP02': 'RP', 'DQ8-RF-RP03': 'RP', 'DQ8-RF-RP04': 'RP'}
assert len(ARMED) == 40 and {c['id']: c['class'] for c in SPEC['causes'] if c['id'] in M.RF2_CAUSES} == {'DQ8-RF2-P01': 'P', 'DQ8-RF2-P02': 'P', 'DQ8-RF2-P03': 'P', 'DQ8-RF2-P04': 'P', 'DQ8-RF2-P05': 'P', 'DQ8-RF2-P06': 'P', 'DQ8-RF2-P07': 'P', 'DQ8-RF2-P08': 'P', 'DQ8-RF2-RP01': 'RP', 'DQ8-RF2-RP02': 'RP', 'DQ8-RF2-RP03': 'RP', 'DQ8-RF2-RP04': 'RP', 'DQ8-RF2-RP05': 'RP', 'DQ8-RF2-RP06': 'RP', 'DQ8-RF2-RP07': 'RP', 'DQ8-RF2-RP08': 'RP', 'DQ8-RF2-RP09': 'RP'}
UNARMED = [c for c in M.CAUSES if c not in ARMED]   # REFILL (2): DQ8-R05, DQ8-P05, DQ8-RP01
assert UNARMED == ["DQ8-R05", "DQ8-P05", "DQ8-RP01"]
GUNS = ("shotgun", "machinegun", "laserrifle")
root = Path(sys.argv[1])


def own(o):
    return None if o is None else str(o).split("_")[0]            # "reflex_dead" -> reflex, "coach_dead" -> coach


out, summ = {}, collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for ad in sorted(p for p in root.iterdir() if p.is_dir() and (p / "episodes.jsonl").exists()):
    if ".cut" in ad.name or ".failed" in ad.name:
        continue
    arm = ad.name
    for ln in (ad / "episodes.jsonl").read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        e = json.loads(ln)
        g, k = e["group"], e["episode"]
        sp = Path(e["stream_file"])
        s = load_stream(str(sp))
        n = len(s)
        meta_bugs = list(e.get("armed") or [])
        assert not meta_bugs or meta_bugs == ARMED, meta_bugs
        armed = meta_bugs
        P = M.dq8_passes(s)
        core = [json.loads(x) for x in gzip.open(ad / "core" / f"{arm}_g{g}_e{k}.jsonl.gz", "rt", encoding="utf-8") if x.strip()]
        ap_ = Path(str(sp).replace("\\streams\\", "\\actions\\").replace("/streams/", "/actions/")[:-3])
        acts = [json.loads(x) for x in open(ap_, encoding="utf-8") if x.strip()]
        applied = {a["i"]: a["applied"] for a in acts if "applied" in a}
        align_bad = sum(1 for j, c in enumerate(core) if applied.get(j + 1) is not None and applied[j + 1].get("fire", 0) != c.get("f"))
        fire = {c: [] for c in M.ALL_CAUSES}
        faults = collections.Counter()
        fault_ex = []
        W, MAG, HP, POS, ALIVE, AMMO = [], [], [], [], [], []
        ev = collections.defaultdict(list)
        for t in range(n):
            o = s.obs(t)
            me = o.get("self") or {}
            W.append(GUNS.index(me.get("weapon")) if me.get("weapon") in GUNS else None)
            MAG.append(me.get("ammo_mag"))
            HP.append(me.get("hp"))
            p = me.get("pos")
            POS.append([round(float(p[0]), 2), round(float(p[1]), 2)] if p else None)
            ALIVE.append(me.get("alive") is not False)
            ex = o.get("extra") or {}
            am = [int((ex.get("ammo") or {}).get(x) or 0) for x in GUNS]
            AMMO.append(am)
            v = ex.get("dead_enemies")
            evs = o.get("events") or []
            types = {x.get("type") for x in evs}
            if not isinstance(v, int) or isinstance(v, bool):
                faults["non_int"] += 1
                fault_ex.append(f"row {t}: dead_enemies {v!r}")
            else:
                if (v & 0xFF) > 9:
                    faults["low_byte_over_9"] += 1
                    fault_ex.append(f"row {t}: low byte {v & 0xFF}")
                bits = M.decode_bits(v)
                if bits and (t == 0 or "round_start" in types):
                    faults["bit_on_reset"] += 1
                    fault_ex.append(f"row {t}: bits {sorted(bits)} on a reset row")
                for c in bits:
                    fire[c].append(t)
            fr = ex.get("engine_frames")                  # ROUND 2 channel
            if not isinstance(fr, int) or isinstance(fr, bool) or fr < 0 or fr >> (32 + len(M.RF2_CAUSES)):
                faults["bad_frames_word"] += 1
                fault_ex.append(f"row {t}: engine_frames {fr!r}")
            else:
                bits2 = M.decode_frames(fr)
                if bits2 and (t == 0 or "round_start" in types):
                    faults["bit_on_reset"] += 1
                    fault_ex.append(f"row {t}: bits {sorted(bits2)} on a reset row")
                for c in bits2:
                    fire[c].append(t)
            if t == 0:
                continue
            if "round_start" in types:
                ev["reset_t"].append(t)
            for x in evs:
                ty, src, tg, det = x.get("type"), x.get("source"), x.get("target"), x.get("detail")
                if ty == "kill" and src == "self":
                    ev["kill"].append([t, tg, det])
                elif ty == "damage_dealt" and src == "self":
                    ev["hit"].append([t, tg, x.get("amount"), det])
                elif ty == "death" and tg == "self":
                    ev["death"].append([t, str(det)])
                elif ty == "respawn" and tg == "self":
                    ev["respawn_t"].append(t)
                elif ty == "damage_taken" and tg == "self":
                    ev["dmg_taken"].append([t, "enemy" if src not in ("world", None) else str(det), x.get("amount")])
                elif ty == "pickup" and src == "self":
                    if det == "health":
                        ev["hpick"].append(t)
                    else:
                        gun = [GUNS[i] for i in range(3) if am[i] > AMMO[t - 1][i]] if t - 1 < len(AMMO) else []
                        ev["apick"].append([t, gun])
                elif ty == "weapon_fired" and src == "self":
                    ev["shot"].append([t, det])
            if W[t] != W[t - 1] and W[t] is not None and W[t - 1] is not None and ALIVE[t] and ALIVE[t - 1] and "round_start" not in types \
                    and "respawn" not in types and "death" not in types:
                ev["sw"].append([t, GUNS[W[t]]])
        passes = {c: list(P[c]) for c in M.ALL_CAUSES}
        cnt = collections.defaultdict(collections.Counter)
        disc = {}
        for c in M.ALL_CAUSES:
            gp, fp = set(passes[c]), set(fire[c])
            if c in armed:
                cnt[c]["gate"] = len(gp)
                cnt[c]["bit"] = len(fp)
                cnt[c]["off_gate"] = len(fp - gp)
                cnt[c]["silent"] = len(gp - fp)
                first = min(gp) if gp else None
                d = sorted(t for t in fp if first is not None and t >= first)
                if d:
                    disc[c] = d
            elif fp:
                faults["unarmed_bits"] += len(fp)
                fault_ex.append(f"{c}: bits of an unarmed cause at {sorted(fp)[:5]}")
        ow = [own(c.get("ow")) for c in core]
        rule = [c.get("rule") for c in core]
        owner_disc = {}
        for c, d in disc.items():
            t = d[0]
            owner_disc[c] = {"step": t, "ow": ow[t - 1] if 1 <= t <= len(ow) else None, "rule": rule[t - 1] if 1 <= t <= len(rule) else None}
        # lives: a death row (the game's death event; on a world reset the same row carries the respawn) is the LAST row of its life;
        # the next row starts a new life, and so does a reset row (round_start: a RestartEnv restart after a death without respawn)
        B = {x[0] for x in ev["death"]} | set(ev["respawn_t"])
        RS = set(ev["reset_t"])
        lives = []
        for t in range(1, n):
            if not lives or (t - 1) in B or t in RS:
                lives.append([t, t])
            else:
                lives[-1][1] = t
        row = {"arm": arm, "mode": "armed" if armed else "other", "group": g, "ep": k, "n": n, "steps": n - 1, "core_rows": len(core),
               "align_bad": align_bad, "armed_n": len(armed),
               "passes": {c: passes[c] for c in ARMED}, "passes_unarmed": {c: passes[c] for c in UNARMED if passes[c]},
               "passes_parts": {c: passes[c] for c in passes if ":" in c and passes[c]},
               "fire": {c: fire[c] for c in M.ALL_CAUSES if fire[c]}, "disc": disc, "counts": {c: dict(v) for c, v in cnt.items()},
               "viol": {c: cnt[c]["off_gate"] + cnt[c]["silent"] for c in armed},   # REFILL (3)
               "faults": dict(faults), "fault_examples": fault_ex[:20], "n_faults": sum(faults.values()), "owner_disc": owner_disc,
               "owner": ow, "rule": rule, "pe": [c.get("pe") for c in core], "f": [c.get("f") for c in core],
               "nw": [int((applied.get(j + 1) or {}).get("next_weapon", 0) or 0) for j in range(len(core))],
               "rs": [c.get("rs", 0) for c in core], "ho": [c.get("ho") for c in core],
               "weapon": W, "mag": MAG, "hp": HP, "pos": POS, "alive": ALIVE, "lives": lives,
               "kill": ev["kill"], "hit": ev["hit"], "death": ev["death"], "dmg_taken": ev["dmg_taken"], "apick": ev["apick"],
               "hpick": ev["hpick"], "shot": ev["shot"], "sw": ev["sw"], "respawn_t": ev["respawn_t"], "reset_t": ev["reset_t"],
               "kills": e.get("kills"), "deaths": e.get("deaths"), "hits": e.get("hits"), "shots": e.get("shots"),
               "restarts": e.get("restarts"), "stream": e["stream_file"]}
        out[f"{arm}|{g}|{k}"] = row
        S = summ[arm]
        S["_"]["episodes"] += 1
        S["_"]["bit_rows"] += sum(1 for c in fire for _ in fire[c])
        S["_"]["faults"] += sum(faults.values())
        S["_"]["align_bad"] += align_bad
        for c in M.ALL_CAUSES:
            S[c]["gate_steps"] += len(passes[c])
            S[c]["gate_eps"] += bool(passes[c])
            if c in armed:
                for kk in ("bit", "off_gate", "silent"):
                    S[c][kk] += cnt[c][kk]
                S[c]["disc_eps"] += bool(disc.get(c))
(root / "eval-rows-refill.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
res = {}
for arm, S in sorted(summ.items()):
    tot = {k: sum(S[c][k] for c in ARMED) for k in ("gate_steps", "bit", "off_gate", "silent")}
    res[arm] = {"episodes": S["_"]["episodes"], "bit_rows": S["_"]["bit_rows"], "faults": S["_"]["faults"],
                "align_bad": S["_"]["align_bad"], "totals": tot, "unexplained": tot["off_gate"] + tot["silent"] + S["_"]["faults"],
                "unarmed_gate_steps": {c: S[c]["gate_steps"] for c in UNARMED},
                "per_bug": {c: dict(S[c]) for c in ARMED}}
    print(f"{arm:20s} eps {res[arm]['episodes']:3d} gate steps {tot['gate_steps']:6d} bit steps {tot['bit']:6d} off gate {tot['off_gate']} "
          f"silent {tot['silent']} faults {S['_']['faults']} unexplained {res[arm]['unexplained']} cause bit marks {S['_']['bit_rows']} "
          f"core align bad {S['_']['align_bad']}")
(root / "eval-summary-refill.json").write_text(json.dumps({"module": MOD_REL, "module_sha256": MOD_SHA, "tag": TAG, "armed": ARMED, "refill": True, "arms": res},
                                                   indent=1), encoding="utf-8")
