"""Phase 2 regression test: shipped strongLucas() and primality() on large NON-Mersenne primes and structured
composites (expected values from the independent oracle; see tests/refs/phase2_lucas_fixture.json)."""
import json
import shutil
import subprocess
import sys

import pytest


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js not available")
def test_lucas_fixture(root, tmp_path):
    fx = json.loads((root / "tests" / "refs" / "phase2_lucas_fixture.json").read_text())
    tasks = [["strongLucas", [c["n"]]] for c in fx["cases"]] + [["primality", [c["n"]]] for c in fx["cases"]]
    tasks += [["strongLucas", [str(n)]] for n, _ in fx["small"]]
    ti, to = tmp_path / "t.json", tmp_path / "o.json"
    ti.write_text(json.dumps(tasks))
    subprocess.run(["node", str(root / "verification" / "js_eval.js"), str(ti), str(to)], check=True, timeout=600)
    res = json.loads(to.read_text())
    k = len(fx["cases"])
    bad = []
    for c, r in zip(fx["cases"], res[:k]):
        if not (r["ok"] and r["v"] == c["strongLucas"]):
            bad.append(("strongLucas", c["category"], c["n"][:30]))
    for c, r in zip(fx["cases"], res[k:2 * k]):
        if not (r["ok"] and r["v"]["prime"] == c["prime"] and r["v"]["certainty"] == c["certainty"]):
            bad.append(("primality", c["category"], c["n"][:30]))
    for (n, e), r in zip(fx["small"], res[2 * k:]):
        if not (r["ok"] and r["v"] == e):
            bad.append(("strongLucas-small", n))
    assert not bad, bad[:10]
