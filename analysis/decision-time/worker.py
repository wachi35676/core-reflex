"""One agent on one game: replay its own recorded observations through the agent's true decision path, compare every action, and time.

    python worker.py job.json            (PYTHONPATH is set by the parent, see run_all.py)

job: game, arm, dir (recorded arm folder), eps [[group, episode, attempt]...], launch_seed, passes, cpu, out, own (false = proxy observations)
No game is started: the adapter class is only built to read its capabilities, and the env handed to the agent raises on any use.
"""
import ctypes, gc, gzip, hashlib, importlib, json, os, re, sys, time
from array import array
from pathlib import Path

job = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.GetCurrentThread.restype = ctypes.c_void_p
k32.GetCurrentProcess.restype = ctypes.c_void_p
k32.QueryThreadCycleTime.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulonglong)]
k32.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
k32.GetPriorityClass.argtypes = [ctypes.c_void_p]
PROC, THR = k32.GetCurrentProcess(), k32.GetCurrentThread()
if job.get("cpu") is not None:
    if not k32.SetProcessAffinityMask(PROC, 1 << int(job["cpu"])):
        raise SystemExit("affinity refused")
_c = ctypes.c_ulonglong()
_cr = ctypes.byref(_c)


def cycles():
    k32.QueryThreadCycleTime(THR, _cr)
    return _c.value


class FT(ctypes.Structure):
    _fields_ = [("lo", ctypes.c_uint32), ("hi", ctypes.c_uint32)]


def system_times():
    """(idle, total) of all logical processors, in 100 ns units."""
    i, k, u = FT(), FT(), FT()
    k32.GetSystemTimes(ctypes.byref(i), ctypes.byref(k), ctypes.byref(u))
    v = [x.hi << 32 | x.lo for x in (i, k, u)]
    return v[0], v[1] + v[2]                                                       # kernel time includes idle time


def cycle_rate():
    """Thread cycles per nanosecond: best of 25 short busy spins (the least disturbed spin gives the highest rate)."""
    best = 0.0
    for _ in range(25):
        c0, t0 = cycles(), time.perf_counter_ns()
        while time.perf_counter_ns() - t0 < 2_000_000:
            pass
        c1, t1 = cycles(), time.perf_counter_ns()
        best = max(best, (c1 - c0) / (t1 - t0))
    return best


game, arm_name, d = job["game"], job["arm"], Path(job["dir"])
import core_reflex, ufa, mixlab                                                    # noqa: E402
from mixlab import arms_ext                                                        # noqa: E402
arms_ext.install()
for m in ("variants_improve5", "variants_improve6", "variants_improve7", "variants_improve8", "variants_improve9", "variants_improve10", "variants_split"):
    importlib.import_module("mixlab." + m)
from core_reflex import arms as A, games as G                                     # noqa: E402
try:
    from core_reflex import coach_versions                                         # only the later game archives have it
except ImportError:
    coach_versions = None
from oq_trial.arms_base import PassHarness                                         # noqa: E402
try:
    from core_reflex.restart import derive_seed
except ImportError:
    derive_seed = None
from ufa.contract import Action                                                    # noqa: E402
from ufa.r1f import plan_f as P                                                    # noqa: E402
from ufa.reflex import aim_v2                                                      # noqa: E402
from ufa.registry import load_adapter_class                                        # noqa: E402
G.register_plan(game)


class NoEnv:
    def __getattr__(self, k):
        raise RuntimeError(f"the agent asked the game env for {k!r}")


