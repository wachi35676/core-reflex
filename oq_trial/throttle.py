"""R-1f pace throttle for our game runs. Logic copied from coach_set_r10.py (timing only: heartbeat.json keys t and
episode of the newest-heartbeat training unit per lane, same unit consecutive samples only), with two additions:
no pause when no training unit has a heartbeat newer than 30 minutes (R-1f is finished), and the baseline is stored
in <trial root>/throttle-baseline.json so each arm process does not sample it again.

    make_throttle(log_path) -> before_episode(g, k)      log_path = <root>/<game>/<set>/<arm>/throttle.log
"""
import json
import time
from pathlib import Path

LANES = {"lane1": Path(r"D:\fps-slr\reflex-r1f\lane1\units"), "lane2": Path(r"D:\fps-slr\reflex-r1f\lane2\units")}
FRESH_S = 1800
BASELINE_MIN = 20


def sample():
    """Per lane: (unit name, episode counter, heartbeat mtime) of the newest-heartbeat training unit. Timing only."""
    out = {}
    for lane, d in LANES.items():
        best = None
        for u in d.glob("train__*"):
            hb = u / "heartbeat.json"
            try:
                m = hb.stat().st_mtime
                if best is None or m > best[0]:
                    j = json.loads(hb.read_text(encoding="utf-8"))
                    best = (m, u.name, int(j["episode"]))
            except Exception:                                              # noqa: BLE001
                pass
        out[lane] = None if best is None else (best[1], best[2], best[0])
    return out


def r1f_finished(s=None) -> bool:
    s = s or sample()
    return not any(v and time.time() - v[2] < FRESH_S for v in s.values())


class Throttle:
    def __init__(self, logf, base_file):
        self.hist = []
        self.logf = Path(logf)
        self.base_file = Path(base_file)
        self.base = None
        self.logf.parent.mkdir(parents=True, exist_ok=True)

    def log(self, m):
        s = time.strftime("%H:%M:%S ") + m
        with open(self.logf, "a", encoding="utf-8") as f:
            f.write(s + chr(10))

    def tick(self):
        self.hist.append((time.time(), sample()))
        self.hist = [h for h in self.hist if h[0] > time.time() - 3600]

    def pace(self, minutes):
        self.tick()
        now = time.time()
        win = [h for h in self.hist if h[0] >= now - minutes * 60 - 20]
        if len(win) < 3 or win[-1][0] - win[0][0] < minutes * 60 * 0.7:
            return None
        r = {}
        for lane in LANES:
            de, dt = 0, 0.0
            for (t0, s0), (t1, s1) in zip(win, win[1:]):
                if s0[lane] and s1[lane] and s0[lane][0] == s1[lane][0]:
                    de += max(0, s1[lane][1] - s0[lane][1])
                    dt += t1 - t0
            if dt < minutes * 60 * 0.4:
                return None
            r[lane] = de / (dt / 60)
        return r

    def baseline(self):
        try:
            b = json.loads(self.base_file.read_text(encoding="utf-8"))
            if b and all(v > 0 for v in b.values()):
                self.base = b
                return
        except Exception:                                                  # noqa: BLE001
            pass
        self.log(f"baseline sampling for {BASELINE_MIN} min")
        t0 = time.time()
        while time.time() - t0 < BASELINE_MIN * 60:
            if r1f_finished():
                self.log("R-1f has no fresh heartbeat; no baseline, no pausing")
                return
            self.tick()
            time.sleep(30)
        b = self.pace(BASELINE_MIN)
        if not b or min(b.values()) <= 0:
            self.log("no usable baseline; not pausing")
            return
        self.base = b
        self.base_file.write_text(json.dumps(b), encoding="utf-8")
        self.log(f"baseline pace episodes/min {b}")

    def before(self, g, k):
        while True:
            if r1f_finished():
                self.log(f"g{g} e{k}: no R-1f training heartbeat in the last 30 minutes, proceeding")
                return
            if self.base is None:
                self.baseline()
                if self.base is None:
                    return
            cur = self.pace(10)
            if cur is None:
                self.log(f"g{g} e{k}: no 10 minute history yet, proceeding")
                return
            slow = {lane: round(cur[lane] / self.base[lane], 2) for lane in LANES}
            ok = all(cur[lane] >= self.base[lane] / 1.3 for lane in LANES)
            self.log(f"g{g} e{k}: ratio-to-baseline {slow} -> {'go' if ok else 'PAUSE'}")
            if ok:
                return
            end = time.time() + 120
            while time.time() < end:
                self.tick()
                time.sleep(30)


def make_throttle(log_path):
    p = Path(log_path)
    root = p.parents[3] if len(p.parents) > 3 else p.parent
    return Throttle(p, root / "throttle-baseline.json").before
