param(
    [string]$Date = "",
    [switch]$SkipRenders,
    [switch]$SkipDeploy,
    [switch]$ForceRestage
)

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

# Hard Zero-Cloud-Spend Firewall: scrub any cloud API keys in this session
$env:GEMINI_API_KEY = ""
$env:GOOGLE_API_KEY = ""
$env:ANTIGRAVITY_AI_MODE = "local"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  CONNECTIONS ASSISTANT - 100% LOCAL (`$0 CLOUD SPEND) MORNING PIPELINE" -ForegroundColor Cyan
Write-Host "  GPU: NVIDIA NVENC + Local Ollama (gemma4-fast) | Cloud Keys: SCRUBBED" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

python -c "from generate_daily_evergreen import ensure_ollama_online; ensure_ollama_online()"
if ($LASTEXITCODE -ne 0) { throw "Local Ollama failed to start at http://localhost:11434." }

$cmdArgs = @("render_daily_pipeline.py")
if ($Date -ne "") { $cmdArgs += @("--date", $Date) }
if ($SkipRenders) { $cmdArgs += "--skip-renders" }
if (-not $SkipDeploy) { $cmdArgs += "--deploy" }
if ($ForceRestage) { $cmdArgs += "--force-stage" }

& python @cmdArgs
if ($LASTEXITCODE -ne 0) { throw "render_daily_pipeline.py exited with code $LASTEXITCODE" }

python audit_phase3_readiness.py
if ($LASTEXITCODE -ne 0) { throw "audit_phase3_readiness.py reported compliance issues." }

$pdate = python -c "import json; print(json.load(open('daily_puzzle.json', encoding='utf-8'))['date'])"
$pid_num = python -c "import json; print(json.load(open('daily_puzzle.json', encoding='utf-8'))['puzzle_number'])"

git add -A
git commit -m "Publish $pdate (Puzzle #$pid_num) local daily pipeline, case study, and web sync"
if ($LASTEXITCODE -ne 0) { Write-Host "[~] Nothing new to commit on git." -ForegroundColor Yellow }

Write-Host "`n[OK] Morning pipeline complete at `$0.00 cloud spend!" -ForegroundColor Green
Write-Host "Next, after uploading Drop 1 (Short) & Drop 3 (Masterclass) to YouTube, run:" -ForegroundColor Yellow
Write-Host '  .\Sync-YouTube-Links.ps1 "<SHORT_URL_OR_ID>" "<MASTERCLASS_URL_OR_ID>"' -ForegroundColor White
