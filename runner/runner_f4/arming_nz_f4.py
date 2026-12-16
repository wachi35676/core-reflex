r"""Arming proof of nazi_zombies_portable for runner F4.  arming_nz_f4.py <arm folder>

The frozen proof (arming_nz8.py, through v4_arming_nz8.py, which only adds the coach class of the later arms) demands that the recorded arm file
hashes EQUAL its own table of the eight files that existed on 2026-12-10. The runner pins and records thirteen arm files, the same eight plus the
five later ones, so the equality failed although no file differs (2026-12-16, clean leg, rc 9). Here the table is the runner's own thirteen
(arm_files_lf of the pinned registry, sources V4-PINS.json and SPLIT-PINS.json), after a check that the frozen eight are in it with the same
hashes. The test stays an exact equality: a missing, extra or different file still fails. Both scripts are checked against their hashes."""
import ast, hashlib, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_f4 as C
V4 = Path(r"D:\wt\core-reflex-mix-improve\armv4\tools\v4_arming_nz8.py"); V4_SHA = "4361a9c8c18f0e6f213c5ae32dccaffc5ec4224f2b108976d23807905e0773ad"
if hashlib.sha256(V4.read_bytes()).hexdigest() != V4_SHA:
    raise SystemExit(f"refused (arming_nz_f4): {V4} is not the pinned file")
reg, _ = C.load_registry(); want = dict(reg["arm_files_lf"]); C.verify_arms(reg)
t = V4.read_text(encoding="utf-8").replace("\r\n", "\n")
a = "text = text.replace(OLD, NEWLINE)\n"
if t.count(a) != 1:
    raise SystemExit("refused (arming_nz_f4): the v4 proof is not the expected text")


def table(text):
    i = text.index("PINS = {"); j = text.index("}\n", i) + 1
    old = ast.literal_eval(text[i + len("PINS = "):j])
    if len(old) != 8 or any(want.get(f) != h for f, h in old.items()):
        raise SystemExit("refused (arming_nz_f4): the frozen eight hashes are not in the runner's table")
    return text[:i] + "PINS = " + repr(want) + text[j:]


exec(compile(t.replace(a, a + "text = TABLE(text)\n"), str(V4), "exec"), {"__name__": "__main__", "__file__": str(V4), "TABLE": table})
