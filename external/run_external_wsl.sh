#!/usr/bin/env bash
# MATHCRYPT 7.0 — external verification against SymPy, PARI/GP and (optionally) SageMath, for Linux or WSL 2.
# Run from the repository root:   bash external/run_external_wsl.sh            (SymPy + PARI/GP)
#                                  bash external/run_external_wsl.sh --sage     (also installs and runs SageMath)
# Needs: Ubuntu/Debian (tested commands: Ubuntu 24.04 in WSL 2), sudo, internet. Node.js is NOT needed:
# MATHCRYPT's outputs are already in external/mathcrypt_outputs.json (identical inputs: external/inputs.json).
# Output: ~/MATHCRYPT_external_results_<date>.zip  — send this file back (attach it in the chat).
set -euo pipefail
cd "$(dirname "$0")/.."
WITH_SAGE=0; [ "${1:-}" = "--sage" ] && WITH_SAGE=1
EXPECT_INPUTS=c6b77352d722fe5e7d81a0581b4c12388e79a32328188fb41c4debbc401171bb
got=$(sha256sum external/inputs.json | cut -d' ' -f1)
[ "$got" = "$EXPECT_INPUTS" ] || { echo "inputs.json checksum mismatch ($got) - do not modify the inputs"; exit 1; }

echo "== 1. system packages (PARI/GP, Python venv)"
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip pari-gp libpari-dev zip

echo "== 2. Python environment with SymPy (and cypari2 if it installs)"
python3 -m venv "$HOME/.venvs/mathcrypt-ext"
. "$HOME/.venvs/mathcrypt-ext/bin/activate"
python -m pip install --upgrade pip
python -m pip install sympy
python -m pip install cypari2 || echo "cypari2 not installed - the gp executable will be used for PARI instead"

echo "== 3. comparisons (correctness first; timings are recorded but secondary)"
python external/compare_external.py run --tool selftest || true
python external/compare_external.py run --tool sympy    || true
python external/compare_external.py run --tool gp       || true
python external/compare_external.py run --tool pari     || true
deactivate

if [ "$WITH_SAGE" = 1 ]; then
  echo "== 4. SageMath via Miniforge (conda-forge); this downloads ~2-4 GB"
  if [ ! -x "$HOME/miniforge3/bin/conda" ]; then
    curl -L -o /tmp/Miniforge3.sh "https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh"
    bash /tmp/Miniforge3.sh -b -p "$HOME/miniforge3"
  fi
  "$HOME/miniforge3/bin/conda" create -y -n mathcrypt-sage -c conda-forge sage python=3.11
  "$HOME/miniforge3/bin/conda" run -n mathcrypt-sage python external/compare_external.py run --tool sage || true
fi

echo "== 5. environment record and archive"
{ echo "date_utc: $(date -u +%FT%TZ)"; uname -a; cat /etc/os-release | head -3; python3 --version
  echo "gp: $(echo 'print(version());quit;' | gp -q -f 2>/dev/null)"
  "$HOME/.venvs/mathcrypt-ext/bin/python" -c "import sympy; print('sympy', sympy.__version__)"
  "$HOME/.venvs/mathcrypt-ext/bin/python" -c "import cypari2; print('cypari2', cypari2.__version__)" 2>/dev/null || echo "cypari2: not installed"
} > external/results/environment_wsl.txt
OUT="$HOME/MATHCRYPT_external_results_$(date -u +%Y%m%d_%H%M).zip"
zip -r "$OUT" external/results >/dev/null
sha256sum "$OUT"
echo "Done. Send back: $OUT"
