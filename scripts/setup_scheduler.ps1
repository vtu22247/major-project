# Windows Task Scheduler Setup for Weekly Retraining
# Run this script as Administrator to set up automatic weekly retraining

$ProjectPath = (Get-Location).Path
$PythonPath = Join-Path $ProjectPath ".venv\Scripts\python.exe"
$ScriptPath = Join-Path $ProjectPath "scripts\auto_retrain.py"
$TaskName = "PhishGuard_Weekly_Retrain"

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "PhishGuard AI - Weekly Retraining Scheduler Setup" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as administrator
$currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "Error: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    pause
    exit 1
}

Write-Host "Project Path: $ProjectPath" -ForegroundColor Green
Write-Host "Python Path: $PythonPath" -ForegroundColor Green
Write-Host "Script Path: $ScriptPath" -ForegroundColor Green
Write-Host ""

# Check if paths exist
if (-not (Test-Path $PythonPath)) {
    Write-Host "Error: Python executable not found at $PythonPath" -ForegroundColor Red
    Write-Host "Make sure virtual environment is created!" -ForegroundColor Yellow
    pause
    exit 1
}

if (-not (Test-Path $ScriptPath)) {
    Write-Host "Error: Auto-retrain script not found at $ScriptPath" -ForegroundColor Red
    pause
    exit 1
}

# Remove existing task if it exists
$existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existingTask) {
    Write-Host "Removing existing task..." -ForegroundColor Yellow
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

# Create scheduled task action
$Action = New-ScheduledTaskAction -Execute $PythonPath -Argument $ScriptPath -WorkingDirectory $ProjectPath

# Create trigger for every Monday at 2:00 AM
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 2:00AM

# Create task settings
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable

# Register the scheduled task
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Highest

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Principal $Principal `
    -Description "Automatically retrains PhishGuard AI model every Monday at 2:00 AM with fresh threat data"

Write-Host ""
Write-Host "================================================" -ForegroundColor Green
Write-Host "Success! Scheduled Task Created" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Task Name: $TaskName" -ForegroundColor Cyan
Write-Host "Schedule: Every Monday at 2:00 AM" -ForegroundColor Cyan
Write-Host ""
Write-Host "To view the task:" -ForegroundColor Yellow
Write-Host "  1. Open Task Scheduler (taskschd.msc)" -ForegroundColor Yellow
Write-Host "  2. Look for '$TaskName'" -ForegroundColor Yellow
Write-Host ""
Write-Host "To test the task now:" -ForegroundColor Yellow
Write-Host "  Start-ScheduledTask -TaskName '$TaskName'" -ForegroundColor Yellow
Write-Host ""
Write-Host "To remove the task:" -ForegroundColor Yellow
Write-Host "  Unregister-ScheduledTask -TaskName '$TaskName'" -ForegroundColor Yellow
Write-Host ""
pause
