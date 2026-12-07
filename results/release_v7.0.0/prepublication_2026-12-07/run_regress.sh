#!/usr/bin/env bash
# Regression campaign for the pre-publication corrections (7 Dec 2026). Writes only to the directory given as argument.
cd "$(git rev-parse --show-toplevel)"
R=${1:?output directory}
export NODE_PATH=$(npm root -g) CHROME_PATH=/usr/bin/google-chrome
echo "commit $(git rev-parse HEAD)" > $R/commit.txt; sha256sum site/index.html offline/mathcrypt.html >> $R/commit.txt
( time python3 verification/differential.py --out $R/differential --label v7.0.0-final ) > $R/differential_log.txt 2>&1; echo "differential exit $?" >> $R/status.txt
( time python3 verification/phase3/field_checks.py ) > $R/field_checks.txt 2>&1; echo "field_checks exit $?" >> $R/status.txt
python3 -m pytest -q tests/python > $R/pytest.txt 2>&1; echo "pytest exit $?" >> $R/status.txt
node tests/run_builtin_suite_multi.js site/index.html $R/builtin_index chromium-chrome,chromium-pw,firefox,webkit > $R/builtin_index.log 2>&1; echo "builtin_index exit $?" >> $R/status.txt
node tests/run_builtin_suite_multi.js offline/mathcrypt.html $R/builtin_mathcrypt chromium-chrome,chromium-pw,firefox,webkit > $R/builtin_mathcrypt.log 2>&1; echo "builtin_mathcrypt exit $?" >> $R/status.txt
for pg in site/index.html offline/mathcrypt.html; do for m in offline online; do n=$(basename $pg .html)_$m
  node tests/release/release_checks_v700.js $pg $R/release_checks_$n.json $m > $R/release_checks_$n.log 2>&1; echo "release_checks_$n exit $?" >> $R/status.txt; done; done
node tests/ui_smoke_phase4.js site/index.html $R/smoke_index chromium-chrome,chromium-pw,firefox,webkit > $R/smoke_index.log 2>&1; echo "smoke_index exit $?" >> $R/status.txt
node tests/ui_smoke_phase4.js offline/mathcrypt.html $R/smoke_mathcrypt chromium-chrome,chromium-pw,firefox,webkit > $R/smoke_mathcrypt.log 2>&1; echo "smoke_mathcrypt exit $?" >> $R/status.txt
python3 scripts/check_release_metadata.py --out $R/metadata_check.json > $R/metadata_check.txt 2>&1; echo "metadata exit $?" >> $R/status.txt
rm -rf /tmp/freshclone7 && git clone -q . /tmp/freshclone7 -b release/v7.0.0-final && (cd /tmp/freshclone7 && python3 source/build.py >/dev/null && sha256sum site/index.html offline/mathcrypt.html) > $R/build_fresh_clone.txt; python3 source/build.py >/dev/null; echo "in-place rebuild changed files: $(git status --short | wc -l)" >> $R/build_fresh_clone.txt
echo DONE >> $R/status.txt
