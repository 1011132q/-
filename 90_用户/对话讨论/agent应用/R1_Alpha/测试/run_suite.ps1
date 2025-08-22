param(
  [string]$Mode = "mock",
  [string]$Out = "artifacts_latest",
  [switch]$StrictExit
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Split-Path -Parent $scriptDir

# Resolve Python interpreter (venv -> PATH commands)
$python = $null
$venvCandidates = @(
  (Join-Path $repoRoot ".venv\Scripts\python.exe"),
  (Join-Path $repoRoot "venv\Scripts\python.exe"),
  (Join-Path $repoRoot "env\Scripts\python.exe")
)
foreach ($cand in $venvCandidates) {
  if (Test-Path $cand) { $python = $cand; break }
}
if (-not $python) {
  $cmds = @("python", "python3", "py")
  foreach ($c in $cmds) {
    $cmdPath = (Get-Command $c -ErrorAction SilentlyContinue).Source
    if ($cmdPath) { $python = $c; break }
  }
}
if (-not $python) {
  throw "Python interpreter not found. Checked venvs: $($venvCandidates -join ', '); PATH commands python/python3/py not found."
}

# Resolve output directory
if ([System.IO.Path]::IsPathRooted($Out)) {
  $outDir = $Out
} else {
  $outDir = Join-Path $scriptDir $Out
}
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

# Runner script
$runner = Join-Path $scriptDir "r1_onetap_runner.py"
if (-not (Test-Path $runner)) {
  throw "Runner not found at $runner"
}

# Build arguments
$args = @($runner, "--mode", $Mode, "--out", $outDir)
if ($StrictExit) { $args += "--strict-exit" }

Write-Host ("Running: {0} {1}" -f $python, ($args -join ' ')) -ForegroundColor Cyan
& $python @args
$exitCode = $LASTEXITCODE
if ($exitCode -ne 0) {
  Write-Error "Runner failed with exit code $exitCode"
  exit $exitCode
}

# Collect and archive artifacts
$specPath = Join-Path $outDir "spec_alignment_report.json"
if (-not (Test-Path $specPath)) {
  throw "spec_alignment_report.json not found at $specPath"
}

$report = Get-Content -Raw -Path $specPath | ConvertFrom-Json
$suiteId = if ($report.suite_id) { $report.suite_id } else { "suite_unknown" }
$version = if ($report.version) { $report.version } else { "0.0.0" }
$runId   = if ($report.run_id) { $report.run_id } else { (Get-Date -Format "yyyyMMddHHmmss") }
$ts = Get-Date -Format "yyyyMMdd-HHmmss"

$archiveRoot = Join-Path $scriptDir "artifacts_archive"
$target = Join-Path (Join-Path (Join-Path $archiveRoot $suiteId) ("v$version")) ("run_{0}_{1}" -f $runId, $ts)
New-Item -ItemType Directory -Force -Path $target | Out-Null
Copy-Item -Path (Join-Path $outDir "*") -Destination $target -Recurse -Force

Write-Host "Archived artifacts to: $target" -ForegroundColor Green

# Brief summary
$suiteSummary = Join-Path $outDir "suite_summary.json"
$junitPath   = Join-Path $outDir "junit.xml"
$included = @()
if (Test-Path $suiteSummary) { $included += "suite_summary.json" }
if (Test-Path $junitPath)     { $included += "junit.xml" }
if (Test-Path $specPath)      { $included += "spec_alignment_report.json" }
Write-Host ("Included: {0}" -f ($included -join ", "))

exit 0