def lf(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def new_layer():
    ad = load_adapter_class(P.GAMES[game]["adapter_module"])()
    cfg = dict(P.GAMES[game]["launch_config"])
    try:
        from ufa.adapter_fixes import enabled_groups
        ad._fix = enabled_groups(cfg)
    except Exception as e:                                                         # noqa: BLE001
        print("no adapter_fixes", e)
    for k in ("config", "cfg"):
        if not hasattr(ad, k) or getattr(ad, k) in (None, {}):
            try:
                setattr(ad, k, cfg)
            except Exception:                                                      # noqa: BLE001
                pass
    layer = aim_v2.make_layer(ad, {"humanlike_layer": P.LAYER_VERSION, "aim_helper": "1.0"}, game=game, aim_seed=job["launch_seed"], strict=True)
    layer._configure(ad.capabilities())
    return layer


def new_arm(layer):
    if coach_versions is not None:
        coach_versions.select(game, None)
    arm = A.make_arm(arm_name, job["launch_seed"], game)
    arm.launch_seed = job["launch_seed"]
    arm.bind(NoEnv(), layer.capabilities())
    return arm


def load(g, e, a):
    """Raw json lines of the stream (strings, so they add nothing to the garbage collector's work) and the recorded actions."""
    sd, ad_ = d / "streams", d / "actions"
    rn = job.get("rec_arm", arm_name)
    with gzip.open(sd / f"{rn}_g{g}_e{e}.a{a}.jsonl.gz", "rt", encoding="utf-8") as f:
        lines = f.read().splitlines()
    meta = json.loads(lines[0])["meta"]
    intended, applied = {}, {}
    with open(ad_ / f"{rn}_g{g}_e{e}.a{a}.jsonl", encoding="utf-8") as f:
        for ln in f:
            x = json.loads(ln)
            if "a" in x:
                intended[x["i"]] = x["a"]
            elif "applied" in x:
                applied[x["i"]] = x["applied"]
    return {"g": g, "e": e, "meta": meta, "rows": lines[1:], "a": intended, "ap": applied}


def canon(x):
    return json.loads(json.dumps(x, default=str))


eps = [load(*x) for x in job["eps"]]
layer0 = new_layer()
gcx = [0, 0, 0]          # ns inside collections during the current span, generation 2 count, start


def gccb(phase, info):
    if phase == "start":
        gcx[2] = time.perf_counter_ns()
    else:
        gcx[0] += time.perf_counter_ns() - gcx[2]
        gcx[1] += int(info["generation"] == 2)


gc.callbacks.append(gccb)
ns, cyc, gcn = array("q"), array("q"), array("q")
res = {"job": job, "python": sys.version, "core_reflex": core_reflex.__file__, "ufa": ufa.__file__, "mixlab": mixlab.__file__,
       "priority_class": k32.GetPriorityClass(PROC), "gc_threshold": gc.get_threshold(), "gc_enabled": gc.isenabled(),
       "arm_files_lf": {p.name: lf(p) for p in sorted(Path(mixlab.__file__).parent.glob("*.py"))}, "passes": []}
pc = time.perf_counter_ns
timing = bool(job.get("timing"))
kinds = None
for pno in range(job["passes"]):
    arm = new_arm(layer0)
    harness = PassHarness(arm)
    gc.collect()
    rate = cycle_rate() if timing else None
    nd = bad = baderr = 0
    first = None
    perep = []
    kd = array("b")
    rl = []
    i0, s0 = system_times()
    for ep in eps:
        arm.reset(ep["meta"]["seed"])
        harness.reset(ep["meta"]["seed"])
        b0, n0 = bad, nd
        for i in range(len(ep["rows"]) - 1):
            row = json.loads(ep["rows"][i])
            if row["i"] != i:
                raise SystemExit(f"row order {row['i']} {i}")
            obs = row["obs"]
            del row
            gcx[0] = 0
            c0 = cycles()
            t0 = pc()
            # ------------------------------------------------ the timed span: exactly what the episode player does with the agent
            if (obs.get("self") or {}).get("alive") is False:
                arm.dead_step()
            a = harness.act(obs, arm)
            # ------------------------------------------------
            t1 = pc()
            c1 = cycles()
            if timing:
                ns.append(t1 - t0); cyc.append(c1 - c0); gcn.append(gcx[0])
            nd += 1
            if pno == 0:
                tr = getattr(getattr(arm, "coach", None), "last_trace", None) or {}
                rl.append([tr.get("rule"), tr.get("intention"), arm.info.get("owner"), arm.info.get("mode"), len(obs.get("actors") or []), len(obs.get("perceived") or [])])
                kd.append((1 if (obs.get("self") or {}).get("alive") is False else 0) + (2 if arm.info.get("owner") == "reflex" else 0))
            want = ep["a"].get(i + 1)
            if want is None:
                raise SystemExit(f"no recorded action {i + 1}")
            if job.get("own", True) and canon(a.to_dict()) != want:
                bad += 1
                if first is None:
                    first = {"g": ep["g"], "e": ep["e"], "i": i + 1, "got": a.to_dict(), "want": want}
        perep.append({"g": ep["g"], "e": ep["e"], "decisions": nd - n0, "differing": bad - b0})
    i1, s1 = system_times()
    if pno == 0:
        kinds, rules = kd, rl
    res["passes"].append({"pass": pno, "decisions": nd, "differing": bad, "first": first, "episodes": perep, "cycles_per_ns": rate,
                          "system_busy_share": round(1 - (i1 - i0) / max(1, s1 - s0), 4)})
    if bad and not timing:
        break

# ---------------------------------------------------------------- the human like limits (layer 1.1), measured apart on the recorded actions
if job.get("layer"):
    lay = []
    for pno in range(job["passes"]):
        layer = new_layer()
        gc.collect()
        ra, pe = array("q"), array("q")
        badp = bada = n = 0
        for ep in eps:
            layer._seen.clear()
            layer.macro.reset(ep["meta"]["seed"])
            nrs = 0
            for i, ln in enumerate(ep["rows"]):
                obs = json.loads(ln)["obs"]
                wantp = obs.pop("perceived", None)
                obs.pop("humanlike", None)
                if i and "restart_obs_events" in obs:              # an in episode restart resets the layer with a derived seed
                    nrs += 1
                    layer._seen.clear()
                    layer.macro.reset(derive_seed(ep["meta"]["seed"], nrs))
                t0 = pc()
                o = layer._perceive(obs)
                t1 = pc()
                pe.append(t1 - t0)
                badp += o["perceived"] != wantp
                if i + 1 in ep["a"]:
                    da = dict(ep["a"][i + 1])
                    if isinstance(da.get("look"), list):
                        da["look"] = tuple(da["look"])
                    act = Action(**da)
                    layer._last_obs = o
                    t0 = pc()
                    r = layer.resolve_action(act)
                    t1 = pc()
                    ra.append(t1 - t0)
                    w = ep["ap"].get(i + 1)
                    bada += w is not None and canon(r.to_dict()) != {k: w.get(k) for k in r.to_dict()}
                    n += 1
        lay.append({"pass": pno, "n": n, "perceive_differs": badp, "applied_differs": bada})
        if timing:
            for nm, arr in (("perceive", pe), ("resolve", ra)):
                with open(job["out"] + f".layer-{nm}-{pno}.i64", "wb") as f:
                    arr.tofile(f)
    res["layer"] = lay
res["kinds"] = {"dead": sum(1 for x in kinds if x & 1), "reflex_owner": sum(1 for x in kinds if x & 2)}
if timing:
    with gzip.open(job["out"] + ".steps.json.gz", "wt", encoding="utf-8") as f:
        json.dump({"kinds": list(kinds), "rule_intention_owner_mode_actors_perceived": rules}, f)
    for nm, arr in (("ns", ns), ("cyc", cyc), ("gc", gcn)):
        with open(job["out"] + f".{nm}.i64", "wb") as f:
            arr.tofile(f)
Path(job["out"] + ".json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
p = res["passes"][-1]
print(game, arm_name, "decisions", p["decisions"], "differing", [x["differing"] for x in res["passes"]], "first", p["first"] and str(p["first"])[:400],
      "layer", res.get("layer", [{}])[0])
