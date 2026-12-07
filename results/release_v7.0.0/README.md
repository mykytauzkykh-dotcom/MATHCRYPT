# Results of the 7.0.0 release test campaign (2 December 2026)

Summary: `FINAL_TEST_RESULTS.json` (generated from the raw files by `make_final_test_results.py`).
Checksums: `SHA256SUMS` (run `sha256sum -c SHA256SUMS` inside this folder).

The repository-wide manifest `results/SHA256SUMS` lists the application build; its two lines for
`site/index.html` and `offline/mathcrypt.html` were updated from the 7.0.0-rc.1 build
(`4823355dab85d5ef47825cfaace594a928518790ab5effda6bd263fa677b2bd2`) to the 7.0.0 build. No data file of Phases 1–4
was changed.

**Note (7 December 2026).** Three log files (`build/sw_update_*.json`, `pytest/pytest_v7.0.0.txt`) contained local
directory paths of the build machine. They were replaced by the same files with the paths written as placeholders
(the transformation that the public-history redactor applies), so that `SHA256SUMS` verifies identically in the
private and the public history. Only the path strings changed; no result value changed.
