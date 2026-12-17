r"""Read another Windows process's command line and environment block from its PEB (read only, ctypes, x64 layout).

Used by mix_stn_run.py as the per launch ARMING PROOF: the game's node server reads the armed list from its own environment
variable UFA_BUGS (server/game.js line 2 of the patched build), so the variable is read back from the live process itself.
  peb_env.read(pid) -> {"cmdline": str, "env": {name: value}}
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes

PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
nt = ctypes.WinDLL("ntdll")


class PBI(ctypes.Structure):
    _fields_ = [("Reserved1", ctypes.c_void_p), ("PebBaseAddress", ctypes.c_void_p), ("Reserved2", ctypes.c_void_p * 2),
                ("UniqueProcessId", ctypes.c_void_p), ("Reserved3", ctypes.c_void_p)]


k32.OpenProcess.restype = wintypes.HANDLE
k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
k32.ReadProcessMemory.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.CloseHandle.argtypes = [wintypes.HANDLE]


def _read(h, addr: int, n: int) -> bytes:
    buf = ctypes.create_string_buffer(n)
    got = ctypes.c_size_t(0)
    if not k32.ReadProcessMemory(h, ctypes.c_void_p(addr), buf, n, ctypes.byref(got)):
        raise OSError(ctypes.get_last_error(), f"ReadProcessMemory {addr:#x} {n}")
    return buf.raw[:got.value]


def _ptr(h, addr: int) -> int:
    return int.from_bytes(_read(h, addr, 8), "little")


def read(pid: int) -> dict:
    h = k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, int(pid))
    if not h:
        raise OSError(ctypes.get_last_error(), f"OpenProcess {pid}")
    try:
        pbi = PBI()
        st = nt.NtQueryInformationProcess(h, 0, ctypes.byref(pbi), ctypes.sizeof(pbi), None)
        if st != 0:
            raise OSError(st, "NtQueryInformationProcess")
        params = _ptr(h, pbi.PebBaseAddress + 0x20)
        cl_len = int.from_bytes(_read(h, params + 0x70, 2), "little")
        cl_buf = _ptr(h, params + 0x78)
        cmdline = _read(h, cl_buf, cl_len).decode("utf-16-le")
        env_ptr = _ptr(h, params + 0x80)
        env_size = _ptr(h, params + 0x3F0)
        raw = _read(h, env_ptr, env_size).decode("utf-16-le", errors="replace")
        env = {}
        for item in raw.split("\0"):
            if not item:
                continue
            k, sep, v = item[1:].partition("=")          # names may start with "=" (drive cwd entries)
            if sep:
                env[item[0] + k] = v
        return {"cmdline": cmdline, "env": env}
    finally:
        k32.CloseHandle(h)


if __name__ == "__main__":
    import os, subprocess, sys, time
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(5)"], env={**os.environ, "UFA_BUGS": "A,B,C"})
    time.sleep(1)
    r = read(p.pid)
    print("self test:", r["env"].get("UFA_BUGS"), "|", r["cmdline"][:80])
    p.kill()
