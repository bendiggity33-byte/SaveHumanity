"""Isolation wrapper (PR #13 integration).

The ea3c7a92 implementation lives in src/savehumanity/ — the same top-level
package name as main's root savehumanity/. Running both suites in one pytest
process would collide on sys.modules['savehumanity']. So main CI collects
THIS test, which runs the ea3c7a92 suite in a clean subprocess with
PYTHONPATH=src (where src/savehumanity is the intended package).
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_ea3c7a92_src_suite_isolated():
    env = dict(os.environ)
    env["PYTHONPATH"] = os.path.join(ROOT, "src") + os.pathsep + env.get("PYTHONPATH", "")
    r = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests_ea3c7a92", "-v"],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, f"ea3c7a92 isolated suite failed:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}"
