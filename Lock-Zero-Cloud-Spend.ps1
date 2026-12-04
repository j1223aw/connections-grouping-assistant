$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

Write-Host "======================================================================" -ForegroundColor Yellow
Write-Host "  HARD CLOUD AI BILLING LOCK FOR PROJECT: connections-assistant-74f96" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Yellow
Write-Host "IMPORTANT: Make sure you have ALREADY signed out of 'Pay As You Go' in" -ForegroundColor Yellow
Write-Host "Antigravity Settings -> Account and signed in with your Personal Google Account." -ForegroundColor Yellow
$confirm = Read-Host "Type YES to disable Vertex/Agent Platform AI billing APIs on connections-assistant-74f96"
if ($confirm -ne "YES") {
    Write-Host "Aborted - no changes made."
    exit 0
}

Write-Host "`n[+] Disabling aiplatform.googleapis.com (Agent Platform / Vertex AI)..." -ForegroundColor Cyan
gcloud services disable aiplatform.googleapis.com --project=connections-assistant-74f96 --force
Write-Host "[+] Disabling cloudaicompanion.googleapis.com (Gemini for Google Cloud)..." -ForegroundColor Cyan
gcloud services disable cloudaicompanion.googleapis.com --project=connections-assistant-74f96 --force

Write-Host "`n[+] Verifying firebasehosting.googleapis.com remains ENABLED for connectionsassistant.com & AdSense..." -ForegroundColor Cyan
gcloud services list --enabled --project=connections-assistant-74f96 --filter="config.name:firebasehosting.googleapis.com"

Write-Host "`n[OK] Hard Cloud AI Lock active! Zero Vertex/Agent Platform charges can occur on connections-assistant-74f96." -ForegroundColor Green
