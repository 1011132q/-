param(
  [string]$ArtifactsDir = "artifacts_latest",
  [switch]$Strict,
  [switch]$VerboseLog
)

$ErrorActionPreference = "Stop"

function Resolve-ScriptDir {
  if ($PSCommandPath) { return Split-Path -Parent $PSCommandPath }
  return Split-Path -Parent $MyInvocation.MyCommand.Path
}

function Save-Json($obj, $path) {
  $json = $obj | ConvertTo-Json -Depth 10
  $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
  [System.IO.File]::WriteAllText($path, $json, $utf8NoBom)
}

try {
  $root = Resolve-ScriptDir
  $artifactsPath = Join-Path $root $ArtifactsDir
  if (-not (Test-Path $artifactsPath)) { throw "Artifacts directory not found: $artifactsPath" }

  $junitPath = Join-Path $artifactsPath "junit.xml"
  $specPath = Join-Path $artifactsPath "spec_alignment_report.json"
  $gateSummaryPath = Join-Path $artifactsPath "quality_gate_summary.json"

  if ($VerboseLog) { Write-Host "[Gate] Using artifacts: $artifactsPath" }

  if (-not (Test-Path $junitPath)) { throw "Missing junit.xml at $junitPath" }
  if (-not (Test-Path $specPath)) { throw "Missing spec_alignment_report.json at $specPath" }

  # Load inputs
  [xml]$junit = Get-Content -Path $junitPath -Raw
  $spec = Get-Content -Path $specPath -Raw | ConvertFrom-Json

  # Extract suite metadata from junit properties
  $suiteId = $junit.testsuite.name
  $version = $null
  if ($junit.testsuite.properties -and $junit.testsuite.properties.property) {
    foreach ($p in $junit.testsuite.properties.property) {
      if ($p.name -eq 'suite_name' -and $p.value) { $suiteId = $p.value }
      if ($p.name -eq 'version' -and $p.value) { $version = $p.value }
    }
  }

  $tests = [int]$junit.testsuite.tests
  $failures = [int]$junit.testsuite.failures

  $alignStatus = $spec.alignment_status
  $failedChecks = @()
  if ($spec.checks) { $failedChecks = @($spec.checks | Where-Object { -not $_.status }) }

  # Robust count for fail_reasons_aggregate
  $failReasonsCount = 0
  if ($null -ne $spec.fail_reasons_aggregate) {
    $fra = $spec.fail_reasons_aggregate
    if ($fra -is [System.Management.Automation.PSObject]) {
      $failReasonsCount = $fra.PSObject.Properties.Count
    } elseif ($fra -is [hashtable]) {
      $failReasonsCount = $fra.Count
    } elseif ($fra -is [System.Collections.IEnumerable] -and -not ($fra -is [string])) {
      $failReasonsCount = @($fra).Count
    }
  }

  if ($VerboseLog) {
    Write-Host "[Gate] junit: tests=$tests, failures=$failures"
    Write-Host "[Gate] spec: align_status=$alignStatus, failed_checks=$($failedChecks.Count), fail_reasons_aggregate_entries=$failReasonsCount"
  }

  $ok = $true
  $reasons = @()

  if ($failures -gt 0) { $ok = $false; $reasons += "JUnit failures=$failures" }
  if ($alignStatus -ne "ok") { $ok = $false; $reasons += "Spec alignment_status=$alignStatus" }
  if ($failedChecks.Count -gt 0) { $ok = $false; $reasons += "Spec failed_checks=$($failedChecks.Count)" }
  if ($failReasonsCount -gt 0) { $ok = $false; $reasons += "Spec fail_reasons_aggregate entries=$failReasonsCount" }

  $gate = [ordered]@{
    suite_id = $suiteId
    run_id = $null
    version = $version
    junit = [ordered]@{ tests = $tests; failures = $failures }
    spec = [ordered]@{ alignment_status = $alignStatus; failed_checks = $failedChecks.Count; fail_reasons_aggregate = $failReasonsCount }
    pass = $ok
    reasons = $reasons
    timestamp = (Get-Date).ToString("s")
  }

  Save-Json -obj $gate -path $gateSummaryPath

  if ($ok) { Write-Host "[Gate] PASS - tests=$tests, failures=$failures, align=$alignStatus"; exit 0 }
  else { Write-Error "[Gate] FAIL - " + ($reasons -join "; "); exit 1 }
}
catch {
  $msg = $_.Exception | Out-String
  try {
    $root = Resolve-ScriptDir
    $artifactsPath = Join-Path $root $ArtifactsDir
    $gateSummaryPath = Join-Path $artifactsPath "quality_gate_summary.json"
    $fallback = [ordered]@{ pass = $false; reasons = @("exception: $msg"); timestamp = (Get-Date).ToString("s") }
    Save-Json -obj $fallback -path $gateSummaryPath
  } catch {}
  Write-Error "[Gate] ERROR: $msg"; exit 1
}