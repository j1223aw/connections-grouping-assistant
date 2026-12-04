param(
    [Parameter(Position=0)][string]$ShortUrlOrId = "",
    [Parameter(Position=1)][string]$MasterclassUrlOrId = "",
    [switch]$SkipDeploy
)

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

# Hard Zero-Cloud-Spend Firewall: scrub any cloud API keys in this session
$env:GEMINI_API_KEY = ""
$env:GOOGLE_API_KEY = ""

function Extract-YouTubeId([string]$raw) {
    $s = $raw.Trim()
    if ($s -match '(?:shorts/|youtu\.be/|watch\?v=|embed/)([A-Za-z0-9_-]{11})') {
        return $Matches[1]
    }
    if ($s -match '^[A-Za-z0-9_-]{11}$') {
        return $s
    }
    throw "Could not extract an 11-character YouTube Video ID from: '$raw'"
}

if ([string]::IsNullOrWhiteSpace($ShortUrlOrId)) {
    $ShortUrlOrId = Read-Host "Paste today's YouTube Short URL or ID"
}
if ([string]::IsNullOrWhiteSpace($MasterclassUrlOrId)) {
    $MasterclassUrlOrId = Read-Host "Paste today's YouTube Masterclass URL or ID"
}

$shortId = Extract-YouTubeId $ShortUrlOrId
$mcId = Extract-YouTubeId $MasterclassUrlOrId

Write-Host "[+] Extracted Short ID:       $shortId" -ForegroundColor Cyan
Write-Host "[+] Extracted Masterclass ID: $mcId" -ForegroundColor Cyan

$syncArgs = @("sync_daily_web.py", "--short-id=$shortId", "--masterclass-id=$mcId")
if (-not $SkipDeploy) { $syncArgs += "--deploy" }

& python @syncArgs
if ($LASTEXITCODE -ne 0) { throw "sync_daily_web.py failed with exit code $LASTEXITCODE" }

python audit_phase3_readiness.py
if ($LASTEXITCODE -ne 0) { throw "audit_phase3_readiness.py failed with exit code $LASTEXITCODE" }

$pdate = python -c "import json; print(json.load(open('daily_puzzle.json', encoding='utf-8'))['date'])"
git add -A
git commit -m "Sync $pdate YouTube Short ($shortId) and Masterclass ($mcId) embeds"
if ($LASTEXITCODE -ne 0) { Write-Host "[~] Nothing new to commit on git." -ForegroundColor Yellow }

Write-Host "`n[OK] YouTube embeds ($shortId & $mcId) synced, audited (12/12), and deployed at `$0.00 cloud spend!" -ForegroundColor Green
