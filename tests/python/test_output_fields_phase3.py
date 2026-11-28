"""Phase 3 regression tests: returned fields that the Phase 1/2 suites did not check.

* factorBig: `probable` must be true iff some prime factor is >= psi13 (detects Phase 1 mutant H40 and Phase 2
  blinded mutant B093; see results/phase3/field_gap_demo.csv);
* crtSolve: `coprime`, `cp`, and the consistency of the displayed step texts;
* pellSolve: `periodLen`, partial quotients and the h^2 - D k^2 values shown in the step table;
* mu, tau, sigma, legendre, primRoots, cfRational, fibLuc, sieveE: values against independent oracles.
Set MATHCRYPT_SRC to run the checks against another source tree (e.g. a mutant)."""
import json
import os
import shutil
import subprocess
import sys

import pytest

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js not available")


def test_output_fields(root):
    sys.path.insert(0, str(root))
    from verification.phase3 import field_checks as FC
    fails, counts = FC.check_all(os.environ.get("MATHCRYPT_SRC"), quick=False)
    assert sum(counts.values()) > 20000
    assert not fails, {k: v[:3] for k, v in fails.items()}


@pytest.mark.xfail(strict=True, reason="Known minor finding (Phase 3): primRoots(1) returns roots [] but count 1")
def test_primroots_n1_consistent(root, tmp_path):
    ti, to = tmp_path / "t.json", tmp_path / "o.json"
    ti.write_text(json.dumps([["primRoots", ["1"]]]))
    subprocess.run(["node", str(root / "verification" / "phase3" / "field_eval.js"), str(ti), str(to)], check=True)
    v = json.loads(to.read_text())[0]["v"]
    assert len(v["roots"]) == int(v["count"])
