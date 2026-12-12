"""Runs every test file and prints one summary table."""
import subprocess
import sys
from pathlib import Path

rows = []
for path in sorted(Path("tests").glob("test_*.py")):
    module = f"tests.{path.stem}"
    result = subprocess.run([sys.executable, "-m", module], capture_output=True, text=True)
    line = next((l for l in result.stdout.splitlines() if l.startswith("RESULT|")), None)
    if line:
        _, name, passed, failed, secs = line.split("|")
        rows.append((module, name, passed, failed, secs, "PASS" if failed == "0" else "FAIL"))
    else:                                     # a file that crashed or has no summary line
        ok = result.returncode == 0
        rows.append((module, "(no summary)", "-", "0" if ok else "?", "-", "PASS" if ok else "FAIL"))
        if not ok:
            print(f"--- {module} crashed:\n{result.stdout}\n{result.stderr}")

print(f"{'Test file':<26}{'Suite':<34}{'Passed':>7}{'Failed':>7}{'Time(s)':>9}  Result")
for r in rows:
    print(f"{r[0]:<26}{r[1]:<34}{r[2]:>7}{r[3]:>7}{r[4]:>9}  {r[5]}")
print(f"\n{sum(r[5] == 'PASS' for r in rows)}/{len(rows)} test files passed")
