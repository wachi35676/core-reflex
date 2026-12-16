"""Wait until the PC is below 50 percent busy for 5 minutes (or 3 hours at the latest), then run sweep2. The load is logged in second_sweep.log."""
import ctypes, subprocess, sys, time


class FT(ctypes.Structure):
    _fields_ = [("lo", ctypes.c_uint32), ("hi", ctypes.c_uint32)]


def st():
    v = [FT(), FT(), FT()]
    ctypes.windll.kernel32.GetSystemTimes(*[ctypes.byref(x) for x in v])
    v = [x.hi << 32 | x.lo for x in v]
    return v[0], v[1] + v[2]


t0, calm = time.mktime(time.strptime("2026-12-16 16:23:24", "%Y-%m-%d %H:%M:%S")), 0      # the first watch began here; a restart keeps its 3 hour limit
log = open("second_sweep.log", "a")
print(time.strftime("%F %T"), "watch restarted, the first one was lost at 16:31", file=log, flush=True)
while calm < 5 and time.time() - t0 < 3 * 3600:
    a = st()
    time.sleep(60)
    b = st()
    busy = 1 - (b[0] - a[0]) / (b[1] - a[1])
    calm = calm + 1 if busy < 0.5 else 0
    print(time.strftime("%F %T"), f"busy {busy:.2f} calm minutes {calm}", file=log, flush=True)
print(time.strftime("%F %T"), "start", "calm" if calm >= 5 else "time limit", file=log, flush=True)
raise SystemExit(subprocess.call([sys.executable, "run_all.py", "timing", "sweep2"]))
