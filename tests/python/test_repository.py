"""Repository-level checks: reproducible build, metadata consistency, structure."""
import json
import re
import shutil
import subprocess
import sys

import pytest

yaml = pytest.importorskip("yaml")

# v7.0.0: the version DOI is PENDING (assigned by Zenodo on deposit); until then the metadata cite the concept DOI
# (all versions). The 6.0.0 version DOI must remain listed as the previous release.
DOI = "10.5281/zenodo.24540764"
PREVIOUS_DOI = "10.5281/zenodo.24540765"
VERSION = "7.0.0"
TITLE = ("MATHCRYPT 7.0: An Interactive Computational Research Platform for "
         "Diophantine Equations, Number Theory, and Modern Cryptography")


def test_build_is_byte_reproducible(root, tmp_path):
    """source/build.py must regenerate the committed site/index.html exactly."""
    work = tmp_path / "repo"
    (work / "site").mkdir(parents=True)
    (work / "offline").mkdir()
    shutil.copytree(root / "source", work / "source")
    subprocess.run([sys.executable, str(work / "source" / "build.py")], check=True,
                   capture_output=True)
    built = (work / "site" / "index.html").read_bytes()
    assert built == (root / "site" / "index.html").read_bytes()
    assert built == (root / "offline" / "mathcrypt.html").read_bytes()


def test_citation_cff_matches_zenodo_record(root):
    cff = yaml.safe_load((root / "CITATION.cff").read_text(encoding="utf-8"))
    assert cff["cff-version"] == "1.2.0"
    assert cff["title"] == TITLE
    assert cff["version"] == VERSION
    assert cff["doi"] == DOI
    assert "date-released" not in cff  # release date PENDING until the release exists
    assert PREVIOUS_DOI in [i["value"] for i in cff["identifiers"]]
    assert cff["repository-code"] == "https://github.com/mykytauzkykh-dotcom/MATHCRYPT"
    author = cff["authors"][0]
    assert (author["family-names"], author["given-names"]) == ("Uzkykh", "Mykyta")
    assert author["orcid"] == "https://orcid.org/0009-0001-7704-8083"
    assert set(cff["license"]) == {"MIT", "CC-BY-4.0"}
    pc = cff["preferred-citation"]
    assert pc["doi"] == DOI and pc["title"] == TITLE and pc["version"] == VERSION


def test_in_app_metadata_matches_citation(root):
    m9j = (root / "source" / "modules" / "m9j.js").read_text(encoding="utf-8")
    build = (root / "source" / "build.py").read_text(encoding="utf-8")
    for text in (m9j, build):
        assert DOI in text
        assert f"'{VERSION}'" in text
    assert TITLE in build


def test_recorded_test_results_all_pass(root):
    data = json.loads((root / "tests" / "test_results.json").read_text(encoding="utf-8"))
    results = data["r"]
    assert len(results) == 248
    assert all(ok for _, ok, *_ in results)


def test_required_repository_files_exist(root):
    required = [
        "README.md", "LICENSE", "LICENSE-DOCS.md", "CITATION.cff", "CHANGELOG.md",
        "CONTRIBUTING.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md", "requirements.txt",
        ".gitignore", "docs/ARCHITECTURE.md", "docs/ALGORITHMS.md",
        "docs/MATHEMATICAL_FOUNDATIONS.md", "docs/TEST_REPORT.md",
        "docs/KNOWN_LIMITATIONS.md", "docs/REPRODUCTION.md", "examples/README.md",
        "examples/reference.py", ".github/workflows/ci.yml", "site/index.html",
        "offline/mathcrypt.html",
    ]
    missing = [p for p in required if not (root / p).is_file()]
    assert not missing, missing


def test_no_obvious_secrets(root):
    pattern = re.compile(
        r"(ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}|"
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,})")
    hits = []
    for path in root.rglob("*"):
        if ".git" in path.parts or not path.is_file() or path.suffix in {".png", ".pdf", ".zip"}:
            continue
        if pattern.search(path.read_text(encoding="utf-8", errors="ignore")):
            hits.append(str(path.relative_to(root)))
    assert not hits, hits


def test_release_metadata_consistent(root, tmp_path):
    """scripts/check_release_metadata.py (7.0.0 rules, version DOI PENDING) must pass. Added 7 Dec 2026."""
    pytest.importorskip("yaml")
    out = tmp_path / "metadata_check.json"
    r = subprocess.run([sys.executable, str(root / "scripts" / "check_release_metadata.py"), "--out", str(out)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["failed"] == 0 and data["passed"] >= 20
