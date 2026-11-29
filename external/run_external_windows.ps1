# MATHCRYPT 7.0 — external verification on native Windows (SymPy + PARI/GP). SageMath does not run natively on
# Windows: use external/run_external_wsl.sh --sage inside WSL 2 for it.
#
# Before running (one time):
#   1. Install Python 3.11+ from https://www.python.org/downloads/windows/ (tick "Add python.exe to PATH").
#   2. Install PARI/GP with the Windows installer from https://pari.math.u-bordeaux.fr/download.html
#      (the "Windows" section; note the version you installed).
#   3. In PowerShell, from the repository root:
#        Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
#        .\external\run_external_windows.ps1
#      If gp.exe is not found automatically:  .\external\run_external_windows.ps1 -GpExe "C:\path\to\gp.exe"
# Output: MATHCRYPT_external_results_<date>.zip in your Documents folder — send it back (attach it in the chat).
param([string]$GpExe = "")
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

$expect = "c6b77352d722fe5e7d81a0581b4c12388e79a32328188fb41c4debbc401171bb"
$got = (Get-FileHash external\inputs.json -Algorithm SHA256).Hash.ToLower()
if ($got -ne $expect) { throw "inputs.json checksum mismatch ($got) - do not modify the inputs" }

Write-Host "== 1. Python environment with SymPy"
py -3 -m venv .venv-mathcrypt-ext
$py = ".\.venv-mathcrypt-ext\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install sympy

Write-Host "== 2. locate gp.exe"
if (-not $GpExe) {
  $c = Get-Command gp.exe -ErrorAction SilentlyContinue
  if ($c) { $GpExe = $c.Source } else {
    $cand = Get-ChildItem -Path "C:\Program Files*", "$env:LOCALAPPDATA" -Recurse -Filter "gp*.exe" -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -match '^gp(-[\d.]+)?\.exe$' } | Select-Object -First 1
    if ($cand) { $GpExe = $cand.FullName }
  }
}
if ($GpExe) { $env:GP_EXE = $GpExe; Write-Host "gp: $GpExe" } else { Write-Warning "gp.exe not found - PARI/GP comparison will be recorded as unavailable" }

Write-Host "== 3. comparisons (correctness first; timings are secondary)"
foreach ($t in "selftest", "sympy", "gp") { & $py external\compare_external.py run --tool $t; if ($LASTEXITCODE -gt 2) { Write-Warning "$t exited with $LASTEXITCODE" } }

Write-Host "== 4. environment record and archive"
$envf = "external\results\environment_windows.txt"
"date_utc: $((Get-Date).ToUniversalTime().ToString('s'))Z" | Out-File $envf -Encoding utf8
(Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture | Out-String) | Out-File $envf -Append -Encoding utf8
& $py --version | Out-File $envf -Append -Encoding utf8
& $py -c "import sympy; print('sympy', sympy.__version__)" | Out-File $envf -Append -Encoding utf8
if ($GpExe) { "gp: $GpExe" | Out-File $envf -Append -Encoding utf8; "print(version());quit;" | & $GpExe -q -f | Out-File $envf -Append -Encoding utf8 }
$out = Join-Path ([Environment]::GetFolderPath("MyDocuments")) ("MATHCRYPT_external_results_" + (Get-Date -Format "yyyyMMdd_HHmm") + ".zip")
Compress-Archive -Path external\results\* -DestinationPath $out -Force
(Get-FileHash $out -Algorithm SHA256).Hash
Write-Host "Done. Send back: $out"
