# Phase 3 — machine-check the Lean models on native Windows. Run in PowerShell from formal\lean:
#   Set-ExecutionPolicy -Scope Process Bypass; .\check_lean.ps1
# (Alternatively use WSL and check_lean.sh.) Writes evidence to build_evidence\ — send that folder back zipped.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Get-Command lake -ErrorAction SilentlyContinue)) {
  Invoke-WebRequest -Uri https://raw.githubusercontent.com/leanprover/elan/master/elan-init.ps1 -OutFile elan-init.ps1
  powershell -ExecutionPolicy Bypass -File .\elan-init.ps1 -NoPrompt 1 -DefaultToolchain none
  $env:Path = "$env:USERPROFILE\.elan\bin;$env:Path"
}
$bad = Select-String -Path MathcryptFormal\*.lean, MathcryptFormal.lean -Pattern '\b(sorry|admit)\b'
if ($bad) { $bad; throw "sorry/admit found" }
Invoke-WebRequest -Uri https://raw.githubusercontent.com/leanprover-community/mathlib4/master/lean-toolchain -OutFile lean-toolchain
lake update
lake exe cache get
New-Item -ItemType Directory -Force build_evidence | Out-Null
lake build 2>&1 | Tee-Object -FilePath build_evidence\build_log.txt
$status = $LASTEXITCODE
@("date_utc: $((Get-Date).ToUniversalTime().ToString('s'))Z", (Get-Content lean-toolchain), (lean --version), (lake --version), "lake build exit status: $status") |
  Out-File build_evidence\environment.txt -Encoding utf8
Copy-Item lake-manifest.json, lean-toolchain build_evidence\
Get-FileHash MathcryptFormal\*.lean, MathcryptFormal.lean | Format-Table Hash, Path | Out-File build_evidence\source_sha256.txt
Write-Host "exit status $status - send back: formal\lean\build_evidence (zip it)"
