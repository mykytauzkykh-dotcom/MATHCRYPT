"""Runs the independent differential verification (quick mode) of the shipped JavaScript mathematics.

Requires Node.js. The oracle is pure Python (no code shared with MATHCRYPT); see
verification/differential.py and MATHEMATICAL_VERIFICATION.md.
"""
import shutil
import subprocess
import sys

import pytest


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js not available")
def test_differential_quick(root, tmp_path):
    r = subprocess.run([sys.executable, str(root / "verification" / "differential.py"), "--quick",
                        "--out", str(tmp_path), "--label", "pytest"], capture_output=True, text=True, timeout=1800)
    assert r.returncode == 0, r.stdout[-4000:] + r.stderr[-2000:]
