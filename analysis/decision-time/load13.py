"""Snapshot of the PC load for the addendum: busy share over 10 s and the game drivers running.   python load13.py <label>   appends to load13.log"""
import ctypes, subprocess, sys, time


class FT(ctypes.Structure):
    _fields_ = [("lo", ctypes.c_uint32), ("hi", ctypes.c_uint32)]


def st():
    v = [FT(), FT(), FT()]
    ctypes.windll.kernel32.GetSystemTimes(*[ctypes.byref(x) for x in v])
    v = [x.hi << 32 | x.lo for x in v]
    return v[0], v[1] + v[2]


a = st(); time.sleep(10); b = st()
busy = 1 - (b[0] - a[0]) / (b[1] - a[1])
ps = subprocess.run(["powershell", "-NoProfile", "-Command",
                     "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object { $_.CommandLine }"], capture_output=True, text=True).stdout
keys = ("inner_f4.py", "live_units_r2.py", "vf_run.py", "chain_pb.py", "mix_nxm", "/drivers/c", "\\drivers\\c")
# a game driver runs under two python.exe (venv launcher and base interpreter); count the venv ones only
drivers = sorted({ln.strip()[:160] for ln in ps.splitlines() if "piqueserver\\.venv" in ln and any(k in ln for k in keys)})
with open("load13.log", "a", encoding="utf-8") as f:
    print(time.strftime("%F %T"), sys.argv[1], f"busy {busy:.3f}", f"game drivers {len(drivers)}", file=f)
    for d in drivers:
        print("   ", d, file=f)
print(sys.argv[1], f"busy {busy:.3f}", "drivers", len(drivers))
