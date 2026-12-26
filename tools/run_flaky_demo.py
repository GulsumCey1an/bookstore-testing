"""Runs the flaky demo 20 times before and after the repair, same 20 seeds.

Usage (from the project root):  python tools/run_flaky_demo.py
Result: evidence/flaky_runs.txt
"""
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = 20


def run(job):
    version, seed = job
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-v", "--tb=line",
         "-p", "no:cacheprovider", f"flaky_demo/{version}"],
        cwd=ROOT, capture_output=True, text=True,
        env={**os.environ, "ORDER_SEED": str(seed)})
    order = re.findall(r"::(\w+) (PASSED|FAILED)", result.stdout)
    outcome = {0: "PASS", 1: "FAIL"}.get(result.returncode, "ERROR")
    return version, seed, outcome, ", ".join(f"{n}={s}" for n, s in order)


jobs = [(v, seed) for v in ("before", "after") for seed in range(1, RUNS + 1)]
with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(run, jobs))
lines = [f"{v:6} seed={s:<2} {o}  {d}" for v, s, o, d in results]
for version in ("before", "after"):
    outcomes = [o for v, _, o, _ in results if v == version]
    lines.append(f"{version}: {outcomes.count('PASS')} passed, "
                 f"{outcomes.count('FAIL')} failed, "
                 f"{outcomes.count('ERROR')} errors, {RUNS} runs")
(ROOT / "evidence" / "flaky_runs.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
